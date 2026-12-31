"""Give MACE-MPA-0 extra training on calculated stresses of stretched uranium crystals.

python3 finetune.py 20        train on 20 materials, write model-20.pt
python3 finetune.py 110       train on all of them, which takes about as long
python3 finetune.py 110 1     the same with other random choices, write model-110-1.pt
python3 finetune.py 110 1 no-relatives    leave out every material with carbon or nitrogen
python3 finetune.py 110 1 no-others       leave out as many random materials without carbon or nitrogen
python3 finetune.py 110 1 plus-carbides-nitrides    add 110 carbides and nitrides without uranium
python3 finetune.py 110 1 plus-others               add 110 other materials without uranium instead

Most of the model's stress error is one constant per material, because its crystal is a little too big or small.
Stiffness is how the stress changes with stretching. So the error is split in two, and the changing part counts most.

The test materials are not in training.xyz or added.xyz, so the model never sees them.
"""
import argparse
import copy
import csv
import random
import sys

import torch
from ase.io import read
from ase.units import GPa
from mace import data
from mace.calculators import mace_mp
from mace.tools import torch_geometric, utils

TEST_MATERIALS = {"U", "UC", "UN", "UO2", "UTe2", "UAs", "USb", "UCoAl"}
ADDED_NEVER = {"TiC", "ZrC", "HfC", "TiN", "ZrN", "HfN", "NbN", "ThO2", "MgO"}
CHECK_MATERIALS = 20  # kept aside to decide when to stop training
STEPS = 600  # the same for every run, so only the amount of data changes
CHECK_EVERY = 50
GROUP = 4  # stretched crystals of one material that are compared with each other
BATCH = 2 * GROUP
SIZE_WEIGHT = 0.02  # the constant part is about 40 times bigger when squared, and would drown out the stiffness
LEARNING_RATE = 1e-4  # falls to zero by the last step, so the training settles
OUTLIER = 0.5  # GPa. Errors above this count less, because a few odd crystals would otherwise drown out the rest


def split(crystals, amount, seed):
    """Choose materials at random. With the same seed, a bigger run contains every smaller one."""
    names = sorted({atoms.info["material"] for atoms in crystals})
    random.Random(seed).shuffle(names)
    check, train = set(names[:CHECK_MATERIALS]), set(names[CHECK_MATERIALS : CHECK_MATERIALS + amount])
    if len(train) < amount:
        sys.exit(f"only {len(names) - CHECK_MATERIALS} materials are available for training")
    return [[atoms for atoms in crystals if atoms.info["material"] in part] for part in (train, check)]


def leave_out(train, check, which, seed):
    """Make the two groups for the fourth bet, described in hypothesis-4.md."""
    relatives = {atoms.info["material"] for atoms in train if {"C", "N"} & set(atoms.symbols)}
    others = sorted({atoms.info["material"] for atoms in train} - relatives)
    dropped = relatives if which == "no-relatives" else set(random.Random(seed).sample(others, len(relatives)))
    # Relatives must not help choose when to stop either.
    check = [atoms for atoms in check if not {"C", "N"} & set(atoms.symbols)]
    return [atoms for atoms in train if atoms.info["material"] not in dropped], check


def add_in(train, which, seed):
    """Add materials without uranium for the tenth test, described in hypothesis-added-carbides.md.

    The kept-aside materials stay the same as without them, so only the training data changes.
    """
    with open("added.csv", newline="") as f:
        chosen = {row["material"] for row in csv.DictReader(f) if row["group"] == which and int(row["seed"]) == seed}
    if not chosen:
        sys.exit(f"added.csv has no materials for seed {seed}")
    added = [atoms for atoms in read("added.xyz", ":") if atoms.info["material"] in chosen]
    formulas = {atoms.info["formula"] for atoms in added}
    assert not ADDED_NEVER & formulas and not any("U" in atoms.symbols for atoms in added), "a test material was added"
    return train + added


def grouped(names, rng):
    """Positions of the crystals in random groups of one material each. Leftover crystals wait for another round."""
    groups = []
    for name in sorted(set(names)):
        places = [i for i, other in enumerate(names) if other == name]
        rng.shuffle(places)
        groups += [places[i : i + GROUP] for i in range(0, len(places) - GROUP + 1, GROUP)]
    rng.shuffle(groups)
    return groups


def prepare(crystals, model):
    table = utils.AtomicNumberTable([int(z) for z in model.atomic_numbers])
    keys = data.KeySpecification(info_keys={"stress": "stress"}, arrays_keys={})
    ready = []
    for atoms in crystals:
        stressed = atoms.copy()
        stressed.info["stress"] = atoms.get_stress()
        config = data.config_from_atoms(stressed, key_specification=keys)
        ready.append(data.AtomicData.from_config(config, z_table=table, cutoff=float(model.r_max)))
    return ready


def batches(ready, groups):
    ordered = [ready[i] for group in groups for i in group]
    return torch_geometric.dataloader.DataLoader(ordered, batch_size=BATCH, shuffle=False)


def miss(model, batch, device, training):
    """Stress error in GPa, as the part that changes with stretching and the constant part of each group.

    The atoms are settled, so the forces should be zero too.
    """
    batch = batch.to(device)
    out = model(batch.to_dict(), training=training, compute_stress=True)
    error = ((out["stress"] - batch["stress"]) / GPa).view(-1, GROUP, 3, 3)
    constant = error.mean(1, keepdim=True)
    return error - constant, constant, out["forces"]


def average(x):
    """Average that lets very large errors count less."""
    return torch.nn.functional.huber_loss(x, torch.zeros_like(x), delta=OUTLIER)


def check(model, loader, device):
    """Typical size of the changing part and of the constant part, in GPa."""
    model.eval()
    parts = [[part.detach().flatten() for part in miss(model, batch, device, False)[:2]] for batch in loader]
    return [torch.cat(part).pow(2).mean().sqrt().item() for part in zip(*parts)]


def main(amount, seed=0, which=None):
    torch.manual_seed(seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    crystals = read("training.xyz", ":")
    assert not TEST_MATERIALS & {atoms.info["formula"] for atoms in crystals}, "a test material is in the training data"
    train, checking = split(crystals, amount, seed)
    if which in ("plus-carbides-nitrides", "plus-others"):
        train = add_in(train, which, seed)
    elif which:
        train, checking = leave_out(train, checking, which, seed)
    torch.set_default_dtype(torch.float64)
    model = mace_mp(model="medium-mpa-0", device=device, default_dtype="float64", return_raw_model=True).double().to(device)
    for weight in model.parameters():
        weight.requires_grad = True
    rng = random.Random(seed)
    names = [atoms.info["material"] for atoms in train]
    one_group_each = {checking[g[0]].info["material"]: g for g in grouped([a.info["material"] for a in checking], rng)}
    check_batches = batches(prepare(checking, model), one_group_each.values())
    train = prepare(train, model)
    (best, constant), best_model = check(model, check_batches, device), copy.deepcopy(model)
    start = best_model
    print(f"{len(train)} crystals of {len(set(names))} materials on {device}")
    print("Errors on the materials kept aside, in GPa")
    print(f"step    0  stiffness part {best:.4f}  size part {constant:.3f}", flush=True)
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)
    slower = torch.optim.lr_scheduler.LinearLR(optimizer, start_factor=1, end_factor=0, total_iters=STEPS)
    step = 0
    while step < STEPS:
        for batch in batches(train, grouped(names, rng)):
            model.train()
            changing, constant, forces = miss(model, batch, device, True)
            optimizer.zero_grad()
            (average(changing) + SIZE_WEIGHT * average(constant) + forces.pow(2).mean()).backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 10)
            optimizer.step()
            slower.step()
            step += 1
            if step % CHECK_EVERY == 0 or step == STEPS:
                error, constant = check(model, check_batches, device)
                print(f"step {step:4}  stiffness part {error:.4f}  size part {constant:.3f}", flush=True)
                if error < best:
                    best, best_model = error, copy.deepcopy(model)
            if step == STEPS:
                break
    file = "-".join(["model", str(amount), *([str(seed)] if seed or which else []), *([which] if which else [])]) + ".pt"
    # Only the change in each weight is saved, in half precision, so the file is about 18 MB instead of 79 MB.
    before = dict(start.named_parameters())
    torch.save({name: (new - before[name]).detach().half().cpu() for name, new in best_model.named_parameters()}, file)
    print(f"best: {best:.4f} GPa, saved as {file}")


if __name__ == "__main__":
    options = argparse.ArgumentParser()
    options.add_argument("amount", type=int)
    options.add_argument("seed", type=int, nargs="?", default=0)
    options.add_argument("which", nargs="?", choices=["no-relatives", "no-others", "plus-carbides-nitrides", "plus-others"])
    main(**vars(options.parse_args()))

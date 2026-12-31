"""Why did seed 3 of test 10 keep the untrained model? Repeat it and save what the normal run throws away.

    python3 check_seed3.py plus-carbides-nitrides     (or plus-others, or uranium-only)

At every check it writes the stiffness error of each kept-aside material, and it saves the model of that step.
Results are described in findings.md, Test 10. added-carbides-seed3.csv holds the stiffness of the last-step models.
"""
import json
import random
import sys

import torch

import finetune

SEED = 3
group = sys.argv[1]
errors, start = [], {}
_, checking = finetune.split(finetune.read("training.xyz", ":"), 110, SEED)
names = [atoms.info["material"] for atoms in checking]
order = {names[places[0]]: places for places in finetune.grouped(names, random.Random(SEED))}  # same order as finetune.py
formula = {atoms.info["material"]: atoms.info["formula"] for atoms in checking}
normal_check, save = finetune.check, torch.save


def check(model, loader, device):
    model.eval()
    changing = torch.cat([finetune.miss(model, batch, device, False)[0].detach() for batch in loader])
    each = changing.pow(2).flatten(1).mean(1).sqrt().tolist()
    errors.append({f"{formula[name]} {name}": error for name, error in zip(order, each, strict=True)})
    with open(f"seed3-{group}.json", "w") as f:
        json.dump(errors, f, indent=1)
    now = {name: weight.detach().clone() for name, weight in model.named_parameters()}
    if start:
        save({n: (now[n] - start[n]).half() for n in now}, f"seed3-{group}-step{finetune.CHECK_EVERY * (len(errors) - 1)}.pt")
    else:
        start.update(now)
    return normal_check(model, loader, device)


finetune.check = check
torch.save = lambda model, file: save(model, "seed3-" + file)  # do not replace the model used in the test
finetune.main(110, SEED, None if group == "uranium-only" else group)

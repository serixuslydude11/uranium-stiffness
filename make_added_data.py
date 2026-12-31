"""Pick the materials without uranium for the tenth test and write added.csv and added.xyz.

The rule is in hypothesis-added-carbides.md. You only need this to rebuild the two files.
It needs: pip install pyarrow requests

For each seed it draws 55 carbides and 55 nitrides, and one control for each of them: a material with another nonmetal
in place of carbon or nitrogen, the same number of elements and the same number of stretched crystals.
"""
import csv
import random
from concurrent.futures import ThreadPoolExecutor

from ase.io import write

from make_training_data import ELASTICITY, MAX_ATOMS, crystals_in, open_table

SEEDS = 4
EACH = 55
NONMETALS = set("H He B C N O F Ne Si P S Cl Ar Ge As Se Br Kr Sb Te I Xe At Rn".split())
MAIN_GROUP_METALS = set("Li Be Na Mg Al K Ca Ga Rb Sr In Sn Cs Ba Tl Pb Bi Po Fr Ra".split())
# No material made only of one of these pairs may be used, whatever its formula or crystal structure.
TEST_PAIRS = [{"Ti", "C"}, {"Zr", "C"}, {"Hf", "C"}, {"Ti", "N"}, {"Zr", "N"}, {"Hf", "N"}, {"Nb", "N"}, {"Th", "O"}]


def candidates():
    """Materials of two or three elements: a transition metal, lanthanide or actinide, one nonmetal, maybe another metal."""
    columns = ["material_id", "formula_pretty", "elements", "nsites", "state", "fitting_data"]
    for row in open_table(ELASTICITY).read(columns=columns).to_pylist():
        elements = set(row["elements"])
        metals = elements - NONMETALS
        if row["state"] != "successful" or row["nsites"] > MAX_ATOMS or "U" in elements or elements in TEST_PAIRS:
            continue
        if len(elements) in (2, 3) and len(elements & NONMETALS) == 1 and metals - MAIN_GROUP_METALS:
            yield row


def shape(row):
    return len(row["elements"]), len(row["fitting_data"]["deformation_tasks"])


def draw(rows, seed):
    rng = random.Random(seed)
    added = [row for element in "CN" for row in rng.sample([r for r in rows if element in r["elements"]], EACH)]
    others = [row for row in rows if not {"C", "N"} & set(row["elements"])]
    rng.shuffle(others)
    controls = []
    for row in added:
        match = next(other for other in others if shape(other) == shape(row))
        others.remove(match)
        controls.append(match)
    return {"plus-carbides-nitrides": added, "plus-others": controls}


if __name__ == "__main__":
    rows = sorted(candidates(), key=lambda row: row["material_id"])
    drawn = [(seed, group, row) for seed in range(SEEDS) for group, part in draw(rows, seed).items() for row in part]
    with open("added.csv", "w", newline="") as f:
        csv.writer(f).writerows([["seed", "group", "material", "formula"], *[[s, g, r["material_id"], r["formula_pretty"]] for s, g, r in drawn]])
    wanted = {}
    for _, _, row in drawn:
        data = row["fitting_data"]
        for task, stress in zip(data["deformation_tasks"], data["cauchy_stresses"], strict=True):
            assert wanted.get(task, (0, row["material_id"]))[1] == row["material_id"], "two materials share a calculation"
            wanted[task] = (row["formula_pretty"], row["material_id"], stress)
    with ThreadPoolExecutor(7) as pool:
        crystals = [atoms for part in pool.map(lambda n: crystals_in(n, wanted), range(7)) for atoms in part]
    assert len(crystals) == len(wanted), "some crystals were not found"
    crystals.sort(key=lambda atoms: atoms.info["material"])
    write("added.xyz", crystals)
    print(f"{len(crystals)} crystals of {len({a.info['material'] for a in crystals})} materials written to added.xyz")

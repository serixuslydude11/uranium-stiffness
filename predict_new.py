"""Unchanged MACE models on the two measured uranium compounds that were never run. Usage: predict_new.py MODEL COMPOUND"""
import sys
from ase.build import bulk
from ase.spacegroup import crystal
from mace.calculators import mace_mp
from stiffness import measure, STRAIN

NAMES = {"MACE-MP-0": "medium", "MACE-MPA-0": "medium-mpa-0"}
START = {
    "UC": lambda: bulk("UC", "rocksalt", a=4.95, cubic=True),  # repeats a known result, to check this setup
    "USb": lambda: bulk("USb", "rocksalt", a=6.19, cubic=True),
    # ZrNiAl structure type; the atoms are free to move from these rough positions
    "UCoAl": lambda: crystal(["U", "Al", "Co", "Co"], [(0.58, 0, 0.5), (0.23, 0, 0), (0, 0, 0.5), (1/3, 2/3, 0)],
                             spacegroup=189, cellpar=[6.686, 6.686, 3.966, 90, 90, 120]),
}
model, compound = sys.argv[1:]
atoms = START[compound]()
atoms.calc = mace_mp(model=NAMES[model], device="cpu", default_dtype="float64")
full = measure(atoms)
half = measure(atoms, STRAIN / 2)
for q, v in full.items():
    print("ROW", model, compound, q, round(v, 3), "yes" if abs(v - half[q]) <= 0.05 * abs(v) else "no", sep=",")
print("ANGLES", atoms.cell.cellpar().round(3), len(atoms))

"""Compare AI-predicted size and stiffness of uranium compounds with measurements.

python3 stiffness.py --check      quick test of the method on copper, no MLIP weights needed
python3 stiffness.py              run every model on the uranium compounds, write results.csv
python3 stiffness.py --controls   run every model on the controls, write controls.csv
python3 stiffness.py --test2      run every model on the second test, write test2.csv
python3 stiffness.py --test3      run every model on the uranium half of the second test, write test3.csv
python3 stiffness.py --bet3       compare MACE-MPA-0 before and after extra training, write bet3.csv
python3 stiffness.py --bet4       find out why UC and UN improve, write bet4.csv
python3 stiffness.py --bet5       see if extra training makes TiC and HfC worse, write tic-hfc.csv
python3 stiffness.py --bet6       see if added carbides and nitrides stop the push on C11, write added-carbides.csv
"""
import csv
import sys
from pathlib import Path

import numpy as np
from ase.build import bulk
from ase.filters import FrechetCellFilter
from ase.optimize import BFGS
from ase.spacegroup import crystal as build
from ase.units import GPa

# compound: (crystal structure, rough starting size in angstrom)
COMPOUNDS = {
    "UC": ("rocksalt", 4.95),
    "UN": ("rocksalt", 4.88),
    "UO2": ("fluorite", 5.45),
}
# Materials without uranium, to test the hypothesis in hypothesis.md
CONTROLS = {
    "ZrC": ("rocksalt", 4.70),
    "ZrN": ("rocksalt", 4.58),
    "ThO2": ("fluorite", 5.60),
    "MgO": ("rocksalt", 4.21),
}
# The second test, described in hypothesis-2.md
TEST2 = {
    "TiC": ("rocksalt", 4.33),
    "TiN": ("rocksalt", 4.24),
    "HfC": ("rocksalt", 4.64),
    "HfN": ("rocksalt", 4.52),
    "NbN": ("rocksalt", 4.39),
    "US": ("rocksalt", 5.49),
    "UTe": ("rocksalt", 6.15),
    "UAs": ("rocksalt", 5.78),
}
# The uranium half of the second test. These two are not cubic, so their full structure is needed.
TEST3 = {
    # Starting structure of UTe2: https://arxiv.org/abs/1905.04377
    "UTe2": dict(
        symbols=["U", "Te", "Te"],
        basis=[(0, 0, 0.1347), (0.5, 0, 0.298), (0, 0.2506, 0.5)],
        spacegroup=71,
        cellpar=[4.123, 6.086, 13.812, 90, 90, 90],
    ),
    "U": dict(symbols=["U"], basis=[(0, 0.098, 0.25)], spacegroup=63, cellpar=[2.794, 5.848, 4.897, 90, 90, 90]),
}
# The third bet, described in hypothesis-3.md. UN, UO2 and MgO show whether the extra training does harm elsewhere.
BET3 = {
    "UC": COMPOUNDS["UC"],
    **TEST3,
    "UN": COMPOUNDS["UN"],
    "UO2": COMPOUNDS["UO2"],
    "MgO": CONTROLS["MgO"],
}
# The fourth bet, described in hypothesis-4.md
BET4 = {"UC": COMPOUNDS["UC"], "UN": COMPOUNDS["UN"], "ZrC": CONTROLS["ZrC"], "ZrN": CONTROLS["ZrN"]}
# The ninth test, described in hypothesis-tic-hfc.md
BET5 = {"TiC": TEST2["TiC"], "HfC": TEST2["HfC"]}
# The tenth test, described in hypothesis-added-carbides.md. TiN, HfN and NbN do not decide it.
BET6 = {name: {**COMPOUNDS, **CONTROLS, **TEST2}[name] for name in ("UC", "UN", "ZrC", "ZrN", "TiC", "HfC", "TiN", "HfN", "NbN")}
STRAIN = 0.005  # stretch the crystal by 0.5%


def relax(atoms):
    if not BFGS(atoms, logfile=None).run(fmax=0.002, steps=300):
        raise RuntimeError("atoms did not settle; the numbers would be unreliable")


def stress(crystal, strain):
    """Deform the crystal, let the atoms settle, and return the stress in GPa."""
    deformed = crystal.copy()
    deformed.calc = crystal.calc
    deformed.set_cell(crystal.cell.array @ (np.eye(3) + strain), scale_atoms=True)
    relax(deformed)
    return deformed.get_stress(voigt=True) / GPa


def response(crystal, direction, size):
    """Change in stress per unit of strain: 0-2 stretch along x, y, z and 3-5 shear yz, xz, xy."""
    i, j = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)][direction]
    strain = np.zeros((3, 3))
    strain[i, j] += size / 2
    strain[j, i] += size / 2
    return (stress(crystal, strain) - stress(crystal, -strain)) / (2 * size)


def measure(crystal, size=STRAIN):
    """Size and elastic constants: three constants for a cubic crystal, nine for a box-shaped one."""
    cubic = np.allclose(crystal.cell.lengths(), crystal.cell.lengths()[0])
    # A cubic crystal may only grow or shrink evenly, so it stays cubic.
    relax(FrechetCellFilter(crystal, hydrostatic_strain=bool(cubic)))
    a, b, c = (float(length) for length in crystal.cell.lengths())
    if cubic:
        pull, twist = response(crystal, 0, size), response(crystal, 3, size)
        return {"a": a, "C11": float(pull[0]), "C12": float(pull[1]), "C44": float(twist[3])}
    table = [response(crystal, direction, size) for direction in range(6)]
    constants = {f"C{i + 1}{j + 1}": float(table[i][j]) for i, j in [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2), (3, 3), (4, 4), (5, 5)]}
    return {"a": a, "b": b, "c": c, **constants}


def models():
    from chgnet.model.dynamics import CHGNetCalculator
    from mace.calculators import mace_mp

    return {
        "CHGNet": CHGNetCalculator(use_device="cpu"),
        "MACE-MP-0": mace_mp(model="medium", device="cpu", default_dtype="float64"),
        "MACE-MPA-0": mace_mp(model="medium-mpa-0", device="cpu", default_dtype="float64"),
    }


def trained_models():
    """MACE-MPA-0 as downloaded, plus every model written by finetune.py."""
    import torch
    from mace.calculators import MACECalculator, mace_mp

    def load(file):
        saved = torch.load(file, map_location="cpu", weights_only=False)
        if isinstance(saved, dict):  # newer files hold only the change in each weight
            model = mace_mp(model="medium-mpa-0", device="cpu", default_dtype="float64", return_raw_model=True).double()
            with torch.no_grad():
                for name, weight in model.named_parameters():
                    weight += saved[name].double()
            saved = model
        return MACECalculator(models=[saved], device="cpu", default_dtype="float64")

    files = sorted(Path().glob("model-*.pt"), key=lambda file: (int(file.stem.split("-")[1]), file.stem))
    return {"MACE-MPA-0": mace_mp(model="medium-mpa-0", device="cpu", default_dtype="float64"), **{file.stem: load(file) for file in files}}


def check():
    """The stiffness from stretching must agree with the stiffness from squeezing."""
    from ase.calculators.emt import EMT
    from ase.eos import EquationOfState

    copper = bulk("Cu", cubic=True)
    copper.calc = EMT()
    c = measure(copper)
    # Two cubes stacked are box-shaped but still copper, so all nine constants must match the three.
    stacked = copper * (1, 1, 2)
    stacked.calc = EMT()
    for name, value in measure(stacked).items():
        if name.startswith("C"):
            same = c["C11"] if name[1] == name[2] < "4" else c["C44"] if name[1] == name[2] else c["C12"]
            assert abs(value - same) < 1, (name, value, same)
    volumes, energies = [], []
    for scale in np.linspace(0.98, 1.02, 9):
        squeezed = copper.copy()
        squeezed.calc = EMT()
        squeezed.set_cell(copper.cell.array * scale, scale_atoms=True)
        volumes.append(squeezed.get_volume())
        energies.append(squeezed.get_potential_energy())
    squeeze = EquationOfState(volumes, energies, eos="birchmurnaghan").fit()[2] / GPa
    stretch = (c["C11"] + 2 * c["C12"]) / 3
    assert abs(stretch - squeeze) / squeeze < 0.02, (stretch, squeeze)
    print(f"check passed: {stretch:.0f} GPa from stretching, {squeeze:.0f} GPa from squeezing")


def blame(rows, measured):
    """Is the calculation far from the measurement, or the model far from the calculation?"""
    with open("calculations.csv", newline="") as f:
        calculated = {r["compound"]: r for r in csv.DictReader(f) if r["status"] == "successful"}
    print("\nWho is to blame? Total miss over the elastic constants, in GPa:")
    for model, compound in dict.fromkeys((row[0], row[1]) for row in rows):
        guess = {row[2]: row[3] for row in rows if row[:2] == [model, compound] and row[2].startswith("C")}
        if compound not in calculated or any((compound, q) not in measured for q in guess):
            continue
        theory = {q: float(calculated[compound][q]) for q in guess}
        calculation = sum(abs(theory[q] - measured[compound, q]) for q in guess)
        student = sum(abs(guess[q] - theory[q]) for q in guess)
        verdict = "calculation" if calculation >= 1.5 * student else "model" if student >= 1.5 * calculation else "no clear winner"
        total = sum(abs(guess[q] - measured[compound, q]) for q in guess)
        print(f"{model:11} {compound:4} calculation {calculation:4.0f}  model {student:4.0f}  -> {verdict:15}  model against measurement {total:4.0f}")


def average_change(rows):
    """Change after extra training, averaged over the models that were trained on the same kind of data."""
    miss, lift = {}, {}
    for model, compound, quantity, value, real, *_ in rows:
        if quantity.startswith("C"):
            miss[model, compound] = miss.get((model, compound), 0) + abs(value - real)
        if quantity in ("C11", "C44"):
            lift[model, compound] = lift.get((model, compound), 0) + value
    groups = {"all kept": [], "no-relatives": [], "no-others": []}
    for model in dict.fromkeys(model for model, _ in miss if model != "MACE-MPA-0"):
        groups[next((name for name in groups if model.endswith(name)), "all kept")].append(model)
    print("\nAverage change after extra training. The miss should fall. C11 + C44 only shows the direction.")
    for name, members in groups.items():
        for compound in dict.fromkeys(compound for _, compound in miss):
            if members:
                fall, rise = [[100 * (t[m, compound] / t["MACE-MPA-0", compound] - 1) for m in members] for t in (miss, lift)]
                each = " ".join(f"{x:+4.0f}%" for x in fall)
                print(f"{name:12} {compound:4} miss {sum(fall) / len(fall):+4.0f}%  (each model {each})  C11 + C44 {sum(rise) / len(rise):+5.1f}%")


def score_bet6(rows):
    """Average change of C11 and of the total miss for the three kinds of training, with a 95% range."""
    value, miss = {}, {}
    for model, compound, quantity, predicted, real, *_ in rows:
        if quantity.startswith("C"):
            value[model, compound, quantity] = predicted
            miss[model, compound] = miss.get((model, compound), 0) + abs(predicted - real)
    models = list(dict.fromkeys(model for model, _ in miss if model != "MACE-MPA-0"))
    endings = {"uranium only": "", "plus carbides and nitrides": "-plus-carbides-nitrides", "plus others": "-plus-others"}
    for compound in dict.fromkeys(compound for _, compound in miss):
        print(f"\n{compound}: miss before training {miss['MACE-MPA-0', compound]:.0f} GPa")
        for name, ending in endings.items():
            members = [m for m in models if (m.endswith(ending) if ending else "-no-" not in m and "-plus-" not in m)]
            for what in ("C11", "C12", "C44", "miss %"):
                if what == "miss %":
                    changes = [100 * (miss[m, compound] / miss["MACE-MPA-0", compound] - 1) for m in members]
                else:
                    changes = [value[m, compound, what] - value["MACE-MPA-0", compound, what] for m in members]
                half = 3.182 * np.std(changes, ddof=1) / 2  # 95% range for four models
                each = " ".join(f"{x:+6.1f}" for x in changes)
                print(f"  {name:27} {what:6} {np.mean(changes):+6.1f}  (range {np.mean(changes) - half:+.0f} to {np.mean(changes) + half:+.0f}; each {each})")


def main(compounds, output, load=models):
    with open("measurements.csv", newline="") as f:
        measured = {(r["compound"], r["quantity"]): (float(r["low"]) + float(r["high"])) / 2 for r in csv.DictReader(f)}
    rows = []
    for model, calculator in load().items():
        for compound, recipe in compounds.items():
            crystal = build(**recipe) if isinstance(recipe, dict) else bulk(compound, recipe[0], a=recipe[1], cubic=True)
            crystal.calc = calculator
            full, half = measure(crystal), measure(crystal, STRAIN / 2)
            for quantity, value in full.items():
                # Real stiffness does not depend on how far you stretch, so a number that moves is not reliable.
                steady = "yes" if abs(value - half[quantity]) <= 0.05 * abs(value) else "no"
                if (compound, quantity) not in measured:
                    rows.append([model, compound, quantity, round(value, 3), "", "", steady])
                    print(f"{model:11} {compound:4} {quantity:4} predicted {value:8.3f} not measured yet  steady: {steady}", flush=True)
                    continue
                real = measured[compound, quantity]
                rows.append([model, compound, quantity, round(value, 3), round(real, 3), round(100 * (value / real - 1), 1), steady])
                print("{:11} {:4} {:4} predicted {:8} measured {:8} error {:6}%  steady: {}".format(*rows[-1]), flush=True)
    with open(output, "w", newline="") as f:
        csv.writer(f).writerows([["model", "compound", "quantity", "predicted", "measured", "error_percent", "steady"], *rows])
    print("\nAverage error of the elastic constants:")
    for model, compound in dict.fromkeys((row[0], row[1]) for row in rows):
        errors = [abs(row[5]) for row in rows if row[:2] == [model, compound] and row[2].startswith("C") and row[5] != ""]
        if errors:
            print(f"{model:11} {compound:4} {sum(errors) / len(errors):5.0f}%")
    blame(rows, measured)
    return rows


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    elif "--controls" in sys.argv:
        main(CONTROLS, "controls.csv")
    elif "--test2" in sys.argv:
        main(TEST2, "test2.csv")
    elif "--test3" in sys.argv:
        main(TEST3, "test3.csv")
    elif "--bet3" in sys.argv:
        main(BET3, "bet3.csv", trained_models)
    elif "--bet4" in sys.argv:
        average_change(main(BET4, "bet4.csv", trained_models))
    elif "--bet5" in sys.argv:
        average_change(main(BET5, "tic-hfc.csv", trained_models))
    elif "--bet6" in sys.argv:
        score_bet6(main(BET6, "added-carbides.csv", trained_models))
    else:
        main(COMPOUNDS, "results.csv")

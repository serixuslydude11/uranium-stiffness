"""Can a few measured stiffness values correct the model? The rule is in correction-rule.md.

python3 correct.py            run the test, write correction-results.csv and correction-curve.csv
python3 correct.py --extra    extra looks added after the verdict was known
python3 correct.py --check    quick test of the method on made-up data

Needs only numpy. Run it in the project folder.
"""
import csv
import sys

import numpy as np

URANIUM = ["UC", "UN", "UO2", "UAs", "USb", "UTe2", "UCoAl", "U"]
FILES = ["results.csv", "controls.csv", "test2.csv", "test3.csv", "correction-new-predictions.csv"]
KIND = {q: kind for kind, qs in enumerate([("C11", "C22", "C33"), ("C12", "C13", "C23"), ("C44", "C55", "C66")]) for q in qs}
DRAWS = 400


def load(model):
    """{compound: (kinds, predicted, measured)} for every compound that has both numbers."""
    with open("measurements.csv", newline="") as f:
        measured = {(r["compound"], r["quantity"]): (float(r["low"]) + float(r["high"])) / 2 for r in csv.DictReader(f)}
    measured.pop(("UCoAl", "C66"))  # follows from C11 and C12
    data = {}
    for file in FILES:
        with open(file, newline="") as f:
            for r in csv.DictReader(f):
                key = r["compound"], r["quantity"]
                if r["model"] == model and key in measured and r["quantity"] in KIND:
                    data.setdefault(key[0], []).append((KIND[key[1]], float(r["predicted"]), measured[key]))
    return {name: tuple(np.array(column) for column in zip(*rows)) for name, rows in data.items()}


def learn(data, names, knobs=3):
    """The multiplier for each kind of constant that fits the measured values best."""
    top, bottom = np.zeros(3), np.zeros(3)
    for name in names:
        kind, guess, real = data[name]
        size = np.abs(real).mean()
        np.add.at(top, kind, guess * real / size**2 / len(real))
        np.add.at(bottom, kind, guess**2 / size**2 / len(real))
    if knobs == 1:
        return np.full(3, top.sum() / bottom.sum())
    # A kind that no chosen material has stays uncorrected.
    return np.divide(top, bottom, out=np.ones(3), where=bottom > 0)


def typical(data, names):
    """Mean-value baseline: average measured elastic constant of each kind (0 if absent)."""
    values = [[real[kind == k].mean() for kind, _, real in (data[n] for n in names) if k in kind] for k in range(3)]
    return np.array([np.mean(v) if v else 0 for v in values])


def miss(data, name, factor=np.ones(3), guess=None):
    kind, predicted, real = data[name]
    value = predicted * factor[kind] if guess is None else guess[kind]
    return np.abs(value - real).sum() / np.abs(real).sum()


def leave_one_out(data, targets, pool, knobs=3):
    """Rows of: before, after, mean-value baseline. Each target is scored leave-one-out."""
    others = {t: [n for n in pool if n != t] for t in targets}
    return np.array([[miss(data, t), miss(data, t, learn(data, others[t], knobs)), miss(data, t, guess=typical(data, others[t]))] for t in targets])


def change(table):
    return 100 * (table[:, 1].mean() / table[:, 0].mean() - 1)


def redraw(table, rng, times=20000):
    """95% range of the change if the scored materials are drawn again at random."""
    picks = rng.integers(len(table), size=(times, len(table)))
    return np.percentile(100 * (table[picks, 1].mean(1) / table[picks, 0].mean(1) - 1), [2.5, 97.5])


def curve(data, targets, pool, rng):
    """Average miss when learning from 1, 2, 3 ... randomly chosen materials."""
    rows = []
    for count in range(1, len(pool)):
        after, plain = np.zeros((DRAWS, len(targets))), np.zeros((DRAWS, len(targets)))
        for column, t in enumerate(targets):
            others = [n for n in pool if n != t]
            for draw in range(DRAWS):
                chosen = [others[i] for i in rng.permutation(len(others))[:count]]
                after[draw, column] = miss(data, t, learn(data, chosen))
                plain[draw, column] = miss(data, t, guess=typical(data, chosen))
        each = after.mean(1)
        rows.append([count, each.mean(), *np.percentile(each, [5, 95]), plain.mean()])
    return rows


def check():
    """If the model is wrong by fixed multipliers, the method must find them. If not, it must not invent a gain."""
    rng = np.random.default_rng(0)
    kinds = np.array([0, 1, 2])
    truth = {f"m{i}": rng.uniform(50, 600, 3) for i in range(17)}
    wrong = {n: (kinds, t / np.array([1.2, 0.7, 1.9]), t) for n, t in truth.items()}
    assert np.allclose(learn(wrong, list(wrong)), [1.2, 0.7, 1.9])
    assert change(leave_one_out(wrong, list(wrong), list(wrong))) < -99.9
    noise = [{n: (kinds, t * rng.uniform(0.6, 1.4, 3), t) for n, t in truth.items()} for _ in range(200)]
    average = np.mean([change(leave_one_out(d, list(d), list(d))) for d in noise])
    assert abs(average) < 10, average
    print("check passed")


def main():
    results = []
    for model in ("MACE-MPA-0", "MACE-MP-0"):
        data = load(model)
        everything = list(data)
        assert len(everything) == 17 and set(URANIUM) <= set(everything), everything
        rest = [n for n in everything if n not in URANIUM]
        rng = np.random.default_rng(0)
        print(f"\n{model}: multipliers from all 17 (stretch, sideways, shear): {learn(data, everything).round(2)}")
        looks = {
            "MAIN: 8 uranium, learn from other 16": (URANIUM, everything, 3),
            "8 uranium, one multiplier": (URANIUM, everything, 1),
            "8 uranium, learn from uranium only": (URANIUM, URANIUM, 3),
            "8 uranium, learn from the 9 others only": (URANIUM, rest, 3),
            "7 uranium, no uranium metal at all": ([n for n in URANIUM if n != "U"], [n for n in everything if n != "U"], 3),
            "all 17": (everything, everything, 3),
        }
        for look, (targets, pool, knobs) in looks.items():
            table = leave_one_out(data, targets, pool, knobs)
            low, high = redraw(table, rng)
            better = int((table[:, 1] < table[:, 0]).sum())
            print(f"{look:40} miss {100 * table[:, 0].mean():3.0f}% -> {100 * table[:, 1].mean():3.0f}%  baseline {100 * table[:, 2].mean():3.0f}%  "
                  f"change {change(table):+4.0f}% [{low:+.0f}, {high:+.0f}]  better {better} of {len(targets)}")
            if look.startswith(("MAIN", "all")):
                for t, row in zip(targets, table):
                    factor = learn(data, [n for n in pool if n != t])
                    print(f"    {t:6} {100 * row[0]:4.0f}% -> {100 * row[1]:4.0f}%   baseline {100 * row[2]:4.0f}%   multipliers {factor.round(2)}")
            results += [[model, look, t, *(100 * row).round(1)] for t, row in zip(targets, table)]
        # Is uranium data worth more than the same number of other materials?
        same = np.mean([miss(data, t, learn(data, list(rng.permutation(rest)[:7]))) for t in URANIUM for _ in range(DRAWS)])
        print(f"learning from 7 random non-uranium materials: miss {100 * same:.0f}%")
        if model == "MACE-MPA-0":
            steps = curve(data, URANIUM, everything, rng)
            print("materials used, miss, 5-95% of draws, baseline")
            for row in steps:
                print(row[0], *(f"{100 * x:.0f}%" for x in row[1:]))
            with open("correction-curve.csv", "w", newline="") as f:
                csv.writer(f).writerows([["materials_used", "miss_percent", "low", "high", "no_ai_miss_percent"], *[[r[0], *(round(100 * x, 1) for x in r[1:])] for r in steps]])
    with open("correction-results.csv", "w", newline="") as f:
        csv.writer(f).writerows([["model", "test", "compound", "miss_before_percent", "miss_after_percent", "no_ai_miss_percent"], *results])


def extra():
    """Added after the verdict: the best any three multipliers could do, and how fast each model learns on all 17."""
    for model in ("MACE-MPA-0", "MACE-MP-0"):
        data, rng = load(model), np.random.default_rng(1)
        everything, grid = list(data), np.arange(0.3, 2.01, 0.05)

        def average(names, factor=np.ones(3)):
            return np.mean([miss(data, n, factor) for n in names])

        best = min(average(URANIUM, np.array([x, y, z])) for x in grid for y in grid for z in grid)
        print(f"{model}: uranium miss {100 * average(URANIUM):.1f}%, best possible with the answers known {100 * best:.1f}%")
        for count in (1, 2, 3, 4, 5, 8, 12, 16):
            picks = [(t, rng.permutation([n for n in everything if n != t])[:count]) for _ in range(300) for t in everything]
            after = np.mean([miss(data, t, learn(data, chosen)) for t, chosen in picks])
            print(f"  learn from {count:2}, score all 17: miss {100 * after:.1f}%, change {100 * (after / average(everything) - 1):+.0f}%")


if __name__ == "__main__":
    check() if "--check" in sys.argv else extra() if "--extra" in sys.argv else main()

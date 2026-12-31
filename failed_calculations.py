"""Do Materials Project stiffness calculations fail more often for uranium?

The rule is in hypothesis-failed-calculations.md. Needs: pip install pandas pyarrow statsmodels
Writes failed-calculations.csv (one row per structure) and prints the scores.
"""
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import statsmodels.formula.api as smf
from pyarrow import fs

STORE = "materialsproject-build/collections/"
ELASTICITY = STORE + "elasticity/version=2026-09-28/part-00000-05658061-4aba-4c90-8e2d-59b0527141f1-c000.zstd.parquet"
SUMMARY = STORE + "summary/version=2026-09-28/part-00000-2cc5f2cc-2a79-4051-b013-2f9dec6a302e-c000.zstd.parquet"
ACTINIDES = ["Ac", "Th", "Pa", "U", "Np", "Pu"]


def read(path, columns):
    return pq.read_table(path, columns=columns, filesystem=fs.S3FileSystem(anonymous=True, region="us-east-1")).to_pandas()


def load():
    e = read(ELASTICITY, ["material_id", "formula_pretty", "formula_anonymous", "chemsys", "elements", "nelements", "nsites", "symmetry", "structure", "state", "warnings"])
    e["crystal_system"] = e.symmetry.map(lambda s: s["crystal_system"])
    e["space_group"] = e.symmetry.map(lambda s: s["number"])
    e["moment"] = e.structure.map(lambda s: max(abs(x["properties"]["magmom"]) for x in s["sites"]))
    e["failed"] = (e.state != "successful").astype(int)
    e["negative"] = e.warnings.map(lambda w: any("Negative modulus" in x for x in w)).astype(int)
    e["critical"] = e.warnings.map(lambda w: any(x.startswith("Critical") for x in w)).astype(int)
    e["rock_salt"] = (e.formula_anonymous == "AB") & (e.space_group == 225)
    for a in ACTINIDES:
        e[a] = e.elements.map(lambda x: a in x)
    e["other"] = ~e[ACTINIDES].any(axis=1)
    e = e.merge(read(SUMMARY, ["material_id", "energy_above_hull", "theoretical"]), on="material_id", how="left", validate="one_to_one")
    return e.drop(columns=["symmetry", "structure", "elements", "warnings"])


def scores(d, y="failed", limit=0.2, draws=10000, seed=0):
    """Gaps in percentage points, each as (value, low, high)."""
    names = ["U", "Th", "other"]
    magnetic = (d.moment >= limit).to_numpy()
    cells = np.column_stack([v for n in names for m in (False, True) for v in ((d[n] & (magnetic == m)), (d[n] & (magnetic == m)) * d[y])]).astype(float)
    groups = pd.DataFrame(cells).groupby(d.chemsys.to_numpy()).sum().to_numpy()

    def gaps(t):
        t = t.reshape(-1, 3, 2, 2)  # group, magnetic or not, (count, failed)
        n, f = t[..., 0], t[..., 1]
        with np.errstate(all="ignore"):
            rate, whole = f / n, f.sum(-1) / n.sum(-1)
        def matched(a, b, mix):
            share = n[:, mix] / n[:, mix].sum(-1, keepdims=True)
            return np.where(share > 0, share * (rate[:, a] - rate[:, b]), 0).sum(-1)
        return 100 * np.column_stack([whole[:, 0] - whole[:, 2], matched(0, 2, 0), rate[:, 0, 0] - rate[:, 2, 0], rate[:, 0, 1] - rate[:, 2, 1], whole[:, 1] - whole[:, 2], matched(1, 2, 1), matched(0, 1, 1),
                                      whole[:, 0] - whole[:, 2] - matched(0, 2, 0), rate[:, 0, 0] - rate[:, 2, 0] - rate[:, 0, 1] + rate[:, 2, 1]])
    rng = np.random.default_rng(seed)
    resampled = np.concatenate([rng.multinomial(len(groups), np.full(len(groups), 1 / len(groups)), size=500) @ groups for _ in range(draws // 500)])
    low, high = np.nanpercentile(gaps(resampled), [2.5, 97.5], axis=0)
    label = ["U - other, unmatched", "U - other, MATCHED", "U - other, nonmagnetic", "U - other, magnetic", "Th - other, unmatched", "Th - other, MATCHED", "U - Th, MATCHED", "shrinkage by matching", "nonmagnetic gap - magnetic gap"]
    return pd.DataFrame({"gap": gaps(groups.sum(0)[None])[0], "low": low, "high": high}, index=label).round(1)


def table(d, limit=0.2):
    rows = []
    for n in ["U", "Th", "Pa", "Np", "Pu", "Ac", "other"]:
        s = d[d[n]]; m = s.moment >= limit
        rows.append([n] + [f"{x.failed.sum()}/{len(x)}" + (f" ({100 * x.failed.mean():.0f}%)" if len(x) else "") for x in (s, s[~m], s[m])])
    return pd.DataFrame(rows, columns=["", "all", "nonmagnetic", "magnetic"]).to_string(index=False)


if __name__ == "__main__":
    d = load()
    d.to_csv("failed-calculations.csv", index=False)
    salt = d[d.rock_salt]
    print("rock salt (known before):", {n: f"{salt[salt[n]].failed.sum()}/{salt[n].sum()}" for n in ["U", "Th"]}, f"{salt[~salt.U].failed.sum()}/{(~salt.U).sum()}")
    new = d[~d.rock_salt]
    print("\nSCORED TEST, rock salt left out\n" + table(new)); print(scores(new).to_string())
    print("\nAll structures\n" + table(d)); print(scores(d).to_string())
    near = new[new.energy_above_hull <= 0.05]
    print("\nCheck 1, close to stable\n" + table(near)); print(scores(near).to_string())
    print("\nCheck 3, magnetic limit 0.5"); print(scores(new, limit=0.5).to_string())
    print("\nCheck 4, negative stiffness only"); print(scores(new, y="negative").to_string())
    print("\nCheck 2, model")
    c = new[(new.U | new.Th | new.other) & new.energy_above_hull.notna()].copy()
    c["magnetic"] = (c.moment >= 0.2).astype(int); c["hull"] = c.energy_above_hull.clip(upper=1)
    for col in ["U", "Th"]: c[col] = c[col].astype(int)
    fit = smf.logit("failed ~ U + Th + magnetic + C(crystal_system) + C(nelements.clip(upper=4)) + hull + np.sqrt(hull)", c).fit(disp=0, cov_type="cluster", cov_kwds={"groups": pd.factorize(c.chemsys)[0]})
    print(np.exp(pd.concat([fit.params, fit.conf_int()], axis=1)).set_axis(["odds ratio", "low", "high"], axis=1).loc[["U", "Th", "magnetic"]].round(2).to_string())

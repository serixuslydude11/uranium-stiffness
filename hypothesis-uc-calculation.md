# Can a better calculation fix UC?

Written on 24 December 2026, before any of our own calculations on UC. Do not change the rule after seeing the results.

## The question

The Materials Project's plain calculation (PBE) gets UC wrong: C11, C12 and C44 are 271, 132 and 16 GPa, against 317, 78 and 65 measured. Does a calculation that treats uranium's 5f electrons better come closer?

## Known before the test

[Alzate-Vargas et al., 2507.17576](https://arxiv.org/abs/2507.17576), Table 1, already tried part of this. Total miss is against 317, 78 and 65.

| Published calculation | C11 | C12 | C44 | Total miss |
| --- | --- | --- | --- | --- |
| Plain PBE, not magnetic | 290.5 | 135.3 | 24.7 | 124 |
| SCAN, not magnetic | 290.7 | 132.0 | 33.3 | 112 |
| 5f correction of 1.25 eV, not magnetic | 304.8 | 134.8 | 43.2 | 91 |
| 5f correction of 1.25 eV, antiferromagnetic | 332.7 | 72.8 | 47.9 | 38 |

Two gaps are left. The size of the correction (U) was picked by comparing with experiments, and spin-orbit coupling, a strong effect in uranium, is not mentioned. Also, their best result needs a magnetic order.

## How it is tested

- Code: Elk 11.2.3, free, with every electron included and no pseudopotential.
- Crystal: UC with no magnetic order, at the size each method itself prefers.
- Four methods: (1) plain PBE, (2) PBE with spin-orbit coupling, (3) PBE with U, (4) **the main test: PBE with both**.
- U is fixed at 2 eV (J = 0, applied to the 5f electrons, fully localized limit). This is the "about 2 eV" in the abstract of [Wdowik et al. 2016](https://doi.org/10.1103/PhysRevB.94.054303). It will not be adjusted. We could read only the abstract, so we do not know everything that value was compared with.
- Grid, basis and stretch sizes are chosen only by checking that the plain method's own numbers stop changing. They are written below before method 2, 3 or 4 is run.

## The rule

The miss is the sum of the three errors in GPa. The comparison is with our own plain calculation, so that a difference between codes does not count.

- **Better calculation helps:** method 4's miss is at least 25% lower than method 1's.
- **Does not help:** it is less than 10% lower, or higher.
- **Unclear:** in between.

The setup counts as working only if method 1 lands within 15 GPa of the published plain PBE numbers (290.5, 135.3, 24.7) for each constant.

## Pre-registered prediction

- Method 4 helps, by about a third: roughly C11 = 310, C12 = 135, C44 = 50.
- Almost all the gain is in C11 and C44. C12 stays near 135, far from 78, because in the published numbers only magnetic order fixed it.
- Spin-orbit coupling alone (method 2) changes the miss by less than 25%.

## Settings, fixed before methods 2 to 4

Chosen on the plain method alone, on 24 December 2026.

- Basis: rgkmax 8 (going to 9 moved nothing by more than 3 GPa). Grid: 16 x 16 x 16. Smearing: 0.2 eV, Methfessel-Paxton.
- Why 0.2 eV: with the usual 0.1 eV, C44 of the plain method jumped from about 20 to 30 GPa between a 12 and a 16 grid. With 0.2 eV it is 24, 23 and 22 GPa for 12, 16 and 20.
- Size and bulk modulus: seven sizes from 4.82 to 5.06 angstrom. C11 - C12: stretches of 1.5% and 3% both ways, cubic fit. C44: shears of 2%, 4% and 6%, one-parameter fit.
- Expect a numerical error of about 5 GPa in each constant. Differences smaller than that mean nothing.
- Every run of a method starts from that method's own saved solution, so all runs of a method follow the same electronic state.

## Outcome (added after the runs, 24 December 2026)

- Setup check: passed.
- Main test: cannot be scored. Nonmagnetic UC is unstable in this method, so it has no stiffness. The rule did not foresee this.
- Prediction 1 (helps by a third): wrong. Prediction 2 (gain in C44, C12 stays wrong): seen with the 5f correction alone, but C11 did not gain. Prediction 3 (spin-orbit alone changes the miss by less than 25%): wrong with the fixed settings (38% higher), though it is 21% higher with stricter ones.
- After the settings were fixed, only the number of solver loops was raised, from 150 to 400. The extra checks in `uc-calculation.csv` came later and do not change the verdict.

## Correction (25 December 2026)

The runs with the 5f correction alone (method 3) had a fault. Elk 11.2.3 counts only half of the energy of the correction when the two spin directions share one channel. They were repeated with two equal channels and otherwise the same settings.

| Method 3, U = 2 eV | C11 | C12 | C44 | Total miss | Change from plain |
| --- | --- | --- | --- | --- | --- |
| First version (faulty) | 277 | 146 | 47 | 126 | 5% higher |
| Repeated | 312 | 141 | 45 | 87 | 27% lower |

- The rule scores method 4, the main test, so the verdict stays: no valid result. Methods 1, 2 and 4 do not have this fault.
- Prediction 2 now reads: seen with the 5f correction alone. The gain is in C44 and a little in C11, and C12 stays wrong.
- The rule and the predictions above were not changed. How the fault was found is in `findings.md`.

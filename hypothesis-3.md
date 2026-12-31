# Hypothesis 3: what can extra training fix?

Written on 23 December 2026, before testing any trained model on the test materials. Do not change the rule after seeing the results.

## The bet

Extra training on calculated data will fix UTe2 and uranium metal, but not UC.

## Why

A model trained only on calculations is pulled toward those calculations. For UTe2 and uranium metal the model is far from the calculation, so there is something to gain. For UC the calculation itself misses the measurement by 149 GPa, so more of the same data teaches the same mistake. Fixing UC would need better calculations or measured data.

One detail makes this sharper. For UC the model is already a little closer to the measurement (126 GPa) than the calculation is (149 GPa). That can only be luck, because the model never saw a measurement. So good training should make UC slightly **worse**.

## How it is tested

- `finetune.py` trains MACE-MPA-0 on calculated stresses of stretched uranium crystals from the Materials Project (`training.xyz`: 1,748 crystals of 130 materials, up to 20 atoms each).
- Every uranium material with a measurement is kept out: uranium metal, UC, UN, UO2, UTe2, UAs, USb and UCoAl.
- 20 other materials are kept aside to choose when to stop. The test materials play no part in that choice.
- Training runs use 20 materials first and then all 110. Every run has the same number of training steps, so only the amount of data changes.
- `python3 stiffness.py --bet3` compares the models before and after.

## The rule

The score is the total miss against the measurement in GPa, added over all elastic constants. "Improved" means the score falls by at least 25%. The run with all 110 materials decides.

| | Before training | Improved if at or below | The calculation's own miss |
| --- | --- | --- | --- |
| UTe2 | 77 | 58 | 38 |
| Uranium metal | 750 | 562 | 374 |
| UC | 126 | 94 | 149 |

- **Supported:** UTe2 and uranium metal both improve, and UC does not.
- **Wrong:** UC improves, or neither UTe2 nor uranium metal does.
- **Unclear:** only one of UTe2 and uranium metal improves, and UC does not.

UN, UO2 and MgO are also run, to see whether the extra training does harm elsewhere. They do not decide the bet.

## Changes to the training settings (23 December 2026)

Both changes were made before any trained model was run on a test material here. They are based only on the training materials and the 20 kept-aside materials. The rule above has not changed.

**First change.** The first full run on 110 materials was not steady. The worst tenth of the training crystals carried about 59% of the squared error, so large errors now count less, and the learning rate falls to zero by the last step. This made the run steadier but not better: the kept-aside error ended higher than it began (0.99 to 1.06 GPa). So the odd crystals were not the main cause.

**Second change.** The stress error has two parts. One is constant for each material and comes from the crystal being a little too big or too small. The other changes with stretching, and that part is the stiffness error. When squared, the constant part is about 40 times bigger, so the training worked on size and ignored stiffness. Now the constant part counts 50 times less, and the kept-aside materials are scored on the stiffness part.

**Settings are now final.** With them, 110 materials lower the stiffness part on the kept-aside materials by 5% (0.154 to 0.146 GPa). With 20 materials there is no gain at all, so that run hands back the untrained model.

**Forecast before the test:** a 5% gain is far below the 25% that the rule asks for. If the test materials behave like the kept-aside ones, neither UTe2 nor uranium metal will improve enough, and the bet will be wrong.

**One control was seen early.** MgO was run after the forecast was written, only to check that the test command loads the trained model. It does not count for the bet.

## Result (23 December 2026)

**Wrong.** UC improved, and neither UTe2 nor uranium metal did. Either one is enough to lose the bet. The numbers are in `findings.md`.

## Repeat check (written before the extra runs)

UC passed the limit only just: its miss fell by 26.4%, and the rule asks for 25%. That was one run with one set of random choices. So `finetune.py 110` is repeated with seeds 1, 2 and 3, which change the kept-aside materials and the training order. No setting changes.

- **UC's gain is solid** if UC improves by at least 25% in all three runs.
- **It was luck** if it does so in none of them.
- **Unclear** otherwise.

The bet stays lost whatever happens here.

**Result:** unclear. UC improved by 21%, 35% and 10%, so one of the three runs passed.

## A guess about crystal shape (made after seeing the result)

**The guess:** extra training helps cubic crystals, because they are simple and highly symmetric. It does not help UTe2 and uranium metal, because their crystals are orthorhombic, stretch differently in every direction, and are poorly covered by the training data.

It fits the result: UC, UN, UO2 and MgO are cubic and their miss fell by 17% to 27%, while UTe2 and uranium metal are orthorhombic and theirs fell by 1% and 4%. But it was made from this result, so the same numbers cannot prove it.

**How it is checked, written before looking:** two things that do not use the test materials.

1. Coverage: count the crystal shapes among the 110 training materials. The guess expects few orthorhombic ones.
2. Gain: for each of the four 110-material models, compare the stiffness error of its own kept-aside materials before and after training. The guess expects the cubic ones to gain clearly more than the rest.

**Result:** not supported by either check. The numbers are in `findings.md`.

## Open question

UTe2 also has 5f electrons, yet a plain calculation gets its stiffness right to about 7%. So "5f electrons break the calculation" cannot be the whole reason for UC.

# Can a few real measurements correct the model?

Written on 24 December 2026, before any corrected values were calculated. Pre-registered prior to running the correction fit.

**Not fully blind.** The model's uncorrected errors for 14 materials were already known when this was written (they are in `findings.md`). New to everyone: the model's numbers for USb and UCoAl, which had never been run, and every corrected number.

## The correction

The model is MACE-MPA-0, unchanged. Three multipliers are learned from measured materials: one for stretching (C11, C22, C33), one for the sideways push (C12, C13, C23) and one for shear (C44, C55, C66). Each multiplier is the one that fits the measured values best by least squares, after dividing every material by its own average stiffness so that hard materials do not count more. The model's number for a new material is then multiplied by them.

## The materials

- All 17 with measurements: UC, UN, UO2, UAs, USb, UTe2, UCoAl, uranium metal, ZrC, ZrN, ThO2, MgO, TiC, TiN, HfC, HfN and NbN.
- UAs has no usable C12, so only C11 and C44 count. C66 of UCoAl follows from C11 and C12, so it is left out.

## The score

A material's miss is the sum of its errors in GPa, divided by the sum of the measured sizes. Each material counts once. A material is always scored with multipliers learned **without** it.

Two things to beat:

1. The model with no correction.
2. Mean-value baseline: predict the mean measured elastic constant of the remaining materials.

## The rule

Main test: for each of the 8 uranium materials, learn from the other 16 and score the one left out.

- **Works:** the average miss falls by at least 25%, it beats the mean-value baseline, at least 6 of the 8 improve, and the 95% range of the change (redrawing the 8 materials at random) stays below zero.
- **Does not work:** the average miss falls by less than 10%, or rises.
- **Unclear:** anything else.

How few are needed: repeat with 1, 2, 3 and so on randomly chosen materials. The answer is the smallest number from which the average miss stays at least 25% lower. If there is none, the answer is "not with this many".

Extra looks, which do not change the verdict: learning from uranium materials only against the same number of others; one multiplier in place of three; the older model MACE-MP-0; leaving out uranium metal.

## Pre-registered prediction

**It will not work.** The errors point different ways: C11 is too low for UC and UN, but too high for TiC, HfC and uranium metal. One multiplier cannot fix both. Shear is most often too low, so that part may improve.

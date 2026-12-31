# Test 9: does the extra training make TiC and HfC worse?

Written on 26 December 2026 (25 December, 19:36 UTC), before any trained model was run on TiC or HfC. Decision thresholds were fixed prior to evaluation and kept unchanged.

## The bet

**Yes. The extra training will make both TiC and HfC worse, and C11 will rise in both.**

The idea: in Test 4, training on 110 uranium materials raised C11 of UC, UN, ZrC and ZrN in 16 of 16 runs. If this is a general push on carbides and nitrides, it should also reach TiC and HfC. Their C11 is already too high, so the push should hurt them.

Falsification criteria:

- C11 does not rise consistently in either compound, or the total miss improves or stays flat for both. Then there is no general upward push across carbides and nitrides.
- HfC gets worse while TiC barely moves. Then the effect is real but narrower, and mainly touches the heavier metals.

## Starting point, in GPa

| | C11 | C12 | C44 | Total miss |
| --- | --- | --- | --- | --- |
| TiC measured | 514.5 | 106 | 178.8 | |
| TiC, MACE-MPA-0 before training | 601.9 | 110.1 | 179.3 | 92 |
| TiC calculated (Materials Project) | 504 | 125 | 162 | |
| HfC measured | 500 | 105 | 180 | |
| HfC, MACE-MPA-0 before training | 571.4 | 148.3 | 201.1 | 136 |
| HfC calculated (Materials Project) | 500 | 108 | 166 | |

The calculated C11 is lower than the untrained model's for both. So if training simply taught the model the calculations better, C11 would fall. The bet says the opposite.

## The rule

The four models trained on all 110 materials decide (`model-110`, `model-110-1`, `-2`, `-3`), as in the first half of Test 4. Every number comes from `stiffness.py --bet5`. A change counts only if it is larger than 0.5 GPa, the size of the numerical noise found in the review.

For each compound:

- **C11 rises:** it is higher than before training in all four models.
- **Worse:** the total miss (C11, C12 and C44 together) is higher in all four models. **Better:** it is lower in all four. Anything else is **no clear change**.

"All four" is used instead of an average, because ZrC's average of 9% worse turned out to hide runs in both directions. By this rule ZrN got worse and ZrC did not clearly change.

| Outcome | Verdict |
| --- | --- |
| C11 rises and the total miss is worse, in both compounds | Bet confirmed |
| Both are true for HfC, but TiC is not worse | Bet lost as written, effect narrower than thought |
| C11 rises in neither | Bet lost, and the general upward push is wrong |
| The total miss is worse in neither | Bet lost, whatever C11 does |
| Anything else | Partly right, with the parts named |

## Known before the test

- No trained model has been run on TiC or HfC; existing result files contain baseline (untrained) runs only.
- HfC's C12 of 105 may never have been measured (see `findings.md`). HfC is therefore also scored on C11 and C44 alone. The full miss decides, but if the two disagree, the verdict for HfC is called uncertain.
- The four models are the same ones that raised C11 of ZrC and ZrN. HfC is very similar to ZrC, so a rise there would be a weaker surprise than a rise in TiC.

## Extra looks, which do not decide the bet

1. The 16 models of the second half of Test 4, to see if the pattern holds in more runs.
2. C12, logged separately, as it may fall in HfC and mask part of a C11 rise. Comparing the models with and without the carbon and nitrogen relatives shows whether the relatives cause that.
3. Whether each compound moves towards its calculation or away from it.

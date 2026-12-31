# Hypothesis: Neighbours

Written on 23 December 2026, before running the controls. Do not change the rule after seeing the results.

## The bet

Uranium's 5f electrons stay localized in ionic UO2 but hybridize and turn metallic in UC and UN. That makes U-C and U-N bonding harder than U-O bonding, both physically and in the calculated data these models learn from.

## What would prove it wrong

The models miss on ZrC and ZrN by roughly the same margin as on UC and UN, while still getting ThO2 right. Zirconium has no 5f electrons, so the problem could not be uranium's bonding.

## The rule

The score is the average size of the error in C11, C12 and C44. Only the two MACE models count, because most of CHGNet's numbers are not steady.

- **Good:** below 15% in both models. UO2 scores 11% and 5%.
- **Bad:** above 25% in both models. UC scores 44% and 41%, UN scores 62% and 28%.
- **Unclear:** anything else.

| ZrC and ZrN | ThO2 | Conclusion |
| --- | --- | --- |
| Both bad | Good | Neighbours is wrong. Use MgO: if it is good, blame Practice (carbides and nitrides in general). If it is bad, blame Shape. |
| Both good | Good | Neighbours survives, but is not proven. Uranium-specific Practice still fits, so count U-O, U-C and U-N entries in the training data. |
| Any | Bad | UO2 may be a lucky exception. Rethink before going on. |
| One good, one bad, or unclear | Any | No conclusion yet. |

## A fourth explanation: the Teacher

The models learn from physics calculations (DFT), not from experiments. If the calculation is wrong, a perfect student is wrong too. Values in GPa:

| | C11 | C12 | C44 | Average error |
| --- | --- | --- | --- | --- |
| UC measured | 317 | 78 | 65 | |
| UC, plain calculation (PBE) | 291 | 135 | 25 | 48% |
| UC, MACE-MPA-0 | 268 | 120 | 31 | 41% |
| UN measured | 424 | 98 | 76 | |
| UN, plain calculation (PBE) | 405 | 127 | 52 | 22% |
| UN, MACE-MPA-0 | 337 | 135 | 57 | 28% |

Sources: [UC paper, Table 1](https://arxiv.org/abs/2507.17576), [UN paper, Table 1](https://arxiv.org/abs/2507.18786). These calculations may not use exactly the same settings as the training data.

A corrected calculation (PBE+U) for UC gives 333, 73 and 48, much closer to experiment.

## Points to check in the reasoning

- The training data is not specially tuned for uranium oxides. The Materials Project tuned its correction for [eight metals](https://docs.materialsproject.org/methodology/materials-methodology/calculation-details/gga+u-calculations/hubbard-u-values), and uranium is not one of them.
- Plain calculations [wrongly predict that UO2 is a metal](https://arxiv.org/abs/1907.03074). So UO2 could have been the hard one, and the hypothesis has to explain why it is not.

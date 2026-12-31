# Hypothesis 2: teacher or student?

Written on 23 December 2026, before running the second test. Do not change the rules after seeing the results.

The models learn from physics calculations. The calculation is the teacher and the model is the student. A wrong prediction can come from either one.

## The bet

Uranium compounds fail because the calculations are wrong, while other carbides and nitrides fail because the model is.

A second, smaller bet: the models will not give a negative C12 for US, UTe or UAs, although [neutron measurements](https://inis.iaea.org/records/4wkh6-2f191) do.

## How blame is decided

For each compound, add up the misses in C11, C12 and C44, in GPa:

- **Calculation's miss:** calculation against measurement.
- **Model's miss:** model against calculation.

One side is to blame if its miss is at least 1.5 times the other. Otherwise there is no clear winner. Only MACE-MPA-0 decides, because it learned from more data. The others are shown for comparison.

The score is in GPa and not in percent, because a percentage makes no sense when the measured C12 is near zero or negative.

## The rules

| Part | Compounds | Supported if | Wrong if |
| --- | --- | --- | --- |
| Other carbides and nitrides | TiC, TiN, HfC, HfN, NbN | The model is to blame in 4 or 5 | The model is to blame in 2 or fewer |
| Uranium | US, UTe | The calculation is to blame in both | The calculation is to blame in neither |
| Negative C12 | US, UTe, UAs | C12 is above zero in all three | C12 is below zero in all three |

Anything in between is unclear. The bet as a whole needs both of the first two parts.

The five carbides and nitrides were chosen because we have both a measurement and a calculation for each. The uranium part has to wait for the measured numbers.

## What we already knew when writing this

- From the first test: the calculation is to blame for UC, the model is to blame for ZrC, and UN and ZrN have no clear winner. So the bet starts with weak support.
- The calculated values for the new compounds were already known (`calculations.csv`). The model predictions were not.
- For US and UTe, the Materials Project marks its own stiffness calculation as failed. The uranium part therefore needs another published calculation of the same kind (PBE).

## Change to the uranium part (23 December 2026)

Measured numbers for US and UTe could not be found in any open source. They are replaced by two uranium materials that have both a full measurement and a plain (PBE) calculation. The script runs them with `--test3`:

- **UTe2:** [measured and calculated in the same paper](https://arxiv.org/abs/2303.03473), Table III
- **Uranium metal:** [measured values](https://arxiv.org/abs/2210.01378), Table II, and the Materials Project's calculation

The rule stays the same: supported if the calculation is to blame in both, wrong if in neither. These crystals are not cubic, so all nine constants are added up instead of three.

This change was made before anyone had run the models on these two. The calculated values were already known: the total miss is about 38 GPa for UTe2 (7% of the measured total) and about 374 GPa for uranium metal (33%). So the bet is already in trouble for UTe2, where the calculation is good.

**Guesses, written before the run:** the calculation is to blame for uranium metal, and the model is to blame for UTe2. If both are right, the uranium half ends as unclear.

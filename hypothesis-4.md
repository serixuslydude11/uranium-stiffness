# Hypothesis 4: why do UC and UN improve?

Written on 23 December 2026, before any trained model was tested on ZrC or ZrN and before any of the new models existed. Do not change the rule after seeing the results.

## What needs explaining

After extra training, UC and UN got better in all four runs. UO2, MgO, UTe2 and uranium metal did not, on average. No uranium metal, UC, UN, UO2 or UTe2 was in the training data.

## The bet

**ZrC and ZrN will improve too, and UC and UN will not improve without their relatives.**

Relatives are the uranium materials with carbon or nitrogen in the training data. The idea is that training teaches the model about stiff bonds between a metal and carbon or nitrogen. ZrC and ZrN have the same crystal and the same kind of bond, so they should gain as well. Without the relatives there is nothing to learn it from.

What would prove it wrong:

- UC and UN still improve without the relatives. Then the gain came from something broader.
- ZrC and ZrN do not improve, although they have room to. Then the gain is narrower than "carbides and nitrides".

## Known before the test

- There are 21 relatives. **None of them has the rock-salt structure** of UC and UN, so the training cannot copy it directly from a carbide or nitride. The only rock-salt uranium compound of that kind in the data is UP, and it stays in every run.
- ZrC and ZrN have room to improve. The untrained model misses them by 140 and 89 GPa in total.
- US, UTe and UAs are rock-salt too, but they cannot help. None of them is in the training data, US and UTe have no measured numbers we can read, and the model already gets UAs right to within the error of the measurement.
- For ZrC, the untrained model's C11 and C44 are too high, while for UC and UN they are too low. Training raised C11 + C44 of UC by 6.5% and of UN by 3.8% on average. If it does the same to ZrC, the match gets worse, not better.

## How it is tested

The score is the total miss against the measurement, averaged over four models with different random choices. A material "improves" if its average miss falls by at least 10%. In the third bet UC (23%) and UN (13%) pass this limit and the other four materials (3% or less) do not. The 25% limit from the third bet is not used, because UN never reached it, so half of this bet would have won by default.

**Test A.** Run the four models from the third bet on ZrC and ZrN.

**Test B.** Train two new groups of four models with the same settings and the same four seeds:

- `no-relatives`: every material with carbon or nitrogen is left out (17 to 19 of the 110).
- `no-others`: the same number of other materials is left out at random. This shows how much is lost just by having less data.

Carbon and nitrogen materials are also left out of the kept-aside group in both, so they cannot influence when the training stops.

`python3 stiffness.py --bet4` runs whichever models are in the folder and prints the averages at the end.

## The rule

| | Bet is right | Bet is wrong | Unclear |
| --- | --- | --- | --- |
| Test A | ZrC and ZrN both improve | Neither improves | Only one improves |
| Test B | For both UC and UN, the fall in the miss without relatives is less than half the fall in the `no-others` group | For both, it is at least half | One of each, or UC or UN does not improve in the `no-others` group |

The whole bet needs both tests.

C11 + C44 is printed as well, but it does not count for the rule. It shows whether training pushes ZrC and ZrN in the same direction as UC and UN, even if that makes their match worse.

## More repeats for Test B (written on 24 December 2026, before any Test B model was finished)

- Each group now gets **eight** models instead of four, with seeds 0 to 7. The settings stay the same. The rule for Test B stays the same too, but it uses the average over all eight. If a run fails, its seed is left out of both groups.
- The four models are not a separate result. The verdict waits for all eight, so nobody can stop early on a lucky set.

- Added at 3:30 AM on 24 December, with 9 of the 16 models finished and none of them tried on UC, UN, ZrC or ZrN: with seed 3, no training step beat the starting model on the kept-aside materials, in either group. So `finetune.py` saved the starting model, and both seed 3 models will give the same numbers as MACE-MPA-0. This is a real result of the method ("training did not help"), not a failed run, so seed 3 stays in both averages as no change. The same goes for any later seed. Only a run that crashes or gives no model is left out.

**A separate check: does longer training help?** One extra run uses all 110 materials, seed 0 and 2,400 steps instead of 600. So far the best step was always between 50 and 250, so the guess is that it does not help. It counts as better only if its best stiffness error on the kept-aside materials is at least 5% below the 0.1456 GPa of the normal run. It is not part of the bet.

## Results

**Test A (24 December 2026): the bet is wrong.** The average miss rose by 9% for ZrC and by 21% for ZrN. The numbers are in `findings.md`. The rule above has not changed.

**Longer training (24 December 2026): it does not help.** The best stiffness error on the kept-aside materials was 0.1437 GPa, at step 1,300. That is 1.3% below the 0.1456 GPa of the normal run, and the rule asked for 5%. After step 100 the error stayed between 0.1437 and 0.1474 GPa for the rest of the 2,400 steps. The size error got worse, from 0.96 to 1.17 GPa.

**Test B models (24 December 2026): all 16 are trained, and none has been tried on UC, UN, ZrC or ZrN.** On the kept-aside materials, the stiffness error fell by 0% to 8% without the relatives and by 0% to 9% in the `no-others` group. The best step was between 50 and 450, except for seed 3, where it was 0.

**Test B (24 December 2026): unclear.** Without the relatives, the average miss fell by 8% for UC and 7% for UN. With random others left out, it fell by 19% and 11%. So UC keeps 41% of its gain, which passes the rule, and UN keeps 61%, which does not. The rule calls one of each unclear. The whole bet needed both tests, so it is lost because of Test A.

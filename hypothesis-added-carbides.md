# Test 10: do added carbides and nitrides stop the push on C11?

Written on 26 December 2026 (25 December, 19:55 UTC), before any of the new models were trained. Decision thresholds were fixed prior to training and kept unchanged.

## The bet

**Yes. The added carbides and nitrides stop, and probably reverse, the rise of C11 in the carbides. That takes away most of UC's gain, while UN still improves.**

The idea, shortened: the untrained model puts C11 of TiC, ZrC and HfC 71 to 98 GPa above the calculation, so calculated carbides should pull it down. UC already sits on its calculation (268 against 271 GPa), so it has nothing to gain from learning calculations better. For the nitrides it is the other way round. The untrained model is 48 to 81 GPa below the calculation, so calculated nitrides should still pull C11 up, which helps UN. ZrN is the trap, because its calculated C11 (528) is above the measured one (471).

Falsification criteria:

1. UC still improves by about 15 to 25% although ZrC, TiC and HfC stop climbing.
2. ZrC, TiC and HfC still climb.
3. UN stalls together with UC. Then the added materials only froze or diluted the training.

## The three kinds of training

All use the same settings, the same 600 steps, the same four seeds (0 to 3) and, seed by seed, the same uranium materials and the same 20 kept-aside materials that decide when to stop.

| Name | Training data |
| --- | --- |
| uranium only | 110 uranium materials. These are the four models from Tests 3, 4 and 9 |
| plus carbides and nitrides | the same, plus 55 carbides and 55 nitrides without uranium |
| plus others | the same, plus 110 materials without uranium, carbon or nitrogen |

**Why the third kind is needed.** Adding 110 materials in the same number of steps means that the model sees each uranium material about half as often. That alone could weaken the push. "Plus others" has the same dilution without carbides or nitrides, so only the difference between the last two can be credited to the carbides and nitrides.

**How the added materials were chosen.** They come from the same Materials Project data. Each has two or three elements: a transition metal, lanthanide or actinide, one nonmetal, and maybe another metal. Each seed gets its own random draw. Each "other" material is paired with a carbide or nitride that has the same number of elements and of stretched crystals. The lists are in `added.csv`.

**What was kept out.** Every material made only of Ti, Zr or Hf with C or N, or only of Nb and N, in any formula or crystal structure. So TiC, ZrC, HfC, TiN, ZrN, HfN, NbN and also Ti2C or Zr3N4 are not in the data. Materials with a third element, such as Ti2AlC, are allowed. Other rock-salt carbides and nitrides, such as VC and TaC, are allowed too.

## The rule

Every number comes from `stiffness.py --bet6`. A change is always counted from the untrained model and averaged over the four models.

**Part 1, the carbides (TiC, ZrC, HfC).** With uranium only, C11 rose by 27, 15 and 21 GPa on average.

- **Stopped:** the average change is +5 GPa or less, about 1% of C11.
- **Reversed:** C11 is lower than before training in all four models.
- **Still climbs:** the average change is above +5 GPa and C11 is higher in all four models. Anything else is unclear.

Part 1 passes if C11 stopped in all three carbides, and fails if it still climbs in two or three. Anything else is unclear.

**Part 2, UC.** With uranium only, the total miss (C11, C12 and C44 together) fell by 23.1%. Part 2 passes if less than half of that is left, so a fall smaller than 11.5%. It fails if the fall is 15% or more. In between it is unclear.

**Part 3, UN.** With uranium only, the total miss fell by 12.7%. Part 3 passes if at least half of that is left, so a fall of 6.4% or more. Otherwise UN has stalled and part 3 fails.

| Outcome | Verdict |
| --- | --- |
| All three parts pass | Bet confirmed |
| Part 1 fails | Bet lost: the push is not a lack of carbides in the data |
| Part 1 passes, part 2 fails | Bet lost: UC's gain did not come from the push |
| Part 1 passes, part 3 fails | Bet lost: UN did not hold up |
| Anything else | Partly right, with the parts named |

**The dilution check.** The verdict above says what happened. This says why. For each carbide, the added carbides and nitrides get the credit only if C11 ends lower with them than with "plus others" in all four seeds. If C11 also stopped in "plus others" for at least two of the three carbides, the verdict carries the words "dilution alone is enough", whatever else is true.

## Known before the test

- The uranium-only numbers above, for all six compounds.
- For UC, C11 rose by 17 GPa on average and gives about 60% of the gain. C12 fell by 10 GPa and gives about a third. So even if the push on C11 stops completely, UC could keep about 40% of its gain through C12.
- The limits for UC and UN are close to the spread between seeds: UN's four falls were 18, 10, 10 and 14%. A result near a limit is therefore weak, and the 95% range is reported with it.
- HfC's C12 may never have been measured. It does not matter for part 1, which uses only C11.

## Extra looks, which do not decide the bet

1. ZrN, where C11 is expected to keep climbing away from the measurement.
2. TiN, HfN and NbN, where C11 is expected to rise under this hypothesis.
3. The total miss of the four carbides and nitrides that training made worse. This decides whether the added data is a useful repair.
4. Whether each compound moves towards its calculation.

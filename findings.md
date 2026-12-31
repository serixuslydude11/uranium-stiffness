# Findings

## Test 1: the controls (23 December 2026)

`hypothesis.md` holds the prediction and the rule, both written before this test. All scores are the average size of the error in C11, C12 and C44.

| | MACE-MP-0 | MACE-MPA-0 | Verdict |
| --- | --- | --- | --- |
| UC | 44% | 41% | Bad |
| UN | 62% | 28% | Bad |
| ZrC | 27% | 29% | Bad |
| ZrN | 45% | 26% | Bad |
| UO2 | 11% | 5% | Good |
| ThO2 | 10% | 8% | Good |
| MgO | 13% | 10% | Good |

**Conclusion under the rule:** Neighbours is wrong as a full explanation. The models also fail on ZrC and ZrN, which have no 5f electrons. MgO is good, so the rock-salt shape is not to blame. What is left is Practice: carbides and nitrides in general.

**How close it was:** three of the four zirconium scores are between 26% and 29%, just over the 25% limit. Uranium still scored worse than zirconium in every pair, although UN and ZrN are nearly tied in MACE-MPA-0 (28% and 26%).

**A pattern we did not predict:** C12 is 38% to 78% too high for all four carbides and nitrides in both models, and within 9% for all three oxides.

## Where does the error come from? (looked at after the test)

The Materials Project publishes its own stiffness calculations, made in the same way as the data the models learned from. They are in `calculations.csv`. The table shows the total miss over C11, C12 and C44 in GPa, for MACE-MPA-0. One side is to blame if its miss is at least 1.5 times the other.

| | Calculation against measurement | Model against calculation | To blame |
| --- | --- | --- | --- |
| UC | 149 | 30 | Calculation |
| UN | 86 | 76 | No clear winner |
| ZrC | 41 | 172 | Model |
| ZrN | 98 | 88 | No clear winner |
| UO2 | 24 | 26 | No clear winner, both small |
| ThO2 | 18 | 18 | No clear winner, both small |
| MgO | 41 | 15 | Calculation, but both small |

The two carbides have opposite causes. The two nitrides are ties. MACE-MP-0 is different: the model is to blame for UN, ZrC and ZrN, and UC has no clear winner.

This is an idea found in the data, so the same data cannot prove it. `hypothesis-2.md` tests it on new compounds.

**Correction:** an earlier version of this file used published calculations from several papers. They made ZrN look like the model's mistake. With the Materials Project's own numbers it is a tie.

## The calculation often fails for uranium

The Materials Project marks each stiffness calculation as successful or failed. For simple rock-salt compounds made of two elements:

| | Failed |
| --- | --- |
| With uranium | 6 of 9 (US, USe, UTe, USb, UBi, UO) |
| With thorium, uranium's neighbor with almost no 5f electrons | 0 of 8 |
| Everything without uranium | 43 of 307 (14%) |

This fits the idea that 5f electrons break the calculation, but it does not prove it. The numbers are small, and magnetic rock-salt compounds without uranium also fail more often (14 of 47).

**Corrected 24 December 2026:** these two counts were 42 of 303 and 12 of 42. The new ones are counted from `failed-calculations.csv`. The conclusion is the same.

## Test 2: carbides and nitrides without uranium (23 December 2026)

The rules are in `hypothesis-2.md`. The misses are for MACE-MPA-0, in GPa.

| | Calculation's miss | Model's miss | To blame |
| --- | --- | --- | --- |
| TiC | 46 | 130 | Model |
| TiN | 70 | 119 | Model |
| HfC | 17 | 147 | Model |
| HfN | 122 | 159 | No clear winner |
| NbN | 159 | 187 | No clear winner |

**Conclusion under the rule:** unclear. The model is to blame in 3 of 5, and the rule asked for at least 4.

**How strong it is:** the carbides are clear, with the model's miss 3 and 9 times bigger. The nitrides are close: 1.7 times for TiN, 1.3 for HfN and 1.2 for NbN, against a limit of 1.5. In the first test, UN and ZrN had no clear winner either.

**Changed 25 December 2026: this verdict used to be "supported (4 of 5)".** NbN decides it, and it has two full sets of measured constants that disagree. The project's rule for two values is to use the midpoint. Before, only the neutron set was used.

| Measured set for NbN | C11, C12, C44 | Calculation's miss | Model's miss | To blame | First half of test 2 |
| --- | --- | --- | --- | --- | --- |
| [Neutron data](https://pmc.ncbi.nlm.nih.gov/articles/PMC552926/), accurate to 10-15% | 608, 134, 117 | 120 | 187 | Model | Supported (4 of 5) |
| **Midpoint (used now)** | 582, 143, 121 | 159 | 187 | No clear winner | Unclear (3 of 5) |
| [Sound waves](https://iopex6.iphy.ac.cn/PDFlist/2017/2320170824.pdf), as listed by Tan et al. 2017 | 556, 152, 125 | 198 | 187 | No clear winner | Unclear (3 of 5) |

Tan et al. credit the second set to Kim et al., J. Appl. Phys. 72 (1992) 1805, and Dzivenko et al., EPL 92 (2010) 66001. [1111.2737](https://arxiv.org/abs/1111.2737) also credits 556 to Kim. Kim et al. itself has not been read, only its abstract, which gives no numbers. Test 2 as a whole was already lost, because of the uranium half below.

**HfC:** our measured C12 of 105 GPa comes from [1306.3139](https://arxiv.org/abs/1306.3139), but [2002.07903](https://arxiv.org/abs/2002.07903) says C12 of HfC has not been measured. Without C12 the model is still to blame. C11 and C44 are credited to Weber, Phys. Rev. B 8 (1973) 5082. Its abstract describes a model fitted to atomic vibrations, so they may not be direct measurements either.

**A pattern that did not hold:** in the first test C12 was far too high for every carbide and nitride. Here MACE-MPA-0 gets C12 of TiC nearly right (4% too high) and C12 of TiN 44% too low.

### The uranium half

| | Calculation's miss | Model's miss | To blame |
| --- | --- | --- | --- |
| UTe2 | 38 | 101 | Model |
| Uranium metal | 374 | 597 | Model |

**Conclusion under the rule:** wrong. The calculation is to blame in neither. Uranium metal was close: the model's miss is 1.6 times the calculation's, against a limit of 1.5. MACE-MP-0 blames the model for both as well.

The guess for UTe2 was right and the guess for uranium metal was wrong.

**So hypothesis 2 is wrong as a whole**, because it needed both halves.

**Added 24 December 2026, after the test.** Uranium metal's calculation is poor too. Its 374 GPa is 33% of the sum of the measured constants (1,128 GPa), about the same share as for UC (32%), and all nine constants come out too high. The verdict is "model" only because the model is even further off. UTe2's 38 GPa is 7%, but its calculation is a specialist study with a different method, so it can't be compared directly with the two from the Materials Project.

### All 14 materials together, MACE-MPA-0

| To blame | Materials |
| --- | --- |
| Model (6) | ZrC, TiC, HfC, TiN, UTe2, uranium metal |
| No clear winner (6) | UN, ZrN, HfN, NbN, UO2, ThO2 |
| Calculation (2) | UC, MgO (small) |

**How firm (added 26 December 2026, after the test).** Random errors were added to the measured values 1,000 times (3% or 5%, and 12.5% for ZrN, HfN and NbN). TiN kept "model" in only 61% or 47% of the trials, so it is close to a coin flip. The other five kept it in at least 86%, UC kept "calculation" in all of them, and MgO in at least 90%. "No clear winner" is firm for UN only. With other plain calculations of UC, its miss is 2.8 times the model's (published) or 1.8 times (our Elk run), against 5.0 with the Materials Project. The Materials Project calculations of UN and UO2 are magnetic, with all moments the same way (1.27 and 1.99 per uranium atom). The one for UC has no moment.

The model's own error is clearly the bigger one more often than the calculation's, with or without uranium. UC is the one clear case where the calculation is the main problem.

### Negative C12

MACE-MPA-0 gives a C12 of 10 for US, 4 for UTe and 15 for UAs. All three are above zero, so under the rule this bet is supported too. But the values are close to zero, while the same model gives 120 for UC and 135 for UN. So the model does see that these compounds are different.

For UAs, the [measured values](https://przyrbwn.icm.edu.pl/APP/PDF/115/a115z313.pdf) are C11 = 250, give or take 10, and C44 = 26, give or take 5. MACE-MPA-0 gives 237 and 17, much closer than for UC. So being a metallic uranium compound is not enough to make the model fail.

The model also gives UTe a C44 of about zero, which would mean a crystal with no resistance to shear. We have no measured number to compare it with.

## Are there enough measurements?

The trial needs at least six uranium compounds with published stiffness. We now have seven: UC, UN, UO2, UAs, USb, UTe2 and UCoAl. Uranium metal is an extra. UAs and USb are quoted second-hand from neutron experiments, so the original paper (Jackman et al. 1986, Physical Review B 33, 7144) still needs checking. Its abstract gives no numbers. UCoAl is missing C13.

C12 of UAs is left out of `measurements.csv` because the sources disagree on its sign: [one](https://inis.iaea.org/records/4wkh6-2f191) says it is negative, [another](https://przyrbwn.icm.edu.pl/APP/PDF/115/a115z313.pdf) quotes 10 GPa, give or take 15.

## Has someone already done this? (checked 23 December 2026)

Close papers, none of which tests the stiffness of a uranium compound with general models:

- [2510.22999](https://arxiv.org/abs/2510.22999): general models against calculated stiffness for about 11,000 materials, with no comparison to experiment. Extra training on 185 materials helped three models but made MACE 13.8% worse.
- [2610.11878](https://arxiv.org/abs/2610.11878): general models on TiC, ZrC, HfC, VC and TaC against calculations. So the carbides without uranium are not new. They are only our comparison group.
- [2603.03223](https://arxiv.org/abs/2603.03223): the 97-element nuclear model. It tests size and heat flow, and leaves stiffness for later.

Only part of each paper could be read, so read them in full before writing.

## Free training data for the next stage

The Materials Project also publishes the stretched crystals behind each calculated stiffness, with the calculated stress. After leaving out our test materials and crystals with more than 20 atoms, 1,748 crystals of 130 uranium materials remain (`training.xyz`). So extra training needs no new physics calculations.

All of them are plain calculations with no special correction for uranium.

## Ordinary extra training fixes size, not stiffness (23 December 2026)

This was seen while setting up the third bet. It uses only training and kept-aside materials.

Each material has 6 to 24 stretched crystals. The stress error splits into a constant part, which means the crystal is a little too big or too small, and a part that changes with stretching, which is the stiffness error. These are typical errors in GPa for 20 materials the model was trained on:

| | Size part | Stiffness part |
| --- | --- | --- |
| Before training | 0.80 | 0.097 |
| After ordinary training on them | 0.08 | 0.097 |

The training removed most of the size error and none of the stiffness error. The size part is so much bigger that it drowns out the rest.

After the training was changed to aim at stiffness:

| | Stiffness part on 20 kept-aside materials | Change |
| --- | --- | --- |
| Before training | 0.154 | |
| Trained on 20 materials | no better at any step | 0% |
| Trained on 110 materials | 0.146 | 5% lower |

On materials it was trained on, the 110-material model's stiffness error fell by about 15%. So it learns those materials better than it learns a rule that carries over to new ones.

**Repeated with other random choices:** three more runs on 110 materials, each with a different kept-aside group, lowered its stiffness part by 2%, 5% and 1%. So the gain on unseen materials is a few percent at most. Even that is a little flattering, because the kept-aside materials choose which step to keep. It is also a rough number: `finetune.py` scores each kept-aside material on only four of its stretched crystals (added 24 December 2026).

## Test 3: can extra training fix the stiffness? (23 December 2026)

The rule is in `hypothesis-3.md` and the full output is in `bet3.csv`. The table shows the total miss against the measurement in GPa, before and after extra training on 110 materials.

| | Before | After | Change | Improved by at least 25%? |
| --- | --- | --- | --- | --- |
| UC | 126 | 92 | 26% lower | Yes, just |
| UTe2 | 77 | 76 | 1% lower | No |
| Uranium metal | 750 | 719 | 4% lower | No |

**Conclusion under the rule:** wrong. We bet that UTe2 and uranium metal would improve and UC would not. The opposite happened for all three.

**What fits the forecast:** the kept-aside materials gained only 5%, so little change was expected for UTe2 and uranium metal.

**What does not fit:** we expected UC to get slightly worse, because the calculation it learns from is further from the measurement than the model already was. Instead UC moved closer to the measurement and further from the calculation (30 to 57 GPa).

The other three do not decide the bet. All of them got closer to the measurement: UN from 143 to 118, UO2 from 32 to 26 and MgO from 56 to 43. The repeats below show that only UN's gain holds up.

### The repeat runs

Three more models were trained with other random choices. The rule for reading them is in `hypothesis-3.md` and was written before they were trained. Total miss against the measurement in GPa:

| | Before | First run | Repeat 1 | Repeat 2 | Repeat 3 | Average change |
| --- | --- | --- | --- | --- | --- | --- |
| UC | 126 | 92 | 99 | 81 | 114 | 23% lower |
| UTe2 | 77 | 76 | 81 | 80 | 77 | 2% higher |
| Uranium metal | 750 | 719 | 743 | 711 | 762 | 2% lower |
| UN | 143 | 118 | 129 | 129 | 124 | 13% lower |
| UO2 | 32 | 26 | 32 | 34 | 32 | 3% lower |
| MgO | 56 | 43 | 59 | 53 | 64 | 2% lower |

**Conclusion under the rule:** unclear. UC reached the 25% mark (94 or lower) in one of the three repeats.

- UC and UN got better in all four runs. So their gain is probably not luck, but its size changes a lot: 10% to 35% for UC.
- UTe2 and uranium metal did not improve by 25% in any run, so the bet is lost in every run.
- The gains of UO2 and MgO in the first run did not repeat.
- UC moved further from its own calculation in every run: from 30 GPa to 57, 50, 68 and 35. So it did not improve by copying that calculation better.

### Is it the crystal shape?

This was a guess made after the first run: training helps simple cubic crystals, and orthorhombic ones like UTe2 and uranium metal are poorly covered. The check was written down before it was done, and it uses no test materials.

**Coverage.** The first run trained on 28 cubic and 14 orthorhombic materials. But a less symmetric crystal needs more kinds of stretching, so the 14 orthorhombic ones supply 258 stretched crystals and the 28 cubic ones only 218. The data is not clearly short of orthorhombic crystals.

**Gain on kept-aside materials, all four runs together:**

| | Cases | Stiffness error, overall | Middle material |
| --- | --- | --- | --- |
| Cubic | 21 | 4% lower | 0.4% lower |
| Orthorhombic | 9 | 1% lower | 1.5% lower |
| Everything that is not cubic | 59 | 3% lower | 1.3% lower |

**Conclusion:** not supported. Cubic materials do not gain clearly more, and UO2 and MgO are cubic but did not improve reliably. The groups are small, so a small effect could be hidden.

**Open:** why UC and UN improve every time and the others do not.

**Added 24 December 2026, not tested.** The 130 training materials include five made only of uranium and carbon or nitrogen (UC2 twice, U3C, U2N3 and UN2). They include no other form of uranium metal and nothing made only of uranium and tellurium, though eight contain tellurium with other elements.

## Test 4A: do ZrC and ZrN improve too? (24 December 2026)

The bet and the rule are in `hypothesis-4.md` and the full output is in `bet4.csv`. The four models from the third bet were run on ZrC and ZrN. The miss is the total against the measurement, and the change is the average over the four models.

| | Miss before | Change | Each model | C11 + C44 |
| --- | --- | --- | --- | --- |
| UC | 126 | 23% lower | -26%, -21%, -35%, -10% | 6.5% higher |
| UN | 143 | 13% lower | -18%, -10%, -10%, -14% | 3.8% higher |
| ZrC | 140 | 9% higher | +22%, +11%, -3%, +5% | 2.4% higher |
| ZrN | 89 | 21% higher | +44%, +20%, +7%, +12% | 3.2% higher |

**Conclusion under the rule:** wrong. Neither ZrC nor ZrN improved, although both had room to. The whole bet needed both tests, so it is lost. Test B still matters, because it shows where the change comes from.

**How firm (added 26 December 2026).** ZrN got worse in all four models. For ZrC there is no clear change: the 95% range of its average is 8% lower to 26% higher. The verdict stays, because neither improved.

**What the training does.** C11 went up in all four models for all four of these compounds, which is 16 times out of 16. For UO2 and MgO it went up in one model and down in three. So the training pushes these carbides and nitrides the same way, with or without uranium.

- UC and UN start with C11 too low, so the push helps them.
- ZrC and ZrN start with C11 too high (ZrN only slightly), so the push goes the wrong way. Only for ZrN is a larger total miss clear.

So "training improves UC" is the wrong way to say it. "Training makes these carbides and nitrides stiffer, and that happens to be the right direction for UC and UN" fits better. The C11 pattern was noticed after the test. Only C11 + C44 was chosen beforehand.

**Not simply copying the calculations.** ZrN moved closer to its calculation in all four models. ZrC moved further from its calculation in three of four, and UC in all four.

## Test 4B: do UC and UN still improve without their relatives? (24 December 2026)

Sixteen new models were trained, eight in each group. `no-relatives` leaves out every uranium material with carbon or nitrogen. `no-others` leaves out the same number of random other materials. The rule was fixed in `hypothesis-4.md` before any of them was trained, and the full output is in `bet4.csv`.

| | Without relatives | Without random others | Share of the gain left without relatives | Under the rule (less than half) |
| --- | --- | --- | --- | --- |
| UC | 8% lower | 19% lower | 41% | Passes |
| UN | 7% lower | 11% lower | 61% | Does not pass |

**Conclusion under the rule:** unclear, because one compound passes and the other does not. The whole bet was already lost in Test 4A.

**How firm this is.** Leaving out any single repeat does not change either answer: the share stays between 36% and 45% for UC, and between 53% and 66% for UN. But eight repeats are few. Redrawing the repeats at random puts the share between 29% and 61% for UC, and between 47% and 84% for UN. Both ranges include one half, so UC and UN may not really differ.

**What it does show.** The relatives matter, but they are not the whole story. In the seven repeats where training changed the model, the gain was smaller without the relatives in six, for UC and for UN. In the eighth repeat (seed 3) training never beat the starting model, so it counts as no change in both groups.

**Noticed after the test, so not proven:**

- For UC, about two thirds of the difference is in C12. The starting value is 120 GPa and the measured one is 78. It goes down to 113 on average with the relatives, but up to 123 without them. The rest is in C11, which rises by 15 GPa with the relatives and by 10 GPa without them.
- ZrN gets worse by 17% with the relatives and by 8% without them. So the same materials that help UC and UN push ZrN the wrong way.
- For ZrC the two groups do not differ clearly (5% and 3% worse).

## Do calculations fail more often for uranium across the whole database? (24 December 2026)

The bets and the rule are in `hypothesis-failed-calculations.md`, written before any of these rates were worked out. The script is `failed_calculations.py` and every structure is in `failed-calculations.csv`. Two-element rock-salt compounds are left out here, because the bets came from them.

| | All | Nonmagnetic | Magnetic |
| --- | --- | --- | --- |
| Uranium | 34 of 171 (20%) | 15 of 64 (23%) | 19 of 107 (18%) |
| Thorium | 16 of 151 (11%) | 15 of 141 (11%) | 1 of 10 (10%) |
| No actinide | 1,821 of 12,450 (15%) | 1,322 of 10,568 (13%) | 499 of 1,882 (27%) |

Gaps in percentage points, with the 95% range:

| | Gap | Range |
| --- | --- | --- |
| Uranium against the rest, unmatched | 5.3 | -0.9 to 12.1 |
| **Uranium against the rest, matched on magnetism** | **-1.4** | **-7.8 to 5.7** |
| Nonmagnetic only | 10.9 | 0.5 to 22.5 |
| Magnetic only | -8.8 | -15.8 to -1.1 |
| **Thorium against the rest, matched** | **-2.8** | **-7.7 to 2.3** |
| **Uranium against thorium, matched** | **12.5** | **1.4 to 24.3** |

**Bet 1 under the rule:** wrong. Once magnetism is matched, uranium does not fail more often overall. 63% of the uranium structures are magnetic, against 15% of the rest, and magnetic compounds fail about twice as often. Both side bets were right: the gap shrank, and it is clearest among nonmagnetic compounds.

**Bet 2 under the rule:** passes. Thorium looks like everything else and fails less often than uranium.

**How firm this is.** Bet 1 is wrong by a small margin. The range still allows a real gap of up to about 6 points either way. With rock salt put back the matched gap is 0.8 (-5.6 to 7.5), which would count as unclear. The overall zero also hides two opposite gaps, above the rest for nonmagnetic compounds and below for magnetic ones. The nonmagnetic gap only just clears zero, and rests on 15 failures.

**The checks** gave the same picture. Matched gap for uranium: 0.4 (-6.3 to 7.6) for structures close to stable, and -1.2 (-7.8 to 5.9) with a magnetic limit of 0.5. In a model that also accounts for crystal system, number of elements and stability, the odds of failing are 1.27 times the rest for uranium (0.81 to 2.02), 0.92 for thorium (0.54 to 1.57) and 2.19 for magnetic compounds (1.91 to 2.51).

**Two kinds of failure.** The label covers a negative stiffness and also calculations that never finished. They behave differently:

| Share of structures | Negative stiffness, nonmagnetic | Unfinished only, nonmagnetic |
| --- | --- | --- |
| Uranium | 7 of 64 (11%) | 8 of 64 (12%) |
| Thorium | 13 of 141 (9%) | 2 of 141 (1%) |
| No actinide | 1,003 of 10,568 (9%) | 319 of 10,568 (3%) |

So nonmagnetic uranium stands out because its calculations did not finish, not because they gave a wrong stiffness. Counting only negative stiffness, uranium and thorium do not differ clearly (2.4 points, -5.5 to 11.0).

**Noticed after the test, so not proven.** The failure rate climbs along the actinides, though uranium sits below protactinium: Ac 6% (6 of 93), Th 11%, Pa 29% (16 of 55), U 20%, Np 38% (10 of 26), Pu 52% (12 of 23). Matched on magnetism, Pa (14.8 points, 3.1 to 27.8) and Pu (27.5, 4.7 to 49.3) fail more often than the rest. Np is not clear (15.2, -4.7 to 36.3). This would fit trouble with 5f electrons, but the groups are small and nobody bet on it.

**What this changes.** The rock-salt count above (6 of 9 against 0 of 8) does not carry over to uranium compounds in general, so it should not be used to say that uranium calculations usually fail.

**Limits.** Many entries are copies of related crystals, so the ranges redraw compounds of the same elements together. "Magnetic" comes from the calculation itself, which can miss real magnetism. A successful label does not mean the stiffness is right: UC is marked successful and is far from the measurement.

## Can a few real measurements correct the model? (24 December 2026)

The rule is in `correction-rule.md`, written before any corrected number was calculated. `correct.py` runs the test and `correction-results.csv` holds the output.

The model itself is not retrained. Three multipliers are learned from measured materials (one each for stretching, sideways push and shear) and applied to a material that was left out. The miss is the total error as a share of the measured stiffness. USb and UCoAl were run for the first time here (`predict_new.py`), so there are now 17 materials, 8 of them with uranium.

**Main test, MACE-MPA-0, each uranium material corrected with the other 16:**

| | Miss before | Miss after |
| --- | --- | --- |
| UC | 27% | 21% |
| UN | 24% | 22% |
| UO2 | 6% | 15% |
| UAs | 8% | 11% |
| USb | 16% | 14% |
| UTe2 | 15% | 21% |
| UCoAl | 19% | 9% |
| Uranium metal | 66% | 57% |
| **Average** | **23%** | **21%** |

**Conclusion under the rule:** it does not work. The average miss fell by 6%. The rule asked for at least 25% and counts less than 10% as a failure. The pre-registered prediction was confirmed.

- **How many are needed?** Not reached with 16. Learning from only one or two materials made the average worse (33% and 25%).
- **Compared with the mean-value baseline:** guessing the average measured value of the other materials misses by 101%, so the model is still far better than that simple baseline. The simple baseline beats the corrected model for UN (13% against 22%) and, only just, for UO2 (14.2% against 14.9%).
- **How sure:** redrawing the 8 materials at random puts the change between 21% lower and 25% higher. That is a wide range, so a small gain or a small loss are both possible.
- **More data of this kind would not rescue it.** Even the best three multipliers, chosen with the answers known, only bring 23% down to 19%.

**Why it fails:** the errors do not point the same way. C11 has to go up by 18% for UC and 26% for UN, but down by 41% for uranium metal and 11% for USb. (For uranium metal's three stretching constants together, the best factor is 36% down.) The sideways push is too high in most materials, and correcting it helps UC and UCoAl but hurts UO2 and UTe2, where it was fine.

**Uranium data was not better than other data:** learning from the 7 other uranium materials left the miss at 23%. Learning from 7 materials without uranium gave 20%. With so few materials this difference is not firm.

### The older model is different

The same test on MACE-MP-0 was an extra look, so it does not change the verdict.

| | Miss before | Miss after | Range of the change |
| --- | --- | --- | --- |
| 8 uranium materials | 31% | 24% | 38% lower to 6% higher |
| All 17 materials | 27% | 18% | 46% to 15% lower |

Its errors mostly point the same way: too weak in stretching (multiplier 1.20) and shear (1.44), too strong sideways (0.70). Over all 17 materials the correction helped 15. About four measured materials were enough for a 25% gain there, but this was noticed after the verdict and is not proven. After correction the older model is about as good as the newer one (18% each), so the newer model seems to have already lost the part of the error that a simple correction can fix.

### Limits of this test

- Some measured values are not yet traced to their original papers, and those for USb and UAs are uncertain by up to 10 to 15 GPa.
- The uncorrected errors of 15 materials were known when the rule was written. Only USb and UCoAl were new.
- Some materials are close relatives, such as ZrC and HfC, so 17 materials count for less than 17 independent ones.
- This tests a simple correction of the model's answers. Retraining the model's insides on measured values was not tried.

## Can a better calculation fix UC? (24 December 2026)

The rule, settings, and pre-registered prediction are in `hypothesis-uc-calculation.md`, written before the runs. The numbers are in `uc-calculation.csv` and the code is `uc_elk.py`. Calculations were run with the all-electron DFT code Elk. The miss is the total against the measurement, in GPa.

| Method | C11 | C12 | C44 | Total miss | Change |
| --- | --- | --- | --- | --- | --- |
| Measured | 317 | 78 | 65 | | |
| Plain PBE | 304 | 142 | 23 | 120 | |
| With spin-orbit coupling (not reliable, see below) | 270 | 144 | 13 | 165 | 38% higher |
| With a 5f correction of 2 eV (corrected 25 December) | 312 | 141 | 45 | 87 | 27% lower |
| **With both (main test)** | | | | **no valid result** | |

**Conclusion under the rule:** the main test cannot be scored. The 5f correction alone lowers the miss by 27%, but the rule was not about that method. The pre-registered prediction of a one-third gain was not confirmed. The plain method passed its check: each constant is within 15 GPa of the published plain numbers.

**Why the main test has no result.** Stiffness needs a crystal that is stable before it is stretched. With both effects switched on, nonmagnetic UC is not. Even with almost no stretch (0.05%), its electrons gain about 0.09 to 0.11 eV by settling into a lopsided arrangement that breaks the crystal's symmetry. A magnetic arrangement gains even more, 0.16 eV. With the 5f correction alone, a small stretch does not cause this.

**What each part does:**

- The 5f correction repairs about half of the error in C44, from 23 to 45 of the measured 65, and brings C11 from 304 to 312, close to the measured 317. **Corrected 25 December 2026:** the first version had C11 falling to 277, because of a fault in Elk (see below).
- Nothing we tried without magnetic order fixes C12. It stays between 135 and 148, against 78 measured.
- Spin-orbit coupling alone: no reliable result. The match looks worse, but see the correction under Limits.

**Compared with the published result.** [2507.17576](https://arxiv.org/abs/2507.17576) got a 27% lower miss with a correction of 1.25 eV and no magnetism. With the same 1.25 eV we now get 22% lower, and all three constants agree within 6 GPa. Their big improvement (miss 38) came only with a magnetic order, tested in the next section.

**A second published result (added 24 December 2026, after the test).** [Thottathil et al. 2027](https://doi.org/10.1016/j.anucene.2026.112700), Table 7, used the 5f correction together with spin-orbit coupling, the combination that had no valid result here. Their total miss is 74 GPa at 1 eV, 19 at 2 eV (C11, C12 and C44 of 311, 71 and 59) and 7 at 3 eV. Without spin-orbit coupling their C12 stays at 128 to 133. At 2 eV without spin-orbit coupling their C11 is 317, and ours is now 312. They do not say which magnetic state these runs had. They also name a source for UC having no magnetic order in experiments (Brodsky 1978).

**What this means for the project.** Blaming the calculation for UC still stands. A 5f correction alone removes about a quarter of the miss for nonmagnetic UC, in our runs and in 2507.17576, but C12 stays almost twice too high.

### Why our C11 was too low (found 25 December 2026)

**The cause is a fault in Elk 11.2.3, not in the physics.** For a crystal without magnetic moments, Elk treats the two spin directions of the electrons as one. When it then adds the energy of the 5f correction, it counts only one of the two. The total comes out 0.17 eV too low per UC, and the missing part changes when the crystal is stretched, so the stiffness comes out wrong.

How we know:

- Elk's source (`vmatmtdu.f90`) halves the 5f electrons to describe one spin direction and never doubles the energy again.
- We ran the same crystals with two equal spin directions written out and no moment. For plain PBE the total energy is the same both ways, to within 0.01 meV. With the 5f correction, the energy of the correction is exactly twice as large.
- All the stretched runs were repeated this way at 2 and at 1.25 eV. C11 rises from 277 to 312 at 2 eV and from 291 to 310 at 1.25 eV. Adding the missing half to the old runs by hand gives the same constants to within 1 GPa.

| | C11 | C12 | C44 |
| --- | --- | --- | --- |
| Ours at 2 eV, first version (faulty) | 277 | 146 | 47 |
| Ours at 2 eV, repeated | 312 | 141 | 45 |
| Published at 2 eV (Thottathil et al.) | 317 | 131 | 53 |
| Ours at 1.25 eV, first version (faulty) | 291 | 144 | 43 |
| Ours at 1.25 eV, repeated | 310 | 141 | 41 |
| Published at 1.25 eV (2507.17576) | 305 | 135 | 43 |

What is left, up to 10 GPa, is about the size of the difference between programs for plain PBE.

**What the fault touches:** only the runs with the 5f correction alone. Plain PBE does not use the correction. The runs with spin-orbit coupling, including the main test and the magnetic test, always treat both spin directions, so this fault does not affect them.

**Why the earlier checks missed it:** they changed the bands, grid, atom size and starting state, but every stiffness in them used the same shortcut.

**Limits:**

- The numerical error is bigger than the 5 GPa expected in the rule file. A coarser grid moved the 2 eV results by 8 to 10 GPa. Doubling the empty bands moved the spin-orbit C11 from 270 to 291, C12 from 144 to 135 and C44 from 13 to about 3. That miss is 145, still 21% higher than plain. **Corrected 24 December 2026:** an earlier version said that "spin-orbit makes it worse" holds. It is not proven. In that stricter run the energy falls when the crystal is sheared by 2% and 4%, which gives a C44 of about -22 and -3 GPa. It is +4 at 6%, and the fitted value of 3 hides this. Either the crystal is unstable or the energies are too noisy, so C44 and the total miss are not valid.
- The instability was tested on a coarser grid (8 x 8 x 8). It was the same size with twice the empty bands.
- Whether real UC is nonmagnetic was taken as known. It needs a source before it goes in the paper.
- Two earlier studies could not be read in full: [Wdowik et al. 2016](https://doi.org/10.1103/PhysRevB.94.054303), where only the abstract was available, and Shi et al. 2009 (Physics Letters A 373, 3577), not read at all. Shi et al. calculated the same property with a 5f correction.

## Does magnetic order fix UC? (25 December 2026)

The pre-registered hypothesis was that with magnetic order UC becomes stable and C12 drops to about 70 to 90 GPa. The rule, settings and full outcome are in `hypothesis-uc-magnetic.md`, the runs in `uc-magnetic.csv` and the code in `uc_magnetic.py`. The method is a 5f correction of 2 eV plus spin-orbit coupling, with the uranium moment flipping from layer to layer.

**Conclusion under the rule:** not stable, so C12 cannot be scored. The first half of the bet is lost, and the second half stays open.

- Magnetic order does lower the energy, by about 0.08 to 0.1 eV per UC, and uranium keeps a clear moment of 0.8 to 1.3 Bohr magnetons.
- But no simple arrangement stays put. After a 0.05% stretch or shear the moments turn to a new direction.

**Side result with the moment direction held by force:**

| | C11 | C12 | C44 | Total miss |
| --- | --- | --- | --- | --- |
| Measured | 317 | 78 | 65 | |
| Plain PBE | 304 | 142 | 23 | 120 |
| Magnetic, direction held | 234 to 246 | 58 to 70 | 46 | 98 to 122 |

These are cubic averages. The separate values are C11 248 to 264, C33 205 to 210, C12 57 to 73 and C13 58 to 68. So C12 does fall by about half while the moment stays near 0.95. But C11 falls as well, and the crystal comes out about 1.5% too large, so the total is not clearly better than the plain method.

**What this means.** A drop in C12 with magnetic order, reported in 2507.17576, also shows up here. The very small total misses in the two published studies do not, because our C11 is far too low.

**Why C11 is so low here (checked later on 25 December 2026).** The fault in Elk described above is not the reason, because it does not affect runs with spin-orbit coupling. We repeated the magnetic runs with the same cell and the same 2 eV correction, but without spin-orbit coupling:

| | C11 | C12 | Moment |
| --- | --- | --- | --- |
| Not magnetic, 5f correction only | 312 | 141 | 0 |
| Magnetic, without spin-orbit coupling | 308 to 318 | 107 to 110 | 1.26 |
| Magnetic, with spin-orbit coupling, direction held | 234 to 246 | 58 to 70 | 0.95 |

- Magnetic order alone keeps C11 near the measured 317 and removes about half of the error in C12 (from 141 to about 108, against 78 measured).
- The low C11 appears only with magnetic order and spin-orbit coupling together, when the moment direction is held by force.
- C44 without spin-orbit coupling did not settle, so there is no total miss for that row.
- We could not repeat the published magnetic result at 1.25 eV. At that correction the moment dies out in our runs, both from a small start and from the 2 eV solution.

**Where the trail ends.** Thottathil et al. get C11 = 311 and C12 = 71 with both effects at 2 eV, and we do not. They do not give the magnetic moments of those runs, so we cannot tell whether they reached the same state. More runs of ours are unlikely to settle this.

**Limits:**

- The true lowest magnetic state is probably a tilted one. Its stiffness was not calculated.
- Expect errors of 10 to 15 GPa, and more for C44.
- Experiments are reported to show no magnetic order in UC (Brodsky 1978, as cited by Thottathil et al.; not read by us). A magnetic calculation that matches the measurement may do so for the wrong reason.

## Test 9: does the extra training make TiC and HfC worse? (26 December 2026)

The pre-registered hypothesis and decision rule are in `hypothesis-tic-hfc.md` (locked prior to running the models and unchanged since). The full output is in `tic-hfc.csv`. The four models trained on all 110 materials decide.

| | Miss before | C11 change in each model (GPa) | Total miss, each model | Average miss (95% range) |
| --- | --- | --- | --- | --- |
| TiC | 92 | +46, +28, +18, +16 | +60%, +38%, +34%, +19% | 38% higher (11 to 65) |
| HfC | 136 | +36, +26, +12, +11 | +33%, +22%, +4%, +10% | 17% higher (-3 to 37) |

**Conclusion under the rule:** bet confirmed. C11 rose and the total miss grew in all four models, for both compounds. HfC gives the same answer without its doubtful C12 (17% to 50% worse).

**What it means.** The upward push on C11 is not special to zirconium. It now holds in 24 of 24 runs over six carbides and nitrides. It also moved both compounds further from their own calculations in all four models, by 41 GPa for TiC and 23 GPa for HfC on average. So the training did not teach the model the right stiffness of these compounds.

**How firm this is:**

- TiC is the stronger half. HfC is clear by the rule, but the 95% range of its average still includes zero, because one model barely changed it.
- The four models are the same ones as in Tests 3 and 4, so this is a new test of the materials, not of new training runs.
- Extra look at the 16 models of Test 4B. In the control group TiC got worse in 7 of 8 and HfC in 6 of 8. One model in each group equals the untrained one, because its training never improved.
- C12 fell in all four models, as hypothesized: by 4 GPa on average in HfC, which hid part of the damage, and by 5 GPa in TiC.
- The relatives seem to give part of the push here too. Without them the average miss rose by 18% for TiC and 7% for HfC, against 35% and 13% in the control group. One of the seven pairs that changed the model went clearly the other way, so this is a hint and not a tested result.

## Test 10: do added carbides and nitrides stop the push on C11? (26 December 2026)

The pre-registered hypothesis and decision rule are in `hypothesis-added-carbides.md` (locked prior to training and unchanged since). Eight new models were trained, four with 110 carbides and nitrides without uranium added to the uranium data and four with 110 other materials added instead. TiC, ZrC, HfC, TiN, ZrN, HfN and NbN stayed out of the training. The full output is in `added-carbides.csv`.

Average change from the untrained model, four models each:

| | Uranium only | Plus carbides and nitrides | Plus others |
| --- | --- | --- | --- |
| TiC, C11 (GPa) | +27 | +10 (-6 to 26) | 0 (-5 to 6) |
| ZrC, C11 | +15 | +3 (-6 to 12) | -6 (-18 to 5) |
| HfC, C11 | +21 | -1 (-6 to 3) | -2 (-14 to 10) |
| UC, C11 | +18 | +15 (-2 to 32) | +11 (-4 to 26) |
| UC, total miss | -23% | -21% (-43 to 2) | -13% (-35 to 9) |
| UN, total miss | -13% | -10% (-20 to 1) | -7% (-14 to 1) |

The ranges are 95% ranges.

**Conclusion under the rule:** partly right, and dilution alone is enough.

- **Part 1, the carbides: unclear.** C11 stopped climbing in ZrC and HfC, but not clearly in TiC. It did not reverse in any of them.
- **Part 2, UC loses most of its gain: failed.** The limit for failing was a fall of 15% or more, and UC's miss still fell by 21%.
- **Part 3, UN still improves: passed.** The fall is 10%, and the limit was 6.4%.
- **Dilution check:** the carbides and nitrides get no credit for any carbide. C11 also stopped in all three with "plus others", and ended lower there on average.

**What it means.** The central step of the bet did not hold. UC kept almost its whole gain, and most of its rise in C11, while ZrC and HfC stopped. So UC's gain does not depend on the push seen in those two carbides. UC also moved away from its own calculation again, so "UC has nothing to learn from calculations" does not describe what training does to it. A lack of carbides in the data is not needed to explain the push on TiC, ZrC and HfC, because materials without carbon or nitrogen also remove most or all of it.

**Why one of the four runs changed nothing (checked after the test).** With both kinds of added data, seed 3 was scored with the untrained model. Its training did work. The stopping check threw the result away.

- The model that is kept is the one with the lowest stiffness error on 20 kept-aside materials. In seed 3, one form of UO3 makes up 52% of that error (squared), and U2Ti another 27%.
- UO3 got worse in training (from 0.43 to 0.46 and 0.48 GPa), and that outweighed everything else. No trained step beat the start, so the untrained model was kept.
- Without that one material, both runs would have beaten the start, by 0.4% and 4% at the last step. So for this seed the check rests on one odd material. It is a weakness of the check, not a crash or a fault. The repeated runs gave exactly the same numbers.
- It affects uranium-only training too. There, seed 3 was kept at step 50 of 600, which helps explain why it is the mildest of the four older models. Seed 3 of Test 4B also kept the untrained model, probably for the same reason, but that was not checked.

**Does the result hold without it? Yes.** The rule and its score stay as written, and the other rows are extra looks:

| Seed 3 counted as | TiC, ZrC, HfC C11 (GPa) | UC miss | UN miss | Verdict |
| --- | --- | --- | --- | --- |
| no change (the rule) | +10, +3, -1 | -21% | -10% | partly right |
| left out | +13, +4, -2 | -28% | -13% | partly right |
| the model of the last step | +10, +1, -3 | -25% | -11% | partly right |

Uranium-only training gives UC -23%, or -28% without seed 3. So UC keeps most or all of its gain every way it is counted.

**The dilution finding is less firm.** Its label holds in all three ways, because C11 stops in at least two of the three carbides with "plus others". But the last-step model of seed 3 points the other way. There C11 rose with "plus others" by 21 GPa in TiC and 13 in HfC, and fell slightly with carbides and nitrides. Counting it, HfC ends lower with carbides and nitrides (-3 against +1), and TiC no longer quite stops with "plus others" (+5.6, limit 5). So other materials can stop the push, but these runs can't say which kind of material does it better. The numbers are in `added-carbides-seed3.csv`, and `check_seed3.py` repeats the runs.

**Extra looks, which do not decide the bet:**

- **Nitrides: consistent with the hypothesis.** With added carbides and nitrides, C11 of TiN, HfN, ZrN and NbN rose by 36, 40, 21 and 10 GPa, against 10, 10, 5 and -6 with the others. It was higher than with the others in all 12 pairs of models that changed, and in 15 of 16 if the last-step models of seed 3 are counted. The gap to the calculation shrank by 35 to 48%. So the nitrides do learn from related calculations.
- **ZrN was the expected trap.** Its C11 rose away from the measurement, by 21 GPa.
- **Not a clean repair.** The four compounds that training made worse now change by -6% (ZrC), +7% (ZrN), +30% (TiC) and -10% (HfC) in total miss. TiC is still clearly harmed. "Plus others" did better on TiC (+6%) and ZrC (-13%).

**How firm this is:**

- Only three of the four models in each group count as changed, so all ranges are wide and most include zero. Part 2 is the firmest part: seed 3 would have to make UC about 23% worse to bring the average fall under 15%.
- "Plus others" also teaches the model about those other materials. It shows that added carbides are not needed to stop the push, but it can't separate seeing uranium less often from learning about more kinds of material.
- One run ran out of memory at step 50 and was repeated from the start with the same seed and settings.
- The nitride result was read off after the test and needs its own test.

## Where the measured values come from (checked 25 December 2026)

A value counts as checked only if the original paper, or its abstract, was read. Quotes in later papers do not count.

| | Material |
| --- | --- |
| Original paper read | MgO, ZrN, HfN, NbN (neutron set only), UTe2, UCoAl |
| Numbers confirmed in the original abstract | ZrC and TiC ([Chang and Graham 1966](https://doi.org/10.1063/1.1707923)), uranium metal ([Fisher and McSkimin 1958](https://pubs.aip.org/aip/jap/article-abstract/29/10/1473/161937/Adiabatic-Elastic-Moduli-of-Single-Crystal-Alpha)), the higher UO2 set ([Wachtman et al. 1965](https://www.sciencedirect.com/science/article/abs/pii/0022311565900899)) |
| Only quoted by later papers | UC, UN, ThO2, TiN, HfC, UAs, USb, the lower UO2 set, the sound-wave set of NbN |

- **Values that changed:** NbN from 608, 134, 117 to 582, 143, 121. TiC from 513, 106, 178 to 514.5, 106, 178.8. UO2 from 393, 120, 62 to 392, 120, 62, because its higher set is 395 and 64.1, not 396 and 64. Everything that depends on them was worked out again. The model runs did not change.
- **Verdicts that changed:** only the first half of test 2, and NbN's place in the table of 14.
- **Now confirmed by a second later paper:** UC and UN. A [2021 review](https://www.osti.gov/servlets/purl/1811419) gives Routbort's UC values as 314.9, 78.8 and 65.2, for a crystal short of carbon (UC0.934). [Kocevski et al. 2022](https://www.osti.gov/servlets/purl/1845260) credit our UN values to Salleh et al. 1986.

**Second search, 26 December 2026.** No value and no verdict changed. [OpenAlex](https://openalex.org), an index of papers, lists no free copy of the originals for NbN, TiN, UC, UN, UAs, USb, ThO2 or HfC. Later papers gave these checks:

- **NbN is still open.** A third kind of measurement exists: pressing a tip into a nearly complete film (NbN0.98) gave an average stiffness (Young's modulus) of 315 GPa, give or take 13 ([Zhang et al. 2016](https://doi.org/10.1016/j.surfcoat.2016.01.009)). Worked out from C11, C12 and C44, the sound-wave set gives 387 and the neutron set 397. Both are too high by far more than they differ from each other, so this can't pick between them.
- **NbN, ZrN and HfN neutron sets:** the 2005 paper worked these out itself, from the slopes of vibration curves that Christensen et al. had measured in 1979 and 1983. So it is the right original for the numbers, but not for the experiment.
- **ThO2 is confirmed by a new experiment.** [Khanolkar et al.](https://arxiv.org/abs/2303.01539) measured it with laser-made sound waves and report excellent agreement with the 1964 values used here. Their fitted curves start at 367, 114 and 80 GPa at absolute zero. An older neutron study they quote gives 377, 146 and 89, which they call consistently too high. With that set, ThO2 would move from "no clear winner" to "calculation".
- **TiN:** a [second paper](https://doi.org/10.1103/PhysRevB.87.094114) quotes the same 625, 165 and 163 from Kim et al. 1992, and says the films were nearly complete TiN.
- **UC:** the [abstract of Routbort 1971](https://doi.org/10.1016/0022-3115(71)90112-7) gives no numbers, but says C44 rises with the carbon content. So a crystal short of carbon can read a little low.

## Limits

- The measured ZrC crystal had some carbon missing (ZrC0.94). The [values extrapolated to perfect ZrC](https://arxiv.org/abs/1301.6083) are within 2% of ours, so this does not explain the error. The same check has not been done for ZrN.
- The first test counts percentages and the blame table counts GPa, so the two cannot be compared directly.

## Source of the calculations

Materials Project elasticity data, version 2026-09-28, from its [public data store](https://materialsproject-build.s3.amazonaws.com/?list-type=2&prefix=collections/elasticity/).

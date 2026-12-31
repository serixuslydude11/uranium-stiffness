# Does magnetic order make UC stable and fix C12?

Written on 24 December 2026, before any stiffness of magnetic UC was calculated here. Do not change the rule after seeing the results.

## The bet

**Yes to both.** With opposite magnetic moments on the uranium atoms (antiferromagnetic order), a 5f correction of 2 eV and spin-orbit coupling, UC becomes stable, and C12 drops to roughly 70 to 90 GPa, provided the uranium keeps a finite moment.

- **Why stable:** without magnetism the electrons sat on an energy hill. A 0.05% stretch let them drop by about 0.1 eV per UC unit, and a magnetic arrangement was 0.16 eV lower. Starting in the magnetic state removes that push.
- **Why C12 drops:** every published or home-made run without both ingredients keeps C12 between 131 and 146. (Note added later on 24 December: the full range is 128 to 153. This is background, not the rule.) Magnetic order at 1.25 eV took it from 135 to 73 in [2507.17576](https://arxiv.org/abs/2507.17576), and the study with 2 eV and spin-orbit coupling got 71. Magnetism plus the correction pulls 5f electrons away from the Fermi level, which should weaken the metallic part of C12.
- **Why up to 90 and not 70:** our C12 was already 10 to 15 GPa higher than the published ones.

Falsification criteria:

- It is still unstable under a small stretch. Then the problem is the electrons hopping between competing 5f arrangements, not magnetism.
- It is stable with a clear moment, but C12 stays above about 110. Then the published drop does not carry over to Elk, which points back to the gap in C11.

## The rule

**Stable** means all three: the crystal gains less than 0.01 eV per UC unit when its symmetry is broken by a 0.05% stretch and by a 0.05% shear, the stretched runs all stay in one electron arrangement, and the stiffness numbers pass the standard stability test for this crystal shape.

**C12.** The layered order makes the crystal slightly tetragonal, so there are two values: C12 inside the layers and C13 between them. Both are reported, and so are C11 and C33, and C44 and C66. The score uses the cubic average (C12 + 2 x C13) / 3, because the measured crystal is cubic.

- 90 GPa or lower: the bet passes on C12. Below 60 it still counts as a drop, but as an overshoot.
- Between 90 and 110: unclear.
- 110 or higher: the bet fails on C12.

**Moment.** Every run's final moment on uranium is logged. The bet needs at least 0.5 Bohr magnetons (spin part) in the finished state. If C12 drops while the moment falls below 0.1, magnetism only helped the solver to find another nonmagnetic state, and the bet's explanation is not supported.

**No stiffness counts as stable = no**, so C12 is then not scored.

**Total miss** against 317, 78 and 65 is also reported, with cubic averages for C11 and C44, next to the 120 GPa of the plain method.

## Settings

Written on 24 December 2026, before the first stretched magnetic run. Only tiny 0.05% test stretches had been done, to choose the state.

**The C11 gap was not explained.** With the 5f correction alone our C11 is 277 against 317 published. We ruled out the number of empty bands, extra 5f and 6d functions, the smearing, the atom size, and a second electron arrangement (starting from the cubic state and from scratch gives the same energy at 3% stretch). A test with uranium's 5d electrons active gave unusable numbers. The gap sits in C11 minus C12, not in the bulk modulus, so the result below carries that limit, about 27 GPa in (C11 - C12)/2 at 2 eV.

*Note added on 25 December 2026, after the outcome: the gap is now explained. Elk counted only half of the energy of the 5f correction in the runs without magnetic moments. Repeated without that fault, C11 is 312. The fault does not affect runs with spin-orbit coupling, so the results below stay as they are and this limit no longer applies.*

**Program and method:** Elk 11.2.3, PBE, 5f correction 2 eV, spin-orbit coupling, 12 empty bands per atom, smearing 0.2 eV, cut-off 8. The cell has two UC units, and the moment flips from one uranium layer to the next. The grid is 8 x 8 x 6.

**Which magnetic state.** On a coarse 6 x 6 x 4 grid, at a = 4.96 angstrom, energy per UC relative to moments pointing across the layers:

| State | Energy (eV) | Moment (spin part) |
| --- | --- | --- |
| No moments | +0.080 | 0 |
| Parallel moments | +0.001 | 1.01 |
| Opposite, across the layers | 0 | 1.26 |
| Opposite, inside the layers along a cube edge | -0.010 | 0.99 |
| Opposite, inside the layers along the diagonal | -0.015 | 0.83 |

Moments across the layers fail the stability rule: in a slightly broken crystal they tilt and gain about 0.02 eV. The diagonal state is the lowest of the neat arrangements, so the stiffness runs use it. It gains less than 0.001 eV after the tiny stretch, but the tiny out-of-plane shear is still settling and its moments are tilting. **Corrected before any stiffness run had finished:** an earlier version said this state passes the stability rule. That was too early. The final verdict goes in the outcome below. Those energies are uncertain by a few thousandths of an eV.

**Runs:** 15 combinations of a and c within 3%, fitted together for the relaxed shape, C11 + C12, C13 and C33. Then, at the relaxed shape, in-plane stretches of +3% and -3% for C11 - C12, in-plane shears of -3, 3 and 6% for C66, and out-of-plane shears of 3 and 6% for C44. The result of each shear is reported separately too. If a run has not settled after 160 rounds, the median energy of the last 20 is used and its spread is reported.

**Expected numerical error:** about 10 to 15 GPa per constant, from the grid and from the easily turning moments. The fit was tested on made-up energies and returned the constants within 0.1 GPa.

## Note on the side result (24 December 2026, evening)

By now the stability tests show that no simple arrangement holds. After a tiny shear the diagonal moments swing almost back across the layers and settle about 15 degrees off that direction. So under the rule there is no scored C12.

The remaining runs are a side result, not the test. They hold the moment direction fixed, once along the diagonal inside the layers and once across the layers, to see what C12 would be if the moments stayed put. The first shapes of the diagonal state had been seen when this was written: that crystal comes out about 1.5% too large, so larger shapes were added. Nothing had been seen yet for moments across the layers.

## Outcome (25 December 2026)

**Stable: no. That half of the bet is lost. C12 is therefore not scored.** This matches the first falsification criterion. All runs and moments are in `uc-magnetic.csv`, and the code is `uc_magnetic.py`.

- **Moments across the layers:** lose. After the tiny stretch and shears they tilt and gain about 0.02 eV, twice the limit.
- **Moments on the diagonal inside the layers:** lose, but on the second condition. The moments do not stay: after the 0.05% shear they swing about 75 degrees. The energy gain looks small, 0.002 to 0.005 eV, but it is not settled: in the sheared run the energy still varied by about 0.03 eV, so the first condition is undecided here. A ~75° reorientation is counted here as a change in magnetic configuration under the rule.
- Three runs from different starts ended near the same place, about 12 to 18 degrees off the across-the-layers direction, with a moment of 1.1 to 1.2. That may be the true lowest state. Its stiffness was not calculated, because after 200 to 400 rounds the energies of those runs still varied by 0.003 to 0.03 eV, and a stiffness run needs about 0.001.
- **Along a cube edge:** higher in energy than the diagonal, and its own stability run was stopped before it settled.

**Side result, moments held on the diagonal.** This is not a pass, because the crystal only stays there when it is forced to.

| | C11 | C33 | C12 | C13 | C44 | C66 |
| --- | --- | --- | --- | --- | --- | --- |
| All 18 shapes | 248 | 205 | 57 | 58 | 35 | 69 |
| Without the smallest crystals | 264 | 210 | 73 | 68 | 35 | 69 |

| Cubic average | C11 | C12 | C44 | Total miss |
| --- | --- | --- | --- | --- |
| Measured | 317 | 78 | 65 | |
| Moments held | 234 to 246 | 58 to 70 | 46 | 98 to 122 |
| Plain method | 304 | 142 | 23 | 120 |

- **C12 does drop, with a clear moment.** It falls from about 140 to between 58 and 70, and the moment stays between 0.91 and 0.99 in these stretches. The proposed mechanism for the C12 drop is therefore supported only when moment directions are constrained.
- **The rest gets worse.** C11 falls too, and the relaxed crystal is about 1.5% too large (5.03 against 4.956 angstrom). The total miss is about the same as for the plain method.
- **C44 is the weakest number.** The two out-of-plane shears give 21 GPa (at 4%) and 38 (at 6%), and the two in-plane shears give 22 and 116, whose average is used.

**Changes to the plan:** the energies are means of the last 10 or 15 rounds instead of the median of 20, because the energy kept wobbling after everything else had settled. Three larger shapes were added. The stretches used were +3% in-plane, -3 and +3% in-plane shear, and 4 and 6% out-of-plane shear, all with the moment direction held. Moments across the layers were stopped after three shapes, because their size jumps from 1.25 to 0.90 when the crystal is squeezed by 1%.

## Added later on 25 December 2026: the same crystal without spin-orbit coupling

This was an extra check, not part of the test, and it does not change the outcome. It asked why C11 is so low with the moments held. The cell, the 2 eV correction, the grid and the fits are the same, with 8 empty bands per atom.

- C11 is 308 to 318 and C12 107 to 110, depending on which shapes are fitted. The moment is 1.26, and the crystal is again about 1.5% too large.
- So the low C11 comes only with magnetic order and spin-orbit coupling together. The magnetic C12 mechanism holds in part without spin-orbit coupling: it falls from 141 to about 108, not to 70 to 90.
- C44 did not settle. In the two smallest crystals the moment vanished, so they were left out of the fit.
- With 1.25 eV, the value in 2507.17576, the moment dies out, from a small start and from the 2 eV solution.

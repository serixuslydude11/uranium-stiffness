# Bet: do stiffness calculations fail more often for uranium?

Written on 24 December 2026, before any failure rate below was worked out.

## Hypotheses (24 December 2026)

1. **Uranium still fails more often** when magnetic compounds are compared with magnetic ones and nonmagnetic with nonmagnetic. The gap gets smaller after this matching, and it is clearest among nonmagnetic compounds.
2. **Thorium looks like everything else**, not like uranium.

The reason given is 5f electrons: uranium has them, and thorium's standard compounds have almost none.

Falsification criteria: uranium's rate matches the rest once magnetism is matched (then magnetism was the cause), or thorium fails like uranium (then open 5f shells are not the cause).

This test counts failed calculations, not model errors. So the part of the reasoning about scarce training data is not tested here.

## What counts as what

- **Data:** Materials Project elasticity data, version 2026-09-28, every crystal structure in it (13,283).
- **Failed:** the database's own label (`state`). It means the calculated crystal has a negative stiffness average, so it would fall apart, or the numbers could not be fitted. It does not mean the program crashed.
- **Magnetic:** at least one atom has a magnetic moment of 0.2 or more in the structure used for the calculation. 0.2 is the limit the database itself uses.
- **Uranium:** contains uranium. **Thorium:** contains thorium. **Everything else:** contains no actinide (Ac, Th, Pa, U, Np, Pu).
- **Matched gap:** uranium's failure rate minus the rate everything else would have with uranium's share of magnetic compounds. Thorium is matched the same way, to thorium's share.
- **Range:** the 95% range from redrawing the data 10,000 times. Compounds of the same elements are drawn together, because they are not independent.

## The rule

**Bet 1.** Passes if the matched gap is above zero over its whole range. Wrong if the matched gap is zero or negative. Unclear otherwise.
Two side bets are scored on their own: the matched gap is smaller than the unmatched gap, and the gap is bigger among nonmagnetic compounds than among magnetic ones.

**Bet 2.** Passes if thorium fails less often than uranium over the whole range, and thorium's gap to everything else is not above zero over its whole range. Wrong if thorium fails at least as often as uranium, or if its gap to everything else is above zero over its whole range. Unclear otherwise.

**Neptunium and plutonium** (31 and 29 structures) and protactinium (59) are shown but not scored. The groups are small and almost all Np and Pu compounds are magnetic.

## What was already known

- Two-element rock-salt compounds had been counted before: uranium 6 of 9 failed, thorium 0 of 8, everything without uranium 42 of 303. The bets came from these numbers, so they cannot also test them. **All two-element rock-salt compounds are left out of the scored test.** The result with them included is shown beside it.
- 17% of all structures are marked as failed or withdrawn (2,256 of 13,283), seen while checking the schema columns.
- An earlier step used about 140 uranium materials with successful calculations, and there are 180 uranium structures. So uranium's overall rate could be guessed at roughly 20%. For this reason the rule has no size limit that could have been picked to suit the answer.
- Per-element magnetic counts were inspected beforehand, but not which structures failed.

## Checks to run afterwards (they do not change the verdict)

1. Only structures close to stable (at most 0.05 eV per atom above the most stable mix). Imaginary, unstable structures are expected to fail for any element.
2. A model that also accounts for crystal system, number of elements and how far each structure is from stable.
3. A magnetic limit of 0.5 instead of 0.2.
4. Only failures caused by negative stiffness.

## Added after the test (24 December 2026)

Nothing above was changed. The verdicts are in `findings.md`.

**One description above was wrong.** It says a failed label does not mean the program crashed. In fact 29% of the failures (560 of 1,915, rock salt left out) have no negative stiffness at all: too few of the 24 stretched-crystal calculations finished. Check 4 exposed this. The label and the rule stayed as written.

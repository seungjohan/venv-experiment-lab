# E6 · Calming the bottom splash

**Idea:** [001 Splash-free urinal](../../../ideas/001-splash-free-urinal.md)

**Status:** running · **Date:** 2026-12-25

## Question
In [E5](../E5-best-design/README.md) the oval arc catches everyone but throws run-off up at the bottom. What causes it,
and which change to the shape stops it?

## Setup
E5's best arc, on the three streams with the most bottom splash (0, 5 and 7). One change at a time (`causes.py`):

| Name | Change | Design or check? |
| :-- | :-- | :-- |
| as is | nothing | reference |
| wide drain | drain radius 2.2 → 4 cm | design |
| round bottom | pointed back fades out between 45 and 30 cm height | design |
| more friction | wall friction 6 → 12 per second | check of the lab |
| thin stream | 6 → 4 mm wide, so 44% of the water | check of the test |

The thin stream matters because 6 mm at 2.47 m/s is about 70 mL/s, and a strong real stream is, as far as I know,
about 20 to 30 mL/s.

## Prediction (agent, written before running)
- The thin stream cuts bottom splash the most, by more than half: thinner run-off slows sooner.
- More friction cuts it by a third or more.
- The wide drain cuts it by a third or more: it catches water that now rushes past.
- The round bottom helps least; it mainly spreads the water sideways.

## Prediction (the owner's)
- [ ]

## Result: the causes
Average of streams 0, 5 and 7, % of the water (`causes-*.csv`):

| Change | Splash at the bottom | Prediction |
| :-- | --: | :-- |
| as is | 27.0 | |
| more friction (6 → 12 per second) | 11.4 | right (a third or more) |
| thin stream (4 mm) | 20.4 | wrong (I said more than half) |
| wide drain (4 cm) | 23.0 | wrong (I said a third or more) |
| round bottom | 57.6 | wrong (I said it would help a little; it doubled the splash) |

So the answer depended mostly on a friction number I had guessed. From here on the lab works friction out from the local
film thickness h with the smooth-film formula 3ν/h². `check_film.py` (in E3): right for films of 0.5 to 1.2 mm, too little
friction at 0.3 mm, and thicknesses over about 2 mm are not resolved. The slider "Wall friction" is now a multiplier (1 = that formula).
The `causes-*.csv` files used the old fixed friction.

## The rematch
All E5 designs again, plus the arc with a 4 cm drain, on the same eight people and aims, with a 4 mm stream (13 to 31 mL/s;
men of 16 to 50 peak at about 23 on average, https://pmc.ncbi.nlm.nih.gov/articles/PMC2808647/), the new friction, and 1.2 s
instead of 0.8 s. `rematch.py`.

Prediction, written before running: bottom splash drops for every design; the arc beats the ordinary shape on splash plus
misses with a 95% range that excludes zero; today's oval still misses stream 3.

## Result: the rematch

## What it does not prove

## What I learned (owner)
- [ ]

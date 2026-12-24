# E5 · The best design

**Idea:** [001 Splash-free urinal](../../../ideas/001-splash-free-urinal.md)

**Status:** done · **Date:** 2026-12-24

## Question
Which urinal shape makes the least splash for everyone, not just one person standing in one place?

## The variables
| Kind | Variables | What we do with them |
| :-- | :-- | :-- |
| **Result** (what we measure) | Splash made + stream that misses | Make it as small as possible |
| **Design** (what we choose) | Point 1 depth and height, point 2 depth and height, oval length, sideways stretch, lip height | The search changes these |
| **People** (what we cannot choose) | Height 160 to 200 cm, distance 0 to 12 cm, aim up/down and sideways, speed 1.0 to 2.5 m/s | Every design faces the same random mix; the average counts |
| **Fixed** | Water, gravity, 6 mm stream | Kept the same so the comparison is fair |

A design must also be usable: opening at least 28 cm wide where the stream enters, at most 36 cm deep inside,
bottom at least 10 cm above the floor. Without these rules the search picks a narrow tube.

## Prediction (agent, written before running)
- The best oval is longer than today's (72 cm), with point 2 low and near the back.
- Over heights 160 to 200 cm it at least halves today's oval's score, mostly by cutting misses.
- In the water simulation it also makes less splash than today's oval, on streams the search never saw.

**Added after the owner's idea to use only part of the oval, before its search ran:** a second family, "oval arc": the
lower curve of an oval, an open leaning wall above, and a back that can come to a rounded point. A first try with
guessed settings already beat the whole oval in the fast model. Prediction: the best arc beats the best whole oval,
because an open top lets tall people in, and it uses a pointed back.

**Added before the second arc search:** in the water simulation the first arc wins at the landing spot but throws run-off
up at the bottom. Its floor is 10 cm up, today's oval's is 24 cm. Second search: same arc, floor at least 24 cm up.
Prediction: a slightly worse quick score than the first arc, but less than half its bottom splash in the water simulation.

## Prediction (the owner's)
- [ ]

## Setup
1. `fast.py`: geometry only. Follows each stream to the wall and turns the impact angle into splash with the published
   rule (5% of the head-on splash at 30°). Takes a fraction of a second, so the search can try thousands of designs.
2. `search.py`: finds the best designs with that model, from three different starting points.
3. `finals.py`: the E3 water simulation judges the finalists against the known shapes, on new streams.

## Result
**Correction, 2026-12-25:** these tests used a guessed wall friction and streams of 28 to 70 mL/s, more than real people
make. Do not rely on the bottom splash or the total ranking below; see [E6](../E6-calm-bottom/README.md) for the rematch.

**Water simulation, eight streams, the same for every design** (0.8 s, 1.2 mm grain, % of the water, `finals-*.csv`):

| Design | Splash at the landing spot | Splash at the bottom | Missed the urinal | Got out after landing |
| :-- | --: | --: | --: | --: |
| Best arc (floor 10 cm) | 3.9 | 13.7 | 0.0 | 0.001 |
| Today's oval | 2.6 | 3.2 | 12.4 | 0.042 |
| Ordinary | 12.6 | 6.7 | 0.0 | 0.153 |
| Best whole oval | 4.2 | 15.4 | 0.0 | 0.003 |
| Realistic | 11.5 | 9.6 | 0.0 | 0.439 |
| Arc, floor 24 cm or higher | 4.1 | 14.6 | 0.0 | 0.961 |

- Splash plus misses is a statistical tie: every design's 95% range against the ordinary shape includes zero.
- Today's oval makes the least splash, but lost one whole stream of eight (193 cm person), as the quick model predicted.
- Both searched designs throw run-off up at the bottom. In the arc's stream 0, 90% of it stayed below 34 cm, under the
  62 cm lip.

**Quick model, 1,024 new streams** (score = splash + misses, 100 = head-on): best arc 1.6, best whole oval 4.6, today's
oval 22.9, ordinary 32.9. The lab's spiral scores 3.1 but is too narrow for the usability rule. The search pushed the
arc's pointed back to its limit (2.5). The quick model cannot see bottom splash, so its ranking did not hold.

**Predictions checked:** the best oval is longer with point 2 low (right), and more than halves today's score (right, quick
model only). It makes less splash than today's oval in the water simulation (**wrong**: 19.6% against 5.8%).
The best arc beats the best whole oval and uses a pointed back (right in the quick model, too close to call in water).


**The higher floor failed.** Predicted: less than half the first arc's bottom splash. Measured: 14.6% against 13.7%, and in
stream 0 (the fastest, 2.47 m/s) 7% of the water ran up the front and over the lip. So the low floor is not the main cause.
The worst bottom splash came with the fastest streams (0, 5 and 7). A likely reason, not tested: a gentle landing takes
little speed out of the water, so it arrives at the bottom fast.

**Pick for now: the first arc.** Best quick score of the usable shapes, no misses, and the least water out. It is now the
lab's default "Oval arc" (points at 0.5/99 cm and 20/17 cm, length 97, stretch 1.6, lean -1, point 2.5, lip 62).
Before this change the default arc was a guess that scored 20.8.

**Next:** slow or guide the run-off at the bottom (wider drain, a longer sloped run, a rounder keel) and judge designs with
the water simulation's bottom splash, not only the landing angle.

## What it does not prove
- Eight streams, one run each. The total scores are a statistical tie; only the landing splash gap is clear.
- The lab cannot form drops under about 1 mm, so 0% out does not mean no mist.
- Bottom splash depends on wall friction and a simple 2.2 cm drain, both rough in this lab. It is probably too high.
- The quick model assumes splash depends only on angle. Its rule comes from published flat-plate tests.
- "Ordinary" and "realistic" are my own models, not real products.

## What I learned (owner)
- [ ]

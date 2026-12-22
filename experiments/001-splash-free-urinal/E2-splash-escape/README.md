# E2 · How much splash gets out?

**Idea:** [001 Splash-free urinal](../../../ideas/001-splash-free-urinal.md)

**Status:** done (computer estimate only) · **Date:** 2026-12-23 · **See it:** open `viewer.html` in a browser (needs internet)

## Question
Which urinal shape lets the least splash out for a 180 cm man, and how does that change
with his height, his distance and the two points of the oval?

## Prediction (the owner's)
Make an oval. Put one point where the stream comes out and the other where the reflections
gather. That shape should block splash most efficiently. It does not need to be 100%.

## Setup

- **Person:** a plain mannequin, 180 cm. Only the stream's starting point matters: 88.8 cm
  above the floor and 5 cm in front of the opening. The height is scaled from the published study.
- **Streams:** 108 per shape: nine speeds (0.8 to 2.4 m/s), three tilts, four directions. Gravity bends them.
- **Splash made:** depends on the impact angle, dropping to 5% at 30° as in the published model.
- **Drops:** thrown off with random speed and direction, then followed until they land or leave.
- **Score:** 0 means nothing gets out. 100 means every stream hits head-on and all of its splash gets out.
- **Oval:** the best of 139 sizes and second points, at least 28 cm wide at its widest.

Run it: `uv run python check.py`, `run.py`, `raised.py`, then `viewer.py`, from this folder.

## Result

| Shape | Splash that gets out | Average impact angle | Heights that can use it (160 to 200 cm) |
| :-- | --: | --: | :-- |
| **Oval** | **0.04** | 24° | 160 to 185; from 190 cm streams start to miss |
| **Oval, raised 6 cm** | **0.15** | 30° | All |
| Spiral (published idea) | 0.26 | 26° | All |
| Oval, open top | 0.37 | 52° | All |
| Ordinary urinal | 2.00 | 52° | All |
| Flat wall | 14.14 | 52° | All |
| Horn (published idea) | 0.00 | 26° | Few: 37% of streams miss at 180 cm |

**The two points.** The best oval is 72 cm long and 35 cm wide, about 2 to 1. Its second point is
12 cm inside the opening and 28 cm above the floor, about 61 cm below the first. Raising the second
point made results worse: the best score was 0.05 with it at 28 cm, 0.25 at 48 cm and 1.31 at 72 cm.

**Do reflections gather at the second point?** Share of paths passing within 3 cm of it:

| Case | Share |
| :-- | --: |
| Straight lines and a perfect mirror (light) | 100% |
| Water that bounced perfectly, with gravity | 13% |
| Water as modelled | 6% |

So the oval works, but not for the expected reason. It wins because a long, narrow oval makes the
stream meet the wall at a shallow angle, so little splash is made at all.

**Distance.** At 20 cm from the opening, about 19% of streams miss the oval and the ordinary urinal,
and 4% miss the spiral. Standing close matters as much as shape.

## Can we trust it?

- The geometry passes four checks with known answers (`check.py`).
- The first version let **no** splash out of an ordinary urinal. Real tests show it does, so the drop
  speeds were raised. The new range is a judgement, not a measurement.
- The spiral cut splash by 70 to 100% against the ordinary shape, depending on speed. The real study
  measured 85% at low flow and 95% at high flow, but 24% in its mildest condition, which this model does not show.
- The oval and spiral both beat the ordinary urinal by a wide margin in five of six sets of assumptions. In the sixth (slow drops) all three were near zero. The spiral edged ahead of the oval in one set (wild scatter).

## What it does not prove
The exact numbers. The gap between the oval and the spiral is small, so treat them as a tie until a real
test. The model ignores air drag, water already on the wall, the stream breaking into drops, and drips.
The "ordinary urinal" is a simple box shape, not a real product.

## Next
[E3](../E3-water-simulation/README.md): a live lab with real fluid physics. The owner does not want printed tests.

## What I learned (owner)
- [ ] 

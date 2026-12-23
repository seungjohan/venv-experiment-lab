# E3 · The live splash lab

**Idea:** [001 Splash-free urinal](../../../ideas/001-splash-free-urinal.md)

**Status:** ready to use · **Date:** 2026-12-23

## Start it
From this folder: `uv run python lab.py`. It opens in your browser. The first start takes about 20 seconds. Press Ctrl+C to stop.

## Question
Which shape keeps the splash in, for any person, stream, liquid and gravity you choose?

## Prediction (the owner's)
- [ ] 

## What it does
- **Real fluid physics.** Water is thousands of small particles with pressure, gravity, viscosity,
  surface tension and wetting. No rule about splash is written in, unlike [E2](../E2-splash-escape/README.md).
- **Everything is a slider.** Person, stream, liquid, gravity, every urinal dimension, and the oval's two points.
- **Test a range.** Pick a setting, a start and an end. The lab runs each step, saves it and draws a chart.
- **Saved tests** go to `runs.csv`. Click one on the page to load its settings.

## Can we trust it?
| Check | Result |
| :-- | :-- |
| `check_stream.py`: a free stream | Whole and within about 1 mm of the true path for 15 cm |
| `check_jet.py`: push on a plate | Within about 6% of theory |
| `check_jet.py`: splash at 90°, 30° and 15° | 6.1%, 4.2% and 0.7%, so shallow angles splash less, as in real tests |
| `check_drop.py`: a wobbling drop | Surface tension reads 17 to 40% high |

## What it does not prove
- Drops smaller than the water grain (1.2 mm) cannot form, so **fine mist is missing** and the splash
  numbers are too low. Compare shapes with each other; do not read the percentages as real-world values.
- At 30° published tests show about 5% of the head-on splash. This shows about two thirds at 1.2 mm grain and
  about a quarter at 0.9 mm, so it is too harsh near 30°. Use the finest grain for close calls.
- "Gets out" is thrown drops plus run-off. The split is a rule: water within 6 mm of the wall or lip as it leaves counts as run-off.
- Water here is thicker than real water, which the method needs to stay stable.
- Escaped splash falls to the floor. It does not land on the person.

## Result
First comparison: 180 cm person, 5 cm away, 0.7 s of water, one run each (`compare.py`).
Share of the water that got out:

| Shape | 1.6 m/s, aimed 15° down | 2.2 m/s, aimed level | Impact angles |
| :-- | --: | --: | :-- |
| **Oval** | 0.00% | **0.02%** | 9° and 18° |
| Horn | 0.00% | 0.03% | 12° and 16° |
| Ordinary | 0.01% | 0.17% | 16° and 29° |
| Flat wall | 1.02% | 0.65% | 16° and 30° |
| Spiral | 0.20% | 1.37% | 17° and 29° |

The oval and horn let out the least, and the oval met the stream at the shallowest or near-shallowest angle.
### Why does the spiral do badly?
First guess: the water grain is too coarse, which makes too much splash near 30°. **That guess was wrong.**
Level stream at 2.2 m/s, 0.5 s of water, one run each:

| Shape | 1.2 mm grain | 0.9 mm grain |
| :-- | --: | --: |
| Oval | 0.01% | 0.03% |
| Ordinary | 0.02% | 0.08% |
| Spiral | 0.44% | 0.49% |

Tracing the water that left the spiral showed the cause: it runs along the curved side wall and shoots out at the edge.

| Stream | Got out | Of that, within 5 mm of the side wall |
| :-- | --: | --: |
| Aimed straight | 0.26% (only 23 particles) | 52% |
| Aimed 15° to the side | 1.25% (145 particles) | 91% |

This is run-off, not splash. It applies to this lab's simplified spiral, which is only about 13 cm wide at the
opening, not to the published design. Wall drag here is also a rough estimate, so real run-off may be slower.

### Does an inward-curling rim stop the run-off?
**Prediction (agent):** yes, mostly for the spiral. Stream at 2.2 m/s, aimed 15° to the side, 0.5 s of water, one run each:

| Shape | Rim curl | Got out | Thrown drops | Run-off |
| :-- | --: | --: | --: | --: |
| Spiral | none | 1.79% | 0.18% | 1.61% |
| Spiral | 1.5 cm | 1.68% | 0.04% | 1.63% |
| Oval | none | 0.07% | 0.01% | 0.07% |
| Oval | 3 cm | 0.03% | 0.00% | 0.03% |
| Ordinary | none | 0.07% | 0.01% | 0.06% |
| Ordinary | 3 cm | 0.03% | 0.02% | 0.02% |

**The prediction failed for the spiral:** its run-off did not change. For the oval and ordinary shapes the amount
halved, but that is only about a dozen particles against about half a dozen, so it could be chance.

### Does the oval really beat an ordinary urinal?
Both faced the same eight random streams (1.3 to 2.5 m/s, varied aim, 3 to 10 cm away, 0.5 s of water). See `repeat.py`.

| Average of eight | Oval | Ordinary | Difference (95% range) |
| :-- | --: | --: | :-- |
| Impact angle | 10.8° | 20.8° | 9.9° lower (6.2° to 15.8°) |
| Water that got out | 0.000% | 0.014% | 0.014 points lower (0 to 0.043) |

**Not shown for escaped water:** seven of the eight streams were a 0% tie. **Clear for the angle:** the oval was lower
all eight times. The lab cannot make fine mist, so 0% here does not mean no splash in real life.

## What I learned (owner)
- [ ] 

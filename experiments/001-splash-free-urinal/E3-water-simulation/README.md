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
- At 30° published tests show about 5% of the head-on splash. This shows about two thirds, so it is too harsh on 30° shapes.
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
The spiral did badly, which disagrees with E2 and with published tests. This solver is too harsh near 30°,
the angle the spiral is built for, so do not trust its spiral result yet.

## What I learned (owner)
- [ ] 

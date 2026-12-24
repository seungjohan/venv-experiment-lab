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

### How much splash does each shape make, inside and out?
Splash made = water that touched a wall, then flew more than 1 cm off it. On a flat plate this matches
`check_jet.py` at 90°, 60°, 30° and 15° (within 0.02 points). Same eight streams as above, 0.9 mm grain.

**Prediction (agent, written before the runs):** the oval makes less than half the splash of the ordinary urinal.

| Average of eight | Oval | Ordinary | Difference (95% range) |
| :-- | --: | --: | :-- |
| Splash made | 1.7% | 10.8% | 9.1 points lower (6.4 to 12.0) |
| Splash made, leaving steeper than 20° | 0.6% | 4.1% | 3.5 points lower (2.5 to 4.5) |
| Splash made, without the first third of the water | 0.8% | 4.8% | 4.0 points lower (2.3 to 5.6) |
| Water that got out | 0.001% | 0.036% | 0.035 points lower (0.002 to 0.092) |

**The prediction held:** the oval made about a sixth of the splash, and less in all eight streams. In stream 1 it made
about half (6.5% against 12.6%), so aiming low is its weak spot.

**Why the ordinary shape makes so much.** Three streams were traced again at 1.2 mm grain. Streams 0 and 6 splashed
within 10 cm of the impact height (8.6% and 7.8%; oval 3.2% and 2.5%) and again lower down, where water runs into the
bottom (5.2% and 4.3%; oval 0.1% both). So part of the oval's lead comes from its smoother run down to the drain, not only
from the impact angle. Stream 1 hits so low that the two cannot be told apart in the ordinary shape.

**Limits:** the ordinary shape is a simple box, not a real product; the solver still makes too much splash near 30°;
fine mist is missing; one person height; eight streams.

## See splash in 3D
- **3D graph** (link at the top left of the lab, or `/graph.html`): pick any two settings and it draws splash as a
  surface, or see every landing spot on the wall as a bar whose height is its splash. It uses E5's quick model, which
  knows only the impact angle, not the water. Built-in shapes only.
- **Splash map** (tick "Show where splash starts" under View): colors the ceramic where splash leaves it, from the
  water simulation itself. Works for imported models too.

**Counter changed on 2026-12-24:** water only counts as splash if there is air between it and the wall, to rule out
pooled water. It barely changed the splash at the bottom (box 18.2% to 17.9%, realistic 43.7% to 39.6%, stream 0, 1.5 s),
so that splash was not a counting mistake: fast water running down the wall is thrown up again at the bottom, by a
median of 2 cm in the box and 7 cm in the realistic model. Real run-off is a thinner film that friction slows more than
this lab can show, so the bottom splash is probably too high. Treat it separately from splash at the landing spot. On a flat plate the new counter gives 6.7, 6.7, 4.4 and 0.7% at 90, 60, 30 and 15°, close to the
old 6.9, 6.6, 4.5 and 0.6%. The splash numbers below were measured with the old counter.

## Test your own 3D model
Model it in Blender (or download one), then `uv run python add_model.py my-model.blend --name "My model"` and refresh the
page. It takes .blend, .glb, .obj and .stl. The model must be sealed, real size, and face the front view. Every slider,
range test and script then works on it, plus stretch and lean sliders.

**Check (`check_model.py`):** the oval was saved as a plain 3D file and loaded back. Its walls were within 0.3 mm of the
formula. Splash made was 3.31% against 3.25% (stream 0) and 8.17% against 8.05% (stream 1), 1.2 mm grain.
Details smaller than about 5 mm are lost.

### Does the oval still win against a realistic urinal?
`models/realistic-urinal.blend`: rounded back, sloped bottom, projecting lip. Same eight streams, 0.9 mm grain.

**Prediction (agent, written before the runs):** the oval still makes less splash, but its lead shrinks to less than half
of what it was against the box shape, because the rounded bottom removes the second splash.

| Average of eight, 0.5 s | Oval | Box ("Ordinary") | Realistic |
| :-- | --: | --: | --: |
| Splash made | 1.7% | 10.8% | 13.1% |
| Water that got out | 0.001% | 0.036% | 0.334% |
| Impact angle | 10.1° | 18.3° | 20.2° |

Oval against realistic: 11.4 points less splash (95% range 7.6 to 15.4), lower in all eight streams.
**Half the prediction failed:** the oval won, but its lead grew. The rounded bottom did not remove the second splash.

**Was 0.5 s too short?** Yes, for the other two shapes. Two streams were run again for 1.5 s (`long.py`, 1.2 mm grain):

| Splash made in 1.5 s | Oval | Box | Realistic |
| :-- | --: | --: | --: |
| Stream 0: near the impact / lower down | 3.4% / 0.2% | 9.2% / 18.2% | 7.7% / 43.7% |
| Stream 6: near the impact / lower down | 2.5% / 0.1% | 8.8% / 15.8% | 4.3% / 27.9% |

The oval's water reached the drain within 0.35 s in both, and its splash stayed level afterwards. In the other shapes
it kept rising until about 0.5 s. So the short test understated their splash, not the oval's.

**Do not quote the "lower down" numbers.** I first blamed pooled water being miscounted. A check on 2026-12-24 showed that
was wrong: the water really is thrown up at the bottom in the simulation, but probably more than in real life (see the
counter note above). The drain is also only a simple 2.2 cm sink. The "near the impact" numbers do not depend on
that. The realistic urinal is my own design, not a copy of a product.

## What I learned (owner)
- [ ] 

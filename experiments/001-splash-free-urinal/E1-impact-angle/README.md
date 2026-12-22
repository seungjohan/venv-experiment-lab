# E1 · Impact angle along three walls

**Idea:** [001 Splash-free urinal](../../../ideas/001-splash-free-urinal.md)

**Status:** done, as part of [E2](../E2-splash-escape/README.md) · **Date:** 2026-12-23

## Question
Where does the stream hit at or below 30° on a flat wall, a long ellipse and a logarithmic spiral?

## Prediction (write it before running)
From the straight-stream formula: an ellipse only reaches 30° if it is at least twice
as long as it is wide, and its long-axis ends are the worst spots (90°).
Owner's prediction: see [E2](../E2-splash-escape/README.md).

## Setup
Geometry only, no fluid simulation. The stream is a curve bent by gravity.
Changes: ellipse proportions, stream speed and aim. Tool: Python.
Method to copy from the [published study](../../../docs/guide/expert-labs.md): split each wall into small
pieces, send a curved stream that starts horizontal to each one, and record the angle.
Fixed values: a 180 cm person, 5 cm from the opening.

## Result

Share of the surface a level stream can reach that it would hit at about 30° or less:

| Shape | Share |
| :-- | --: |
| Spiral | 90% |
| Horn | 89% |
| Oval | 79% |
| Ordinary urinal | 48% |
| Flat wall | 20% |

The prediction held: the best oval is just over twice as long as it is wide. Its poor spots are the two ends.

## What it does not prove
Angle alone does not measure splash. The best shapes still need a fluid simulation
and a test with real water.

## What I learned (owner)
- [ ] 

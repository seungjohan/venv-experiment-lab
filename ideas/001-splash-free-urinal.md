# 001 · Splash-free urinal

> The lab's first case. The owner also calls it the Poseidon's kiss experiment.

**Stage:** testing · **Started:** 2026-12-23 (the idea dates from the owner's high school years)

## The idea, in the owner's words
> the definitions of oval is the sum of 2 lines from 2 dots. And the set of the sum, the same sum from the fixed 2 dots. So 1 dot can be the guy's penis and the other dot can be the spot where the pee splashed and reflect.

> So what I want to do is to cover the reflections as much as I can, efficiently. It doesn't need to be 100%, but like by the efficiency, like I want to figure out which design is the most efficient way to block the splash.

## The everyday problem it fixes
"how to not getting splash of pee."

## The math behind it
The focus property of the ellipse. A liquid jet does not reflect cleanly the way light
does, so the useful question becomes the impact angle along the wall.
Details: [starting research](../docs/research/2026-12-23-starting-research.md).

## What already exists
A 2025 paper found a critical angle of about 30° and designs that cut splashback to
1.4% of a common commercial urinal at best; one shape managed only 24% less splash
in the mildest condition. How they did it: [expert labs](../docs/guide/expert-labs.md). Paper: https://doi.org/10.1093/pnasnexus/pgaf087

## Experiments

| # | Question | Result |
| :-- | :-- | :-- |
| [E1](../experiments/001-splash-free-urinal/E1-impact-angle/README.md) | Where does each wall shape stay at or below 30°? | Spiral 90% of its surface, oval 79%, ordinary 48% |
| [E2](../experiments/001-splash-free-urinal/E2-splash-escape/README.md) | Which shape lets the least splash out? | Oval and spiral, close to a tie; both far better than ordinary |
| [E5](../experiments/001-splash-free-urinal/E5-best-design/README.md) | Which shape makes the least splash for everyone? | Oval arc keeps the most water in; no clear winner on total splash |

## Open questions
- How can the run-off at the bottom of the oval arc be calmed? (E5)
- Does a real water test agree with E2?
- Can one oval suit every height? E2 suggests yes, if it is mounted 6 cm higher.

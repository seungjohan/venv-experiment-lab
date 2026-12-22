# How expert labs do it

Four examples, and what we copy from each. Researched 2026-12-23.

## 1. The urinal team (University of Waterloo)

The closest example to invention 001. Everything here is from their open paper [1].

### Their setup

| Part | What they used |
| :-- | :-- |
| Stream | 3D printed nozzle shaped like a real urethra, with a pump, flow meter, volume counter and valves |
| Angle test | A 10 cm glass disk that tilts, inside a bucket |
| Catching splash | Paper towel, weighed before and after |
| Seeing splash | Dyed water on a large sheet of paper, photographed |
| Test urinals | Foam cut by a computer-controlled mill, coated in resin, sanded, painted and waxed |
| Comparison | A normal commercial urinal and a copy of Duchamp's "La Fontaine" |

### Their process

1. **Theory.** Predict how splash changes with impact angle.
2. **Simple test.** Tilt a flat plate from 20° to 90° and check the prediction. Splash nearly vanished at about 30°.
3. **Math.** Solve for the curves a stream always meets at 30°.
4. **Virtual test.** Split each 3D urinal into small triangles, send a curved stream to each one, and map the angle.
5. **Build** the best shapes and the comparison shapes.
6. **Look** at the splash pattern with dyed water.
7. **Measure** the splash by weight: 1 L each time, five conditions, three repeats, error bars shown.

### How they kept it fair

- Same nozzle and same amount of water for every urinal.
- Three flow rates (0.4, 0.7 and 1.9 L/min) and three user heights.
- Humidity kept above 60%, so drops did not dry before weighing.

### What to notice

- They proved the idea on a **flat plate** before designing any urinal.
- The improvement depends on the condition. Their open "Nautilus" shape cut splash by 95% at high flow, but only 24% at medium flow and height, where splash was already low.
- Deep side walls also catch drops, so **angle is not the whole story**.
- They chose the Nautilus over the shape that splashed least, because it suits more heights and is easier to clean.

## 2. The Splash Lab (Utah State University)

- For a urine sample cup problem, they built a realistic model that copied the pressure and flow of a human bladder [2].
- They expected one effect to matter more than it did, and said so [2].
- The findings were applied to a real patented product [2].

## 3. James Dyson

- Built and tested about one cyclone a day [3].
- "Because I only made one change at a time, I knew exactly what it was that had made it better or exactly what it was that made it worse." [3]

## 4. X, the moonshot factory

- Work on the hardest part first. If you must teach a monkey to recite Shakespeare on a pedestal, do not start with the pedestal [4].
- One team made fuel from seawater, could not show it would be cheap enough, and ended its own project [4].

## What we copy

| Expert habit | Our rule |
| :-- | :-- |
| Hardest part first (X) | Name the question that could kill the idea, and test it first |
| Simple test before the real shape (Waterloo) | Flat plate before urinal |
| Virtual test before building (Waterloo) | Python and build123d before printing |
| One change at a time (Dyson) | One variable per run |
| Fair comparison (Waterloo) | Always include an ordinary design |
| Several conditions, three repeats (Waterloo) | Never trust one run |
| Admit surprises (Splash Lab) | Write the prediction first, then what was wrong |

## The home version

Our own suggestion, not from the sources.

| Expert equipment | At home |
| :-- | :-- |
| Pump, flow meter, valves | A water container at a fixed height, a nozzle, a measuring cup and a timer |
| Tilting glass disk | A tile or piece of glass on a stand, with a phone angle app |
| Lab balance | A kitchen scale that reads 0.1 g |
| High-speed camera | Phone slow motion |
| Milled foam urinal | A small 3D print of the important part |
| Humidity control | Weigh the paper towel straight away, the same way every time |

Use water, with food colouring to see the drops.

## Sources

1. Splash-free urinals, PNAS Nexus 2025: [full text](https://academic.oup.com/pnasnexus/article/4/4/pgaf087/8098745)
2. American Physical Society, 2018: [press release](https://higherlogicdownload.s3.amazonaws.com/APS/22d184d0-d6d2-4493-97da-847d341d3d82/UploadedImages/Documents/DFD-2-E05-6-Willie-Urine-AM-6-mn.pdf)
3. James Dyson, The Tim Ferriss Show, 2021: [transcript](https://tim.blog/2021/09/03/james-dyson-transcript/)
4. Astro Teller, X: [Tackle the Monkey First](https://x.company/blog/posts/tackle-the-monkey-first/)

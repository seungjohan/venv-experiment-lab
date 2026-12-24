"""Fair test: every shape faces the same random streams. Reports an average and its margin of error.

uv run python repeat.py run 0 8      simulate streams 0 to 7 for the oval and ordinary shapes
uv run python repeat.py run 0 8 0.9  the same with 0.9 mm water
uv run python repeat.py run 0 8 0.9 m_realistic   any other shapes, imported models included
uv run python repeat.py report 0.9 oval m_realistic   compare two shapes
uv run python repeat.py report [0.9]  read the results back from runs.csv
"""

import sys

import numpy as np

rest = sys.argv[4 if sys.argv[1] == "run" else 2 :]
GRAIN = float(next(iter(rest), 0)) or None
SHAPES = tuple(rest[1:]) or ("oval", "ordinary")
TAG = f"repeat{GRAIN:g}" if GRAIN else "repeat"


def stream(i):
    """Stream number i: always the same for the same number."""
    r = np.random.default_rng(1000 + i)
    return dict(speed=round(r.uniform(1.3, 2.5), 2), pitch=round(r.uniform(-25, 5), 1), yaw=round(r.uniform(-15, 15), 1), gap=round(r.uniform(3, 10), 1))


if sys.argv[1] == "run":
    from lab import clean, defaults, save_run, sim

    for i in range(int(sys.argv[2]), int(sys.argv[3])):
        for shape in SHAPES:
            sim.change(clean({**defaults(shape), **stream(i), "duration": 0.5, **({"detail": GRAIN} if GRAIN else {})}), restart=True, playing=True)
            sim.stats = {}
            while not (sim.stats.get("done") or sim.error):
                sim.tick()
            if sim.error:
                raise SystemExit(f"{shape} {i}: {sim.error}")
            r = save_run(f"{TAG} {i}")
            print(i, shape, stream(i), f"out {r['out']:.3f} thrown {r['thrown']:.3f} ran {r['ran']:.3f} missed {r['missed']:.2f} angle {r['angle'] or 0:.0f} made {r['made']:.2f} steep {r['steep']:.2f} steady {r['steady']:.2f} full={sim.stats['full']}", flush=True)
else:
    import csv
    from pathlib import Path

    rows = {(r["shape"], int(r["note"].split()[1])): r for r in csv.DictReader((Path(__file__).parent / "runs.csv").open()) if r["note"].startswith(TAG + " ")}
    ids = sorted(i for s, i in rows if s == SHAPES[0] and (SHAPES[1], i) in rows)
    rng = np.random.default_rng(0)
    pick = rng.integers(0, len(ids), (20000, len(ids)))
    for k in ("made", "steep", "steady", "out", "thrown", "ran", "missed", "angle"):
        a, b = (np.array([float(rows[s, i][k] or "nan") for i in ids]) for s in SHAPES)
        if np.isnan(a).any() or np.isnan(b).any():
            continue  # not measured in these runs
        low, high = np.percentile((a - b)[pick].mean(1), [2.5, 97.5])
        print(f"{k:7s} {SHAPES[0]} {a.mean():.3f}  {SHAPES[1]} {b.mean():.3f}  difference {(a - b).mean():+.3f} (95% range {low:+.3f} to {high:+.3f})  {SHAPES[0]} lower in {(a < b).sum()}, equal in {(a == b).sum()} of {len(ids)}")

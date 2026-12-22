"""Run several shapes with the same person and stream, and save each to runs.csv.

uv run python compare.py --speed 2.2 --aim 0 --grain 0.9 --shapes oval spiral
"""

import argparse

from lab import SHAPES, clean, defaults, save_run, sim

a = argparse.ArgumentParser()
a.add_argument("--speed", type=float, default=1.6)
a.add_argument("--aim", type=float, default=-15)
a.add_argument("--grain", type=float, default=1.2)
a.add_argument("--side", type=float, default=0, help="aim left or right, degrees")
a.add_argument("--rim", type=float, nargs="+", default=[0], help="rim curl in cm; several values allowed")
a.add_argument("--time", type=float, default=0.7)
a.add_argument("--shapes", nargs="+", default=list(SHAPES), choices=list(SHAPES))
a = a.parse_args()
for shape, rim in ((s, r) for s in a.shapes for r in a.rim):
    p = clean({**defaults(shape), "speed": a.speed, "pitch": a.aim, "yaw": a.side, "duration": a.time, "detail": a.grain, "rim": rim})
    sim.change(p, restart=True, playing=True)
    sim.stats = {}
    while not (sim.stats.get("done") or sim.error):
        sim.tick()
    if sim.error:
        raise SystemExit(f"{shape}: {sim.error}")
    r = save_run(f"{a.speed:g} m/s, aim {a.aim:g}/{a.side:g}, rim {rim:g}, grain {a.grain:g}")
    print(f"{shape:9s} rim {rim} out {r['out']:.3f}% (thrown {r['thrown']:.3f}, ran {r['ran']:.3f}) missed {r['missed']:.2f}%  angle {r['angle'] or 0:.0f}  landed {r['landed_ml']:.1f} mL", flush=True)

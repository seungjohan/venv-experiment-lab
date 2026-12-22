"""Run the five shapes with the same person and stream, and save each to runs.csv.

uv run python compare.py [speed] [aim in degrees]
"""

import sys

from lab import clean, defaults, save_run, sim

speed, aim = (float(a) for a in (sys.argv[1:] + ["1.6", "-15"][len(sys.argv) - 1 :])[:2])
for shape in ("flat", "ordinary", "horn", "spiral", "oval"):
    sim.change(clean({**defaults(shape), "speed": speed, "pitch": aim, "duration": 0.7}), restart=True, playing=True)
    sim.stats = {}
    while not (sim.stats.get("done") or sim.error):
        sim.tick()
    r = save_run(f"start values, {speed:g} m/s, aim {aim:g}")
    print(f"{shape:9s} out {r['out']:.2f}%  missed {r['missed']:.2f}%  angle {r['angle'] or 0:.0f}  landed {r['landed_ml']:.1f} mL {sim.error}", flush=True)

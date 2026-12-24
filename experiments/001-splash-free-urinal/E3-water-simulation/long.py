"""Splash over time, in tests long enough for the water to reach the drain.

uv run python long.py 0 oval ordinary m_realistic      (stream number from repeat.py, then shapes)
"""

import sys

import numpy as np

from lab import CAP, clean, defaults, sim

T, GRAIN, STEP = 1.5, 1.2, 0.25
i = int(sys.argv[1])
r = np.random.default_rng(1000 + i)
st = dict(speed=round(r.uniform(1.3, 2.5), 2), pitch=round(r.uniform(-25, 5), 1), yaw=round(r.uniform(-15, 15), 1), gap=round(r.uniform(3, 10), 1))
for shape in sys.argv[2:]:
    sim.change(clean({**defaults(shape), **st, "duration": T, "detail": GRAIN}), restart=True, playing=True)
    sim.p, sim.stats = None, {}
    seen, touched = np.zeros(CAP, bool), np.zeros(CAP, bool)
    flew, landed, first, drained = [], [], [], None
    while not (sim.stats.get("done") or sim.error):
        sim.tick()
        w = sim.water
        x, s, f = w.x.to_numpy()[: w.n], w.s.to_numpy()[: w.n], w.fly.to_numpy()[: w.n] > 0
        new = f & ~seen[: w.n]
        flew += [(sim.t, z) for z in x[new, 2]]
        seen[: w.n] |= f
        new = np.isin(s, (2, 3, 4, 7)) & ~touched[: w.n]
        landed += [sim.t] * int(new.sum())
        first += list(x[new, 2])
        touched[: w.n] |= new
        if drained is None and (s == 4).any():
            drained = sim.t
    flew, landed, hit = np.array(flew).reshape(-1, 2), np.array(landed), np.median(first)
    low = flew[:, 1] < hit - 0.1
    print(f"stream {i} {shape:12s} made {sim.stats['made']:.2f}% (near impact {100 * (~low).sum() / len(landed):.2f}, lower down {100 * low.sum() / len(landed):.2f})  out {sim.stats['out']:.3f}%  first water drained at {drained or np.nan:.2f} s  full={sim.stats['full']} {sim.error}")
    print("   splash as % of water landing, per quarter second:", "  ".join(
        f"{a:.2f}s {100 * ((flew[:, 0] >= a) & (flew[:, 0] < a + STEP)).sum() / max(((landed >= a) & (landed < a + STEP)).sum(), 1):.1f}" for a in np.arange(0, T, STEP)), flush=True)

"""Does the lab read the thickness of a water film correctly, and slow it as theory says?

A flat film of known thickness slides over a flat floor, without gravity. Theory (laminar film): speed falls as
exp(-3 nu t / h^2). Run: uv run python check_film.py"""

import numpy as np
import taichi as ti

from sph import Water


class Floor:
    lip = -1.0

    def free(self, p):
        return p[:, 2] - 0.1


ti.init(arch=ti.gpu, log_level=ti.ERROR, offline_cache=True)
d0, T = 0.0012, 0.02
w = Water(d0=d0, cap=60000)
w.set_shape(Floor(), lip=-1.0)
w.g[None] = 0.0
for h in (0.0003, 0.0005, 0.0008, 0.0012, 0.0024, 0.0036):
    layers = max(1, round(h / d0))
    s = np.sqrt(d0**3 * layers / h)  # spacing that gives this thickness
    a = np.arange(-0.03, 0.03, s)
    x = np.concatenate([np.stack([g.ravel() for g in np.meshgrid(a, a + 0.2, [0.1 + d0 * (0.3 + k)])], 1) for k in range(layers)])
    w.reset()
    w.add(x, np.tile([1.0, 0, 0], (len(x), 1)))
    mid = (np.abs(x[:, 0]) < 0.015) & (np.abs(x[:, 1] - 0.2) < 0.015)
    w.step()
    read = w.film.to_numpy()[: w.n][mid].mean()
    n = int(T / w.dt)
    for _ in range(n):
        w.step()
    v = w.v.to_numpy()[: w.n][mid, 0].mean()
    print(f"film {h * 1000:.1f} mm: lab reads {read * 1000:.2f} mm | speed left after {T * 1000:.0f} ms: lab {v:.3f}, theory {np.exp(-3e-6 * n * w.dt / h**2):.3f}", flush=True)

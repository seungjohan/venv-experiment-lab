"""A free stream must stay in one piece at first, land where gravity says, and only later break up."""
import sys
import numpy as np, taichi as ti
from sph import Jet, Water, G

ti.init(arch=ti.gpu, log_level=ti.ERROR)
for name, kw, ripple, jitter in [eval(a) for a in sys.argv[1:]] or [("lab start values", dict(d0=0.0012), 0.02, 0.0)]:
    w = Water(cap=30000, **kw)
    w.sdf.fill(0.03); w.lip[None] = -1
    j = Jet(w, (0, -0.4, 1.0), 1.6, ripple=ripple); j.jitter = jitter
    for i in range(int(0.22 / w.dt)):
        j.step(w.dt); w.step()
    x = w.x.to_numpy()[: w.n][w.s.to_numpy()[: w.n] == 1]
    d = x[:, 1] + 0.4
    off = np.hypot(x[:, 0], x[:, 2] - (1.0 - G * (d / 1.6) ** 2 / 2))
    row = []
    for a in (0.03, 0.08, 0.15, 0.25):
        m = np.abs(d - a) < 0.02
        # Gaps: empty 2 mm slices along the stream. Stray: water more than 1.5 radii off the path.
        slices = np.histogram(d[m], bins=20, range=(a - 0.02, a + 0.02))[0]
        row.append(f"{100 * a:.0f}cm: gaps {5 * (slices == 0).sum():3d}% stray {100 * (off[m] > 0.0045).mean():3.0f}% centre {1000 * (x[m, 2] - (1.0 - G * (d[m] / 1.6) ** 2 / 2)).mean():+.1f}mm")
    print(f"{name:26s} n={w.n}", " | ".join(row), flush=True)

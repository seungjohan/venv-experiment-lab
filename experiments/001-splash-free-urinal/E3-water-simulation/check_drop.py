"""Known answer: a squashed free drop wobbles at Rayleigh's frequency for its surface tension."""
import sys
import numpy as np, taichi as ti
from sph import Water, RHO

ti.init(arch=ti.gpu, log_level=ti.ERROR)
for kw, sigma in [(dict(), 0.06), (dict(), 0.12), (dict(d0=0.0016), 0.06)][: int((sys.argv + [3])[1])]:
    w = Water(cap=12000, tension=sigma, **kw)
    w.g[None] = 0
    k = np.arange(-14, 15) * w.d0
    x = np.stack(np.meshgrid(k, k, k), -1).reshape(-1, 3)
    x = x[np.linalg.norm(x * [1 / 1.2, 1.095, 1.095], axis=1) < 0.010] + [0, -0.3, 0.5]
    w.add(x, 0 * x)
    out = []
    for i in range(int(0.26 / w.dt)):
        w.step()
        if i % 60 == 0:
            p = w.x.to_numpy()[: w.n]
            s = (p - p.mean(0)).std(0)
            out.append((i * w.dt, s[0] / s[1:].mean() - 1))
    t, r = np.array(out).T
    # Fit a damped wobble: r = exp(-b t) (A cos wt + B sin wt) + C
    best = min(((np.linalg.lstsq(M := np.stack([np.exp(-b * t) * np.cos(o * t), np.exp(-b * t) * np.sin(o * t), 1 + 0 * t], 1), r, rcond=None)[0], b, o, M) for b in np.arange(0, 40, 2) for o in np.arange(8, 70, 0.5)),
               key=lambda q: ((q[3] @ q[0] - r) ** 2).sum())
    _, b, o, M = best
    R = (3 * len(x) * w.d0**3 / 4 / np.pi) ** (1 / 3)
    got = (o * o + b * b) * RHO * R**3 / 8
    print(f"{kw} asked {sigma} N/m, wobble gives {got:.3f} N/m (decay {b}/s, fit error {np.sqrt(((M @ best[0] - r) ** 2).mean()):.3f}), n={len(x)}", np.round(r[:: len(r) // 12], 2), flush=True)

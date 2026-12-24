"""Known answers for a stream, then splash off a flat plate at different angles."""
import os, sys, time
import numpy as np, taichi as ti
from sph import Jet, Water, RHO, G

ti.init(arch=ti.gpu, log_level=ti.ERROR)


class Plate:
    lip = -1.0

    def __init__(self, angle):
        self.n = np.array([0, -np.sin(angle), np.cos(angle)])
        self.p = np.array([0, 0.22, 0.6])

    def free(self, p):
        return (p - self.p) @ self.n


speed = 2.0
for deg in map(float, sys.argv[1:] or ["90"]):
    w = Water(cap=40000, **eval(os.environ.get("W", "{}")))
    a = np.radians(deg)
    w.set_shape(Plate(a)); w.g[None] = 0  # no gravity: the angle is then exact
    j = Jet(w, (0, 0.10, 0.6), speed, ripple=float(os.environ.get("RIPPLE", 0.03)), seed=int(os.environ.get("SEED", 1)))
    t0, force, T = time.time(), [], 0.22
    n = int(T / w.dt)
    for i in range(n):
        j.step(w.dt); w.step()
        if i == int(0.6 * n): w.push.fill(0); m0 = i
    imp = w.push.to_numpy()[2] / (n - 1 - m0)
    x, v, s = w.x.to_numpy()[: w.n], w.v.to_numpy()[: w.n], w.s.to_numpy()[: w.n]
    N = Plate(a).n; h = (x - Plate(a).p) @ N; hit = s >= 2
    # Splash: touched the plate, then left it by more than 10 mm, still moving away.
    up = hit & (h > 0.010) & (v @ N > 0.05)
    # The same, leaving out the first water to arrive: its blunt front always splashes.
    late = np.arange(w.n) > 0.35 * w.n
    steady = 100 * (up & late).sum() / max((hit & late).sum(), 1)
    # How steeply it leaves: skimming water stays low, real splash climbs away from the wall.
    rise = np.degrees(np.arcsin(np.clip((v @ N) / np.maximum(np.linalg.norm(v, axis=1), 1e-9), -1, 1)))
    thrown = [100 * (up & late & (rise > k)).sum() / max((hit & late).sum(), 1) for k in (10, 20, 30)]
    fly = w.fly.to_numpy()[: w.n]
    flagged = 100 * (fly > 0).sum() / max(hit.sum(), 1)  # the lab's own measure; should match splash
    fz = RHO * j.rate * speed * np.sin(a) * N[2]
    print(f"{deg:4.0f} deg: n={w.n} finite={np.isfinite(x).all()} splash={100 * up.sum() / max(hit.sum(), 1):6.2f}% flagged by lab={flagged:.2f}% steady={steady:5.2f}% leaving above 10/20/30 deg={thrown[0]:.2f}/{thrown[1]:.2f}/{thrown[2]:.2f}% thrown speed={np.linalg.norm(v[up], axis=1).mean() if up.any() else 0:.2f} below plate={(h < -0.001).sum()} rho99={np.percentile(w.rho.to_numpy()[: w.n], 99):.0f}" + (f" force up {imp:.4f} N, expected {fz:.4f}" if N[2] > 0.05 else "") + f" | {time.time() - t0:.0f}s {1000 * (time.time() - t0) / n:.2f} ms/step", flush=True)

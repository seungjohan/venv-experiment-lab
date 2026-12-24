"""The E3 water lab on the same jet and plate as jet.c, measured the same way.
Run: uv run python lab_side.py ANGLE GRAIN_MM [SEED]
Prints angle, grain, time in ms, then the columns named in summary.py."""
import subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np, taichi as ti
# The lab's solver exactly as committed for v0.10, so later edits to E3 cannot change this check.
SOLVER = "0bceef5:experiments/001-splash-free-urinal/E3-water-simulation/sph.py"
frozen = Path(tempfile.mkdtemp())
(frozen / "sph.py").write_text(subprocess.check_output(["git", "show", SOLVER], text=True, cwd=Path(__file__).parent))
sys.path.insert(0, str(frozen))
from sph import Jet, Water, RHO

ti.init(arch=ti.gpu, log_level=ti.ERROR)
deg, d0 = float(sys.argv[1]), float(sys.argv[2]) / 1000
P, SPEED, R0 = np.array([0, 0.22, 0.6]), 2.0, 0.003


class Plate:
    lip = -1.0

    def free(self, p):
        return p[..., 2] - P[2]


w = Water(cap=60000, d0=d0)
w.set_shape(Plate()); w.g[None] = 0
a = np.radians(deg)
d = np.array([0, np.cos(a), -np.sin(a)])
j = Jet(w, P - 0.020 * d, SPEED, pitch=-a, ripple=0.03, seed=int(sys.argv[3]) if len(sys.argv) > 3 else 1)
t = 0.0; next_t = 0.024; rows = []; t0 = time.time(); force = 0.0; last = 0; i = 0
while t < 0.060:
    j.step(w.dt); w.step(); t += w.dt; i += 1
    if t >= next_t:
        x, v = w.x.to_numpy()[: w.n] - P, w.v.to_numpy()[: w.n]
        push = w.push.to_numpy()[2] / (i - last) if last else np.nan
        w.push.fill(0); last = i; next_t += 0.001
        R = np.hypot(x[:, 0], x[:, 1]); out = (x[:, 0] * v[:, 0] + x[:, 1] * v[:, 1]) / np.maximum(R, 1e-9)
        k = (R > 0.020) & (R < 0.028) & (out > 0) & np.isfinite(out)
        allw = out[k].sum()
        part = [100 * out[k & (x[:, 2] > h)].sum() / max(allw, 1e-9) for h in (0.002, 0.005, 0.010)]
        rows.append([push / (RHO * np.pi * R0**2 * SPEED**2 * np.sin(a)), push / (RHO * j.rate * SPEED * np.sin(a)),
                     j.rate / (np.pi * R0**2 * SPEED), allw * w.m / RHO / 0.008 / (np.pi * R0**2 * SPEED), *part])
        print(",".join([f"{deg:g}", f"{1000 * d0:g}mm", f"{1000 * t:.1f}"] + [f"{q:.4f}" for q in rows[-1]]), flush=True)
print(f"done n={w.n} finite={np.isfinite(w.x.to_numpy()[: w.n]).all()} {time.time() - t0:.0f}s", file=sys.stderr)

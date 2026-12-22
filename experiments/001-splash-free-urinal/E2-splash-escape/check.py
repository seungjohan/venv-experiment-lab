"""Check the model against answers known in advance. Run: uv run python check.py"""

import numpy as np

from model import CRITICAL, HIT, Horn, Oval, Spiral, fly, normals, splash

rng = np.random.default_rng(0)


def report(name, ok, detail):
    print("PASS " if ok else "FAIL ", name, "-", detail)
    return ok


ok = []
# 1. Oval, straight lines, perfect mirror: everything must reach the second point.
f1, f2 = np.array([0, -0.05, 0.89]), np.array([0, 0.12, 0.62])
oval = Oval(f1, f2, 0.22)
d = np.stack([rng.uniform(-0.4, 0.4, 300), np.ones(300), rng.uniform(-0.8, 0.2, 300)], 1)
d /= np.linalg.norm(d, axis=1, keepdims=True)
start = f1 + d * (0.0501 / d[:, 1])[:, None]
s, p, v, _ = fly(oval, start, d, gravity=0)
n = normals(oval, p)
m = v - 2 * np.einsum("ij,ij->i", v, n)[:, None] * n
miss = np.linalg.norm(np.cross(f2 - p, m), axis=1)[s == HIT]
ok.append(report("oval mirror property", miss.max() < 1e-3, f"worst miss {miss.max()*1000:.3f} mm"))
# 2. Angle formula sin(angle) = b / sqrt(r1 r2).
r1, r2 = np.linalg.norm(p - f1, axis=1), np.linalg.norm(p - f2, axis=1)
got = -np.einsum("ij,ij->i", v, n)[s == HIT]
err = np.abs(got - (oval.b / np.sqrt(r1 * r2))[s == HIT]).max()
ok.append(report("oval angle formula", err < 1e-3, f"worst error {err:.1e}"))
# 3. Horn: any level stream aimed straight ahead meets it at 30 degrees.
sp = np.linspace(0.9, 3, 12)
z = np.zeros(12)
r = splash(Horn(0.05, 0.89), 0.89, 0.05, sp, z, z, drops=1)
a = np.degrees(r["angle"][~r["missed"]])
ok.append(report("horn meets stream at 30", len(a) > 5 and np.abs(a - 30).max() < 0.5, f"{a.min():.2f} to {a.max():.2f} deg, {len(a)} streams"))
# 4. Spiral: never above 30 degrees where the stream reaches the wall.
yaw = np.radians(np.linspace(-20, 20, 12) + 0.7)
r = splash(Spiral(0.05), 0.89, 0.05, np.full(12, 2.0), z, yaw, drops=1)
a = np.degrees(r["angle"])
ok.append(report("spiral stays at or under 30", a.max() < 30.1, f"max {a.max():.2f} deg"))
raise SystemExit(0 if all(ok) else 1)

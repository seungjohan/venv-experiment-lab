"""Is an imported model as good as a formula? The oval is saved as a plain 3D file, loaded back, and compared.

uv run python check_model.py make      then      walls | 0 | 1   (stream numbers from repeat.py)      then      clear
Add "formula" or "imported" after a stream number to run only that half.
"""

import sys, tempfile
from pathlib import Path

import numpy as np

from models import FOLDER, FRONT, Model
from shapes import Shape, ceramic, clean, defaults

KEY = "m_oval-check"
what = sys.argv[1]
if what == "make":
    from add_model import add

    v, t, _ = ceramic(Shape(defaults("oval")), 0.005)
    r = np.zeros(len(t), np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    r["v"] = v[t]
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "oval.stl"
        f.write_bytes(b"\0" * 80 + np.uint32(len(t)).tobytes() + r.tobytes())
        add(f, "Oval check")
elif what == "clear":
    (FOLDER / "oval-check.npz").unlink(missing_ok=True)
else:
    front = ceramic(Shape(defaults("oval")), 0.005)[0][:, 1].min()
    shift = FRONT - front  # the lab moves a model's foremost point to a fixed place
    if what == "walls":
        ax = [np.arange(a, b, 0.005) for a, b in ((-0.33, 0.33), (-0.02, 0.52), (-0.01, 1.44))]
        d, zone = Model(clean(defaults(KEY))).volume(ax)
        q = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3) - [0, shift, 0]
        s = Shape(defaults("oval"))
        g = np.sqrt(sum(((s.free(q + 1e-4 * e) - s.free(q - 1e-4 * e)) / 2e-4) ** 2 for e in np.eye(3)))
        true = s.free(q) / np.maximum(g, 0.05)
        use = (np.abs(true) < 0.01) & (q[:, 1] > 0.02) & (q[:, 2] > 0.26) & (q[:, 2] < 1.2)
        use &= (q[:, 2] > 0.62) | (q[:, 1] > 0.03)
        e = (d.ravel() - true)[use] * 1000
        print(f"wall position, imported minus formula: average {e.mean():+.2f} mm, 95% within {np.percentile(abs(e), 95):.2f} mm, worst {abs(e).max():.2f} mm, {use.sum()} points")
    else:
        from lab import sim

        r = np.random.default_rng(1000 + int(what))
        st = dict(speed=round(r.uniform(1.3, 2.5), 2), pitch=round(r.uniform(-25, 5), 1), yaw=round(r.uniform(-15, 15), 1), gap=round(r.uniform(3, 10), 1))
        for shape in {"formula": ["oval"], "imported": [KEY]}.get((sys.argv + [""])[2], ["oval", KEY]):
            p = clean({**defaults(shape), **st, "duration": 0.5, "detail": 1.2})
            if shape == KEY:
                p["gap"] -= shift * 100  # same distance from stream to wall
            sim.change(p, restart=True, playing=True)
            sim.p, sim.stats = None, {}
            while not (sim.stats.get("done") or sim.error):
                sim.tick()
            print(f"stream {what} {shape:13s}", " ".join(f"{k} {sim.stats.get(k) or 0:.3f}" for k in ("made", "steep", "steady", "out", "missed", "angle")), sim.error, flush=True)

"""Worlds with a stream of water, using the splash lab's engine (001, E3) where it stands.

model.py gives part(s): a sealed build123d solid with a bowl in it. Without model.py, use one
of the lab's own shapes: shape = "oval" in world.toml. Settings have the names used in E3's shapes.py.
"""

import sys, tempfile
from pathlib import Path

import numpy as np

from cad import mesh

ENGINE = Path(__file__).resolve().parents[2] / "experiments/001-splash-free-urinal/E3-water-simulation"
SOURCES, VERSION = [Path(__file__), Path(__file__).with_name("cad.py"), *(ENGINE / f for f in ("sph.py", "shapes.py", "models.py", "lab.py"))], "water"
FAR = 0.032  # metres; the engine cuts distances off at 0.03
lab = shapes = models = None


def setup(w):
    global lab, shapes, models
    sys.path.insert(0, str(ENGINE))
    import models

    if w.model:
        w.tmp = tempfile.TemporaryDirectory()  # this world's shape, not shared with the splash lab
        models.FOLDER = Path(w.tmp.name)
        models.Model.distance = distance  # in this process only
        store(w, w.start)
    import shapes

    clash = set(w.cad) & set(shapes.SETTINGS)
    if clash:
        raise SystemExit(f"Rename these CAD dimensions in world.toml, because the water already uses the names: {', '.join(sorted(clash))}")
    for k, (at, lo, hi) in w.cad.items():  # CAD dimensions become sliders on the page
        shapes.SETTINGS["c_" + k] = ("CAD shape", k.replace("_", " ").capitalize(), "", lo, hi, round((hi - lo) / 100, 3), at, "m_cad")
    import lab

    if w.model:
        w.start["shape"] = "m_cad"
        plain = lab.make

        def make(p):
            if p["shape"] == "m_cad":
                store(w, {**w.start, **p, **{k: p["c_" + k] for k in w.cad}})
            return plain(p)

        lab.make = make


def distance(self, q):
    """E3's wall distance, but exact only within FAR of a wall, where the water engine stops caring.
    A rough pass finds those grid points first; measuring all 4 million took minutes on a busy computer."""
    from scipy.ndimage import distance_transform_edt
    from scipy.spatial import cKDTree

    tri = self.v[self.t]
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    long = np.max([np.linalg.norm(e, axis=1) for e in (e1, e2, e1 - e2)], 0)
    cuts = np.clip(np.ceil(long / 0.003).astype(int), 1, 500)
    pts, who = [], []
    for m in np.unique(cuts):
        f = np.nonzero(cuts == m)[0]
        a, b = np.meshgrid(np.arange(m + 1), np.arange(m + 1), indexing="ij")
        keep = a + b <= m
        a, b = (a[keep] / m)[None, :, None], (b[keep] / m)[None, :, None]
        x = (tri[f, 0][:, None] + a * e1[f][:, None] + b * e2[f][:, None]).reshape(-1, 3)
        k = np.floor((x + 5) / 0.002).astype(np.int64)
        one = np.unique((k[:, 0] * 10000 + k[:, 1]) * 10000 + k[:, 2], return_index=True)[1]
        pts.append(x[one])
        who.append(np.repeat(f, a.shape[1])[one])
    pts, who = np.concatenate(pts), np.concatenate(who)
    lo, step = q[0], q[1, 2] - q[0, 2]
    size = np.round((q[-1] - lo) / step).astype(int) + 1
    cell = np.round((pts - lo) / step).astype(int)
    cell = cell[((cell >= 0) & (cell < size)).all(1)]
    empty = np.ones(size, bool)
    empty[tuple(cell.T)] = False
    r = np.maximum(distance_transform_edt(empty, sampling=step).ravel(), FAR)
    near = np.nonzero(r < FAR + 2 * step)[0]
    d, j = cKDTree(pts).query(q[near], distance_upper_bound=FAR, workers=4)
    near, j, d = near[np.isfinite(d)], j[np.isfinite(d)], d[np.isfinite(d)]
    n = np.cross(e1[who[j]], e2[who[j]])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-15)[:, None]
    flat = np.abs(((q[near] - pts[j]) * n).sum(1))
    side = np.sqrt(np.maximum(d**2 - flat**2, 0))
    r[near] = np.where(side < 0.005, flat, d)  # beside the nearest point: height above its triangle
    return r


def store(w, s):
    v, t = mesh(w.model.part(s), 0.3, 0.3)
    if not len(t) or models.open_edges(t):
        raise RuntimeError("The CAD shape is not a sealed solid with these dimensions.")
    size = np.ptp(v, axis=0) * 100
    if size[0] > 64 or size[1] > 50 or v[:, 2].max() > 1.42 or v[:, 2].min() < 0:
        raise RuntimeError(f"The CAD shape does not fit the water space (64 wide, 50 deep, 0 to 142 cm high). It is {size[0]:.0f} x {size[1]:.0f} cm, from {100 * v[:, 2].min():.0f} to {100 * v[:, 2].max():.0f} cm.")
    np.savez(models.FOLDER / "cad.npz", v=v.astype("f4"), t=t.astype("i4"), label="CAD shape")


def known(w):
    return {k for k in shapes.SETTINGS if k[:2] != "c_"} | set(w.cad) | {"shape"}


def settings(w, s):
    if s.get("shape", "oval") not in shapes.SHAPES:
        raise SystemExit(f"There is no shape '{s['shape']}'. There are: {', '.join(shapes.SHAPES)}")
    p = {**shapes.defaults(s.get("shape", "oval")), **{("c_" + k if k in w.cad else k): v for k, v in s.items()}}
    q = shapes.clean(p)
    for k, v in p.items():
        if q.get(k) != v:
            raise SystemExit(f"{k} = {v} is not possible here. " + (f"Limits: {shapes.SETTINGS[k][3]} to {shapes.SETTINGS[k][4]}." if k in shapes.SETTINGS else "No such setting."))
    return q


def run(w, s):
    sim = lab.sim
    sim.change(settings(w, s), restart=True, playing=True)
    sim.stats = {}
    while not sim.stats.get("done"):
        sim.tick()
    if sim.water.drain[None][2] < 0:
        raise SystemExit("No bowl was found in this shape, so the result means nothing. Check which way it faces: the front is -y.")
    if sim.stats["full"]:
        print("  Warning: reached the water limit, so the stream was cut short.", flush=True)
    return {k: sim.stats.get(k) for k in lab.RESULTS}


def look(w, s):
    """The splash lab's page, holding only this world. Saved tests stay in this world's folder."""
    import threading, webbrowser

    lab.RUNS = w.folder / "saved.csv"
    lab.sim.change(settings(w, s), restart=True)
    server = lab.ThreadingHTTPServer(("127.0.0.1", 0), lab.Page)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}"
    print(f"This world is open at {url}  (press Ctrl+C to leave)", flush=True)
    webbrowser.open(url)
    try:
        lab.sim.loop()
    except KeyboardInterrupt:
        pass

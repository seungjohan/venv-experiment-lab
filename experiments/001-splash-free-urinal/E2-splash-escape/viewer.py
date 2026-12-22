"""Build viewer.html from results.json. Run: uv run python viewer.py"""

import json

import numpy as np

from model import ESCAPED, G, Oval, normals, outlet_height, splash
from run import GAP, H, score, shapes_from

F1 = np.array([0, -GAP, H])


def mesh(shape):
    """Inside surface as seen from the start of the stream, with a level-stream angle map."""
    az, el = np.radians(np.linspace(-88, 88, 89)), np.radians(np.linspace(-88, 60, 90))
    A, L = np.meshgrid(az, el)
    d = np.stack([np.sin(A) * np.cos(L), np.cos(A) * np.cos(L), np.sin(L)], -1).reshape(-1, 3)
    start = GAP / d[:, 1] + 1e-6
    t, done = start.copy(), np.zeros(len(d), bool)
    good = shape.free(F1 + d * start[:, None]) > 0
    for _ in range(800):
        p = F1 + d * (t + 0.002)[:, None]
        done |= (shape.free(p) <= 0) | (p[:, 2] > shape.top) | (p[:, 2] < 0)
        t = np.where(done, t, t + 0.002)
    lo, hi = t.copy(), t + 0.002
    for _ in range(12):
        m = (lo + hi) / 2
        f = shape.free(F1 + d * m[:, None]) > 0
        lo, hi = np.where(f, m, lo), np.where(f, hi, m)
    p = F1 + d * lo[:, None]
    good &= (p[:, 2] < shape.top - 0.004) & (p[:, 2] > 0.01) & (lo < 1.5)
    if hasattr(shape, "half_width"):
        good &= np.abs(p[:, 0]) <= shape.half_width
    n = normals(shape, p)
    rel = p - F1
    v = np.column_stack([rel[:, 0], rel[:, 1], 2 * rel[:, 2]])  # tangent of a level throw
    angle = np.degrees(np.arcsin(np.clip(-(v * n).sum(1) / np.linalg.norm(v, axis=1), 0, 1)))
    w = len(az)
    i = (np.arange(len(el) - 1)[:, None] * w + np.arange(w - 1)).ravel()
    tri = np.concatenate([np.stack([i, i + 1, i + w], 1), np.stack([i + 1, i + w + 1, i + w], 1)])
    tri = tri[good[tri].all(1)]
    e = p[tri]
    area = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1) / 2
    reach = (e[:, :, 2].mean(1) < H)  # a level stream only falls
    safe = 100 * area[reach & (angle[tri].mean(1) <= 30.5)].sum() / area[reach].sum()
    return p, tri, angle, float(safe)


def front(shape, step=0.01):
    """The closed front below the lip, as small squares (left edge, bottom edge) in mm."""
    x, z = np.meshgrid(np.arange(-0.3, 0.3, step), np.arange(0.0, shape.lip, step))
    p = np.column_stack([x.ravel() + step / 2, np.full(x.size, 1e-4), z.ravel() + step / 2])
    ok = shape.free(p) > 0
    if hasattr(shape, "half_width"):
        ok &= np.abs(p[:, 0]) < shape.half_width
    return np.round(np.column_stack([x.ravel(), z.ravel()])[ok] * 1000).astype(int).ravel().tolist()


def flight(p, v, t_end, frames):
    t = np.linspace(0, 1, frames)[None, :] * t_end[:, None]
    q = p[:, None] + v[:, None] * t[..., None]
    q[..., 2] -= G * t * t / 2
    return q


def scene(shape, stature, speed, frames=14, drops=160):
    h = outlet_height(stature)
    z = np.zeros(1)
    r = splash(shape, h, GAP, np.array([speed]), z + np.radians(-15), z, drops=drops)
    if r["missed"][0]:
        return None
    hit = r["hit"][0]
    v0 = np.array([[0, speed * np.cos(np.radians(15)), -speed * np.sin(np.radians(15))]])
    stream = flight(np.array([[0, -GAP, h]]), v0, np.array([(hit[1] + GAP) / v0[0, 1]]), 24)[0]
    n = max(1, int(round(drops * r["made"][0])))  # fewer drops drawn when less splash is made
    p, v, esc = np.repeat(r["hit"], n, 0), r["out"][:n], r["state"][:n] == ESCAPED
    level = v[:, :2]
    t = ((r["land"][:n, :2] - p[:, :2]) * level).sum(1) / np.maximum((level**2).sum(1), 1e-9)
    t = np.where(esc, (v[:, 2] + np.sqrt(v[:, 2] ** 2 + 2 * G * p[:, 2])) / G, np.maximum(t, 1e-3))
    mm = lambda a: np.round(a * 1000).astype(int).ravel().tolist()
    return dict(stream=mm(stream), drops=mm(flight(p, v, t, frames)), out=esc.astype(int).tolist(), angle=round(float(np.degrees(r["angle"][0]))))


if __name__ == "__main__":
    res = json.load(open("results.json"))
    data = dict(H=H, gap=GAP, heights={s: outlet_height(s / 100) for s in (160, 180, 200)}, shapes=[])
    res["safe_area"] = {}
    shapes = shapes_from(res)
    o = shapes[2]
    raised = Oval(o.f1 + [0, 0, 0.06], o.f2 + [0, 0, 0.06], o.a, "Oval, raised 6 cm")
    res["main"][raised.name] = {"all": score(raised, drops=600)}
    res["stature"][raised.name] = res["raised_oval"]["6"]
    shapes.insert(3, raised)
    for s in shapes:
        p, tri, angle, safe = mesh(s)
        res["safe_area"][s.name] = safe
        used, tri = np.unique(tri, return_inverse=True)
        data["shapes"].append(dict(
            name=s.name, front=front(s), safe=round(safe), main=res["main"][s.name]["all"],
            stature={k: v["total"] for k, v in res["stature"][s.name].items()},
            f2=[float(x) for x in s.f2] if hasattr(s, "f2") else None,
            v=np.round(p[used] * 1000).astype(int).ravel().tolist(), t=tri.ravel().tolist(),
            a=np.round(angle[used]).astype(int).tolist(),
            scenes={f"{st}-{sp}": scene(s, st / 100, sp) for st in (160, 180, 200) for sp in (0.8, 1.6, 2.4)}))
        print(f"{s.name:18s} surface at or under 30 deg: {safe:.0f}%")
    json.dump(res, open("results.json", "w"), indent=1)
    page = open("viewer.template.html").read().replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
    open("viewer.html", "w").write(page)
    print("viewer.html", round(len(page) / 1e6, 1), "MB")

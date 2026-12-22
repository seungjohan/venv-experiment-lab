"""Compare urinal shapes. Run: uv run python run.py   (writes results.json)"""

import itertools
import json
from multiprocessing import Pool

import numpy as np

from model import FlatWall, Horn, OpenOval, Ordinary, Oval, Spiral, Splash, fly, outlet_height, splash

STATURE, GAP = 1.80, 0.05
H = outlet_height(STATURE)
SPEEDS, PITCHES, YAWS = np.linspace(0.8, 2.4, 9), np.radians([-30, -15, 0]), np.radians([-10, -3, 3, 10])


def streams(speeds=SPEEDS, pitches=PITCHES, yaws=YAWS):
    return np.array(list(itertools.product(speeds, pitches, yaws))).T


def score(shape, height=H, gap=GAP, rule=Splash(), drops=150, seed=1, conditions=None):
    s, p, w = streams() if conditions is None else conditions
    r = splash(shape, height, gap, s, p, w, rule, drops, seed)
    ok = ~r["missed"]
    if not ok.any():
        return dict(missed=100.0, made=None, escaping=None, blocked=None, angle=None, total=100.0)
    lost = (r["made"] * r["escaped"])[ok]
    return dict(
        missed=100 * r["missed"].mean(),
        made=100 * r["made"][ok].mean(),
        escaping=100 * lost.mean(),
        blocked=100 * (1 - lost.sum() / r["made"][ok].sum()),
        angle=float(np.degrees(r["angle"][ok]).mean()),
        total=100 * (lost.sum() + r["missed"].sum()) / len(s),  # a miss counts as a full splash
    )


# Without this the search picks a 9 cm wide tube: no splash, but nobody could use it.
MIN_HALF_WIDTH = 0.14


def try_oval(job):
    """Average result for one oval. The open-top one is judged on short and tall people too."""
    kind, y, z, a = job
    f1 = (0, -GAP, H)
    if a <= np.hypot(y + GAP, z - H) / 2 * 1.02:
        return None
    o = Oval(f1, (0, y, z), a)
    if o.depth > 0.35 or not MIN_HALF_WIDTH <= o.b <= 0.18 or o.bottom < 0.15:
        return None
    if kind == "open":
        o = OpenOval(f1, (0, y, z), a)
    # (height of person, distance from the opening)
    people = [(1.8, 0.05), (1.8, 0.10)]
    if kind == "open":
        people += [(1.6, 0.05), (2.0, 0.05), (1.8, 0.15)]
    return float(np.mean([score(o, outlet_height(t), g, drops=40)["total"] for t, g in people])), y, z, a


GRID = list(itertools.product(np.arange(0.0, 0.29, 0.04).round(3), np.arange(0.24, 0.81, 0.04).round(3), np.arange(0.14, 0.41, 0.02).round(3)))


def focus_test(o):
    """The original idea: does the reflection gather at the second point?"""
    s, p, w = streams()
    out = {}
    for name, g, rule in (
        ("light: straight lines, perfect mirror", 0.0, Splash(normal=(1, 1), tangent=(1, 1), spread=0)),
        ("water that bounced perfectly", 9.81, Splash(normal=(1, 1), tangent=(1, 1), spread=0)),
        ("water as modelled", 9.81, Splash()),
    ):
        if g == 0:
            v = np.stack([np.cos(p) * np.sin(w), np.cos(p) * np.cos(w), np.sin(p)], 1) * 2
            q = o.f1 + v * ((GAP + 1e-6) / v[:, 1])[:, None]
            from model import HIT, normals
            st, hit, vh, _ = fly(o, q, v, gravity=0)
            n = normals(o, hit)
            m = vh - 2 * np.einsum("ij,ij->i", vh, n)[:, None] * n
            hit, m, vert = hit[st == HIT], m[st == HIT], 0.0
        else:
            r = splash(o, H, GAP, s, p, w, rule, 40)
            k = np.repeat(~r["missed"], 40)
            hit, m, vert = np.repeat(r["hit"], 40, 0)[k], r["out"][k], g
        t = np.linspace(0, 0.6, 1201)[None, :, None]
        path = hit[:, None] + m[:, None] * t - np.array([0, 0, vert]) * t * t / 2
        near = np.linalg.norm(path - o.f2, axis=2).min(axis=1)
        out[name] = 100 * float((near < 0.03).mean())
    return out


def shapes_from(res):
    """Rebuild the tested shapes from results.json."""
    o, w = res["ovals"]["Oval"], res["ovals"]["Oval, open top"]
    f1 = (0, -GAP, H)
    return [FlatWall(), Ordinary(), Oval(f1, (0, o["second_point_y"], o["second_point_z"]), o["a"]),
            OpenOval(f1, (0, w["second_point_y"], w["second_point_z"]), w["a"]), Spiral(GAP), Horn(GAP, H)]


def job(args):
    label, shape, kw = args
    return label, score(shape, **kw)


if __name__ == "__main__":
    f1 = (0, -GAP, H)
    with Pool(6) as pool:
        found = {k: sorted(r for r in pool.map(try_oval, [(k, *g) for g in GRID], chunksize=8) if r) for k in ("closed", "open")}
        oval = Oval(f1, (0, *found["closed"][0][1:3]), found["closed"][0][3], "Oval")
        open_oval = OpenOval(f1, (0, *found["open"][0][1:3]), found["open"][0][3])
        shapes = [FlatWall(), Ordinary(), oval, open_oval, Spiral(GAP), Horn(GAP, H)]
        rules = {
            "base": Splash(), "slow drops (first version)": Splash(normal=(0.1, 0.6), spread=0.3),
            "fast drops": Splash(normal=(0.5, 1.8)), "wild scatter": Splash(spread=1.0),
            "angle matters less": Splash(exponent=2.0), "angle matters more": Splash(exponent=6.0),
        }
        jobs = []
        for s in shapes:
            n = s.name
            jobs += [(("main", n, "all"), s, dict(drops=600))]
            # The urinals stay as built for 180 cm; only the person changes.
            jobs += [(("stature", n, int(100 * t)), s, dict(height=outlet_height(t))) for t in (1.6, 1.7, 1.75, 1.8, 1.85, 1.9, 2.0)]
            jobs += [(("gap", n, int(round(100 * g))), s, dict(gap=g)) for g in (0.0, 0.05, 0.10, 0.15, 0.20)]
            jobs += [(("speed", n, v), s, dict(conditions=streams(speeds=[v]))) for v in (0.8, 1.2, 1.6, 2.0, 2.4)]
            jobs += [(("aim", n, d), s, dict(conditions=streams(yaws=np.radians([-d, d])))) for d in (0, 10, 20, 30)]
            jobs += [(("assumptions", n, k), s, dict(rule=r)) for k, r in rules.items()]
            jobs += [(("seed", n, k), s, dict(seed=k)) for k in (2, 3, 4)]
        res = {}
        for (table, n, key), v in pool.map(job, jobs, chunksize=2):
            res.setdefault(table, {}).setdefault(n, {})[key] = v
    res["setup"] = dict(outlet_height=H, streams=len(streams()[0]), ovals_tried=len(found["closed"]))
    res["ovals"] = {o.name: dict(second_point_y=float(o.f2[1]), second_point_z=float(o.f2[2]), a=float(o.a), b=float(o.b), depth=float(o.depth), bottom=float(o.bottom), length_to_width=float(o.a / o.b)) for o in (oval, open_oval)}
    # Best closed oval for each height of the second point.
    res["second_point_height"] = {str(z): min(r[0] for r in found["closed"] if r[2] == z) for z in sorted({r[2] for r in found["closed"]})}
    res["focus"] = focus_test(oval)
    json.dump(res, open("results.json", "w"), indent=1, default=float)

    print(res["setup"], json.dumps(res["ovals"]), "\nbest score by second-point height", {k: round(v, 2) for k, v in res["second_point_height"].items()})
    for n, d in res["main"].items():
        print(f"{n:18s}", " ".join(f"{k}={'-' if v is None else format(v, '.2f')}" for k, v in d["all"].items()))
    print("focus", res["focus"])
    for t in ("stature", "gap", "speed", "aim", "assumptions", "seed"):
        print(t)
        for n, d in res[t].items():
            print(f"  {n:18s}", " | ".join(f"{k}: {v['total']:.1f} m{v['missed']:.0f}" for k, v in d.items()))
    print("spiral vs ordinary, splash cut by speed:", {v: round(100 * (1 - res["speed"]["Spiral"][v]["total"] / max(res["speed"]["Ordinary urinal"][v]["total"], 1e-9))) for v in (0.8, 1.2, 1.6, 2.0, 2.4)})

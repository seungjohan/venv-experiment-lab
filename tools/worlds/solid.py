"""Worlds of solid things that fall, slide, tip and hit each other (MuJoCo).

model.py gives things(s): a dictionary of name -> Thing. Place parts with build123d
(Pos, Rot); z is up and the floor is z = 0. s holds this test's settings.
"""

from dataclasses import dataclass

import mujoco
import numpy as np
from pathlib import Path

from cad import mesh

SOURCES, VERSION = [Path(__file__), Path(__file__).with_name("cad.py")], "mujoco " + mujoco.__version__


@dataclass
class Thing:
    part: object
    fixed: bool = False
    density: float = 1000.0  # kg per cubic metre; water is 1000
    friction: float = 0.5  # between two things, the higher value counts
    color: tuple = (0.85, 0.45, 0.25, 1)


def setup(w):
    if w.model is None or not hasattr(w.model, "things"):
        raise SystemExit("A solid world needs a model.py with things(s).")
    for k in ("gravity", "duration"):
        w.start.setdefault(k, {"gravity": 9.81, "duration": 2.0}[k])


def known(w):
    return set(w.start)


def build(w, s):
    spec = mujoco.MjSpec()
    spec.option.gravity = [0, 0, -s["gravity"]]
    spec.option.timestep = 0.001
    spec.option.cone, spec.option.impratio = mujoco.mjtCone.mjCONE_ELLIPTIC, 10  # firmer grip, less creeping
    spec.visual.headlight.ambient = [0.4, 0.4, 0.4]
    spec.worldbody.add_light(pos=[1, -2, 4], dir=[-0.2, 0.4, -1])
    spec.worldbody.add_geom(name="floor", type=mujoco.mjtGeom.mjGEOM_PLANE, size=[5, 5, 0.1], rgba=[0.8, 0.82, 0.85, 1], friction=[s.get("floor_friction", 0.5), 0.005, 0.0001])
    free = []
    for name, thing in w.model.things(s).items():
        body = spec.worldbody.add_body(name=name)
        if not thing.fixed:
            body.add_freejoint()
            free.append(name)
        solids = thing.part.solids()
        if not solids:
            raise SystemExit(f"'{name}' has no solid shape with these settings.")
        for i, solid in enumerate(solids):
            v, t = mesh(solid)
            hollow(name, v, solid.volume * 1e-9)
            m = spec.add_mesh(name=f"{name}_{i}", uservert=v.ravel(), userface=t.ravel(), inertia=mujoco.mjtMeshInertia.mjMESH_INERTIA_EXACT)
            body.add_geom(type=mujoco.mjtGeom.mjGEOM_MESH, meshname=m.name, density=thing.density, rgba=thing.color, friction=[thing.friction, 0.005, 0.0001])
    return spec.compile(), free


def hollow(name, v, volume):
    from scipy.spatial import ConvexHull

    extra = ConvexHull(v).volume / volume - 1
    if extra > 0.02:
        print(f"  Warning: '{name}' has hollows or inward corners. Contact fills them in ({100 * extra:.0f}% extra). Build it from separate simple solids: Compound(children=[...]).", flush=True)


def run(w, s):
    m, free = build(w, s)
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    start = {n: d.body(n).xipos.copy() for n in free}
    lean = dict.fromkeys(free, 0.0)
    while d.time < s["duration"] - 1e-9:
        mujoco.mj_step(m, d)
        for n in free:
            lean[n] = max(lean[n], tilt(d, n))
    if any(d.warning[k].number for k in (mujoco.mjtWarning.mjWARN_BADQPOS, mujoco.mjtWarning.mjWARN_BADQVEL, mujoco.mjtWarning.mjWARN_BADQACC)):
        raise SystemExit("The simulation became unstable, so nothing was saved for this step.")
    mujoco.mj_forward(m, d)
    r = {}
    for n in free:
        go = 100 * (d.body(n).xipos - start[n])
        r |= {f"{n} moved cm": float(np.linalg.norm(go)), f"{n} rose cm": float(go[2]), f"{n} tilt deg": tilt(d, n), f"{n} most tilt deg": lean[n]}
    if hasattr(w.model, "measure"):
        r |= w.model.measure(m, d, s)
    return r


def tilt(d, name):
    return float(np.degrees(np.arccos(np.clip(d.body(name).xmat[8], -1, 1))))


def look(w, s):
    import mujoco.viewer

    m, _ = build(w, s)
    print("Space pauses. Double-click a thing, then Ctrl and drag to push it. Close the window to leave.")
    mujoco.viewer.launch(m, mujoco.MjData(m))

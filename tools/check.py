"""Check that the lab's tools work, against answers we can work out by hand.

Run: uv run tools/check.py
"""

import math
import tempfile
from pathlib import Path

import mujoco
from build123d import Ellipse, export_stl, extrude, import_stl


def check(name, got, expected, tolerance):
    error = abs(got - expected) / abs(expected)
    ok = error <= tolerance
    print(f"{'PASS' if ok else 'FAIL'}  {name}: got {got:.4f}, expected {expected:.4f}")
    return ok


def ellipse_wall():
    a, b, thickness, height = 30, 15, 1, 5
    wall = extrude(Ellipse(a, b), height) - extrude(
        Ellipse(a - thickness, b - thickness), height
    )
    expected = math.pi * (a * b - (a - thickness) * (b - thickness)) * height
    ok = check("build123d ellipse wall volume", wall.volume, expected, 1e-4)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "wall.stl"
        export_stl(wall, str(path))
        width = import_stl(str(path)).bounding_box().size.X
    return check("STL export width", width, 2 * a, 1e-2) and ok


def falling_ball():
    model = mujoco.MjModel.from_xml_string(
        '<mujoco><worldbody><body pos="0 0 10"><freejoint/>'
        '<geom size=".1"/></body></worldbody></mujoco>'
    )
    data = mujoco.MjData(model)
    while data.time < 1:
        mujoco.mj_step(model, data)
    return check("MuJoCo fall distance", 10 - data.qpos[2], 9.81 * data.time**2 / 2, 5e-3)


if __name__ == "__main__":
    results = [ellipse_wall(), falling_ball()]
    raise SystemExit(0 if all(results) else 1)

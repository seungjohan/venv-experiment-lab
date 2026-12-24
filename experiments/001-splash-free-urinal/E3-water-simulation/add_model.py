"""Put a 3D model into the lab. Works with .blend, .glb, .obj and .stl.

uv run python add_model.py my-urinal.blend --name "My urinal"
uv run python add_model.py download.stl --scale 0.001 --bottom 30      (made in mm; hang its bottom at 30 cm)

In Blender: real size, front facing you in front view, z up. Objects hidden from render are left out.
"""

import argparse, re, shutil, subprocess, sys, tempfile
from pathlib import Path

import numpy as np

from models import FOLDER, Model, open_edges

INSIDE = r'''
import bpy, bmesh, sys
import numpy as np
src, out = sys.argv[sys.argv.index("--") + 1 :]
kind = src.lower().rsplit(".", 1)[-1]
if kind == "blend":
    bpy.ops.wm.open_mainfile(filepath=src, use_scripts=False)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if kind == "stl": bpy.ops.wm.stl_import(filepath=src, forward_axis="Y", up_axis="Z")
    elif kind == "obj": bpy.ops.wm.obj_import(filepath=src)
    else: bpy.ops.import_scene.gltf(filepath=src)
deps, V, T, n = bpy.context.evaluated_depsgraph_get(), [], [], 0
for o in bpy.context.scene.objects:
    if o.type not in ("MESH", "CURVE", "SURFACE", "META", "FONT") or o.hide_render: continue
    m = o.evaluated_get(deps).to_mesh()
    b = bmesh.new(); b.from_mesh(m); b.transform(o.matrix_world)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5 * max(max(o.dimensions), 1e-9))
    bmesh.ops.recalc_face_normals(b, faces=b.faces); bmesh.ops.triangulate(b, faces=b.faces); b.verts.index_update()
    V.append(np.array([v.co for v in b.verts]).reshape(-1, 3)); T.append(np.array([[v.index for v in f.verts] for f in b.faces], int).reshape(-1, 3) + n); n += len(V[-1])
np.savez(out, v=np.concatenate(V) if V else np.zeros((0, 3)), t=np.concatenate(T) if T else np.zeros((0, 3), int))
'''


def add(path, name=None, scale=1.0, bottom=None):
    path = Path(path).resolve()
    blender = shutil.which("blender") or "/Applications/Blender.app/Contents/MacOS/Blender"
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "read.py").write_text(INSIDE)
        out = Path(tmp) / "m.npz"
        r = subprocess.run([blender, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1", "-P", str(Path(tmp) / "read.py"), "--", str(path), str(out)], capture_output=True, text=True)
        if not out.exists():
            raise SystemExit("Blender could not read this file:\n" + (r.stderr or r.stdout)[-800:])
        f = np.load(out)
        v, t = f["v"] * scale, f["t"]
    if not len(t):
        raise SystemExit("There is no visible solid object in this file.")
    if bottom is not None:
        v[:, 2] += bottom / 100 - v[:, 2].min()
    size, bad = np.ptp(v, axis=0) * 100, open_edges(t)
    print(f"{path.name}: {len(t)} triangles, {size[0]:.1f} wide x {size[1]:.1f} deep x {size[2]:.1f} high cm, bottom at {v[:, 2].min() * 100:.1f} cm")
    if bad:
        raise SystemExit(f"Not sealed: {bad} open edges. In Blender try Mesh > Clean Up > Fill Holes, or add a Remesh modifier.")
    if size.max() < 10 or size[0] > 64 or size[1] > 50 or v[:, 2].max() > 1.42 or v[:, 2].min() < 0:
        raise SystemExit("The size or height does not fit the lab (up to 64 wide, 50 deep, between 0 and 142 cm high). Use --scale or --bottom.")
    FOLDER.mkdir(exist_ok=True)
    name = name or path.stem
    to = FOLDER / (re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + ".npz")
    np.savez_compressed(to, v=v.astype("f4"), t=t.astype("i4"), label=name)
    m = Model({"shape": "m_" + to.stem, "raise": 0, "m_width": 100, "m_depth": 100, "m_height": 100, "m_tilt": 0})
    m.volume([np.arange(a, b, 0.005) for a, b in ((-0.33, 0.33), (-0.02, 0.52), (-0.01, 1.44))])
    if m.low is None:
        to.unlink()
        raise SystemExit("No bowl found: nothing has material on both sides of an open space. Check which way it faces.")
    print(f"Ready to test as '{name}'. Drain at {m.low[2] * 100:.0f} cm. Refresh the lab page.")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("file")
    a.add_argument("--name")
    a.add_argument("--scale", type=float, default=1)
    a.add_argument("--bottom", type=float, help="height of its lowest point, cm")
    a = a.parse_args()
    add(a.file, a.name, a.scale, a.bottom)

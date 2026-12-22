"""Dress Blender's free (CC0) realistic male body and export it for the lab's viewer.

blender -b human_base_meshes_bundle.blend --python build.py -- person.glb [preview.png]
"""
import math, sys
import bpy, bmesh
from mathutils import Matrix, Vector, noise

out = sys.argv[sys.argv.index("--") + 1:]
keep = {"GEO-body_male_realistic", "GEO-body_male_realistic.eye.L", "GEO-body_male_realistic.eye.R"}
src = [bpy.data.objects[n] for n in keep]
scene = bpy.data.scenes.new("person"); bpy.context.window.scene = scene
objs = []
for o in src:
    c = bpy.data.objects.new(o.name + "_p", o.data.copy()); scene.collection.objects.link(c)
    c.matrix_world = o.matrix_world.copy(); objs.append(c)
body = next(o for o in objs if "eye" not in o.name); eyes = [o for o in objs if "eye" in o.name]
off = body.matrix_world.translation.copy()
for o in objs:
    o.data.transform(Matrix.Translation(-off) @ o.matrix_world); o.matrix_world = Matrix()
lowest = min(v.co.z for v in body.data.vertices); H = max(v.co.z for v in body.data.vertices) - lowest
for o in objs:
    o.data.transform(Matrix.Scale(1.8 / H, 4) @ Matrix.Translation((0, 0, -lowest)))
V = body.data.vertices
print("SIZE", [round(max(v.co[i] for v in V) - min(v.co[i] for v in V), 3) for i in range(3)])

def ss(a, b, x):
    t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)

# Lower the arms to the sides, then bend the elbows a little.
hand = max(V, key=lambda v: v.co.x).co.copy(); shoulder = Vector((0.19, 0.03, 1.47))
now = math.atan2(shoulder.z - hand.z, hand.x - shoulder.x); turn = math.radians(80) - now
print("ARM angle", round(math.degrees(now)), "hand", [round(a, 2) for a in hand])
arm = set()
for v in V:
    s = 1 if v.co.x > 0 else -1
    p = Vector((abs(v.co.x), v.co.y, v.co.z))
    d = Vector((math.cos(now), 0, -math.sin(now)))
    along = (p - shoulder).dot(d)
    if p.x > 0.15 and p.z > 0.6:
        w = ss(-0.03, 0.10, along)
        if along > 0.06 and p.x > 0.2: arm.add(v.index)
        q = p - shoulder; q.rotate(Matrix.Rotation(turn * w, 3, "Y")); q.rotate(Matrix.Rotation(math.radians(36) * w, 3, "X")); p = shoulder + q
        e = shoulder + Vector((math.cos(now + turn), 0, -math.sin(now + turn))) * 0.30; e = shoulder + Matrix.Rotation(math.radians(36), 3, "X") @ (e - shoulder)
        b = ss(0.24, 0.36, along); q = p - e; q.rotate(Matrix.Rotation(math.radians(-9) * b, 3, "X")); p = e + q
        v.co = Vector((s * p.x, p.y, p.z))
body.data.update()

def ring_at(z, side=0):
    """Width and depth of the body at one height, without the arms. side=1 is one leg."""
    p = [v.co for v in V if abs(v.co.z - z) < 0.02 and v.index not in arm and abs(v.co.x) < 0.24 and (v.co.x > 0.005 or not side)]
    x0, x1, y0, y1 = min(c.x for c in p), max(c.x for c in p), min(c.y for c in p), max(c.y for c in p)
    return Vector((z, (x0 + x1) / 2 if side else 0, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2))

def tube(bm, rings, n=48, power=2.4):
    """Skin over a stack of rounded rings (centre, half width, half depth)."""
    loops = []
    for c, rx, ry, ax, ay in rings:
        lp = []
        for i in range(n):
            t = 2 * math.pi * i / n; u, w = math.cos(t), math.sin(t); r = (abs(u) ** power + abs(w) ** power) ** (-1 / power)
            lp.append(bm.verts.new(c + ax * (rx * r * u) + ay * (ry * r * w)))
        loops.append(lp)
    for p, q in zip(loops, loops[1:]):
        for i in range(n): bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
    bm.faces.new(loops[0][::-1]); bm.faces.new(loops[-1])

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
def level(r, ease, grow=1.0, side=1): return (Vector((side * r[1], r[2], r[0])), r[3] * grow + ease, r[4] * grow + ease, X, Y)

def garment(name, build, voxel, smooth, wrinkle, color, rough):
    bm = bmesh.new(); build(bm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); scene.collection.objects.link(o)
    m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel
    m = o.modifiers.new("s", "SMOOTH"); m.factor = 0.5; m.iterations = smooth
    dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); o.data = me2
    for v in me2.vertices:
        c = v.co; k = wrinkle(c)
        if k:
            n = noise.noise(Vector((c.x * 8, c.y * 8, c.z * 24))) + 0.5 * noise.noise(Vector((c.x * 22, c.y * 22, c.z * 12 + 7)))
            v.co = c + v.normal * n * k
    for f in me2.polygons: f.use_smooth = True
    paint(o, name, color, rough); return o

def paint(o, name, color, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    o.data.materials.clear(); o.data.materials.append(m)

waist, chest = ring_at(1.04), ring_at(1.27)
legs = [ring_at(z, 1) for z in (0.10, 0.28, 0.48)]
# Set by hand from here up, because the lowered hands sit beside the thighs.
legs += [Vector((0.62, 0.122, 0.004, 0.066, 0.078)), Vector((0.72, 0.100, -0.004, 0.080, 0.090))]
print("RINGS", [[round(a, 3) for a in r] for r in [waist, chest, *legs]])

def make_pants(bm):
    top = legs[-1]
    for s in (1, -1):
        rs = [level(r, e, side=s) for r, e in zip(legs, (0.040, 0.026, 0.022, 0.018, 0.014))]
        rs[0] = (rs[0][0] + Vector((0, -0.01, -0.055)), max(rs[0][1], 0.082), max(rs[0][2], 0.098), X, Y)
        rs.append((Vector((s * top[1] * 0.96, top[2], 0.86)), top[3] + 0.010, top[4] + 0.012, X, Y))
        tube(bm, rs)
    # The hips are drawn straight from thigh to waist, so the front stays plain and flat.
    hip = (Vector((0, (waist[2] + top[2]) / 2 + 0.012, 0.90)), max(waist[3], top[1] + top[3]) + 0.012, max(waist[4], top[4]) + 0.014, X, Y)
    tube(bm, [(Vector((0, top[2], 0.81)), top[1] + top[3], top[4] + 0.004, X, Y), hip, level(waist, 0.012)])

def make_shirt(bm):
    hem = level(waist, 0.022); hem = (hem[0] + Vector((0, 0, -0.07)), hem[1] + 0.012, hem[2] + 0.012, X, Y)
    r = [hem, level(waist, 0.022), level(ring_at(1.15), 0.024), level(chest, 0.026), level(ring_at(1.36), 0.022)]
    y = chest[2] + 0.02
    r += [(Vector((0, y, 1.435)), 0.178, 0.098, X, Y), (Vector((0, y, 1.475)), 0.150, 0.088, X, Y), (Vector((0, y, 1.515)), 0.098, 0.078, X, Y), (Vector((0, y, 1.55)), 0.074, 0.073, X, Y)]
    tube(bm, r)
    for s in (1, -1):
        a = Vector((s * 0.150, y, 1.405)); d = Vector((s * math.cos(now + turn), 0, -math.sin(now + turn))); b = d.cross(Y).normalized()
        c = [v.co for v in V if v.index in arm and v.co.x * s > 0 and 1.17 < v.co.z < 1.21]
        mid = sum(c, Vector()) / len(c)
        end = (mid - a)
        tube(bm, [(a, 0.045, 0.060, b, Y), (a + end * 0.15, 0.064, 0.074, b, Y), (a + end * 0.4, 0.068, 0.076, b, Y), (a + end * 1.0, 0.064, 0.074, b, Y)])

shirt = garment("Shirt", make_shirt, 0.007, 12, lambda c: 0.003 + 0.006 * ss(1.30, 1.0, c.z), (0.16, 0.27, 0.40), 0.85)
pants = garment("Trousers", make_pants, 0.007, 16, lambda c: 0.002 + 0.007 * ss(0.62, 0.1, c.z), (0.055, 0.06, 0.075), 0.9)

def make_shoes(bm):
    f = [v.co for v in V if v.co.z < 0.09 and v.co.x > 0]
    x = (min(c.x for c in f) + max(c.x for c in f)) / 2; y0, y1 = min(c.y for c in f), max(c.y for c in f); L = y1 - y0 + 0.03
    for s in (1, -1):
        prof = [(0, .030, .035), (.08, .038, .046), (.25, .040, .052), (.45, .043, .045), (.68, .050, .034), (.86, .046, .028), (.97, .030, .022), (1, .014, .014)]
        tube(bm, [(Vector((s * (x + 0.012 * (t - .3)), y1 + 0.015 - t * L, h + 0.002)), w, h, X, Z) for t, w, h in prof], power=2.6)

shoes = garment("Shoes", make_shoes, 0.005, 6, lambda c: 0, (0.03, 0.022, 0.018), 0.35)

bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table(); bm.normal_update()
scalp = lambda c: c.z > 1.645 and abs(c.x) < 0.079 and not (c.y < -0.035 and c.z < 1.752) and not (abs(c.x) > 0.066 and c.z < 1.70)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not scalp(v.co)], context="VERTS")
for v in bm.verts:
    edge = any(e.is_boundary for e in v.link_edges); v.co += v.normal * (0.001 if edge else 0.011 + 0.004 * noise.noise(v.co * 60))
me = bpy.data.meshes.new("Hair"); bm.to_mesh(me); bm.free()
hair = bpy.data.objects.new("Hair", me); scene.collection.objects.link(hair); m = hair.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 2
for f in me.polygons: f.use_smooth = True
paint(hair, "Hair", (0.012, 0.010, 0.009), 0.55)
# Only skin that shows is kept, so nothing pokes through the clothes.
bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not ((v.co.z > 1.525 and abs(v.co.x) < 0.10) or (v.index in arm and v.co.z < 1.23 and (abs(v.co.x) > 0.22 or v.co.z > 0.95)))], context="VERTS")
bm.to_mesh(body.data); bm.free()
body.modifiers.clear(); m = body.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1
for f in body.data.polygons: f.use_smooth = True
paint(body, "Skin", (0.60, 0.38, 0.27), 0.5)
for e in eyes:
    paint(e, "Eye", (0.7, 0.68, 0.65), 0.15)
    y0 = min(v.co.y for v in e.data.vertices); d = max(v.co.y for v in e.data.vertices) - y0
    m = bpy.data.materials.new("Iris"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.03, 0.015, 0.01, 1)
    e.data.materials.append(m)
    for f in e.data.polygons: f.material_index = 1 if f.center.y < y0 + 0.09 * d else 0
all_ = [body, *eyes, shirt, pants, shoes, hair]
for o in all_:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out[0], use_selection=True, export_apply=True, export_format="GLB", export_yup=True, export_draco_mesh_compression_enable=False)
if len(out) > 1:
    scene.render.engine = "CYCLES"; scene.cycles.samples = 12; scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1200, 800
    w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.85, 0.9, 1); scene.world = w
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.data.energy = 2.5; s.rotation_euler = (0.8, 0.3, -0.5); scene.collection.objects.link(s)
    twins = []
    for x, r in ((-1.0, 0), (0, 2.4), (1.0, 4.4)):
        for o in all_:
            t = o.copy(); t.matrix_world = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(r, 4, "Z"); scene.collection.objects.link(t)
    for o in all_: o.hide_render = True
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); c.location = (0, -5.2, 1.1); c.rotation_euler = (math.radians(88), 0, 0); c.data.lens = 50
    scene.collection.objects.link(c); scene.camera = c; scene.render.filepath = out[1]; bpy.ops.render.render(write_still=True)
print("DONE", [(o.name, len(o.data.vertices)) for o in all_])

"""Builds realistic-urinal.blend: a wall-hung urinal with a rounded back, sloped bottom and projecting lip.

/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P realistic_urinal.py
Open the .blend to edit it: 'Body' is the ceramic, 'Hollow' (hidden) is cut out of it.
"""
import bpy, os
import numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
# height, half width, front, middle, back (metres)
BODY = [(.30, .070, .130, .24, .36), (.34, .110, .090, .22, .36), (.42, .155, .040, .19, .36), (.52, .175, .012, .18, .36), (.60, .180, .010, .18, .36),
        (.66, .180, .030, .18, .36), (.74, .180, .100, .20, .36), (.85, .178, .140, .22, .36), (1.0, .175, .150, .23, .36), (1.08, .165, .170, .24, .36)]
HOLLOW = [(.355, .025, .165, .19, .215), (.375, .055, .135, .19, .245), (.40, .085, .105, .19, .275), (.46, .125, .060, .185, .305), (.52, .142, .040, .18, .322),
          (.585, .148, .036, .18, .330), (.60, .148, .010, .16, .330), (.62, .148, -.25, .14, .330), (.98, .145, -.25, .14, .330), (1.02, .130, -.25, .14, .315), (1.045, .085, -.25, .14, .275)]


def loft(name, rows, back):
    rows = np.array(rows)
    z = np.linspace(rows[0, 0], rows[-1, 0], 90)
    w, f, m, b = (np.interp(z, rows[:, 0], rows[:, k]) for k in (1, 2, 3, 4))
    a = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    n = np.where(s > 0, back, 2.6)
    x, y = np.sign(c) * np.abs(c) ** (2 / n), np.sign(s) * np.abs(s) ** (2 / n)
    v = [(w[i] * x[j], m[i] + y[j] * (b[i] - m[i] if y[j] > 0 else m[i] - f[i]), z[i]) for i in range(90) for j in range(96)]
    q = [(i * 96 + j, i * 96 + (j + 1) % 96, (i + 1) * 96 + (j + 1) % 96, (i + 1) * 96 + j) for i in range(89) for j in range(96)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], q + [tuple(range(95, -1, -1)), tuple(89 * 96 + j for j in range(96))])
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


body, hollow = loft("Body", BODY, 7), loft("Hollow", HOLLOW, 2.6)
hollow.hide_render = True
hollow.display_type = "WIRE"
b = body.modifiers.new("Cut out the hollow", "BOOLEAN"); b.object, b.operation, b.solver = hollow, "DIFFERENCE", "EXACT"
r = body.modifiers.new("Even mesh", "REMESH"); r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", .004, True
s = body.modifiers.new("Round the edges", "SMOOTH"); s.factor, s.iterations = .5, 8
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "realistic-urinal.blend"))

"""Every setting in the lab, and the urinal shapes built from them.

SETTINGS is the single list of what can be changed: the page draws its sliders from it.
Lengths are in cm and angles in degrees here; the shapes convert to metres.
"""

import numpy as np

from models import Model, found

G = 9.81
# key: (group, label, unit, lowest, highest, step, start, which shapes it applies to)
ALL = "*"
SETTINGS = {
    "stature": ("Person", "Height", "cm", 120, 220, 1, 180, ALL),
    "outlet": ("Person", "Stream start, compared with average", "cm", -20, 20, 0.5, 0, ALL),
    "gap": ("Person", "Distance from opening", "cm", 0, 60, 0.5, 5, ALL),
    "side": ("Person", "Standing to the side", "cm", -15, 15, 0.5, 0, ALL),
    "speed": ("Stream", "Speed", "m/s", 0.3, 4, 0.05, 1.6, ALL),
    "pitch": ("Stream", "Aim up or down", "°", -80, 60, 1, -15, ALL),
    "yaw": ("Stream", "Aim left or right", "°", -45, 45, 1, 0, ALL),
    "width": ("Stream", "Thickness of stream", "mm", 3, 12, 0.5, 6, ALL),
    "ripple": ("Stream", "Unsteadiness", "%", 0, 10, 0.5, 3, ALL),
    "tension": ("Liquid and gravity", "Surface tension", "mN/m", 0, 150, 1, 60, ALL),
    "visc": ("Liquid and gravity", "Thickness of liquid (1 = water)", "×", 0.5, 12, 0.1, 1, ALL),
    "contact": ("Liquid and gravity", "Surface repels water", "°", 0, 170, 1, 20, ALL),
    "gravity": ("Liquid and gravity", "Gravity (Earth 9.81, Moon 1.62)", "m/s²", 0, 25, 0.01, 9.81, ALL),
    "drag": ("Liquid and gravity", "Wall friction (1 = real water film)", "×", 0, 10, 0.1, 1, ALL),
    "raise": ("Urinal", "Mount higher or lower", "cm", -30, 30, 0.5, 0, ALL),
    "drain_r": ("Urinal", "Drain radius", "cm", 0.5, 10, 0.1, 2.2, ALL),
    "lip": ("Urinal", "Front lip height", "cm", 5, 90, 0.5, 60, "ordinary oval arc spiral flat"),
    "o_width": ("Urinal", "Inside width", "cm", 15, 60, 0.5, 34, "ordinary"),
    "o_depth": ("Urinal", "Inside depth", "cm", 10, 45, 0.5, 30, "ordinary"),
    "o_floor": ("Urinal", "Bottom height", "cm", 5, 80, 0.5, 42, "ordinary"),
    "o_round": ("Urinal", "Corner roundness", "cm", 1, 14, 0.5, 6, "ordinary"),
    "o_tilt": ("Urinal", "Back wall leans away", "°", -30, 45, 1, 0, "ordinary"),
    "e_y1": ("Urinal", "Point 1: depth inside", "cm", -30, 30, 0.5, -5, "oval"),
    "e_z1": ("Urinal", "Point 1: height", "cm", 30, 130, 0.5, 88.8, "oval"),
    "e_y2": ("Urinal", "Point 2: depth inside", "cm", -20, 40, 0.5, 12, "oval"),
    "e_z2": ("Urinal", "Point 2: height", "cm", 5, 120, 0.5, 28, "oval"),
    "e_len": ("Urinal", "Oval length", "cm", 20, 130, 0.5, 72, "oval"),
    "e_side": ("Urinal", "Stretch sideways (1 = true oval)", "×", 0.5, 2, 0.05, 1, "oval"),
    "a_y1": ("Urinal", "Point 1: depth inside", "cm", -40, 30, 0.5, 0.5, "arc"),
    "a_z1": ("Urinal", "Point 1: height", "cm", 30, 140, 0.5, 99, "arc"),
    "a_y2": ("Urinal", "Point 2: depth inside", "cm", -20, 40, 0.5, 20, "arc"),
    "a_z2": ("Urinal", "Point 2: height", "cm", 5, 120, 0.5, 17, "arc"),
    "a_len": ("Urinal", "Oval length", "cm", 20, 150, 0.5, 97, "arc"),
    "a_side": ("Urinal", "Stretch sideways (1 = true oval)", "×", 0.5, 2, 0.05, 1.6, "arc"),
    "a_lean": ("Urinal", "Upper wall leans away", "°", -30, 30, 0.5, -1, "arc"),
    "a_point": ("Urinal", "Pointed back (0 = round)", "×", 0, 3, 0.05, 2.5, "arc"),
    "a_round": ("Urinal", "Pointed back turns round below", "cm", 0, 90, 0.5, 0, "arc"),
    "s_angle": ("Urinal", "Spiral angle", "°", 10, 70, 1, 30, "spiral"),
    "s_depth": ("Urinal", "Inside depth", "cm", 10, 45, 0.5, 35, "spiral"),
    "s_floor": ("Urinal", "Bottom height", "cm", 5, 80, 0.5, 15, "spiral"),
    "h_angle": ("Urinal", "Curve angle", "°", 10, 60, 1, 30, "horn"),
    "h_depth": ("Urinal", "Inside depth", "cm", 10, 45, 0.5, 35, "horn"),
    "h_height": ("Urinal", "Designed for stream height", "cm", 40, 120, 0.5, 88.8, "horn"),
    "f_depth": ("Urinal", "Distance to wall", "cm", 5, 45, 0.5, 30, "flat"),
    "f_tilt": ("Urinal", "Wall tilt", "°", -45, 70, 1, 0, "flat"),
    "f_floor": ("Urinal", "Bottom height", "cm", 5, 80, 0.5, 42, "flat"),
    "rim": ("Urinal", "Rim curls inward", "cm", 0, 6, 0.1, 0, "ordinary oval arc spiral horn flat"),
    "rim_w": ("Urinal", "Rim curl starts this far inside", "cm", 1, 10, 0.1, 3, "ordinary oval arc spiral horn flat"),
    "thick": ("Urinal", "Ceramic thickness", "cm", 0.8, 6, 0.1, 2.2, "ordinary oval arc spiral horn flat"),
    "m_width": ("Urinal", "Stretch width", "%", 50, 170, 1, 100, "models"),
    "m_depth": ("Urinal", "Stretch depth", "%", 50, 170, 1, 100, "models"),
    "m_height": ("Urinal", "Stretch height", "%", 50, 170, 1, 100, "models"),
    "m_tilt": ("Urinal", "Lean back", "°", -30, 30, 1, 0, "models"),
    "duration": ("Simulation", "Length of test", "s", 0.2, 5, 0.1, 1, ALL),
    "detail": ("Simulation", "Water grain (smaller = finer, slower)", "mm", 0.9, 2.4, 0.1, 1.2, ALL),
}
SHAPES = {"ordinary": "Ordinary", "oval": "Oval", "arc": "Oval arc", "spiral": "Spiral", "horn": "Horn", "flat": "Flat wall"}
LIPS = {"ordinary": 60, "oval": 60, "arc": 62, "spiral": 43, "horn": 0, "flat": 45}
TOP = 1.30


def load_models():
    """Add every imported 3D model as a shape. Safe to call again after adding one."""
    new = found()
    for k in [k for k in SHAPES if k.startswith("m_") and k not in new]:
        del SHAPES[k]
    SHAPES.update(new)
    for k in ("m_width", "m_depth", "m_height", "m_tilt"):
        SETTINGS[k] = (*SETTINGS[k][:7], " ".join(["models", *new]))


load_models()


def defaults(shape="oval"):
    return {"shape": shape, **{k: v[6] for k, v in SETTINGS.items()}, "lip": LIPS.get(shape, 60)}


def clean(p):
    """Keep every value inside its limits."""
    q = defaults(p.get("shape") if p.get("shape") in SHAPES else "oval")
    for k, v in SETTINGS.items():
        try:
            x = float(p.get(k, q[k]))
            q[k] = min(max(x, 0 if k == "lip" else v[3]), v[4]) if np.isfinite(x) else q[k]
        except (TypeError, ValueError):
            pass
    return q


def outlet(p):
    """Where the stream starts. The published study's height, scaled to this person."""
    return np.array([p["side"] / 100, -p["gap"] / 100, 0.866 * p["stature"] / 175.6 + p["outlet"] / 100])


def smin(*v, k):
    v = np.stack(v)
    m = v.min(axis=0)
    return m - k * np.log(np.exp(-(v - m) / k).sum(axis=0))


def make(p):
    return Model(p) if p["shape"].startswith("m_") else Shape(p)


class Shape:
    """free(p) is positive in the open space and zero on the wall."""

    def __init__(self, p):
        self.p, self.kind = p, p["shape"]
        c = {k: (v / 100 if SETTINGS.get(k, (0, 0, ""))[2] == "cm" else v) for k, v in p.items()}
        self.up, self.lip, self.T = c["raise"], (c["lip"] + c["raise"]) if self.kind != "horn" else 0.0, c["thick"]
        self.top = TOP
        if self.kind == "oval":
            self.f1, self.f2 = np.array([0, c["e_y1"], c["e_z1"]]), np.array([0, c["e_y2"], c["e_z2"]])
            # An oval must be longer than the distance between its two points.
            self.a = max(c["e_len"] / 2, np.linalg.norm(self.f1 - self.f2) / 2 + 0.02)
        if self.kind == "arc":
            f1, f2 = np.array([0, c["a_y1"], c["a_z1"]]), np.array([0, c["a_y2"], c["a_z2"]])
            half = np.linalg.norm(f1 - f2) / 2
            self.f1, self.f2, self.a = f1, f2, max(c["a_len"] / 2, half + 0.02)
            # Height where the oval is deepest. Above it the wall carries on straight, so the top stays open.
            u, b2 = (f2 - f1)[1:] / max(2 * half, 1e-9), self.a**2 - half**2
            m = self.a**2 * np.outer(u, u) + b2 * (np.eye(2) - np.outer(u, u))
            self.zc = (f1[2] + f2[2]) / 2 + m[1, 0] / np.sqrt(m[0, 0])
        if self.kind == "horn":
            R, crit = c["h_depth"] + 0.05, np.radians(c["h_angle"])
            r, drop = np.linspace(R, 0.004, 3000), np.zeros(3000)
            for i in range(1, len(r)):
                drop[i] = drop[i - 1] + np.tan(np.clip(np.arctan2(2 * drop[i - 1], r[i - 1]) - crit, -1.45, 1.45)) * (r[i] - r[i - 1])
            self.r, self.drop, self.R = r[::-1], np.clip(drop[::-1], -0.6, 1.2), R
        self.c = c

    def curl(self, depth):
        """How far the rim reaches inward: a quarter ellipse that turns running water back."""
        w = self.c["rim_w"]
        t = np.clip(1 - depth / w, 0, 1)
        return self.c["rim"] * (1 - np.sqrt(1 - t * t))

    def free(self, q, h=1e-4):
        f = self.wall(q)
        if self.c["rim"] <= 0:
            return f
        near = (q[:, 1] < self.c["rim_w"]) & (q[:, 1] > -0.02)
        r = q[near]
        slope = np.sqrt(sum(((self.wall(r + h * e) - self.wall(r - h * e)) / (2 * h)) ** 2 for e in np.eye(3)))
        f[near] -= self.curl(r[:, 1]) * slope
        if self.lip > 0:  # the front lip curls the same way
            f = np.minimum(f, np.maximum(q[:, 1] - self.curl(self.lip - q[:, 2]), q[:, 2] - self.lip))
        return f

    def wall(self, q):
        """The shape without its rim."""
        c, x, y, z = self.c, q[:, 0], q[:, 1], q[:, 2] - self.up
        if self.kind == "ordinary":
            t = np.radians(c["o_tilt"])
            back = (c["o_depth"] - y) * np.cos(t) + (z - c["o_floor"]) * np.sin(t)
            return smin(back, c["o_width"] / 2 - np.abs(x), z - c["o_floor"], 1.14 - z, k=c["o_round"] / 4)
        if self.kind == "flat":
            t = np.radians(c["f_tilt"])
            back = (c["f_depth"] - y) * np.cos(t) + (z - c["f_floor"]) * np.sin(t)
            return smin(back, z - c["f_floor"], k=0.008)
        if self.kind == "oval":
            u = np.stack([x / c["e_side"], y, z], 1)
            return self.a - (np.linalg.norm(u - self.f1, axis=1) + np.linalg.norm(u - self.f2, axis=1)) / 2
        if self.kind == "arc":
            over = np.maximum(z - self.zc, 0)
            point = c["a_point"]
            if c["a_round"] > 0:  # fades over the 15 cm under that height
                t = np.clip((z - c["a_round"]) / 0.15 + 1, 0, 1)
                point = point * t * t * (3 - 2 * t)
            y = y - over * np.tan(np.radians(c["a_lean"])) + point * (np.hypot(x, 0.012) - 0.012)
            u = np.stack([x / c["a_side"], y, z - over], 1)
            f = self.a - (np.linalg.norm(u - self.f1, axis=1) + np.linalg.norm(u - self.f2, axis=1)) / 2
            return smin(f, 1.14 - z, k=0.006)
        if self.kind == "spiral":
            r, ang = np.hypot(x, y + 0.05), np.abs(np.arctan2(x, y + 0.05))
            wall = (c["s_depth"] + 0.05) * np.exp(-ang / np.tan(np.radians(c["s_angle"]))) - r
            return smin(wall, z - c["s_floor"], 1.14 - z, k=0.01)
        r = np.hypot(x, y + 0.05)
        return smin(z - c["h_height"] + np.interp(r, self.r, self.drop), self.R - r, 1.14 - z, k=0.006)


def grid(lo, hi, step):
    ax = [np.arange(a, b + step / 2, step) for a, b in zip(lo, hi)]
    return ax, np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)


def drain(shape):
    """The lowest open point inside, or None if there is no space."""
    if isinstance(shape, Model):
        return None  # found together with its walls
    _, q = grid((-0.02, 0.005, 0.0), (0.02, 0.45, TOP), 0.01)
    q = q[shape.free(q) > 0]
    if not len(q):
        return None
    low = q[q[:, 2] < q[:, 2].min() + 0.006]
    return low.mean(0)


def ceramic(shape, step=0.0075):
    """The solid body as a smooth surface: points, triangles, outward directions."""
    if isinstance(shape, Model):
        return shape.surface()
    from skimage.measure import marching_cubes

    T = shape.T
    lo, hi = (-0.38, -T - 0.02, -0.02), (0.38, 0.54, TOP + 0.03)
    ax, q = grid(lo, hi, step)
    size = [len(a) for a in ax]

    def distance(f):
        f = f.reshape(size)
        slope = np.sqrt(sum(g**2 for g in np.gradient(f, step)))
        return np.clip(f / np.maximum(slope, 0.05), -0.2, 0.2).ravel()

    d, z, y = distance(shape.free(q)), q[:, 2], q[:, 1]
    plain = distance(shape.wall(q)) if shape.c["rim"] > 0 else d
    # The front panel stands in front of the opening, below the lip, with a rounded edge.
    front = -T / (1 + np.exp(np.clip((z - shape.lip) / 0.004, -50, 50)))
    limits = [plain + T, y - front, TOP - z, z - 0.005]
    if shape.kind == "flat":
        limits.append(0.30 - np.abs(q[:, 0]))
    # The outer skin needs the opening closed in y, but the oval may reach past the wall.
    body = smin(*limits, k=0.003)
    hollow = np.minimum(d, np.maximum(y, z - shape.lip))
    f = smin(body, -hollow, k=0.003).reshape(size)
    f[[0, -1]] = f[:, [0, -1]] = f[:, :, [0, -1]] = -0.01
    if f.max() <= 0:
        return np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 3))
    v, t, n, _ = marching_cubes(f, 0.0, spacing=(step,) * 3, gradient_direction="ascent")
    return v + np.array(lo), t, n

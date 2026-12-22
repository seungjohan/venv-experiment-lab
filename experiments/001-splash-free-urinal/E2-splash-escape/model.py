"""Splash model: urinal shapes, a falling stream, and the drops it throws off.

Units: metres, seconds. x = left/right, y = into the urinal, z = up from the floor.
The opening of the urinal is the plane y = 0; the person stands at y < 0.
"""

from dataclasses import dataclass

import numpy as np

G = 9.81
CRITICAL = np.radians(30)


def outlet_height(stature):
    """Height of the stream's starting point.

    Scaled from the published study's 0.866 m for a median US man, taken as 1.756 m tall.
    """
    return 0.866 * stature / 1.756


@dataclass
class Splash:
    """Assumptions about the drops. Varied in run.py to see if the ranking survives."""

    # Splash falls to 5% of the 90-degree value at 30 degrees (published model).
    exponent: float = np.log(0.05) / np.log(0.5)
    # Share of the speed into the wall that a drop leaves with. The first version used
    # 0.1 to 0.6 and let nothing out of an ordinary urinal, which contradicts real tests.
    normal: tuple = (0.1, 1.2)
    tangent: tuple = (0.5, 1.0)  # share of the speed along the wall that is kept
    spread: float = 0.5  # sideways scatter, as a share of the speed into the wall


class Shape:
    lip = 0.60
    top = 1.15

    def free(self, p):
        """Positive inside the open space, zero on the wall."""
        raise NotImplementedError


def smooth_min(*values, k=0.012):
    v = np.stack(values)
    m = v.min(axis=0)
    return m - k * np.log(np.exp(-(v - m) / k).sum(axis=0))


class FlatWall(Shape):
    name = "Flat wall"
    half_width = 0.18

    def free(self, p):
        return smooth_min(0.30 - p[:, 1], p[:, 2] - 0.42)


class Ordinary(Shape):
    name = "Ordinary urinal"

    def free(self, p):
        x, y, z = p.T
        return smooth_min(0.30 - y, 0.17 - np.abs(x), z - 0.42)


class Oval(Shape):
    """Every wall point has the same total distance to two points, f1 and f2."""

    name = "Oval"

    def __init__(self, f1, f2, a, name="Oval"):
        self.f1, self.f2, self.a, self.name = np.array(f1), np.array(f2), a, name
        self.c = np.linalg.norm(self.f1 - self.f2) / 2
        self.b = np.sqrt(max(a * a - self.c**2, 0))
        axis = (self.f2 - self.f1) / (2 * self.c)
        mid = (self.f1 + self.f2) / 2
        reach = np.sqrt((a * axis) ** 2 + self.b**2 * (1 - axis**2))
        self.depth, self.bottom = mid[1] + reach[1], mid[2] - reach[2]

    def free(self, p):
        d = np.linalg.norm(p - self.f1, axis=1) + np.linalg.norm(p - self.f2, axis=1)
        return self.a - d / 2


class OpenOval(Oval):
    """The oval's lower half, with its widest section carried straight up."""

    def __init__(self, f1, f2, a, name="Oval, open top"):
        super().__init__(f1, f2, a, name)
        z = np.linspace(self.bottom, self.bottom + 1, 800)
        y = np.linspace(-0.2, 0.36, 300)
        Y, Z = np.meshgrid(y, z)
        inside = super().free(np.stack([0 * Y.ravel(), Y.ravel(), Z.ravel()], 1)).reshape(Y.shape) > 0
        self.zc = z[np.where(inside, Y, -9).max(axis=1).argmax()]

    def free(self, p):
        return super().free(np.column_stack([p[:, :2], np.minimum(p[:, 2], self.zc)]))


class Spiral(Shape):
    """Logarithmic spiral seen from above: a level stream meets it at 30 degrees."""

    name = "Spiral"
    lip = 0.43

    def __init__(self, gap, depth=0.35):
        self.gap, self.B = gap, depth + gap

    def free(self, p):
        x, y, z = p[:, 0], p[:, 1] + self.gap, p[:, 2]
        r, angle = np.hypot(x, y), np.abs(np.arctan2(x, y))
        return np.minimum(self.B * np.exp(-angle / np.tan(CRITICAL)) - r, z - 0.15)


class Horn(Shape):
    """Side curve that every level stream, fast or slow, meets at 30 degrees."""

    name = "Horn"
    lip = 0.0  # its own curve forms the lip

    def __init__(self, gap, height, depth=0.35):
        self.gap, self.height, self.R = gap, height, depth + gap
        r = np.linspace(self.R, 0.004, 4000)
        drop = np.zeros_like(r)
        for i in range(1, len(r)):
            stream = np.arctan2(2 * drop[i - 1], r[i - 1])
            drop[i] = drop[i - 1] + np.tan(stream - CRITICAL) * (r[i] - r[i - 1])
        self.r, self.drop = r[::-1], drop[::-1]

    def free(self, p):
        r = np.hypot(p[:, 0], p[:, 1] + self.gap)
        return np.minimum(
            p[:, 2] - self.height + np.interp(r, self.r, self.drop), self.R - r
        )


def normals(shape, p, h=1e-5):
    g = np.stack(
        [shape.free(p + h * e) - shape.free(p - h * e) for e in np.eye(3)], axis=1
    )
    return g / np.linalg.norm(g, axis=1, keepdims=True)


HIT, ESCAPED, FLYING = 0, 1, 2


def fly(shape, p0, v0, gravity=G, dt=0.002, tmax=1.2, keep=None):
    """Move drops until they hit the wall or leave. Returns state, place, velocity."""
    g = np.array([0, 0, -gravity])
    state = np.full(len(p0), FLYING)
    end, vend = p0.copy(), v0.copy()
    active = np.arange(len(p0))
    path = [p0.copy()] if keep else None
    for step in range(1, int(tmax / dt) + 1):
        t = step * dt
        p = p0[active] + v0[active] * t + g * t * t / 2
        out_front = p[:, 1] < 0
        below_lip = out_front & ((p[:, 2] < shape.lip) | (shape.free(p) <= 0))
        out = (out_front & ~below_lip) | (p[:, 2] > shape.top)
        if hasattr(shape, "half_width"):
            out |= np.abs(p[:, 0]) > shape.half_width
        hit = ~out & (below_lip | (shape.free(p) <= 0))
        if hit.any():
            who = active[hit]
            lo, hi = np.full(len(who), t - dt), np.full(len(who), t)
            for _ in range(18):
                mid = (lo + hi) / 2
                q = p0[who] + v0[who] * mid[:, None] + g * mid[:, None] ** 2 / 2
                inside = (shape.free(q) > 0) & (q[:, 1] >= 0)
                lo, hi = np.where(inside, mid, lo), np.where(inside, hi, mid)
            end[who] = p0[who] + v0[who] * lo[:, None] + g * lo[:, None] ** 2 / 2
            vend[who] = v0[who] + g * lo[:, None]
            state[who] = HIT
        if out.any():
            who = active[out]
            end[who], state[who] = p[out], ESCAPED
            vend[who] = v0[who] + g * t
        active = active[~(hit | out)]
        if keep:
            now = end.copy()
            now[active] = p[~(hit | out)]
            path.append(now)
        if not len(active):
            break
    return state, end, vend, path


def stream_start(height, gap, speed, pitch, yaw):
    """Follow each stream to the opening. Returns place and velocity there."""
    v = np.stack(
        [
            speed * np.cos(pitch) * np.sin(yaw),
            speed * np.cos(pitch) * np.cos(yaw),
            speed * np.sin(pitch),
        ],
        axis=1,
    )
    t = np.maximum(gap, 0) / v[:, 1]
    p = np.zeros_like(v)
    p[:, 1], p[:, 2] = -gap, height
    p = p + v * t[:, None]
    p[:, 2] -= G * t * t / 2
    p[:, 1] = np.maximum(p[:, 1], 1e-6)
    v[:, 2] -= G * t
    return p, v


def splash(shape, height, gap, speed, pitch, yaw, rule=Splash(), drops=150, seed=1):
    """Return per-stream: missed?, impact angle, splash made, share of it escaping."""
    rng = np.random.default_rng(seed)
    p, v = stream_start(height, gap, speed, pitch, yaw)
    missed = (p[:, 2] < shape.lip) | (shape.free(p) <= 0)
    state, hit, vh, _ = fly(shape, p, v)
    missed |= state != HIT
    n = normals(shape, hit)
    into = -np.einsum("ij,ij->i", vh, n)
    size = np.linalg.norm(vh, axis=1)
    angle = np.arcsin(np.clip(into / size, 0, 1))
    made = np.sin(angle) ** rule.exponent

    k = np.repeat(np.arange(len(p)), drops)
    N = n[k]
    along = vh[k] + into[k][:, None] * N
    noise = rng.normal(size=(len(k), 3))
    noise -= np.einsum("ij,ij->i", noise, N)[:, None] * N
    out = (
        rng.uniform(*rule.tangent, len(k))[:, None] * along
        + (rng.uniform(*rule.normal, len(k)) * into[k])[:, None] * N
        + rule.spread * into[k][:, None] * noise
    )
    s, land, _, _ = fly(shape, hit[k] + 1e-4 * N, out)
    escaped = (s == ESCAPED).reshape(-1, drops).mean(axis=1)
    return dict(missed=missed, angle=angle, made=made, escaped=escaped, hit=hit,
                land=land, state=s, out=out, n=n, start=p, v=v)

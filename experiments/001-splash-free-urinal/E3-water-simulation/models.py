"""Any sealed 3D model as a test shape. add_model.py puts models here; the lab picks them up.

Axes as everywhere: x right, y into the urinal, z up, metres. The front faces -y (Blender's front view).
"""

from pathlib import Path

import numpy as np

FOLDER = Path(__file__).parent / "models"
FRONT = 0.01  # the model's foremost point sits this far behind the opening plane
BAND = 0.04  # distances are exact up to here, which is all the water needs


def found():
    return {"m_" + f.stem: str(np.load(f)["label"]) for f in sorted(FOLDER.glob("*.npz"))}


def open_edges(t):
    """How many triangle edges have no neighbour. A sealed model has none."""
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]).astype(np.int64)
    k = int(t.max()) + 1
    a, b = np.unique(e[:, 0] * k + e[:, 1], return_counts=True), np.unique(e[:, 1] * k + e[:, 0], return_counts=True)
    both, i, j = np.intersect1d(a[0], b[0], return_indices=True)
    return int(len(e) - np.minimum(a[1][i], b[1][j]).sum())


class Model:
    lip = -1.0  # the lip is part of the model itself

    def __init__(self, p):
        f = np.load(FOLDER / (p["shape"][2:] + ".npz"))
        self.t = f["t"]
        v = f["v"] * np.array([p["m_width"], p["m_depth"], p["m_height"]]) / 100
        low = f["v"][:, 2].min()
        v[:, 2] += low * (1 - p["m_height"] / 100)  # stretching keeps the bottom where it was
        a, mid = np.radians(p["m_tilt"]), v[:, 2].mean()
        y, z = v[:, 1].copy(), v[:, 2] - mid
        v[:, 1], v[:, 2] = y * np.cos(a) + z * np.sin(a), z * np.cos(a) - y * np.sin(a) + mid + p["raise"] / 100
        v[:, 0] -= (v[:, 0].min() + v[:, 0].max()) / 2
        v[:, 1] += FRONT - v[:, 1].min()
        self.v, self.low = v, None

    def surface(self):
        v, t = self.v, self.t
        n = np.zeros_like(v)
        face = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        for k in range(3):
            np.add.at(n, t[:, k], face)
        return v, t, n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]

    def solid(self, ax):
        """Which grid points are inside the material: count surfaces crossed on the way up."""
        tri = self.v[self.t]
        step = ax[0][1] - ax[0][0]
        o = np.array([ax[0][0] + 1.3e-6, ax[1][0] + 1.7e-6])  # off the grid, so no ray runs along an edge
        size = [len(a) for a in ax]
        lo = np.maximum(np.ceil((tri[:, :, :2].min(1) - o) / step).astype(int), 0)
        hi = np.minimum(np.floor((tri[:, :, :2].max(1) - o) / step).astype(int), [size[0] - 1, size[1] - 1])
        n = np.maximum(hi - lo + 1, 0)
        many = n[:, 0] * n[:, 1]
        i = np.repeat(np.arange(len(tri)), many)
        k = np.arange(len(i)) - np.repeat(np.cumsum(many) - many, many)
        cx, cy = lo[i, 0] + k // n[i, 1], lo[i, 1] + k % n[i, 1]
        px, py = o[0] + cx * step, o[1] + cy * step
        A, B, C = tri[i, 0], tri[i, 1], tri[i, 2]
        area = (B[:, 0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1]) * (C[:, 0] - A[:, 0])
        ok = area != 0
        area = np.where(ok, area, 1)
        b = ((px - A[:, 0]) * (C[:, 1] - A[:, 1]) - (py - A[:, 1]) * (C[:, 0] - A[:, 0])) / area
        c = ((B[:, 0] - A[:, 0]) * (py - A[:, 1]) - (B[:, 1] - A[:, 1]) * (px - A[:, 0])) / area
        ok &= (b >= 0) & (c >= 0) & (b + c <= 1)
        z = A[:, 2] + b * (B[:, 2] - A[:, 2]) + c * (C[:, 2] - A[:, 2])
        at = np.clip(np.ceil((z - ax[2][0]) / step).astype(int), 0, size[2])
        turn = np.zeros((size[0], size[1], size[2] + 1), int)
        np.add.at(turn, (cx[ok], cy[ok], at[ok]), -np.sign(area[ok]).astype(int))
        return np.cumsum(turn, 2)[:, :, :-1] != 0

    def distance(self, q):
        """Distance from each point to the surface, exact near it."""
        from scipy.spatial import cKDTree

        tri = self.v[self.t]
        e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
        long = np.max([np.linalg.norm(e, axis=1) for e in (e1, e2, e1 - e2)], 0)
        cuts = np.clip(np.ceil(long / 0.003).astype(int), 1, 400)
        pts, who = [], []
        for m in np.unique(cuts):  # points spread over every triangle
            f = np.nonzero(cuts == m)[0]
            a, b = np.meshgrid(np.arange(m + 1), np.arange(m + 1), indexing="ij")
            keep = a + b <= m
            a, b = (a[keep] / m)[None, :, None], (b[keep] / m)[None, :, None]
            pts.append((tri[f, 0][:, None] + a * e1[f][:, None] + b * e2[f][:, None]).reshape(-1, 3))
            who.append(np.repeat(f, a.shape[1]))
        pts, who = np.concatenate(pts), np.concatenate(who)
        d, j = cKDTree(pts).query(q, distance_upper_bound=BAND, workers=-1)
        r = np.full(len(q), BAND)
        near = np.isfinite(d)
        f = who[j[near]]
        n = np.cross(e1[f], e2[f])
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-15)[:, None]
        flat = np.abs(((q[near] - pts[j[near]]) * n).sum(1))
        side = np.sqrt(np.maximum(d[near] ** 2 - flat**2, 0))
        r[near] = np.where(side < 0.003, flat, d[near])  # beside the nearest point: height above its triangle
        return r

    def volume(self, ax):
        """Signed distance (positive in air) and zones: 0 outside, 1 inside the bowl, 2 material."""
        from scipy.ndimage import label

        size = [len(a) for a in ax]
        solid = self.solid(ax)
        d = self.distance(np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)).reshape(size)
        left = np.logical_or.accumulate(solid, 0)
        right = np.logical_or.accumulate(solid[::-1], 0)[::-1]
        parts, count = label(~solid & left & right)  # air with material on both sides
        zone = np.where(solid, 2, 0)
        if count:
            bowl = parts == 1 + np.argmax(np.bincount(parts.ravel())[1:])
            above = np.logical_or.accumulate(bowl, 2) & ~solid  # drops over the bowl can still fall back in
            zone[above | bowl] = 1
            i = np.argwhere(bowl)
            i = i[i[:, 2] == i[:, 2].min()]
            self.low = np.array([ax[k][0] + (ax[k][1] - ax[k][0]) * i[:, k].mean() for k in range(3)])
        return np.where(solid, -d, d), zone

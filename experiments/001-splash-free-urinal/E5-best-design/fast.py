"""Fast score for a design: where does each stream hit, at what angle, and how much splash is that?"""

import sys
from pathlib import Path

import numpy as np
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "E3-water-simulation"), str(ROOT / "E2-splash-escape")]
from model import HIT, fly, normals, stream_start  # noqa: E402
from shapes import SETTINGS, Shape, clean, defaults  # noqa: E402

PEOPLE = {"stature": (160, 200), "gap": (0, 12), "speed": (1.0, 2.5), "pitch": (-30, 10), "yaw": (-15, 15)}
DESIGN = {"e_y1": (-30, 15), "e_z1": (60, 130), "e_y2": (-5, 30), "e_z2": (10, 70), "e_len": (50, 130), "e_side": (0.8, 1.6), "lip": (43, 65)}
# Part of an oval: its lower curve, a leaning wall above, and a back that can come to a rounded point.
ARC = {"a_y1": (-40, 15), "a_z1": (60, 140), "a_y2": (-10, 35), "a_z2": (10, 70), "a_len": (50, 150), "a_side": (0.7, 1.8), "a_lean": (-25, 25), "a_point": (0, 2.5), "lip": (43, 65)}
FAMILIES = {"oval": DESIGN, "arc": ARC}
MISS = 1.0  # a stream that misses counts like a head-on splash


def crowd(n=256, seed=0):
    """n random streams spread evenly over all people and aims."""
    q = qmc.scale(qmc.Sobol(len(PEOPLE), seed=seed).random(n), *zip(*PEOPLE.values()))
    return dict(zip(PEOPLE, q.T))


def streams(shape, c):
    """Per stream: missed?, impact angle (degrees), splash (0 to 1), place."""
    h = 0.866 * c["stature"] / 175.6
    p, v = stream_start(h, c["gap"] / 100, c["speed"], np.radians(c["pitch"]), np.radians(c["yaw"]))
    missed = (p[:, 2] < shape.lip) | (shape.free(p) <= 0)
    state, hit, vh, _ = fly(shape, p, v, dt=0.004)
    missed |= state != HIT
    front = hit[:, 1] < 0.002  # the back of the front panel
    n = normals(shape, hit)
    n[front] = [0, 1, 0]
    s = np.clip(-(vh * n).sum(1) / np.linalg.norm(vh, axis=1), 0, 1)
    return missed, np.degrees(np.arcsin(s)), np.where(missed, MISS, s ** (np.log(0.05) / np.log(0.5))), hit


def usable(shape, floor=0.10):
    """0 if people could use it, otherwise how far it breaks the rules (metres)."""
    y, z = np.linspace(0, 0.6, 121), np.linspace(0.02, 1.3, 129)
    x = np.linspace(0, 0.4, 81)
    X, Z = np.meshgrid(x, np.linspace(0.76, 1.0, 13))
    open_ = shape.free(np.column_stack([X.ravel(), 0 * X.ravel(), Z.ravel()])).reshape(X.shape) > 0
    wide = np.where(open_, X, 0).max(1).min() if open_[:, 0].all() else 0
    Y, Z = np.meshgrid(y, z)
    inside = shape.free(np.column_stack([0 * Y.ravel(), Y.ravel(), Z.ravel()])).reshape(Y.shape) > 0
    deep, low = np.where(inside, Y, 0).max(), Z[inside].min() if inside.any() else 0
    return max(0.14 - wide, 0) + max(deep - 0.36, 0) + max(floor - low, 0)


def score(p, c, floor=0.10):
    """Average splash in %, with misses counted as head-on splash."""
    shape = Shape(p)
    m, a, s, _ = streams(shape, c)
    return dict(score=100 * s.mean(), missed=100 * m.mean(), made=100 * s[~m].mean() if (~m).any() else 100.0, angle=a[~m].mean() if (~m).any() else 90.0, breaks=usable(shape, floor))

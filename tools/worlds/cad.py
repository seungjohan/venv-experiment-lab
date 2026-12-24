"""Turn a build123d part (millimetres) into a sealed triangle mesh (metres)."""

import numpy as np


def mesh(part, fine=0.1, turn=0.1):
    """Points and triangles, with the shared edges of neighbouring faces joined."""
    v, t = part.tessellate(fine, turn)
    v = np.array([tuple(p) for p in v], float).reshape(-1, 3)
    _, first, same = np.unique(np.round(v, 4), axis=0, return_index=True, return_inverse=True)
    t = same.reshape(-1)[np.array(t, int).reshape(-1, 3)]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])]
    return v[first] / 1000, t

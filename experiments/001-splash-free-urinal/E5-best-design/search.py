"""Find the best designs with the fast model. Run: uv run python search.py oval   (or arc; writes found-*.json)

uv run python search.py arc 24   keep the bottom at least 24 cm above the floor"""

import json
import sys
from multiprocessing import Pool

import numpy as np
from scipy.optimize import differential_evolution

from fast import FAMILIES, clean, crowd, defaults, score

CROWD = crowd(128)
KIND = sys.argv[1] if len(sys.argv) > 1 else "oval"
FLOOR = float(sys.argv[2]) / 100 if len(sys.argv) > 2 else 0.10  # lowest allowed bottom
NAME = KIND + (f"-floor{sys.argv[2]}" if len(sys.argv) > 2 else "")
DESIGN = FAMILIES[KIND]


def design(q):
    return clean({**defaults(KIND), **dict(zip(DESIGN, q))})


def cost(q):
    r = score(design(q), CROWD, FLOOR)
    return r["score"] + 1000 * r["breaks"]


def hunt(seed):
    log = []
    r = differential_evolution(cost, list(DESIGN.values()), popsize=8, maxiter=70, tol=1e-4, seed=seed, polish=False, callback=lambda x, convergence: log.append(cost(x)))
    return dict(seed=seed, cost=r.fun, tried=r.nfev, x=[round(float(v), 2) for v in r.x], history=[round(v, 3) for v in log[::5]])


if __name__ == "__main__":
    new = crowd(1024, seed=99)  # streams the search did not use
    with Pool(3) as pool:
        best = sorted(pool.map(hunt, (1, 2, 3)), key=lambda r: r["cost"])
    out = {}
    for i, r in enumerate(best):
        out[f"best {i + 1}"] = dict(design=dict(shape=KIND) | {k: v for k, v in zip(DESIGN, r["x"])}, search=r, check=score(design(r["x"]), new, FLOOR))
    for s in ("oval", "arc", "horn", "spiral", "ordinary", "flat"):
        out[s] = dict(design=dict(shape=s), check=score(clean(defaults(s)), new))
    out["oval, 6 cm higher"] = dict(design={"shape": "oval", "raise": 6}, check=score(clean({**defaults("oval"), "raise": 6}), new))
    json.dump(out, open(f"found-{NAME}.json", "w"), indent=1, default=float)
    for k, v in out.items():
        print(f"{k:18s}", " ".join(f"{a} {b:.2f}" for a, b in v["check"].items()), v["design"], v.get("search", {}).get("tried", ""), v.get("search", {}).get("cost", ""))

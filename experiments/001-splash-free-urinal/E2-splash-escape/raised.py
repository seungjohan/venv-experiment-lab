"""Follow-up: mount the same oval higher so tall people can use it. Adds to results.json."""

import json

from model import Oval, outlet_height
from run import GAP, H, score, shapes_from

res = json.load(open("results.json"))
base = shapes_from(res)[2]
res["raised_oval"] = {}
for cm in (0, 3, 6, 9, 12):
    up = cm / 100
    o = Oval((0, -GAP, H + up), base.f2 + [0, 0, up], base.a)
    res["raised_oval"][cm] = {int(100 * t): score(o, outlet_height(t)) for t in (1.6, 1.7, 1.8, 1.9, 2.0)}
    print(f"raised {cm:2d} cm:", " | ".join(f"{k}: {v['total']:.2f} miss {v['missed']:.0f}%" for k, v in res["raised_oval"][cm].items()))
json.dump(res, open("results.json", "w"), indent=1)

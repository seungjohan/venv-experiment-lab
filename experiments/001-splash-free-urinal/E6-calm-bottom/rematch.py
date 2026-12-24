"""Every design again, with a realistic stream and friction that follows the film's thickness.

uv run python rematch.py run 0 4   streams 0 to 3
uv run python rematch.py report"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E5-best-design"))
from finals import KEEP, finalists, simulate, stream  # noqa: E402

DESIGNS = finalists()
DESIGNS["best arc, 4 cm drain"] = DESIGNS["best arc"] | {"drain_r": 4}

if sys.argv[1] == "run":
    a, b = int(sys.argv[2]), int(sys.argv[3])
    with (HERE / f"rematch-{a}-{b}.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["design", "stream", *stream(0), *KEEP])
        for i in range(a, b):
            for name, d in DESIGNS.items():
                r = simulate(d, stream(i), width=4, duration=1.2)
                w.writerow([name, i, *stream(i).values(), *(r[k] for k in KEEP)])
                f.flush()
                print(i, name, " ".join(f"{k} {r[k] or 0:.2f}" for k in KEEP), f"full={r['full']}", flush=True)
else:
    rows = {}
    for file in sorted(HERE.glob("rematch-*.csv")):
        for r in csv.DictReader(file.open()):
            rows[r["design"], int(r["stream"])] = {k: float(r[k] or "nan") for k in KEEP}
    ids = [i for i in range(16) if all((n, i) in rows for n in DESIGNS)]
    pick = np.random.default_rng(0).integers(0, len(ids), (20000, len(ids)))
    get = lambda n, k: np.array([rows[n, i][k] for i in ids])  # noqa: E731
    total = {n: get(n, "made") + get(n, "missed") for n in DESIGNS}
    print(f"{len(ids)} streams, the same for every design")
    for n in sorted(DESIGNS, key=lambda n: total[n].mean()):
        d = total[n] - total["ordinary"]
        lo, hi = np.percentile(d[pick].mean(1), [2.5, 97.5])
        print(f"{n:21s} total {total[n].mean():6.2f} = landing {get(n, 'hit').mean():5.2f} + bottom {get(n, 'low').mean():5.2f} + missed {get(n, 'missed').mean():5.2f} | out {get(n, 'out').mean():.3f} | against ordinary {d.mean():+6.2f} ({lo:+.2f} to {hi:+.2f}), lower in {(d < 0).sum()}")

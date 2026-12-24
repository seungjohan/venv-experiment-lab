"""Judge the finalists with E3's real water simulation, all against the same new streams.

uv run python finals.py run 0 4       simulate streams 0 to 3 for every finalist (writes finals-0-4.csv)
uv run python finals.py run 0 4 arc oval   only these finalists
uv run python finals.py report        compare them all"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
from fast import clean, crowd, defaults  # noqa: E402  (also puts E3 on the path)

KEEP = ["made", "hit", "low", "out", "thrown", "ran", "missed", "angle"]


def finalists():
    """The best design of each search, and the shapes the lab already had."""
    f = {}
    for kind in ("arc", "oval", "arc-floor24"):
        file = HERE / f"found-{kind}.json"
        if not file.exists():
            continue  # that search has not finished
        f[f"best {kind}"] = json.loads(file.read_text())["best 1"]["design"] | {"shape": kind.split("-")[0]}
    return f | {s: {"shape": s} for s in ("oval", "ordinary", "m_realistic")}


def run(a, b, names):
    from lab import CAP, sim

    c, designs = crowd(16, seed=7), finalists()
    path = HERE / f"finals-{a}-{b}{'-' + '-'.join(names).replace(' ', '') if names else ''}.csv"
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["design", "stream", *c, *KEEP])
        for i in range(a, b):
            s = {k: round(float(v[i]), 2) for k, v in c.items()}
            for name, d in designs.items():
                if names and name.replace(" ", "") not in names:
                    continue
                sim.change(clean({**defaults(d["shape"]), **d, **s, "duration": 0.8, "detail": 1.2}), restart=True, playing=True)
                sim.p, sim.stats = None, {}  # so a repeated design still starts fresh
                seen, first = np.zeros(CAP, bool), []
                while not (sim.stats.get("done") or sim.error):
                    sim.tick()
                    water = sim.water
                    new = np.isin(water.s.to_numpy()[: water.n], (2, 3, 4, 7)) & ~seen[: water.n]
                    first += list(water.x.to_numpy()[: water.n][new, 2])
                    seen[: water.n] |= new
                if sim.error:
                    raise SystemExit(f"{name} {i}: {sim.error}")
                r = dict(sim.stats)
                # Split the splash: near where the stream lands, or more than 10 cm lower, where run-off is thrown up.
                start = np.concatenate(sim.origins)[:, 2] if sim.origins else np.zeros(0)
                r["low"] = r["made"] * float((start < np.median(first) - 0.1).mean()) if len(start) and first else 0.0
                r["hit"] = r["made"] - r["low"]
                w.writerow([name, i, *s.values(), *(r[k] for k in KEEP)])
                f.flush()
                print(i, name, " ".join(f"{k} {r[k] or 0:.2f}" for k in KEEP), f"full={r['full']}", flush=True)


def report():
    rows = {}
    for file in sorted(HERE.glob("finals-*.csv")):
        for r in csv.DictReader(file.open()):
            rows[r["design"], int(r["stream"])] = {k: float(r[k] or "nan") for k in KEEP}
    names = list(dict.fromkeys(n for n, _ in rows))
    ids = sorted(set.intersection(*({i for n, i in rows if n == m} for m in names)))
    pick = np.random.default_rng(0).integers(0, len(ids), (20000, len(ids)))
    print(f"{len(ids)} streams, the same for every design")
    get = lambda n, k: np.array([rows[n, i][k] for i in ids])  # noqa: E731
    # A stream that misses is as bad as anything, so the total counts misses as well as splash.
    total = {n: get(n, "made") + get(n, "missed") for n in names}
    for n in sorted(names, key=lambda n: total[n].mean()):
        d = total[n] - total["ordinary"]
        lo, hi = np.percentile(d[pick].mean(1), [2.5, 97.5])
        print(f"{n:12s} splash+missed {total[n].mean():6.2f}  made {get(n, 'made').mean():5.2f} (landing {get(n, 'hit').mean():5.2f}, lower {get(n, 'low').mean():5.2f})  missed {get(n, 'missed').mean():5.2f}  out {get(n, 'out').mean():6.3f}  angle {np.nanmean(get(n, 'angle')):4.0f}  vs ordinary {d.mean():+6.2f} ({lo:+.2f} to {hi:+.2f}), lower in {(d < 0).sum()} of {len(ids)}")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:])
    else:
        report()

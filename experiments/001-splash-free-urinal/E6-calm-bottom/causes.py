"""What throws water up at the bottom of the oval arc? One change at a time.

uv run python causes.py run NAME...   simulate these variants ("as is", "wide drain", ...)
uv run python causes.py report"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E5-best-design"))
from finals import KEEP, simulate, stream  # noqa: E402

ARC = json.loads((HERE.parent / "E5-best-design" / "found-arc.json").read_text())["best 1"]["design"]
STREAMS = (0, 5, 7)
VARIANTS = {
    "as is": {},
    "wide drain": {"drain_r": 4},
    "round bottom": {"a_round": 45},
    "more friction": {"drag": 12},
    "thin stream": {"width": 4},
}

if __name__ == "__main__":
    if sys.argv[1] == "run":
        for name in sys.argv[2:]:
            with (HERE / f"causes-{name.replace(' ', '-')}.csv").open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["variant", "stream", *KEEP])
                for i in STREAMS:
                    r = simulate(ARC, stream(i), **VARIANTS[name])
                    w.writerow([name, i, *(r[k] for k in KEEP)])
                    f.flush()
                    print(i, name, " ".join(f"{k} {r[k] or 0:.2f}" for k in KEEP), f"full={r['full']}", flush=True)
    else:
        for name in VARIANTS:
            rows = list(csv.DictReader((HERE / f"causes-{name.replace(' ', '-')}.csv").open()))
            m = {k: np.mean([float(r[k]) for r in rows]) for k in KEEP}
            print(f"{name:14s} bottom {m['low']:6.2f} ({', '.join(f'{float(r['low']):.1f}' for r in rows)})  landing {m['hit']:5.2f}  out {m['out']:.3f}  missed {m['missed']:.2f}")

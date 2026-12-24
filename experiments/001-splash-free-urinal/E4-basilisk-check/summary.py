"""Average each saved run from 36 to 60 ms. Run: python3 summary.py"""
import csv, glob, statistics as st
from pathlib import Path
O = Path(__file__).parent / "out"


def rows(f):
    keep = {}
    for l in csv.reader(open(f)):
        try: r = [float(q) for q in l[2:]]
        except ValueError: continue
        if len(r) == 8 and r[0] >= 35.9: keep[round(r[0])] = r  # a restart may repeat a moment
    return [keep[k] for k in sorted(keep)]


print("run,push/theory,push/theory(measured flow),flow in jet,flow at ring,% above 2 mm,% above 5 mm,% above 10 mm")
for a in ("90", "30"):
    for g in ("1.2", "0.9", "0.7"):
        out = [[st.mean(c) for c in list(zip(*rows(f)))[1:]] for f in sorted(O.glob(f"lab-{a}-{g}-?.csv")) if rows(f)]
        if out: print(f"lab {a} deg {g} mm x{len(out)}," + ",".join(f"{st.mean(c):.3f}+-{(max(c) - min(c)) / 2:.3f}" for c in zip(*out)))
    for l in "678":
        f = O / f"L{l}-{a}.csv"
        r = rows(f) if f.exists() else []
        if r: print(f"basilisk {a} deg {2 * 32 / 2 ** int(l):g} mm to {r[-1][0]:g} ms," + ",".join(f"{st.mean(c):.3f}" for c in list(zip(*r))[1:]))

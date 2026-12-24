"""Check separate worlds: known physics answers, and that nothing leaks between them.

uv run tools/check_worlds.py          solid worlds
uv run tools/check_worlds.py water    a CAD shape in the water world (uses the graphics card)
"""

import csv, math, sys, tempfile
from pathlib import Path

import world

failed = 0


def check(name, ok, detail=""):
    global failed
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}", flush=True)


def do(*words):
    sys.argv = ["world.py", *words]
    world.main()


def refuses(name, *words):
    try:
        do(*words)
        check(name, False)
    except SystemExit as e:
        check(name, bool(e.code), str(e)[:90])


def rows(where):
    return list(csv.DictReader((world.EXPERIMENTS / where / "results.csv").open()))


def solid():
    do("new", "900-check/E1-slope")
    do("new", "900-check/E2-moon", "--from", "900/E1")
    moon = world.EXPERIMENTS / "900-check/E2-moon/world.toml"
    moon.write_text(moon.read_text().replace("gravity = 9.81", "gravity = 1.62"))
    do("test", "900/E1", "T1-slide", "--predict", "slides")
    do("test", "900/E1", "T2-ice", "friction=0", "duration=0.5", "--predict", "slides further")
    do("test", "900/E1", "T3-grip", "friction=0.6", "--predict", "stays")
    do("test", "900/E1", "T4-range", "size=4:8:3", "--predict", "size does not matter")
    do("test", "900/E2", "T1-slide", "--predict", "slides slowly")
    do("run", "900/E1")
    do("run", "900/E2")
    do("run", "900/E1", "T1")

    def slide(g, mu, t=1.0, a=math.radians(25)):
        return max(0, 50 * g * (math.sin(a) - mu * math.cos(a)) * t * t)

    def moved(where, i=0):
        return float(rows(where)[i]["= block moved cm"])

    E1, E2 = "900-check/E1-slope/tests/", "900-check/E2-moon/tests/"
    for name, where, want in (("slide on Earth", E1 + "T1-slide", slide(9.81, 0.3)), ("no friction, 0.5 s", E1 + "T2-ice", slide(9.81, 0, 0.5)), ("slide on the Moon", E2 + "T1-slide", slide(1.62, 0.3))):
        got = moved(where)
        check(name, abs(got / want - 1) < 0.03, f"{got:.1f} cm, by hand {want:.1f} cm")
    check("enough friction holds it", moved(E1 + "T3-grip") < 0.5, f"{moved(E1 + 'T3-grip'):.2f} cm")
    sizes = [moved(E1 + "T4-range", i) for i in range(3)]
    check("a CAD dimension can be a range", len(rows(E1 + "T4-range")) == 3 and max(sizes) / min(sizes) < 1.03, str([round(q, 1) for q in sizes]))
    check("same test, same answer after other tests ran", moved(E1 + "T1-slide", 0) == moved(E1 + "T1-slide", 1))
    check("the Moon world did not change the Earth world", rows(E1 + "T1-slide")[1]["gravity"] == "9.81")
    refuses("will not overwrite a world", "new", "900-check/E1-slope")
    refuses("will not overwrite a test", "test", "900/E1", "T1-slide")
    refuses("unknown setting", "test", "900/E1", "T9-x", "frictoin=1")
    refuses("CAD limit", "test", "900/E1", "T9-x", "size=50")
    refuses("unknown world", "run", "901/E1")


def water():
    do("new", "900-check/E1-bowl", "--engine", "water")
    do("test", "900/E1", "T1-lip", "lip_height=60:70:2", "width=7", "duration=0.3", "detail=1.6", "--predict", "runs")
    do("run", "900/E1")
    r = rows("900-check/E1-bowl/tests/T1-lip")
    rules = world.EXPERIMENTS / "900-check/E1-bowl/world.toml"
    rules.write_text(rules.read_text() + "width = [5, 1, 9]\n")
    refuses("a CAD name that hides a water setting", "run", "900/E1")
    check("two CAD lips ran", [float(q["lip_height"]) for q in r] == [60, 70])
    check("water landed", all(float(q["= landed_ml"]) > 1 for q in r), str([round(float(q["= landed_ml"]), 1) for q in r]))
    check("the stream met the wall", all(q["= angle"] and 0 < float(q["= angle"]) < 90 for q in r), str([q["= angle"][:5] for q in r]))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        world.EXPERIMENTS = Path(folder)
        water() if "water" in sys.argv else solid()
    raise SystemExit(failed > 0)

"""Make and enter separate worlds. Each experiment is a world; each test is a fresh copy of it.

uv run tools/world.py new 002-my-idea/E1-tip-over            a new world for solid things (MuJoCo)
uv run tools/world.py new 001-splash-free-urinal/E9-x --engine water     a new world with water
uv run tools/world.py new 002-my-idea/E2-copy --from 002-my-idea/E1      copy a world, without its tests
uv run tools/world.py test 002/E1 T1-ice friction=0.02       a test: only what differs from the world
uv run tools/world.py test 002/E1 T2-slope tilt=5:45:9       a range: from 5 to 45 in 9 steps
uv run tools/world.py run 002/E1 [T1 ...]                    run all its tests, or some
uv run tools/world.py open 002/E1 [T1] [tilt=30]             go inside and look
uv run tools/world.py list                                   every world and test
"""

import argparse, csv, hashlib, importlib.util, json, math, re, shutil, subprocess, sys, time, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPERIMENTS = ROOT / "experiments"
KIT = Path(__file__).resolve().parent / "worlds"
sys.path.insert(0, str(KIT))


class Problem(SystemExit):
    """Something the person can fix; printed without a traceback."""


def worlds():
    return sorted(f.parent for f in EXPERIMENTS.glob("*/*/world.toml"))


def pick(folders, text, kind):
    """Find a folder from its name or the start of it: 002/E1 finds 002-my-idea/E1-tip-over."""
    def fits(f):
        parts = text.strip("/").split("/")
        own = f.parts[-len(parts):]
        return all(o == p or o.startswith(p + "-") for o, p in zip(own, parts))

    hit = [f for f in folders if fits(f)]
    if len(hit) != 1:
        names = ", ".join("/".join(f.parts[-2:]) if kind == "world" else f.name for f in hit or folders)
        raise Problem(f"{'More than one' if hit else 'No'} {kind} matches '{text}'. {'Matches' if hit else 'There are'}: {names or 'none yet'}")
    return hit[0]


def tests(world):
    return sorted(f.parent for f in world.glob("tests/*/test.toml"))


def number(text):
    try:
        x = float(text)
    except ValueError:
        return text
    if not math.isfinite(x):
        raise Problem(f"'{text}' is not a usable number.")
    return x


class World:
    """One experiment's own rules: engine, settings, CAD dimensions and model."""

    def __init__(self, folder):
        self.folder, w = folder, tomllib.loads((folder / "world.toml").read_text())
        self.engine, self.settings, self.cad = w["engine"], w.get("settings", {}), w.get("cad", {})
        if self.engine not in ("solid", "water"):
            raise Problem(f"{folder.name}: engine must be 'solid' or 'water', not '{self.engine}'.")
        for k, v in self.cad.items():
            if not (isinstance(v, list) and len(v) == 3 and v[1] <= v[0] <= v[2]):
                raise Problem(f"{folder.name}: CAD dimension '{k}' must be [start, lowest, highest].")
        self.start = {**self.settings, **{k: v[0] for k, v in self.cad.items()}}
        self.model = None
        if (folder / "model.py").exists():
            spec = importlib.util.spec_from_file_location("model", folder / "model.py")
            self.model = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(self.model)
        self.kit = __import__(self.engine)
        self.kit.setup(self)

    def values(self, change):
        v = {**self.start, **change}
        known = self.kit.known(self)
        for k, x in change.items():
            if k not in known:
                raise Problem(f"This world has no setting '{k}'. It has: {', '.join(sorted(known))}")
            if k in self.cad and not self.cad[k][1] <= x <= self.cad[k][2]:
                raise Problem(f"{k} = {x} is outside its limits, {self.cad[k][1]} to {self.cad[k][2]}. Change them in world.toml.")
        return v

    def mark(self):
        """A short code that changes when this world or its engine changes."""
        own = [self.folder / "world.toml", self.folder / "model.py", *self.kit.SOURCES]
        return hashlib.sha256(b"".join(f.read_bytes() for f in own if f.exists()) + self.kit.VERSION.encode()).hexdigest()[:8]


def steps(test):
    """The settings to run: one set, or one per step of a range."""
    change, span = test.get("change", {}), test.get("range", {})
    if len(span) > 1:
        raise Problem("A test can have only one range, so that one thing changes at a time.")
    if not span:
        return [change]
    (k, (a, b, n)), n = next(iter(span.items())), int(next(iter(span.values()))[2])
    if n < 2:
        raise Problem("A range needs at least 2 steps.")
    return [{**change, k: round(a + (b - a) * i / (n - 1), 9)} for i in range(n)]


def save(file, row):
    old = list(csv.DictReader(file.open())) if file.exists() else []
    names = list(dict.fromkeys([*(old[0] if old else []), *row]))
    part = file.with_suffix(".part")
    with part.open("w", newline="") as f:
        w = csv.DictWriter(f, names, restval="")
        w.writeheader()
        w.writerows([*old, row])
    part.replace(file)


def run_here(folder):
    """Run one test in this process. The run command starts a new process for each test."""
    w, t = World(folder.parent.parent), tomllib.loads((folder / "test.toml").read_text())
    todo, code = [w.values(c) for c in steps(t)], w.mark()  # check every step before running any
    for v in todo:
        r = w.kit.run(w, v)
        save(folder / "results.csv", {"when": time.strftime("%Y-%m-%d %H:%M:%S"), "world": code, **v, **{f"= {k}": x for k, x in r.items()}})
        shown = {k: v[k] for k in {**t.get("change", {}), **t.get("range", {})}}
        print("  " + " ".join(f"{k}={x:g}" if isinstance(x, float) else f"{k}={x}" for k, x in shown.items()), "->",
              ", ".join(f"{k} {x:.4g}" if isinstance(x, float) else f"{k} {x}" for k, x in r.items()), flush=True)


def new(a):
    if not re.fullmatch(r"\d{3}-[a-z0-9-]+/E\d+-[a-z0-9-]+", a.name):
        raise Problem("Name it like 002-my-idea/E1-tip-over (small letters, numbers and dashes).")
    to = EXPERIMENTS / a.name
    if to.exists():
        raise Problem(f"{a.name} already exists. Nothing was changed.")
    source = pick(worlds(), a.source, "world") if a.source else KIT / "new" / a.engine
    to.mkdir(parents=True)
    for f in ("world.toml", "model.py"):
        if (source / f).exists():
            shutil.copy(source / f, to / f)
    idea, e = a.name.split("/")
    note = (ROOT / "experiments/_template.md").read_text().replace("# E# · Name", f"# {e.replace('-', ' · ', 1).replace('-', ' ')}")
    note = note.replace("YYYY-MM-DD", time.strftime("%Y-%m-%d"))
    if (ROOT / "ideas" / f"{idea}.md").exists():
        note = note.replace("link to the file in `ideas/`", f"[{idea}](../../../ideas/{idea}.md)")
    (to / "README.md").write_text(note)
    print(f"New world: experiments/{a.name}\nIts rules are in world.toml, its CAD shape in model.py. Add its row to experiments/README.md.\nLook inside: uv run tools/world.py open {a.name}")


def changes(words):
    change, span = {}, {}
    for w in words:
        k, eq, x = w.partition("=")
        if not eq:
            raise Problem(f"'{w}' should look like name=number or name=from:to:steps.")
        if x.count(":") == 2:
            span[k] = [number(q) for q in x.split(":")]
            if any(isinstance(q, str) for q in span[k]):
                raise Problem(f"'{w}' should look like name=from:to:steps.")
        else:
            change[k] = number(x)
    return change, span


def test(a):
    world = pick(worlds(), a.world, "world")
    if not re.fullmatch(r"T\d+-[a-z0-9-]+", a.name):
        raise Problem("Name it like T1-ice (small letters, numbers and dashes).")
    to = world / "tests" / a.name
    if to.exists():
        raise Problem(f"{a.name} already exists. Nothing was changed.")
    change, span = changes(a.change)
    w = World(world)
    for c in steps({"change": change, "range": span}):
        w.values(c)
    lines = [f"question = {json.dumps(a.question, ensure_ascii=False)}", "# Write this before running.", f"prediction = {json.dumps(a.predict, ensure_ascii=False)}", "", "[change]  # everything else comes from world.toml"]
    lines += [f"{k} = {json.dumps(v)}" for k, v in change.items()] + ["", "[range]  # from, to, how many steps"] + [f"{k} = {v}" for k, v in span.items()]
    to.mkdir(parents=True)
    (to / "test.toml").write_text("\n".join(lines) + "\n")
    print(f"New test: {to.relative_to(ROOT) if to.is_relative_to(ROOT) else to}")


def run(a):
    world = pick(worlds(), a.world, "world")
    todo = [pick(tests(world), t, "test") for t in a.tests] or tests(world)
    if not todo:
        raise Problem("This world has no tests yet. Add one with: uv run tools/world.py test ...")
    bad = 0
    for t in todo:
        print(t.name, flush=True)
        if not tomllib.loads((t / "test.toml").read_text()).get("prediction"):
            print("  Note: no prediction is written in test.toml.", flush=True)
        bad += subprocess.run([sys.executable, __file__, "_run", str(t)]).returncode != 0
    if bad:
        raise Problem(f"{bad} of {len(todo)} tests did not finish.")


def look(a):
    folder = pick(worlds(), a.world, "world")
    names, words = [x for x in a.rest if "=" not in x], [x for x in a.rest if "=" in x]
    change = {}
    if names:
        change = steps(tomllib.loads((pick(tests(folder), names[0], "test") / "test.toml").read_text()))[0]
    more, span = changes(words)
    if span or len(names) > 1:
        raise Problem("Open one world at a time, with single values.")
    w = World(folder)
    w.kit.look(w, w.values({**change, **more}))


def show(a):
    for w in worlds():
        print(f"{w.parent.name}/{w.name}  ({tomllib.loads((w / 'world.toml').read_text())['engine']})")
        for t in tests(w):
            f = t / "results.csv"
            print(f"    {t.name}: {len(list(csv.DictReader(f.open()))) if f.exists() else 0} results")


def main():
    if sys.argv[1:2] == ["_run"]:
        return run_here(Path(sys.argv[2]))
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(required=True)
    q = s.add_parser("new"); q.add_argument("name"); q.set_defaults(go=new)
    g = q.add_mutually_exclusive_group(); g.add_argument("--engine", choices=("solid", "water"), default="solid"); g.add_argument("--from", dest="source")
    q = s.add_parser("test"); q.add_argument("world"); q.add_argument("name"); q.add_argument("change", nargs="*"); q.set_defaults(go=test)
    q.add_argument("--question", default=""); q.add_argument("--predict", default="")
    q = s.add_parser("run"); q.add_argument("world"); q.add_argument("tests", nargs="*"); q.set_defaults(go=run)
    q = s.add_parser("open"); q.add_argument("world"); q.add_argument("rest", nargs="*"); q.set_defaults(go=look)
    q = s.add_parser("list"); q.set_defaults(go=show)
    a = p.parse_args()
    a.go(a)


if __name__ == "__main__":
    main()

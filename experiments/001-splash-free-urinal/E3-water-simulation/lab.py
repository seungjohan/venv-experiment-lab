"""The live lab. Run: uv run python lab.py   then use the page it opens.

One thread runs the water on the graphics card. The page sends settings and collects frames.
Everything stays on this computer.
"""

import csv, json, struct, sys, threading, time, webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import numpy as np
import taichi as ti

from shapes import SETTINGS, SHAPES, ceramic, clean, defaults, drain, load_models, make, outlet
from sph import Jet, Water

HERE = Path(__file__).parent
PERSON = HERE.parents[2] / "tools/person/person.glb"
FRAME = 0.004  # seconds of water time between frames
SHAPE_KEYS = {"shape", "raise", "lip", "thick", "rim", "rim_w"} | {k for k in SETTINGS if k[1] == "_"}
CAP = 70000


def sound_speed(p):
    """Water here is slightly squashy to run fast; keep that under about 1%."""
    fall = np.sqrt(2 * p["gravity"] * 0.8)
    return max(12.0, 8 * np.hypot(p["speed"], fall * 0.6))


class Sim:
    def __init__(self):
        self.lock, self.wake = threading.Condition(), threading.Event()
        self.want, self.restart, self.playing = clean(defaults()), True, False
        self.p, self.run, self.frames, self.mesh, self.mesh_id = None, 0, [], b"", 0
        self.stats, self.error, self.water = {}, "", None
        self.verts, self.origins = np.zeros((0, 3)), []

    def change(self, p=None, restart=False, playing=None):
        with self.lock:
            if p is not None:
                self.want = clean(p)
            self.restart |= restart
            if playing is not None:
                self.playing = playing
        self.wake.set()

    def build(self, p):
        old = self.p or {}
        c = sound_speed(p)
        new_water = self.water is None or self.water.d0 != p["detail"] / 1000
        if new_water:
            self.water = None
            ti.reset()
            ti.init(arch=ti.gpu, log_level=ti.ERROR, offline_cache=True)
            self.water = Water(d0=p["detail"] / 1000, cap=CAP, c=c)
        if new_water or any(old.get(k) != p[k] for k in SHAPE_KEYS):
            shape = make(p)
            self.water.set_shape(shape, drain=drain(shape))
            if any(old.get(k) != p[k] for k in SHAPE_KEYS):
                v, t, n = ceramic(shape)
                self.verts = v
                self.mesh = struct.pack("<II", len(v), len(t)) + v.astype("<f4").tobytes() + n.astype("<f4").tobytes() + t.astype("<u4").tobytes()
                self.mesh_id += 1
        self.water.set_sound(c)
        self.water.reset()
        self.jet, self.t, self.next = Jet(self.water, (0, 0, 0), 1.0), 0.0, 0.0

    def tune(self, p):
        """Settings that can change while the water is running."""
        self.water.set_sound(sound_speed(p))
        self.water.set_liquid(p["tension"] / 1000, p["contact"], 0.03 * p["visc"])
        self.water.g[None], self.water.drag[None], self.water.nu[None] = p["gravity"], p["drag"], 1e-6 * p["visc"]
        self.water.drain[None][3] = p["drain_r"] / 100
        self.jet.aim(outlet(p), p["speed"], np.radians(p["pitch"]), np.radians(p["yaw"]), p["width"] / 2000, p["ripple"] / 100)

    def loop(self):
        while True:
            try:
                self.tick()
            except Exception as e:  # show it on the page instead of dying silently
                self.error, self.playing, self.p = f"{type(e).__name__}: {e}", False, None
                print("simulation error:", self.error, file=sys.stderr)
                time.sleep(0.5)

    def tick(self):
        with self.lock:
            p, restart, playing = dict(self.want), self.restart, self.playing
            self.restart = False
        if self.p is None or restart or any(self.p[k] != p[k] for k in SHAPE_KEYS | {"detail"}):
            self.build(p)
            self.tune(p)
            with self.lock:
                self.run += 1
                self.origins, self.counted = [], np.zeros(CAP, bool)
                self.frames, self.p, self.error, self.stats = [], p, "", {"t": 0, "done": False}
            self.snap()
        elif p != self.p:
            self.tune(p)
            self.p = p
        done = self.t >= p["duration"]
        if not playing or done:
            if done and not self.stats.get("done"):
                self.stats = {**self.stats, "done": True}
            self.wake.wait(0.2)
            self.wake.clear()
            return
        w = self.water
        while self.t < self.next:
            self.jet.step(w.dt)
            w.step()
            self.t += w.dt
        self.snap()

    def snap(self):
        w, self.next = self.water, self.next + FRAME
        n = w.n
        x, s = w.x.to_numpy()[:n], w.s.to_numpy()[:n]
        if not np.isfinite(x).all():
            raise RuntimeError("The water became unstable. Try finer water or a slower stream.")
        hits = w.hits.to_numpy()
        inside, thrown, drained, missed, ran = ((s == k).sum() for k in (2, 3, 4, 5, 7))
        out = thrown + ran
        fly, touched = w.fly.to_numpy()[:n], (s == 2) | (s == 3) | (s == 4) | (s == 7)
        # Steady part: leaves out the first third of the water, whose blunt front always splashes.
        late = touched & (np.arange(n) > 0.35 * n)
        landed = max(inside + out + drained + missed, 1)
        ml = w.d0**3 * 1e6
        done = self.t >= self.p["duration"]
        self.stats = dict(
            t=round(self.t, 4), done=bool(done), out=100 * out / landed, thrown=100 * thrown / landed, ran=100 * ran / landed, missed=100 * missed / landed,
            made=100 * (fly > 0).sum() / landed, steep=100 * (fly == 2).sum() / landed, steady=100 * ((fly > 0) & late).sum() / max(late.sum(), 1),
            angle=float(np.degrees(hits[1] / hits[0])) if hits[0] else None, out_ml=out * ml, total_ml=n * ml,
            particles=int(n), full=n >= CAP, landed_ml=float((inside + out + drained + missed) * ml),
        )
        new = (fly > 0) & ~self.counted[:n]
        if new.any():  # remember where on the wall each splash left from
            self.origins.append(w.src.to_numpy()[:n][new])
            self.counted[:n] |= new
        keep = (s != 4) & (s != 6)
        q = np.empty((keep.sum(), 4), "<i2")
        q[:, :3] = np.clip(x[keep] * 1e4, -32000, 32000)
        q[:, 3] = s[keep]
        with self.lock:
            self.frames.append(struct.pack("<fI", self.t, len(q)) + q.tobytes())


    def splash_map(self, reach=0.012):
        """Splash that left each point of the ceramic, in mL per square centimetre."""
        from scipy.spatial import cKDTree

        with self.lock:
            v, o, ml = self.verts, list(self.origins), self.p["detail"] ** 3 / 1000 if self.p else 0
        if not len(v) or not o:
            return np.zeros(len(v), "<f4")
        near = cKDTree(np.concatenate(o)).query_ball_point(v, reach, workers=-1, return_length=True)
        return (near * ml / (np.pi * (reach * 100) ** 2)).astype("<f4")


sim = Sim()


class Page(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(HERE / "web"), **k)

    def log_message(self, *a):
        pass

    def local(self):
        """Only this computer's own page may talk to the lab."""
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        origin = self.headers.get("Origin")
        return host in ("127.0.0.1", "localhost") and (not origin or urlparse(origin).hostname in ("127.0.0.1", "localhost"))

    def send(self, body, kind="application/json"):
        body = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def handle(self):
        try:
            super().handle()
        except ConnectionError:  # the page was closed or reloaded
            pass

    def do_GET(self):
        if not self.local():
            return self.send_error(403)
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == "/setup":
            load_models()  # a model added while the lab runs shows up on refresh
            return self.send(dict(settings=SETTINGS, shapes=SHAPES, defaults={s: defaults(s) for s in SHAPES}, now=sim.want))
        if u.path == "/mesh":
            return self.send(sim.mesh, "application/octet-stream")
        if u.path == "/splashmap":
            return self.send(sim.splash_map().tobytes(), "application/octet-stream")
        if u.path == "/person.glb":
            return self.send(PERSON.read_bytes(), "model/gltf-binary")
        if u.path == "/runs":
            return self.send(read_runs())
        if u.path == "/frames":
            with sim.lock:
                since = int(q.get("since", 0)) if int(q.get("run", -1)) == sim.run else 0
                new = sim.frames[since : since + 12]
                head = json.dumps(dict(run=sim.run, since=since, total=len(sim.frames), count=len(new), mesh=sim.mesh_id, stats=sim.stats,
                                       d0=(sim.p or sim.want)["detail"] / 1000, playing=sim.playing, error=sim.error, start=outlet(sim.want).tolist())).encode()
            head += b" " * (-len(head) % 4)
            return self.send(struct.pack("<I", len(head)) + head + b"".join(new), "application/octet-stream")
        super().do_GET()

    def do_POST(self):
        if not self.local() or self.headers.get("Content-Type") != "application/json":
            return self.send_error(403)
        body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 100000)) or b"{}")
        if self.path == "/set":
            sim.change(body.get("p"), bool(body.get("restart")), body.get("playing"))
            return self.send(dict(p=sim.want, run=sim.run))
        if self.path in ("/row", "/hits"):
            try:
                return self.send(graph_row(body) if self.path == "/row" else graph_hits(body))
            except (KeyError, TypeError, ValueError) as e:
                return self.send(dict(error=str(e)))
        if self.path == "/save":
            return self.send(save_run(body.get("note", "")))
        self.send_error(404)


def fast_model():
    """E5's geometry-only model: quick enough to draw a graph, but it only knows impact angles."""
    path = str(HERE.parent / "E5-best-design")
    if path not in sys.path:
        sys.path.append(path)
    import fast

    return fast


def graph_people(p, fixed, everyone, n=64):
    """The streams a graph averages over: a mix of people, or only the one set on the page."""
    fast = fast_model()
    c = fast.crowd(n) if everyone else {k: np.linspace(p[k] - w, p[k] + w, 9) for k, w in zip(fast.PEOPLE, (0, 0, 0, 0, 0))}
    for k in fixed:
        if k in c:
            c[k] = np.full(len(c[k]), p[k])
    return c


def graph_row(b):
    """One row of the surface: the y setting stays put while the x setting changes."""
    fast, out = fast_model(), []
    if str(b["p"].get("shape", "")).startswith("m_"):
        raise ValueError("The quick graph works for the built-in shapes. Use Test a range for imported models.")
    for v in list(b["xs"])[:41]:
        p = clean({**b["p"], b["x"]: v, b["y"]: b["at"]})
        r = fast.score(p, graph_people(p, (b["x"], b["y"]), b.get("everyone", True)))
        out.append([round(float(r[k]), 3) for k in ("score", "missed", "made", "angle")])
    return out


def graph_hits(b):
    """Where many streams land on the wall, and how much each one splashes."""
    fast, p = fast_model(), clean(b["p"])
    if p["shape"].startswith("m_"):
        raise ValueError("The quick graph works for the built-in shapes. Use the splash map for imported models.")
    missed, angle, s, hit = fast.streams(fast.Shape(p), graph_people(p, (), b.get("everyone", True), 1024))
    return dict(hits=[[round(float(v), 4) for v in (*h, 100 * k, a)] for h, k, a, m in zip(hit, s, angle, missed) if not m], missed=100 * float(missed.mean()))


RUNS = HERE / "runs.csv"
RESULTS = ["out", "thrown", "ran", "missed", "made", "steep", "steady", "angle", "out_ml", "landed_ml", "t"]


def read_runs():
    return list(csv.DictReader(RUNS.open())) if RUNS.exists() else []


def save_run(note):
    with sim.lock:
        row = dict(when=time.strftime("%Y-%m-%d %H:%M:%S"), note=str(note)[:200], **{k: sim.stats.get(k) for k in RESULTS}, **sim.p)
        old = read_runs()
        names = list(row) + [k for k in (old[0] if old else {}) if k not in row]
        if old and list(old[0]) == names:
            with RUNS.open("a", newline="") as f:
                csv.DictWriter(f, names).writerow(row)
        else:  # first test, or the lab has gained settings since: write the file again
            part = RUNS.with_suffix(".part")
            with part.open("w", newline="") as f:
                w = csv.DictWriter(f, names, restval="")
                w.writeheader()
                w.writerows([*old, row])
            part.replace(RUNS)
    return row


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 8710
    server = ThreadingHTTPServer(("127.0.0.1", port), Page)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"Lab is open at http://127.0.0.1:{port}  (press Ctrl+C to stop)", flush=True)
    if "--quiet" not in sys.argv:
        webbrowser.open(f"http://127.0.0.1:{port}")
    try:
        sim.loop()  # the graphics card must be driven from the main thread
    except KeyboardInterrupt:
        pass

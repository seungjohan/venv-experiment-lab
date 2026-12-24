"""Water simulation on the graphics card (SPH: water as many small interacting particles).

Pressure, gravity, viscosity and surface tension act on every particle. Nothing about
splash is assumed. Walls come from any shape with free(p) > 0 inside the open space.
Units: metres, seconds, kilograms. Axes as in E2: x right, y into the urinal, z up.
"""

import numpy as np
import taichi as ti

RHO, G = 1000.0, 9.81
PULL = 6.4e-6
TABLE, SLOTS, LAM = 1 << 17, 40, 256


@ti.data_oriented
class Water:
    def __init__(self, d0=0.00125, cap=60000, c=22.0, tension=0.06, contact=20.0, visc=0.03, grid=0.005,
                 lo=(-0.33, -0.02, -0.01), hi=(0.33, 0.52, 1.44), cfl=0.28):
        self.d0, self.H, self.cap = d0, 2.6 * d0, cap
        self.m = RHO * d0**3
        self.cfl, self.sound = cfl, ti.field(ti.f32, ())
        self.set_sound(c)
        self.visc, self.tension, self.wet = (ti.field(ti.f32, ()) for _ in range(3))
        # tension is in N/m. The factor comes from check_drop.py (wobble of a free drop).
        self.set_liquid(tension, contact, visc)
        self.sig = 21 / (2 * np.pi * self.H**3)  # Wendland C2 kernel
        # Particles at rest spacing must read as exactly normal density, or the pressure
        # of a 1% error throws water sideways at metres per second.
        k = np.arange(-3, 4)
        q = np.sqrt((np.stack(np.meshgrid(k, k, k)) ** 2).sum(0)) * d0 / self.H
        total = (np.where(q < 1, (1 - q) ** 4 * (1 + 4 * q), 0) * self.sig * d0**3).sum()
        self.norm = 0.995 / total
        self.x = ti.Vector.field(3, ti.f32, cap)
        self.v = ti.Vector.field(3, ti.f32, cap)
        self.a = ti.Vector.field(3, ti.f32, cap)
        self.rho = ti.field(ti.f32, cap)
        self.wall = ti.Vector.field(4, ti.f32, cap)  # normal, distance
        # 0 unused, 1 in the stream, 2 has touched the wall, 3 got out, 4 drained, 5 missed the opening,
        # 6 still inside the nozzle, where the speed is fixed, 7 got out by running over the edge
        self.s = ti.field(ti.i32, cap)
        # Splash made: 1 touched a wall, then flew more than 10 mm off it with air underneath (a pool does not
        # count); 2 the same, leaving steeper than 20 degrees. src: the place on the wall it left from.
        self.fly = ti.field(ti.i32, cap)
        self.src = ti.Vector.field(3, ti.f32, cap)
        self.count = ti.field(ti.i32, TABLE)
        self.slot = ti.field(ti.i32, (TABLE, SLOTS))
        self.push = ti.field(ti.f32, 3)
        self.n = 0
        self.glo, self.gd = np.array(lo), grid
        self.gn = tuple(int(round((b - a) / grid)) + 1 for a, b in zip(lo, hi))
        self.origin = ti.Vector([float(v) for v in lo])
        self.sdf = ti.field(ti.f32, self.gn)
        self.lip = ti.field(ti.f32, ())
        # Only for imported models: 0 outside, 1 inside the bowl, 2 material
        self.zone, self.zoned = ti.field(ti.i32, self.gn), ti.field(ti.i32, ())
        self.drain = ti.Vector.field(4, ti.f32, ())
        self.g, self.drag = ti.field(ti.f32, ()), ti.field(ti.f32, ())
        self.drag[None] = 1.0  # times the friction of a real water film; see film()
        self.film = ti.field(ti.f32, cap)  # local thickness of the water on the wall, metres
        self.nu = ti.field(ti.f32, ())
        self.nu[None] = 1e-6
        self.out, self.aim = ti.Vector.field(3, ti.f32, ()), ti.Vector.field(3, ti.f32, ())
        self.g[None] = G
        # How much of the kernel lies behind a flat wall at each distance.
        z = np.linspace(-1, 1, 4001)
        q = np.linspace(0, 1, 2001)
        w = (1 - q) ** 4 * (1 + 4 * q) * q
        cum = np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(q))])
        area = 2 * np.pi * (cum[-1] - np.interp(np.abs(z), q, cum)) * 21 / (2 * np.pi)
        beyond = np.cumsum(area[::-1])[::-1] * (z[1] - z[0])
        t = np.linspace(0, 1, LAM)
        self.lam, self.dlam = ti.field(ti.f32, LAM), ti.field(ti.f32, LAM)
        self.lam.from_numpy(np.interp(t, z, beyond).astype("f4"))
        self.dlam.from_numpy((np.interp(t, z, area) / self.H).astype("f4"))
        # Pull of a wall that attracts water exactly as strongly as water does.
        qq = np.linspace(1e-4, 1, 2000)
        f = 40 * 16 * (qq * (1 - qq)) ** 2 * (qq > 0.35)
        hold = [np.sum(np.where(qq > d, f * np.pi * (qq**2 - d * d), 0)) * (qq[1] - qq[0]) * (self.H / d0) ** 3 for d in t]
        self.hold = ti.field(ti.f32, LAM)
        self.hold.from_numpy(np.array(hold, "f4"))
        self.hits = ti.field(ti.f32, 2)  # first touches: how many, sum of impact angles

    def set_sound(self, c):
        self.sound[None] = c
        self.dt = self.cfl * self.H / c

    def set_liquid(self, tension, contact, visc):
        self.tension[None] = PULL * tension / self.d0**2
        # Young-Dupre: contact angle 0 = water spreads fully, 180 = water is repelled.
        self.wet[None] = self.tension[None] * (1 + np.cos(np.radians(contact))) / 2
        self.visc[None] = visc

    def set_shape(self, shape, lip=None, drain=None):
        ax = [self.glo[i] + self.gd * np.arange(self.gn[i]) for i in range(3)]
        self.zoned[None] = hasattr(shape, "volume")
        if self.zoned[None]:
            f, zone = shape.volume(ax)
            self.zone.from_numpy(zone.astype("i4"))
            drain = shape.low
        else:
            p = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
            f = shape.free(p).reshape(self.gn)
        slope = np.sqrt(sum(g**2 for g in np.gradient(f, self.gd)))
        d = np.clip(f / np.maximum(slope, 0.05), -0.03, 0.03)
        self.sdf.from_numpy(d.astype("f4"))
        self.lip[None] = shape.lip if lip is None else lip
        self.drain[None] = [*(drain if drain is not None else (0, 0, -9)), 0.022]

    def reset(self):
        self.n = 0
        self.s.fill(0)
        self.fly.fill(0)
        self.push.fill(0)
        self.hits.fill(0)

    def add(self, x, v, nozzle=0):
        k = min(len(x), self.cap - self.n)
        if k:
            self._add(x[:k].astype("f4"), v[:k].astype("f4"), self.n, k, nozzle)
            self.n += k

    @ti.kernel
    def _add(self, x: ti.types.ndarray(), v: ti.types.ndarray(), at: ti.i32, k: ti.i32, nozzle: ti.i32):
        for i in range(k):
            for j in ti.static(range(3)):
                self.x[at + i][j] = x[i, j]
                self.v[at + i][j] = v[i, j]
            self.s[at + i] = 6 if nozzle else 1
            self.fly[at + i] = 0

    @ti.func
    def dist(self, p):
        q = (p - self.origin) / self.gd
        i = ti.floor(q, ti.i32)
        r = ti.cast(0.03, ti.f32)
        if all(i >= 0) and i[0] < self.gn[0] - 1 and i[1] < self.gn[1] - 1 and i[2] < self.gn[2] - 1:
            f, r = q - i, 0.0
            for o in ti.static(ti.ndrange(2, 2, 2)):
                w = 1.0
                for k in ti.static(range(3)):
                    w *= f[k] if o[k] else 1 - f[k]
                r += w * self.sdf[i + ti.Vector(o)]
        return r

    @ti.func
    def gap(self, p, down, d):
        """True if there is air somewhere between a particle and the wall below it."""
        r = False
        for k in range(1, 5):
            q = p - down * d * k / 5.0
            c, wet = self.cell(q), False
            for ox, oy, oz in ti.ndrange((-1, 2), (-1, 2), (-1, 2)):
                key = self.key(c + ti.Vector([ox, oy, oz]))
                for l in range(ti.min(self.count[key], SLOTS)):
                    if (self.x[self.slot[key, l]] - q).norm() < 1.5 * self.d0:
                        wet = True
            if not wet:
                r = True
        return r

    @ti.func
    def outside(self, p):
        """True where water has left an imported model's bowl."""
        i, r = ti.round((p - self.origin) / self.gd, ti.i32), False
        if self.zoned[None] == 1 and p[1] > 0:
            r = True
            if all(i >= 0) and i[0] < self.gn[0] and i[1] < self.gn[1] and i[2] < self.gn[2]:
                r = self.zone[i] == 0
        return r

    @ti.func
    def near(self, p):
        """Direction away from the nearest wall, and the distance to it."""
        n, d = ti.Vector([0.0, 0.0, 1.0]), 0.03
        if p[1] > 0:
            d = self.dist(p)
            if d < self.H:
                e = 0.5 * self.gd
                n = ti.Vector([self.dist(p + ti.Vector.unit(3, k) * e) - self.dist(p - ti.Vector.unit(3, k) * e) for k in range(3)])
                n = n.normalized(1e-9)
            if p[2] < self.lip[None] and p[1] < d:
                d, n = p[1], ti.Vector([0.0, 1.0, 0.0])
        return ti.Vector([n[0], n[1], n[2], d])

    @ti.func
    def alive(self, s):
        return s != 0 and s != 4

    @ti.func
    def cell(self, p):
        return ti.floor(p / self.H, ti.i32)

    @ti.func
    def key(self, c):
        return ((c[0] * 73856093) ^ (c[1] * 19349663) ^ (c[2] * 83492791)) & (TABLE - 1)

    @ti.kernel
    def bin(self, n: ti.i32):
        for i in self.count:
            self.count[i] = 0
        for i in range(n):
            if self.alive(self.s[i]):
                k = self.key(self.cell(self.x[i]))
                j = ti.atomic_add(self.count[k], 1)
                if j < SLOTS:
                    self.slot[k, j] = i

    @ti.kernel
    def density(self, n: ti.i32):
        for i in range(n):
            if self.alive(self.s[i]):
                p, r = self.x[i], 0.0
                c = self.cell(p)
                for ox, oy, oz in ti.ndrange((-1, 2), (-1, 2), (-1, 2)):
                    cc = c + ti.Vector([ox, oy, oz])
                    k = self.key(cc)
                    for l in range(ti.min(self.count[k], SLOTS)):
                        j = self.slot[k, l]
                        u = p - self.x[j]
                        q = u.norm() / self.H
                        if q < 1 and all(self.cell(self.x[j]) == cc):
                            r += self.norm * self.m * self.sig * (1 - q) ** 4 * (1 + 4 * q)
                w = self.near(p)
                # Water spread thinly fills less of the kernel, in proportion to its thickness.
                self.film[i] = r / RHO / self.dlam[0]
                if w[3] < self.H:
                    r += RHO * self.lam[ti.cast(ti.max(w[3], 0) / self.H * (LAM - 1), ti.i32)]
                self.rho[i], self.wall[i] = ti.max(r, RHO), w

    @ti.kernel
    def forces(self, n: ti.i32):
        c0 = self.sound[None]
        k0 = c0 * c0
        for i in range(n):
            if self.alive(self.s[i]):
                p, v, ri = self.x[i], self.v[i], self.rho[i]
                pi = k0 * (ri - RHO) / (ri * ri)
                a = ti.Vector([0.0, 0.0, -self.g[None]])
                c = self.cell(p)
                for ox, oy, oz in ti.ndrange((-1, 2), (-1, 2), (-1, 2)):
                    cc = c + ti.Vector([ox, oy, oz])
                    k = self.key(cc)
                    for l in range(ti.min(self.count[k], SLOTS)):
                        j = self.slot[k, l]
                        if j != i:
                            u = p - self.x[j]
                            r = u.norm() + 1e-9
                            q = r / self.H
                            if q < 1 and all(self.cell(self.x[j]) == cc):
                                rj = self.rho[j]
                                dw = -20 * self.sig / self.H * q * (1 - q) ** 3
                                e = u / r
                                f = pi + k0 * (rj - RHO) / (rj * rj)
                                vr = (v - self.v[j]).dot(e)
                                if vr < 0:
                                    f += -self.visc[None] * c0 * vr / (0.5 * (ri + rj))
                                a -= self.m * f * dw * e
                                # Pairwise attraction: this is what makes surface tension.
                                a -= self.pull(q) * e
                w = self.wall[i]
                nrm = ti.Vector([w[0], w[1], w[2]])
                if w[3] < self.H:
                    k = ti.cast(ti.max(w[3], 0) / self.H * (LAM - 1), ti.i32)
                    g = self.dlam[k]
                    a -= self.wet[None] * self.hold[k] * nrm
                    self.push[2] -= self.m * self.wet[None] * self.hold[k] * nrm[2]
                    push = 2 * pi * RHO * g
                    a += push * nrm
                    self.push[2] += self.m * push * nrm[2]
                self.a[i] = a

    @ti.func
    def pull(self, q):
        # Zero at contact, strongest about 0.7 of the way out, zero at the edge.
        return self.tension[None] * 40.0 * (q * (1 - q)) ** 2 * 16 * (1.0 if q > 0.35 else 0.0)

    @ti.kernel
    def move(self, n: ti.i32, dt: ti.f32):
        dr = self.drain[None]
        for i in range(n):
            s = self.s[i]
            if s == 6:
                self.x[i] += dt * self.v[i]
                if (self.x[i] - self.out[None]).dot(self.aim[None]) > 0:
                    self.s[i] = 1
            elif self.alive(s):
                v = self.v[i] + dt * self.a[i]
                w = self.wall[i]
                nrm, p0 = ti.Vector([w[0], w[1], w[2]]), self.x[i]
                if w[3] < 0.5 * self.d0:
                    if s == 1 and (self.outside(p0 + 0.005 * nrm) or self.outside(p0 + 0.010 * nrm)):
                        s = 5  # hit the outside of the model
                    if s == 1:
                        s = 2
                        self.hits[0] += 1
                        self.hits[1] += ti.asin(ti.min(ti.max(-v.dot(nrm) / (v.norm() + 1e-9), 0.0), 1.0))
                    vn = v.dot(nrm)
                    if vn < 0:
                        self.push[2] -= self.m * vn * nrm[2] / dt
                        v -= vn * nrm
                    # Drag of the wall on a smooth film of thickness h: 3 nu / h^2 for the whole film. Only the
                    # first layer feels it here, so it carries the share of the layers above it too.
                    h = self.film[i]
                    v *= ti.exp(-dt * self.drag[None] * 3 * self.nu[None] / (h * ti.min(h, self.d0)))
                if s == 2 and self.fly[i] == 0 and self.x[i][1] > 0 and w[3] > 0.010:
                    e = 0.5 * self.gd
                    q = self.x[i]
                    m = ti.Vector([self.dist(q + ti.Vector.unit(3, k) * e) - self.dist(q - ti.Vector.unit(3, k) * e) for k in range(3)])
                    if q[2] < self.lip[None] and q[1] < self.dist(q):
                        m = ti.Vector([0.0, 1.0, 0.0])
                    m = m.normalized(1e-9)
                    away = v.dot(m)
                    if away > 0.05 and self.gap(q, m, w[3]):
                        self.fly[i] = 2 if away > 0.342 * v.norm() else 1
                if s == 2 and self.fly[i] == 0 and w[3] < 0.004:
                    self.src[i] = self.x[i] - w[3] * nrm
                p = self.x[i] + dt * v
                if w[3] < 0.1 * self.d0:
                    p += (0.1 * self.d0 - w[3]) * nrm
                if s == 2 and (p[1] < 0 or self.outside(p)):
                    # Water still hugging the wall or lip ran out; anything else was thrown out.
                    s = 7 if w[3] < 0.006 or ti.abs(p[2] - self.lip[None]) < 0.006 else 3
                    if s == 3 and self.fly[i] == 0:
                        self.fly[i] = 1
                if s == 1 and self.x[i][1] < 0 and p[1] >= 0 and (p[2] < self.lip[None] or self.dist(p) < 0):
                    s = 5  # ran into the front or the rim instead of going in
                if s == 5 and p[1] > -0.001 and self.zoned[None] == 0:
                    p[1], v[1] = -0.001, -0.1 * ti.abs(v[1])
                if p[2] < 0.001:
                    if s == 1:
                        s = 5
                    p[2], v = 0.001, ti.Vector([0.0, 0.0, 0.0])
                if s == 2 and (p - ti.Vector([dr[0], dr[1], dr[2]])).norm() < dr[3]:
                    s = 4
                self.x[i], self.v[i], self.s[i] = p, v, s

    def step(self):
        self.bin(self.n)
        self.density(self.n)
        self.forces(self.n)
        self.move(self.n, self.dt)


class Jet:
    """A round stream with the small ripples that make real streams break into drops."""

    def __init__(self, water, start, speed, pitch=0.0, yaw=0.0, radius=0.003, ripple=0.03, seed=1):
        self.w, self.rng = water, np.random.default_rng(seed)
        self.gone, self.layers, self.jitter = 0.0, 0, 0.0
        self.aim(start, speed, pitch, yaw, radius, ripple)

    def aim(self, start, speed, pitch=0.0, yaw=0.0, radius=0.003, ripple=0.03):
        """Can be called at any time, so the stream can change while it runs."""
        d0 = self.w.d0
        self.start, self.speed, self.ripple = np.array(start, float), speed, ripple
        self.d = np.array([np.cos(pitch) * np.sin(yaw), np.cos(pitch) * np.cos(yaw), np.sin(pitch)])
        self.w.out[None], self.w.aim[None] = self.start.tolist(), self.d.tolist()
        e1 = np.cross(self.d, [1.0, 0, 0] if abs(self.d[0]) < 0.9 else [0, 1.0, 0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(self.d, e1)
        k = np.arange(-15, 16) * d0
        u, w = np.meshgrid(k, k)
        keep = u**2 + w**2 < radius**2
        self.disk = u[keep][:, None] * e1 + w[keep][:, None] * e2
        self.rate = len(self.disk) * d0**2 * speed  # cubic metres per second
        self.k = 2 * np.pi / (9 * radius)  # the ripple length that grows fastest

    def step(self, dt):
        self.gone += self.speed * dt
        while self.gone >= self.layers * self.w.d0:
            s = self.layers * self.w.d0
            v = self.speed * (1 + self.ripple / 2 * (np.sin(self.k * s) + 0.5 * np.sin(1.7 * self.k * s + 1) + 0.5 * np.sin(0.45 * self.k * s + 2)) + self.jitter * self.rng.normal())
            x = self.start + self.disk + self.d * (self.gone - s - 2.5 * self.w.H) + self.rng.normal(0, 0.03 * self.w.d0, self.disk.shape)
            self.w.add(x, np.broadcast_to(self.d * v, x.shape), nozzle=1)
            self.layers += 1

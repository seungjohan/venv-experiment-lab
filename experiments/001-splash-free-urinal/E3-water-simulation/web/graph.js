import * as THREE from 'three';
import {OrbitControls} from './vendor/OrbitControls.js';
const $ = i => document.getElementById(i), box = $('view');
const say = t => { $('say').innerHTML = ''; if (t) { const s = document.createElement('span'); s.textContent = t; $('say').append(s); } };
const R = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.setClearColor('#eef1f0'); box.append(R.domElement);
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, 1, .05, 40), orbit = new OrbitControls(cam, R.domElement); cam.position.set(2.1, 1.85, 2.95); orbit.target.set(.08, .3, 0); orbit.enableDamping = true; orbit.maxDistance = 8;
scene.add(new THREE.HemisphereLight('#ffffff', '#b8c4c4', 2.1)); const sun = new THREE.DirectionalLight('#ffffff', 1.4); sun.position.set(-1.5, 3, 1); scene.add(sun);
const ramp = [[0, '#17595f'], [.18, '#5aa391'], [.42, '#f2d46b'], [.7, '#ea7d32'], [1, '#a5132b']].map(([a, c]) => [a, new THREE.Color(c)]);
const color = t => { t = Math.min(1, Math.max(0, t)); let k = 1; while (k < ramp.length - 1 && t > ramp[k][0]) k++; return ramp[k - 1][1].clone().lerp(ramp[k][1], (t - ramp[k - 1][0]) / (ramp[k][0] - ramp[k - 1][0])); };
let plot = new THREE.Group(), tags = [], picks = [], job = 0; scene.add(plot);
const V = (x, y, z) => new THREE.Vector3(x, y, z), f = (v, d = 1) => (+v).toFixed(d);
function clear() { plot.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); scene.remove(plot); plot = new THREE.Group(); scene.add(plot); tags.forEach(t => t.el.remove()); tags = []; picks = []; }
function tag(text, at, name) { const el = document.createElement('span'); el.className = 'tag' + (name ? ' name' : ''); el.textContent = text; box.parentElement.append(el); tags.push({el, at}); }
const line = (a, c = '#9aa8a8') => plot.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(a), new THREE.LineBasicMaterial({color: c})));
function frame(xl, yl, zl, xt, yt, zt) {  // tick lists: [position, text]
  const a = []; for (const [p] of xt) a.push(V(p, 0, -.8), V(p, 0, .8)); for (const [p] of yt) a.push(V(-.8, 0, p), V(.8, 0, p)); for (const [p] of zt) a.push(V(-.8, p, -.8), V(.8, p, -.8), V(-.8, p, -.8), V(-.8, p, .8)); line(a, '#c3cdcc');
  for (const [p, t] of xt) tag(t, V(p, 0, .9)); for (const [p, t] of yt) tag(t, V(.92, 0, p)); for (const [p, t] of zt) tag(t, V(-.88, p, .86)); tag(xl, V(0, 0, 1.08), 1); tag(yl, V(1.2, 0, 0), 1); tag(zl, V(-.5, 1.0, .8), 1);
}
const spread = (lo, hi, n, d = 0) => [...Array(n)].map((_, i) => { const t = i / (n - 1); return [1.6 * t - .8, f(lo + (hi - lo) * t, d)]; });
const nice = v => { const p = 10 ** Math.floor(Math.log10(v)); return [1, 2, 2.5, 5, 10].map(k => k * p).find(k => k >= v); };

const setup = await (await fetch('/setup')).json(), {settings, shapes, defaults} = setup; let p = {...setup.now};
if (p.shape.startsWith('m_')) p = {...defaults.oval, shape: 'oval'};
for (const [k, t] of Object.entries(shapes)) if (!k.startsWith('m_')) $('shape').add(new Option(t, k)); $('shape').value = p.shape;
const applies = k => settings[k][7] === '*' || settings[k][7].split(' ').includes(p.shape), skip = ['Liquid and gravity', 'Simulation'], no = ['width', 'ripple', 'thick'];
const FIRST = {oval: ['e_y2', 'e_z2'], arc: ['a_y2', 'a_z2'], spiral: ['s_angle', 's_depth'], horn: ['h_angle', 'h_height'], ordinary: ['o_depth', 'o_tilt'], flat: ['f_tilt', 'f_depth']};
function span(a) { const [, , , lo, hi] = settings[$(a).value], w = (hi - lo) / 4, v = p[$(a).value]; $(a + '0').value = +Math.max(lo, v - w).toFixed(2); $(a + '1').value = +Math.min(hi, v + w).toFixed(2); }
function lists() { for (const [a, i] of [['x', 0], ['y', 1]]) { $(a).innerHTML = ''; for (const k in settings) if (applies(k) && !skip.includes(settings[k][0]) && !no.includes(k)) $(a).add(new Option(`${settings[k][0]}: ${settings[k][1]}`, k)); $(a).value = FIRST[p.shape][i]; span(a); } }
$('shape').onchange = () => { p = {...defaults[$('shape').value], shape: $('shape').value, stature: p.stature, gap: p.gap, speed: p.speed, pitch: p.pitch, yaw: p.yaw}; lists(); };
$('x').onchange = () => span('x'); $('y').onchange = () => span('y'); $('mode').onchange = () => { $('two').hidden = $('mode').value !== 'two'; };
$('z').onchange = () => last && surface(...last);
const post = async (u, b) => { const r = await fetch(u, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(b)}); const j = await r.json(); if (j.error) throw Error(j.error); return j; };
const label = k => settings[k][1] + (settings[k][2] ? ` (${settings[k][2]})` : '');
let last = null;
function surface(xs, ys, rows, kx, ky, done) {
  last = [xs, ys, rows, kx, ky, done]; clear(); const m = +$('z').value, all = rows.flat().map(r => r[m]), hi = nice(Math.max(...all, .5)), nx = xs.length, ny = rows.length, X = i => 1.6 * i / (nx - 1) - .8, Z = j => .8 - 1.6 * j / (ys.length - 1), H = v => .85 * v / hi, unit = m === 3 ? '°' : '%';
  const dx = Math.abs(xs.at(-1) - xs[0]) < 6 ? 1 : 0, dy = Math.abs(ys.at(-1) - ys[0]) < 6 ? 1 : 0;
  frame(label(kx), label(ky), $('z').selectedOptions[0].text, spread(xs[0], xs.at(-1), 5, dx), spread(ys[0], ys.at(-1), 5, dy).map(([q, t]) => [-q, t]), [...Array(5)].map((_, i) => [.85 * i / 4, f(hi * i / 4, hi < 8 ? 1 : 0) + unit]));
  if (ny > 1) {
    const g = new THREE.BufferGeometry(), P = [], C = [], T = [], L = [];
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const v = rows[j][i][m]; P.push(X(i), H(v), Z(j)); C.push(...color(v / hi).toArray()); }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = j * nx + i; if (i < nx - 1 && j < ny - 1) T.push(a, a + 1, a + nx, a + 1, a + nx + 1, a + nx); const q = k => V(P[3 * k], P[3 * k + 1] + .002, P[3 * k + 2]); if (i < nx - 1) L.push(q(a), q(a + 1)); if (j < ny - 1) L.push(q(a), q(a + nx)); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(T); g.computeVertexNormals();
    const s = new THREE.Mesh(g, new THREE.MeshStandardMaterial({vertexColors: true, side: THREE.DoubleSide, roughness: .75})); plot.add(s); picks.push(s); line(L, '#33474a');
    s.userData.read = h => { const i = Math.round((h.x + .8) / 1.6 * (nx - 1)), j = Math.round((.8 - h.z) / 1.6 * (ys.length - 1)), r = rows[j]?.[i]; return r && `${label(kx)} ${f(xs[i], 1)}, ${label(ky)} ${f(ys[j], 1)}: splash ${f(r[0])}%, misses ${f(r[1])}%, angle ${f(r[3], 0)}°`; };
  }
  let b = [0, 0]; rows.forEach((r, j) => r.forEach((q, i) => { if (q[m] < rows[b[0]][b[1]][m]) b = [j, i]; })); const low = rows[b[0]][b[1]][m], dot = new THREE.Mesh(new THREE.SphereGeometry(.024, 24, 16), new THREE.MeshStandardMaterial({color: '#1d2528'})); dot.position.set(X(b[1]), H(low) + .02, Z(b[0])); plot.add(dot);
  tag('Lowest ' + f(low) + unit, dot.position.clone().add(V(0, .08, 0)), 1);
  $('read').textContent = done ? `Lowest point: ${label(kx)} ${f(xs[b[1]], 1)}, ${label(ky)} ${f(ys[b[0]], 1)}, at ${f(low)}${unit}. Move the pointer over the surface to read it.` : '';
}
function hits(d) {
  last = null; clear(); const h = d.hits; if (!h.length) { $('read').textContent = 'Every stream missed this shape.'; return; }
  const xm = nice(Math.max(...h.map(q => Math.abs(q[0])), .05)), z0 = Math.floor(Math.min(...h.map(q => q[2])) * 10) / 10, z1 = Math.ceil(Math.max(...h.map(q => q[2])) * 10) / 10, top = nice(Math.max(...h.map(q => q[3]), .5));
  frame('Left and right on the wall (cm)', 'Height on the wall (cm)', 'Splash from a stream landing here', spread(-100 * xm, 100 * xm, 5, 0), spread(100 * z0, 100 * z1, 5).map(([q, t]) => [-q, t]), [...Array(5)].map((_, i) => [.85 * i / 4, f(top * i / 4, top < 8 ? 1 : 0) + '%']));
  const g = new THREE.CylinderGeometry(.009, .009, 1, 8), m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({roughness: .7}), h.length), o = new THREE.Object3D();
  h.forEach((q, i) => { const y = Math.max(.85 * q[3] / top, .004); o.position.set(.8 * q[0] / xm, y / 2, .8 - 1.6 * (q[2] - z0) / (z1 - z0)); o.scale.set(1, y, 1); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, color(q[3] / top)); }); m.frustumCulled = false; plot.add(m); picks.push(m);
  m.userData.read = (_, i) => `${f(100 * h[i][0], 0)} cm sideways, ${f(100 * h[i][2], 0)} cm high, ${f(100 * h[i][1], 0)} cm deep: splash ${f(h[i][3])}%, angle ${f(h[i][4], 0)}°`;
  $('read').textContent = `${h.length} streams landed, ${f(d.missed)}% missed. Move the pointer over a bar to read it.`;
}
$('go').onclick = async () => {
  if (job) { job = 0; return; } const me = job = Date.now(), everyone = $('who').value === '1'; $('go').textContent = 'Stop'; $('read').textContent = '';
  try {
    if ($('mode').value === 'hits') { say('Following 1,024 streams…'); hits(await post('/hits', {p, everyone})); }
    else {
      const kx = $('x').value, ky = $('y').value; if (kx === ky) throw Error('Choose two different settings.');
      const ls = a => { const n = Math.min(41, Math.max(3, Math.round(+$(a + 'n').value) || 15)), s = settings[$(a).value], c = v => Math.min(s[4], Math.max(s[3], +v || 0)), lo = c($(a + '0').value), hi = c($(a + '1').value); if (lo === hi) throw Error('From and To must be different.'); return [...Array(n)].map((_, i) => lo + (hi - lo) * i / (n - 1)); };
      const xs = ls('x'), ys = ls('y'), rows = [];
      for (const at of ys) { say(`Row ${rows.length + 1} of ${ys.length}`); rows.push(await post('/row', {p, x: kx, y: ky, xs, at, everyone})); if (job !== me) break; surface(xs, ys, rows, kx, ky, rows.length === ys.length); }
    }
    say('');
  } catch (e) { say(e instanceof TypeError ? 'The lab program has stopped. Start it again with: uv run python lab.py' : e.message); }
  job = 0; $('go').textContent = 'Draw the graph';
};
const ray = new THREE.Raycaster(); R.domElement.onpointermove = e => { if (e.buttons) return; const r = R.domElement.getBoundingClientRect(); ray.setFromCamera(new THREE.Vector2(2 * (e.clientX - r.left) / r.width - 1, 1 - 2 * (e.clientY - r.top) / r.height), cam); const h = ray.intersectObjects(picks)[0], t = h?.object.userData.read(h.point, h.instanceId); if (t) $('read').textContent = t; };
function size() { const w = Math.max(box.clientWidth, 2), h = Math.max(box.clientHeight, 2); R.setSize(w, h); cam.aspect = w / h; cam.updateProjectionMatrix(); } new ResizeObserver(size).observe(box); size(); lists();
window.graph = {cam, busy: () => !!job};
R.setAnimationLoop(() => { orbit.update(); R.render(scene, cam); const w = box.clientWidth, h = box.clientHeight; for (const t of tags) { const q = t.at.clone().project(cam); t.el.style.left = (q.x + 1) / 2 * w + 'px'; t.el.style.top = (1 - q.y) / 2 * h + 'px'; } });

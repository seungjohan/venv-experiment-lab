import * as THREE from 'three';
import {OrbitControls} from './vendor/OrbitControls.js';
import {GLTFLoader} from './vendor/GLTFLoader.js';
import {RoomEnvironment} from './vendor/RoomEnvironment.js';

const $ = i => document.getElementById(i), box = $('view');
const say = t => { $('say').innerHTML = ''; if (t) { const s = document.createElement('span'); s.textContent = t; $('say').append(s); } };
// Lab axes (x right, y into the urinal, z up) to screen axes.
const V = (x, y, z) => new THREE.Vector3(x, z, -y);

/* ---------- the room ---------- */
let R;
try { R = new THREE.WebGLRenderer({antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}); }
catch (e) { say('This browser cannot show 3D. Try Chrome or Safari with graphics acceleration on.'); throw e; }
box.append(R.domElement);
R.setPixelRatio(Math.min(devicePixelRatio, 1.5)); R.localClippingEnabled = true;
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(36, 1, .05, 12);
scene.background = new THREE.Color('#b9c1c0');
scene.environment = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), .03).texture; scene.environmentIntensity = .5;
cam.position.set(-1.95, 1.3, .55);
const orbit = new OrbitControls(cam, R.domElement); orbit.target.set(0, .8, .04); orbit.enableDamping = true; orbit.minDistance = .15; orbit.maxDistance = 4.5; orbit.maxPolarAngle = 1.75;
const sun = new THREE.DirectionalLight('#fff4e6', 2.1); sun.position.set(-1.6, 3.1, 1.9); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 6; sun.shadow.bias = -.0004; sun.shadow.normalBias = .01;
Object.assign(sun.shadow.camera, {left: -1.8, right: 1.8, top: 2, bottom: -1.6, near: .5, far: 7}); sun.target.position.set(0, .7, 0); scene.add(sun, sun.target);
const fill = new THREE.PointLight('#dbe9ff', 1.3, 6); fill.position.set(.9, 2, 1.5); scene.add(fill);

function tiles(w, h, nx, ny, base, grout, vary) {
  const S = 1024, c = document.createElement('canvas'), b = document.createElement('canvas'); c.width = c.height = b.width = b.height = S;
  const g = c.getContext('2d'), k = b.getContext('2d'); g.fillStyle = grout; g.fillRect(0, 0, S, S); k.fillStyle = '#000'; k.fillRect(0, 0, S, S);
  const tw = S / nx, th = S / ny, gap = 5, col = new THREE.Color();
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
    const q = Math.sin(i * 127.1 + j * 311.7) * 43758.5453, r = q - Math.floor(q);
    col.set(base).offsetHSL(0, 0, (r - .5) * vary); g.fillStyle = '#' + col.getHexString(); g.beginPath(); g.roundRect(i * tw + gap / 2, j * th + gap / 2, tw - gap, th - gap, 4); g.fill();
    k.fillStyle = '#fff'; k.filter = 'blur(2px)'; k.beginPath(); k.roundRect(i * tw + gap / 2 + 1, j * th + gap / 2 + 1, tw - gap - 2, th - gap - 2, 5); k.fill();
  }
  const mk = x => { const t = new THREE.CanvasTexture(x); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(w, h); t.anisotropy = 8; return t; };
  const map = mk(c); map.colorSpace = THREE.SRGBColorSpace; return {map, bumpMap: mk(b), bumpScale: 1.2};
}
const wall = new THREE.Mesh(new THREE.PlaneGeometry(6, 2.8), new THREE.MeshPhysicalMaterial({...tiles(5, 4.67, 6, 12, '#8fa7a3', '#dfe3df', .05), roughness: .22, clearcoat: .5, clearcoatRoughness: .15}));
wall.position.y = 1.4; wall.receiveShadow = true; scene.add(wall);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(6, 5), new THREE.MeshStandardMaterial({...tiles(3, 2.5, 6, 6, '#6d6f6c', '#4c4e4c', .05), roughness: .5}));
floor.rotation.x = -Math.PI / 2; floor.position.z = 1.9; floor.receiveShadow = true; scene.add(floor);

const cut = new THREE.Plane(new THREE.Vector3(1, 0, 0), 0);
const glaze = new THREE.MeshPhysicalMaterial({color: '#f3f3ef', roughness: .12, clearcoat: 1, clearcoatRoughness: .04, side: THREE.DoubleSide, clippingPlanes: [cut], clipShadows: false});
const body = new THREE.Mesh(new THREE.BufferGeometry(), glaze); body.castShadow = body.receiveShadow = true; scene.add(body);
const chrome = new THREE.MeshStandardMaterial({color: '#d9dcdd', metalness: 1, roughness: .16});
const pipe = new THREE.Group(); scene.add(pipe);
function cyl(r, h, x, y, z, rot) { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 40), chrome); m.position.set(x, y, z); if (rot) m.rotation.x = Math.PI / 2; m.castShadow = true; pipe.add(m); return m; }
let spots = {start: null, f1: null, f2: null};
const dot = c => { const m = new THREE.Mesh(new THREE.SphereGeometry(.007, 24, 16), new THREE.MeshStandardMaterial({color: c, emissive: c, emissiveIntensity: .35, roughness: .4, depthTest: true})); scene.add(m); return m; };
spots.start = dot('#e0a100'); spots.f1 = dot('#7a3fb0'); spots.f2 = dot('#7a3fb0');

let person = null;
new GLTFLoader().load('/person.glb', g => { person = g.scene; person.rotation.y = Math.PI; person.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.material.envMapIntensity = .8; } }); scene.add(person); place(); }, undefined, () => say('The person model did not load.'));

/* ---------- water: drawn as one smooth surface from the particles ---------- */
const MAXP = 70000, wg = new THREE.BufferGeometry(), wpos = new THREE.BufferAttribute(new Float32Array(MAXP * 4), 4); wpos.setUsage(THREE.DynamicDrawUsage); wg.setAttribute('position', wpos); wg.setDrawRange(0, 0);
const shared = {uR: {value: .002}, uScale: {value: 1}, uCut: {value: 0}, proj: {value: cam.projectionMatrix}};
const vs = `attribute vec4 position; uniform mat4 viewMatrix, projectionMatrix; uniform float uR, uScale, uCut; varying vec3 vC; varying float vS;
void main(){ vec4 c = viewMatrix*vec4(position.xyz,1.); vC=c.xyz; vS=position.w; gl_Position=projectionMatrix*c; if(position.x<uCut && position.z<0. && vS!=5.) gl_Position=vec4(2.,2.,2.,1.); gl_PointSize=max(uScale*uR/-c.z, 1.6); }`;
const mkp = (fs, o = {}) => new THREE.RawShaderMaterial({vertexShader: 'precision highp float;' + vs, fragmentShader: 'precision highp float; uniform mat4 projectionMatrix; uniform float uR; varying vec3 vC; varying float vS;' + fs, uniforms: shared, ...o});
const depthMat = mkp(`void main(){ vec2 q=gl_PointCoord*2.-1.; float r=dot(q,q); if(r>1.) discard; float z=vC.z+uR*.75*sqrt(1.-r); gl_FragColor=vec4(-z, vS==3.?1.:vS==7.?-1.:0., 0., 1.); }`);
const thickMat = mkp(`void main(){ vec2 q=gl_PointCoord*2.-1.; float r=dot(q,q); if(r>1.) discard; gl_FragColor=vec4(2.*uR*sqrt(1.-r)*.12,0.,0.,1.); }`, {blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false});
const pts = new THREE.Points(wg, depthMat); pts.frustumCulled = false; const wscene = new THREE.Scene(); wscene.add(pts);
const fl = {type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter}, f32 = {type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter};
const rScene = new THREE.WebGLRenderTarget(4, 4, {...fl, samples: 4}); rScene.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType);
const rA = new THREE.WebGLRenderTarget(4, 4, f32), rB = new THREE.WebGLRenderTarget(4, 4, {...f32, depthBuffer: false}), rT = new THREE.WebGLRenderTarget(4, 4, {...fl, depthBuffer: false});
const quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene(); quad.frustumCulled = false; qs.add(quad);
const qv = 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }';
const blur = new THREE.ShaderMaterial({vertexShader: qv, depthTest: false, depthWrite: false, uniforms: {t: {value: null}, dir: {value: new THREE.Vector2()}, uR: shared.uR, uScale: shared.uScale}, fragmentShader: `
varying vec2 vUv; uniform sampler2D t; uniform vec2 dir; uniform float uR,uScale;
void main(){ vec4 c=texture2D(t,vUv); if(c.r<=0.){gl_FragColor=vec4(0.);return;} float px=clamp(uScale*uR/c.r*.9,1.,30.), s=0.,w=0.,o=0.;
 for(int i=-9;i<=9;i++){ float f=float(i)/9.; vec4 d=texture2D(t,vUv+dir*f*px); if(d.r<=0.) continue; float e=(d.r-c.r)/(uR*2.6); float k=exp(-3.*f*f-e*e); s+=d.r*k; o+=d.g*k; w+=k; } gl_FragColor=vec4(s/w,o/w,0.,1.); }`});
const show = new THREE.ShaderMaterial({vertexShader: qv, depthTest: false, depthWrite: false, uniforms: {sc: {value: rScene.texture}, sd: {value: rScene.depthTexture}, t: {value: null}, th: {value: rT.texture}, px: {value: new THREE.Vector2()}, inv: {value: new THREE.Matrix4()}, view: {value: new THREE.Matrix4()}, near: {value: .05}, far: {value: 12}, tint: {value: 1.6}, mark: {value: 1}, L: {value: new THREE.Vector3()}}, fragmentShader: `
varying vec2 vUv; uniform sampler2D sc,sd,t,th; uniform vec2 px; uniform mat4 inv,view; uniform float near,far,tint,mark; uniform vec3 L;
vec3 at(vec2 u,float d){ vec4 p=inv*vec4(u*2.-1.,1.,1.); vec3 r=p.xyz/p.w; return r*(d/-r.z); }
vec3 sky(vec3 d){ float u=d.y*.5+.5; vec3 c=mix(vec3(.16,.17,.17),vec3(.62,.66,.67),smoothstep(.2,.85,u)); c+=vec3(2.2)*smoothstep(.93,.99,d.y)+vec3(1.1)*smoothstep(.86,.9,d.x*.55+d.y*.75+.12); return c; }
void main(){ vec3 bg=texture2D(sc,vUv).rgb; vec4 c=texture2D(t,vUv); vec3 col=bg;
 float zb=texture2D(sd,vUv).r; float sceneD=near*far/(far-zb*(far-near));
 if(c.r>0. && c.r<sceneD+.0015){ vec3 P=at(vUv,c.r);
  float l=texture2D(t,vUv-vec2(px.x,0.)).r,r=texture2D(t,vUv+vec2(px.x,0.)).r,d=texture2D(t,vUv-vec2(0.,px.y)).r,u=texture2D(t,vUv+vec2(0.,px.y)).r;
  vec3 dx1=r>0.?at(vUv+vec2(px.x,0.),r)-P:vec3(9.),dx2=l>0.?P-at(vUv-vec2(px.x,0.),l):vec3(9.); vec3 dx=abs(dx1.z)<abs(dx2.z)?dx1:dx2;
  vec3 dy1=u>0.?at(vUv+vec2(0.,px.y),u)-P:vec3(9.),dy2=d>0.?P-at(vUv-vec2(0.,px.y),d):vec3(9.); vec3 dy=abs(dy1.z)<abs(dy2.z)?dy1:dy2;
  vec3 n=normalize(cross(dx,dy)); if(!(n.z>-2.)) n=vec3(0.,0.,1.); if(n.z<0.) n=-n; vec3 v=normalize(-P); float k=min(texture2D(th,vUv).r,.03);
  float f=.02+.98*pow(1.-max(dot(n,v),0.),5.); vec2 off=n.xy*(.012+k*1.2); vec3 back=texture2D(sc,clamp(vUv-off,0.,1.)).rgb;
  back*=exp(-k*tint*vec3(8.,16.,95.)); vec3 w=normalize((inverse(view)*vec4(reflect(-v,n),0.)).xyz); vec3 h=normalize(v+L); float sp=pow(max(dot(n,h),0.),240.)*5.;
  col=mix(back*(.9+.1*n.y),sky(w),f)+sp; col*=mix(.8,1.,smoothstep(0.,.45,n.z)); if(mark>.5) col=mix(col,(c.g>0.?vec3(.85,.10,.03):vec3(.05,.22,.85))*(.45+.6*n.z)+sp*.5,.85*smoothstep(.25,.6,abs(c.g))); }
 gl_FragColor=vec4(col,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`});
R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.12;
function pass(m, target) { quad.material = m; R.setRenderTarget(target); R.render(qs, quadCam); }
function render() {
  R.setRenderTarget(rScene); R.clear(); R.render(scene, cam);
  const cc = R.getClearColor(new THREE.Color()), ca = R.getClearAlpha(); R.setClearColor(0, 0);
  R.shadowMap.autoUpdate = false;
  pts.material = depthMat; R.setRenderTarget(rA); R.clear(); R.render(wscene, cam);
  pts.material = thickMat; R.setRenderTarget(rT); R.clear(); R.render(wscene, cam);
  let a = rA, b = rB;
  for (let i = 0; i < 2; i++) { blur.uniforms.t.value = a.texture; blur.uniforms.dir.value.set(show.uniforms.px.value.x, 0); pass(blur, b); [a, b] = [b, a]; blur.uniforms.t.value = a.texture; blur.uniforms.dir.value.set(0, show.uniforms.px.value.y); pass(blur, b); [a, b] = [b, a]; }
  R.setClearColor(cc, ca); R.shadowMap.autoUpdate = true;
  const u = show.uniforms; u.t.value = a.texture; u.inv.value.copy(cam.projectionMatrixInverse); u.view.value.copy(cam.matrixWorldInverse); u.L.value.copy(sun.position).normalize().transformDirection(cam.matrixWorldInverse);
  pass(show, null);
}
function size() {
  const w = Math.max(box.clientWidth, 2), h = Math.max(box.clientHeight, 2), d = R.getPixelRatio(), W = Math.floor(w * d), H = Math.floor(h * d);
  R.setSize(w, h); cam.aspect = w / h; cam.updateProjectionMatrix(); for (const t of [rScene, rA, rB, rT]) t.setSize(W, H);
  show.uniforms.px.value.set(1 / W, 1 / H); shared.uScale.value = H * cam.projectionMatrix.elements[5];
}
new ResizeObserver(size).observe(box); size();

/* ---------- settings ---------- */
const setup = await (await fetch('/setup')).json(), {settings, shapes, defaults} = setup;
let p = {...defaults.oval, ...setup.now}, stats = {}, busy = false;
const fields = {}, applies = k => settings[k][7] === '*' || settings[k][7].split(' ').includes(p.shape);
const post = (u, b) => fetch(u, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(b)}).then(r => { if (!r.ok) throw Error('The lab refused that change.'); return r.json(); });
let timer; const send = () => { clearTimeout(timer); timer = setTimeout(() => post('/set', {p}).catch(lost), 60); };
const lost = () => say('The lab program has stopped. Start it again with: uv run python lab.py');
for (const [k, t] of Object.entries(shapes)) { const b = document.createElement('button'); b.textContent = t; b.dataset.k = k; b.onclick = () => { const own = Object.fromEntries(Object.keys(p).filter(x => settings[x]?.[7] === '*').map(x => [x, p[x]])); p = {...defaults[k], ...own, shape: k}; draw(); send(); }; $('shapes').append(b); }
const groups = {};
for (const [k, [g, label, unit, lo, hi, step]] of Object.entries(settings)) {
  if (!groups[g]) { const d = document.createElement('details'); d.open = g !== 'Liquid and gravity'; const s = document.createElement('summary'); s.textContent = g; d.append(s); $('groups').append(d); groups[g] = d; }
  const s = document.createElement('div'); s.className = 's'; const l = document.createElement('label'), r = document.createElement('input'), n = document.createElement('input'), u = document.createElement('span');
  l.textContent = label; l.htmlFor = 'n_' + k; r.type = 'range'; n.type = 'number'; n.id = 'n_' + k; r.setAttribute('aria-label', label); u.textContent = unit;
  for (const i of [r, n]) { i.min = lo; i.max = hi; i.step = i === n ? 'any' : step; }
  r.oninput = () => { p[k] = +r.value; n.value = r.value; place(); send(); }; n.onchange = () => { const v = Math.min(hi, Math.max(lo, +n.value || 0)); p[k] = v; n.value = r.value = v; place(); send(); };
  r.ondblclick = () => { p[k] = defaults[p.shape][k]; draw(); send(); }; r.title = 'Double-click to reset';
  s.append(l, r, n, u); groups[g].append(s); fields[k] = {s, r, n};
}
function draw() {
  for (const b of $('shapes').children) b.setAttribute('aria-pressed', b.dataset.k === p.shape);
  for (const [k, f] of Object.entries(fields)) { f.s.hidden = !applies(k); f.s.style.display = applies(k) ? '' : 'none'; f.r.value = f.n.value = p[k]; }
  const old = $('sk').value; $('sk').innerHTML = ''; for (const k in settings) if (applies(k) && settings[k][0] !== 'Simulation') $('sk').add(new Option(`${settings[k][0]}: ${settings[k][1]}`, k)); if ([...$('sk').options].some(o => o.value === old)) $('sk').value = old; else range(); place();
}
function range() { const k = $('sk').value, [, , , lo, hi] = settings[k], w = (hi - lo) / 5; $('s0').value = +Math.max(lo, p[k] - w).toFixed(2); $('s1').value = +Math.min(hi, p[k] + w).toFixed(2); }
$('sk').onchange = range;
function place() {
  const h = .866 * p.stature / 175.6 + p.outlet / 100, k = p.stature / 180; spots.start.position.copy(V(p.side / 100, -p.gap / 100, h));
  const o = p.shape === 'arc' ? 'a_' : 'e_', up = p.raise / 100; spots.f1.visible = spots.f2.visible = (p.shape === 'oval' || p.shape === 'arc') && look.points; spots.f1.position.copy(V(0, p[o + 'y1'] / 100, p[o + 'z1'] / 100 + up)); spots.f2.position.copy(V(0, p[o + 'y2'] / 100, p[o + 'z2'] / 100 + up));
  if (person) { person.scale.setScalar(k); person.position.copy(V(p.side / 100, -p.gap / 100 - .115 * k, 0)); }
}

/* ---------- view options ---------- */
const look = {cut: 0, person: 1, points: true, mark: true, tint: 1};
const opt = (t, el) => { const l = document.createElement('label'); if (el.type === 'checkbox') { l.append(el, ' ' + t); } else l.append(t, el); $('look').append(l); return el; };
const slide = (t, lo, hi, v, f) => { const i = document.createElement('input'); Object.assign(i, {type: 'range', min: lo, max: hi, step: .01}); i.value = v; i.oninput = () => f(+i.value); opt(t, i); };
const tick = (t, v, f) => { const i = document.createElement('input'); i.type = 'checkbox'; i.checked = v; i.onchange = () => f(i.checked); opt(t, i); };
slide('Cut the urinal open', -.4, .4, 0, v => { cut.constant = -v; shared.uCut.value = v; });
slide('Show the person', 0, 1, 1, v => { look.person = v; if (person) { person.visible = v > .02; person.traverse(o => { if (o.isMesh) { o.material.transparent = v < 1; o.material.opacity = v; o.castShadow = v > .5; } }); } });
slide('Water color', 0, 3, 1.6, v => { show.uniforms.tint.value = v; });
tick('Color escaped water', true, v => { show.uniforms.mark.value = +v; }); tick('Show the oval’s two points', true, v => { look.points = v; place(); });

tick('Show where splash starts', false, v => { look.map = v; mapped = ''; paint(); });

/* ---------- splash map: colors on the ceramic where splash leaves it ---------- */
let mapped = '', painting = false;
const heat = [[0, '#f3f3ef'], [.12, '#f7d768'], [.45, '#ee8433'], [1, '#a5132b']].map(([a, c]) => [a, new THREE.Color(c)]);
async function paint() {
  const on = !!look.map, g = body.geometry, n = g.attributes.position?.count || 0; $('key').hidden = !on;
  if (!on) { if (glaze.vertexColors) { glaze.vertexColors = false; glaze.color.set('#f3f3ef'); glaze.needsUpdate = true; } return; }
  const id = `${run}:${stats.t}:${n}`; if (painting || !n || id === mapped) return; painting = true;
  try {
    const a = new Float32Array(await (await fetch('/splashmap')).arrayBuffer()); if (a.length !== n || g !== body.geometry) return;
    let hi = 0; for (const v of a) if (v > hi) hi = v; const C = new Float32Array(n * 3), q = new THREE.Color();
    for (let i = 0; i < n; i++) { const t = hi ? Math.sqrt(a[i] / hi) : 0; let k = 1; while (k < heat.length - 1 && t > heat[k][0]) k++; q.copy(heat[k - 1][1]).lerp(heat[k][1], (t - heat[k - 1][0]) / (heat[k][0] - heat[k - 1][0])); q.toArray(C, i * 3); }
    g.setAttribute('color', new THREE.BufferAttribute(C, 3)); if (!glaze.vertexColors) { glaze.vertexColors = true; glaze.color.set('#ffffff'); glaze.needsUpdate = true; }
    $('keyhi').textContent = hi ? fx(hi, 3) + ' mL/cm²' : 'no splash yet'; mapped = id;
  } catch (e) { console.error(e); } finally { painting = false; }
}
setInterval(paint, 1000);

/* ---------- frames from the simulation ---------- */
let run = -1, frames = [], mesh = -1, at = 0, live = true, playing = false, d0 = .0016, stamp = 0, clock = 0;
async function loadMesh(id) {
  const b = await (await fetch('/mesh?' + id)).arrayBuffer(); if (b.byteLength < 8) return; const [n, m] = new Uint32Array(b, 0, 2), a = new Float32Array(b, 8, n * 3), q = new Float32Array(b, 8 + n * 12, n * 3), t = new Uint32Array(b, 8 + n * 24, m * 3), A = new Float32Array(n * 3), N = new Float32Array(n * 3); let deep = .3, top = 0;
  for (let i = 0; i < n; i++) { const o = 3 * i; A[o] = a[o]; A[o + 1] = a[o + 2]; A[o + 2] = -a[o + 1]; N[o] = q[o]; N[o + 1] = q[o + 2]; N[o + 2] = -q[o + 1]; deep = Math.max(deep, a[o + 1]); top = Math.max(top, a[o + 2]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(A, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(t), 1)); body.geometry.dispose(); body.geometry = g; mesh = id; mapped = ''; paint();
  wall.position.z = -deep - .002; for (const c of pipe.children) c.geometry.dispose(); pipe.clear(); const z = -deep + .05, h = Math.min(1.75, Math.max(top + .28, 1.3)); cyl(.011, h - top + .02, 0, (h + top) / 2, z); cyl(.024, .012, 0, top + .008, z); cyl(.03, .05, 0, h, z + .005, true); cyl(.024, .012, 0, h, z + .036, true); cyl(.034, .006, 0, h, -deep + .004, true); cyl(.013, .05, 0, h, -deep + .025, true);
}
async function poll() {
  let wait = 40;
  try {
    const b = await (await fetch(`/frames?run=${run}&since=${frames.length}`)).arrayBuffer(), v = new DataView(b), hl = v.getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, hl)));
    if (h.run !== run) { run = h.run; frames = []; live = true; at = 0; } if (h.since === frames.length) { let o = 4 + hl; for (let i = 0; i < h.count; i++) { const t = v.getFloat32(o, true), n = v.getUint32(o + 4, true); frames.push({t, n, q: new Int16Array(b, o + 8, n * 4)}); o += 8 + n * 8; } }
    stats = h.stats; playing = h.playing; d0 = h.d0; shared.uR.value = d0 * 1.7; if (h.mesh !== mesh) await loadMesh(h.mesh);
    if (h.total > frames.length) wait = 0; if (live && frames.length) put(frames.length - 1); $('time').max = Math.max(frames.length - 1, 0); info(h.error); busy = false;
  } catch (e) { console.error(e); lost(); wait = 1000; }
  setTimeout(poll, wait);
}
function put(i) { at = i; const f = frames[i]; if (!f) return; const a = wpos.array, q = f.q; for (let j = 0; j < f.n; j++) { const o = 4 * j; a[o] = q[o] / 1e4; a[o + 1] = q[o + 2] / 1e4; a[o + 2] = -q[o + 1] / 1e4; a[o + 3] = q[o + 3]; } wpos.clearUpdateRanges(); wpos.addUpdateRange(0, f.n * 4); wpos.needsUpdate = true; wg.setDrawRange(0, f.n); $('time').value = i; $('clock').textContent = f.t.toFixed(3) + ' s'; }
const fx = (v, d = 1) => v == null || Number.isNaN(+v) || v === '' ? '–' : (+v).toFixed(d);
function info(err) {
  const s = stats; $('nums').innerHTML = `<dt>Water that gets out</dt><dd class="big">${fx(s.out, 2)}%</dd><dt>Splash made (leaves the wall)</dt><dd>${fx(s.made, 2)}%</dd><dt>Thrown out as drops (red)</dt><dd>${fx(s.thrown, 2)}%</dd><dt>Ran over the edge (blue)</dt><dd>${fx(s.ran, 2)}%</dd><dt>Stream that misses</dt><dd>${fx(s.missed)}%</dd><dt>Average impact angle</dt><dd>${fx(s.angle, 0)}°</dd><dt>Water used</dt><dd>${fx(s.total_ml)} mL</dd>`;
  const over = s.done; $('play').textContent = over ? 'Run again' : playing ? 'Pause water' : s.t ? 'Continue' : 'Start water'; $('save').disabled = !s.t || !!sweeping;
  say(err ? 'The simulation stopped. ' + err : sweeping ? sweeping : s.full ? 'This test reached the water limit. Use a coarser grain for longer tests.' : over ? 'Test finished. Drag the bar to replay it, or save it.' : playing ? 'Simulating in slow motion.' : '');
}
$('play').onclick = () => { setReplay(false); live = true; if (stats.done) post('/set', {p, restart: true, playing: true}).catch(lost); else post('/set', {p, playing: !playing}).catch(lost); };
$('again').onclick = () => { setReplay(false); live = true; post('/set', {p, restart: true}).catch(lost); };
let replaying = false; const setReplay = v => { replaying = v; $('replay').setAttribute('aria-pressed', v); if (v) { live = false; if (at >= frames.length - 1) at = 0; clock = frames[at]?.t || 0; } };
$('replay').onclick = () => setReplay(!replaying); $('time').oninput = () => { setReplay(false); live = +$('time').value === frames.length - 1; put(+$('time').value); };

/* ---------- saved tests and ranges ---------- */
let runs = [], sweeping = '', stop = false;
async function list() {
  runs = await (await fetch('/runs')).json(); const el = $('runs'); if (!runs.length) { el.innerHTML = '<p>None yet. Save a test to compare it here.</p>'; return; }
  el.innerHTML = '<table><thead><tr><th>Shape</th><th>Out</th><th>Miss</th><th>Angle</th></tr></thead><tbody></tbody></table>';
  runs.slice(-40).reverse().forEach(r => { const t = document.createElement('tr'); t.tabIndex = 0; t.title = 'Load these settings'; for (const x of [(shapes[r.shape] || r.shape) + (r.note ? ', ' + r.note : ''), fx(r.out, 2) + '%', fx(r.missed) + '%', fx(r.angle, 0) + '°']) { const d = document.createElement('td'); d.textContent = x; t.append(d); } const go = () => { p = {...defaults[r.shape], shape: r.shape}; for (const k in settings) if (r[k] !== undefined && r[k] !== '') p[k] = +r[k]; draw(); send(); }; t.onclick = go; t.onkeydown = e => { if (e.key === 'Enter') go(); }; el.querySelector('tbody').append(t); });
}
$('save').onclick = async () => { try { await post('/save', {}); await list(); } catch { lost(); } };
function chart(k, d) {
  const W = 250, H = 150, l = 34, b = 32, hi = Math.max(1, ...d.map(q => Math.max(q.out, q.missed))) * 1.1, x0 = d[0].v, x1 = d.at(-1).v, X = v => l + (W - l - 10) * (x1 === x0 ? .5 : (v - x0) / (x1 - x0)), Y = v => H - b - (H - b - 10) * v / hi;
  const line = (f, c, dash) => `<polyline fill="none" stroke="${c}" stroke-width="2" ${dash ? 'stroke-dasharray="4 3"' : ''} points="${d.map(q => X(q.v) + ',' + Y(q[f])).join(' ')}"/>` + d.map(q => `<circle cx="${X(q.v)}" cy="${Y(q[f])}" r="3.5" fill="${c}"><title>${fx(q.v, 2)}: ${fx(q[f])}%</title></circle>`).join('');
  $('chart').innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Splash out and stream missed for each step"><line x1="${l}" x2="${W - 8}" y1="${H - b}" y2="${H - b}" stroke="#aab4b4"/><text x="${l - 4}" y="${Y(hi / 1.1) + 4}" text-anchor="end">${fx(hi / 1.1, hi < 11 ? 1 : 0)}%</text><text x="${l - 4}" y="${H - b}" text-anchor="end">0</text>${line('missed', '#6b7a7e', 1)}${line('out', '#c43d1d')}<text x="${l}" y="${H - 16}">${fx(x0, 1)}</text><text x="${W - 8}" y="${H - 16}" text-anchor="end">${fx(x1, 1)} ${settings[k][2]}</text><text x="${l}" y="${H - 2}">Red: gets out. Dashed: misses.</text></svg>`;
}
$('sweep').onclick = async () => {
  if (sweeping) { stop = true; return; } const k = $('sk').value, n = Math.min(25, Math.max(2, Math.round(+$('sn').value) || 5)), a = +$('s0').value, b = +$('s1').value, was = {...p}, d = []; stop = false; $('sweep').textContent = 'Stop the range'; setReplay(false);
  try { for (let i = 0; i < n && !stop; i++) {
    const v = Math.min(settings[k][4], Math.max(settings[k][3], a + (b - a) * i / (n - 1))); p = {...was, [k]: v}; sweeping = `Test ${i + 1} of ${n}: ${settings[k][1].toLowerCase()} ${fx(v, 2)} ${settings[k][2]}`; fields[k].r.value = fields[k].n.value = +v.toFixed(3); place(); const before = run; live = true;
    await post('/set', {p, restart: true, playing: true}); while (!stop && (run === before || !stats.done)) { await new Promise(r => setTimeout(r, 100)); }
    if (!stop) { const r = await post('/save', {note: `${settings[k][1].toLowerCase()} ${fx(v, 1)}`}); d.push({v, out: +r.out, missed: +r.missed}); chart(k, d); await list(); } } }
  catch { lost(); } sweeping = ''; $('sweep').textContent = 'Run the range'; p = was; draw(); await post('/set', {p, playing: false}).catch(lost);
};

draw(); list(); poll(); let last = performance.now();
window.lab = {cam, orbit, stats: () => stats, count: () => frames.length, settings: () => p, look};
R.setAnimationLoop(now => {
  const dt = Math.min((now - last) / 1000, .1); last = now;
  if (replaying && frames.length > 1) { clock += dt * (Math.max(.01, +$('rate').value) || .1); if (clock > frames.at(-1).t) clock = 0; let i = 0; while (i < frames.length - 1 && frames[i].t < clock) i++; if (i !== at) put(i); }
  orbit.update(); render();
});

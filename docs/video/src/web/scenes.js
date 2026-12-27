import * as THREE from 'three';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';

const W = 1920, H = 1080;
const ov = document.getElementById('ov');
const scene = new URLSearchParams(location.search).get('scene') || 'hero';
const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('gl'), antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.setClearColor(0x000000, 0);
const sc = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(28, W / H, 5, 5000);
sc.add(new THREE.HemisphereLight(0xffffff, 0x2a2a26, 1.4));
const key = new THREE.DirectionalLight(0xffffff, 2.6); key.position.set(260, 520, 380); key.castShadow = true;
key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -400, right: 400, top: 400, bottom: -400, near: 10, far: 2000 }); key.shadow.bias = -0.0005; key.shadow.radius = 6;
sc.add(key);
const rim = new THREE.DirectionalLight(0x9fc7ff, 1.1); rim.position.set(-400, 260, -420); sc.add(rim);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), new THREE.ShadowMaterial({ opacity: 0.38 }));
ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; sc.add(ground);

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = (x) => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const easeOut = (x) => 1 - Math.pow(1 - clamp(x), 3);
const prog = (t, a, d) => clamp((t - a) / d);
const el = (html, style = '', cls = 'blk') => { const d = document.createElement('div'); d.className = cls; d.style.cssText = style; d.innerHTML = html; ov.appendChild(d); return d; };
const anims = [];
// fade/slide-in element el between times a..a+d, optional fade out at o
const show = (e, a, d = .7, dy = 30, o = null, od = .5) => anims.push((t) => {
  const p = easeOut(prog(t, a, d)), q = o === null ? 1 : 1 - ease(prog(t, o, od));
  e.style.opacity = p * q; e.style.transform = `translateY(${(1 - p) * dy}px)`;
});
const header = (kicker, title, sub, x = 130, y = 110, a = .2, w = 900) => {
  const k = el(`<div class="kicker">${kicker}</div>`, `left:${x}px;top:${y}px`);
  const h = el(`<div class="h1">${title}</div>`, `left:${x}px;top:${y + 34}px;width:${w}px`);
  show(k, a, .6, 16); show(h, a + .15, .8, 34);
  let s = null; if (sub) { s = el(`<div class="sub">${sub}</div>`, `left:${x}px;top:${y + 34 + (title.includes('<br>') ? 160 : 92)}px;width:${w}px`); show(s, a + .4, .8, 24); }
  return { k, h, s };
};
const loader = new STLLoader();
const manifest = await (await fetch('../parts/parts.json')).json();
const loadPart = (name) => new Promise((res) => loader.load(`../parts/${name}.stl`, (g) => { g.computeVertexNormals(); res(g); }));
const mat = (c) => new THREE.MeshStandardMaterial({ color: new THREE.Color(c), roughness: .55, metalness: .05, side: THREE.DoubleSide });

// PCB texture from KiCad layer SVGs
async function pcbCanvas(S = 22) {
  const W0 = 70 * S, H0 = 50 * S, cv = document.createElement('canvas'); cv.width = W0; cv.height = H0;
  const g = cv.getContext('2d'); g.fillStyle = '#145c3a'; g.fillRect(0, 0, W0, H0);
  const layer = async (file, color, alpha = 1) => {
    const img = new Image(); img.src = `../pcb/${file}.svg`; await img.decode();
    const o = document.createElement('canvas'); o.width = W0; o.height = H0; const og = o.getContext('2d');
    og.drawImage(img, -5.4821 * S, -1.3786 * S, 80.9498 * S, 54.7878 * S);
    og.globalCompositeOperation = 'source-in'; og.fillStyle = color; og.fillRect(0, 0, W0, H0);
    g.globalAlpha = alpha; g.drawImage(o, 0, 0); g.globalAlpha = 1;
  };
  await layer('F.Cu', '#1f7a4f'); await layer('F.Mask', '#d9b45a'); await layer('F.Silkscreen', '#f4f4ee');
  return cv;
}

// Build a robot group from manifest parts (scad coords, Z up) -> returns {root, parts}
async function buildRobot(group, skip = []) {
  const root = new THREE.Group(); const inner = new THREE.Group(); inner.rotation.x = -Math.PI / 2; root.add(inner);
  const parts = [];
  for (const p of manifest[group]) {
    if (skip.includes(p.name)) continue;
    const g = await loadPart(p.name);
    const m = new THREE.Mesh(g, mat(p.color)); m.castShadow = true; m.receiveShadow = true;
    const holder = new THREE.Group(); holder.add(m); inner.add(holder);
    g.computeBoundingBox(); const c = new THREE.Vector3(); g.boundingBox.getCenter(c);
    const part = { ...p, mesh: m, holder, center: c };
    if (p.name.endsWith('pcb')) {
      const bb = g.boundingBox, tex = new THREE.CanvasTexture(await pcbCanvas()); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
      const top = new THREE.Mesh(new THREE.PlaneGeometry(bb.max.x - bb.min.x, bb.max.y - bb.min.y), new THREE.MeshStandardMaterial({ map: tex, roughness: .45 }));
      top.position.set(c.x, c.y, bb.max.z + .05); holder.add(top);
    }
    parts.push(part);
  }
  // centre on chassis footprint
  const box = new THREE.Box3().setFromObject(inner); const ctr = box.getCenter(new THREE.Vector3());
  inner.position.set(-ctr.x, -box.min.y, -ctr.z);
  return { root, inner, parts, box };
}
const setExplode = (rb, k, mult = 1.25) => { for (const p of rb.parts) { const e = p.explode; p.holder.position.set(e[0] * k * mult, e[1] * k * mult, e[2] * k * mult); } };
const project = (v) => { const p = v.clone().project(cam); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H]; };
const worldOf = (p) => p.holder.localToWorld(p.center.clone());
// floating labels with leader lines
const svgNS = 'http://www.w3.org/2000/svg';
const lines = document.createElementNS(svgNS, 'svg'); lines.id = 'lines'; lines.style.zIndex = 5; lines.setAttribute('width', W); lines.setAttribute('height', H); ov.appendChild(lines);
function makeLabels(rb, cx) {
  return rb.parts.filter((p) => p.label).map((p) => {
    const lab = el(p.label, '', 'lab'), dot = el('', '', 'dot');
    const ln = document.createElementNS(svgNS, 'line'); ln.setAttribute('stroke', '#0071e4'); ln.setAttribute('stroke-width', '2'); lines.appendChild(ln);
    return { p, lab, dot, ln, cx };
  });
}
function placeLabels(L, alpha) {
  const pts = L.map((l) => ({ l, xy: project(worldOf(l.p)) }));
  // lock each label's side and stacking order the first time labels are shown, so they never swap or jump
  if (!L.locked && alpha > 0) {
    for (const q of pts) q.l.side = q.xy[0] < q.l.cx ? -1 : 1;
    for (const side of [-1, 1]) pts.filter((q) => q.l.side === side).sort((x, y) => x.xy[1] - y.xy[1]).forEach((q, i) => { q.l.rank = i; });
    L.locked = true;
  }
  if (!L.locked) { for (const l of L) { for (const e of [l.lab, l.dot]) e.style.opacity = 0; l.ln.setAttribute('opacity', 0); } return; }
  for (const side of [-1, 1]) {
    const S = pts.filter((q) => q.l.side === side).sort((x, y) => x.l.rank - y.l.rank);
    let lastY = -1e9;
    S.forEach((q, i) => {
      const ty = Math.max(q.xy[1] - 18, lastY + 52); lastY = ty;
      const tx = side < 0 ? Math.min(q.xy[0] - 110, q.l.cx - 230) : Math.max(q.xy[0] + 110, q.l.cx + 230);
      const l = q.l; const k = l.sx === undefined ? 1 : 0.16;      // ease toward the target every frame
      l.sx = l.sx === undefined ? tx : l.sx + (tx - l.sx) * k; l.sy = l.sy === undefined ? ty : l.sy + (ty - l.sy) * k;
      const { lab, dot, ln } = l; const w = lab.offsetWidth;
      lab.style.left = (side < 0 ? l.sx - w : l.sx) + 'px'; lab.style.top = (l.sy - 20) + 'px';
      dot.style.left = q.xy[0] + 'px'; dot.style.top = q.xy[1] + 'px';
      ln.setAttribute('x1', q.xy[0]); ln.setAttribute('y1', q.xy[1]); ln.setAttribute('x2', l.sx); ln.setAttribute('y2', l.sy);
      const a = easeOut(clamp(alpha * 1.8 - i * 0.12));               // staggered fade, no pop-in
      lab.style.opacity = a; lab.style.transform = `translateX(${side * (1 - a) * 24}px)`; dot.style.opacity = a; ln.setAttribute('opacity', a);
    });
  }
}
const camOrbit = (r, az, el_, target = [0, 30, 0]) => { const a = az * Math.PI / 180, e = el_ * Math.PI / 180;
  cam.position.set(target[0] + r * Math.cos(e) * Math.sin(a), target[1] + r * Math.sin(e), target[2] + r * Math.cos(e) * Math.cos(a)); cam.lookAt(...target); cam.updateMatrixWorld(); };

// ---------- scenes ----------
let draw3d = true; let update = () => {};
const S = {};

S.hero = async () => {
  const rb = await buildRobot('tractor'); sc.add(rb.root); rb.root.position.x = 210;
  header('Naujiena', 'Susipažinkite –<br>M-Bot.', 'Robotukas, kurį surenki, užprogramuoji<br>ir išbandai pats.', 130, 330, .3, 800);
  const pills = el('<span class="pill">8–14 metų</span> &nbsp;<span class="pill">Bluetooth</span> &nbsp;<span class="pill">3D spausdintas</span>', 'left:130px;top:760px'); show(pills, 1.4, .7, 20);
  update = (t) => { const p = easeOut(prog(t, 0, 1.6)); rb.root.rotation.y = Math.PI - 0.95 + t * 0.3; rb.root.position.y = (1 - p) * -40; rb.root.scale.setScalar(.85 + .15 * p);
    camOrbit(620, 0, 22, [120, 40, 0]); };
};

S.specs = async () => {
  const rb = await buildRobot("tractor"); sc.add(rb.root);
  const k = el('<div class="kicker">Specifikacija</div>', 'left:930px;top:120px'); show(k, .1, .6, 14);
  const h = el('<div class="h2">Kas viduje?</div>', 'left:930px;top:152px'); show(h, .2, .7, 26);
  const rows = [['Smegenys', 'ESP32-C3 · Bluetooth LE'], ['Varikliai', '2 × TT 1:48 · DRV8833'], ['Jutikliai', 'Ultragarsas + 2 linijos jutikliai'],
    ['Maitinimas', '4 × AA (NiMH arba šarminės)'], ['Signalai', '2 LED · garsiakalbis · mygtukas'], ['Plokštė', '70 × 50 mm · surenka JLCPCB'],
    ['Dydis', '122 × 179 × 66 mm'], ['Spausdinimas', '230 g · ~23 val. · be atramų']];
  rows.forEach(([a, b], i) => { const r = el(`<div class="spec"><b>${a}</b><span>${b}</span></div>`, `left:930px;top:${250 + i * 82}px;width:860px`); show(r, .7 + i * .38, .6, 18); });
  update = (t) => { rb.root.rotation.y = Math.PI + 0.75 - t * 0.3; camOrbit(640, 0, 20, [170, 35, 0]); };
};

async function explodeScene(group, kicker, title, sub, opts = {}) {
  const rb = await buildRobot(group, opts.skip || []); sc.add(rb.root);
  header(kicker, title, sub, 110, 80, .2, 1200);
  const L = makeLabels(rb, W / 2);
  const tl = opts.tl || [1.6, 2.6, 7.0, 2.4];  // start explode, dur, start reassemble, dur
  const caption = el('', 'left:110px;bottom:70px;font-weight:600;font-size:24px;color:#8f8f8a', 'blk');
  update = (t) => {
    const k = ease(prog(t, tl[0], tl[1])) * (1 - ease(prog(t, tl[2], tl[3])));
    setExplode(rb, k, opts.mult || 1.6);
    rb.root.rotation.y = Math.PI - 0.6 + t * .09;
    camOrbit(opts.r || 720 + 260 * k, 0, 24, [0, 40 + 70 * k, 0]);
    rb.root.updateMatrixWorld(true);
    placeLabels(L, clamp((k - .55) / .3));
    caption.innerHTML = k > .02 ? (t < tl[2] ? '● Išardome' : '● Surenkame atgal') : '';
    caption.style.opacity = clamp(Math.min((t - tl[0]) * 3, (tl[2] + tl[3] - t) * 3 + .0001));
  };
}
S.explode = () => explodeScene('tractor', 'Iš ko jis sudarytas', 'Išardom ir vėl surenkam.', null);
S.roverx = () => explodeScene('rover', 'Marsaeigio kėbulas', 'Tas pats robotas – nauja išvaizda.', null, { skip: ['r_bumper'], tl: [1.2, 2.2, 5.2, 2.0], mult: 0.85 });

S.bodies = async () => {
  const a = await buildRobot('tractor'); const b = await buildRobot('rover');
  sc.add(a.root, b.root); a.root.position.x = -190; b.root.position.x = 190;
  header('Keičiami kėbulai', 'Vienas pagrindas – skirtingi kėbulai.', null, 130, 90, .2, 1600);
  const la = el('<div class="h2" style="font-size:34px">Traktorius</div><div class="sub" style="font-size:20px">Variklio dangtis = baterijų durelės</div>', 'left:300px;top:860px;width:520px;text-align:center');
  const lb = el('<div class="h2" style="font-size:34px">Marsaeigis</div><div class="sub" style="font-size:20px">Saulės bateria · švytintis stiebas</div>', 'left:1100px;top:860px;width:520px;text-align:center');
  show(la, .8, .7, 20); show(lb, 1.1, .7, 20);
  update = (t) => { a.root.rotation.y = Math.PI - 0.7 + t * .3; b.root.rotation.y = Math.PI - 0.7 + t * .3; camOrbit(900, 0, 20, [0, 45, 0]); };
};

S.arm = async () => {
  const rb = await buildRobot('rover', ['r_bumper']); sc.add(rb.root);
  // arm parts in the same inner frame
  const inner = rb.inner, A = {};
  for (const p of manifest.arm) A[p.name] = { ...p, g: await loadPart(p.name) };
  const mk = (n) => { const m = new THREE.Mesh(A[n].g, mat(A[n].color)); m.castShadow = true; return m; };
  for (const n of ['a_frame', 'a_cam', 'a_deck', 'a_servo']) inner.add(mk(n));
  const pivot = new THREE.Group(); pivot.position.set(0, 151, 54); inner.add(pivot);
  const off = new THREE.Group(); off.position.set(0, -151, -54); pivot.add(off);
  off.add(mk('a_yoke'));
  const jaws = [];
  for (const sx of [1, -1]) { const w = new THREE.Group(); w.scale.x = sx; off.add(w);
    const j = new THREE.Group(); j.position.set(14, 180, 0); w.add(j); j.add(mk('a_jaw')); j.add(mk('a_pad')); jaws.push(j); }
  const ball = new THREE.Mesh(new THREE.SphereGeometry(20, 48, 32), new THREE.MeshStandardMaterial({ color: 0xff5a1f, roughness: .5 })); ball.castShadow = true; inner.add(ball);
  // re-centre including arm
  const box = new THREE.Box3().setFromObject(inner);
  const phiT = [[0, 44], [3.75, 31.46], [7.5, 18.57], [11.25, 5], [75, 5]];
  const lerpT = (T, x) => { for (let i = 1; i < T.length; i++) if (x <= T[i][0]) { const [a, b] = [T[i - 1], T[i]]; return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]); } return T[T.length - 1][1]; };
  const rot = (y, z, a) => { const c = Math.cos(a), s = Math.sin(a), dy = y - 151, dz = z - 54; return [151 + dy * c - dz * s, 54 + dy * s + dz * c]; };
  header('Priedas', 'Griebtuvas, kuris<br>tikrai pakelia.', null, 110, 90, .2, 900);
  const facts = [['1 servo', 'du judesiai: pakelia ir suspaudžia'], ['20–45 mm', 'kamuoliukai ir „Marso akmenys“'], ['≤ 0,55 N', 'švelnus spyruoklės suspaudimas'], ['~6 €', 'priedo savikaina']];
  facts.forEach(([a, b], i) => { const r = el(`<div class="card" style="width:430px"><div class="num" style="font-size:40px">${a}</div><div class="sub" style="font-size:21px">${b}</div></div>`, `left:110px;top:${400 + i * 150}px`); show(r, 3.2 + i * .45, .6, 24); });
  const posLab = el('', 'right:110px;bottom:80px;font-weight:600;font-size:24px;color:#8f8f8a;text-align:right');
  update = (t) => {
    // 0-1.6 open/down, 1.6-4.2 lift to 100, 4.2-6.8 hold, 6.8-8.6 lower, release
    const pos = 100 * (ease(prog(t, 1.6, 2.6)) * (1 - ease(prog(t, 7.0, 1.8))));
    const th = pos * .75, thr = th * Math.PI / 180; pivot.rotation.x = thr;
    let phi = lerpT(phiT, th); if (th >= 3.5 && t < 8.2) phi = Math.max(phi, 32.3);
    for (const j of jaws) j.rotation.z = -phi * Math.PI / 180;
    const ga = th >= 3.5 && t < 8.2 ? (th - 3.5) * Math.PI / 180 : 0; const [by, bz] = rot(216, 20, ga); ball.position.set(0, by, bz);
    rb.root.rotation.y = Math.PI - 1.15 + Math.sin(t * .3) * .1;
    camOrbit(600, 0, 15, [190, 70, 0]); rb.root.position.x = 280;
    posLab.textContent = `A ${Math.round(pos)}  ·  rankos padėtis ${Math.round(pos)} %`;
  };
};

S.pcb = async () => {
  draw3d = false;
  header('Elektronika', 'Mūsų pačių suprojektuota plokštė.', '70 × 50 mm · 2 sluoksniai · surenkama gamykloje', 110, 80, .2, 1500);
  const cv = await pcbCanvas(16); cv.style.cssText = 'position:absolute;left:0;top:0;width:1000px;height:714px;border-radius:18px;box-shadow:0 50px 90px rgba(0,0,0,.55)';
  const wrap = el('', 'left:480px;top:270px;width:1000px;height:714px;perspective:1600px'); const card = document.createElement('div');
  card.style.cssText = 'position:absolute;inset:0;transform-style:preserve-3d'; card.appendChild(cv); wrap.appendChild(card);
  const meta = await (await fetch('../pcb/pcb.json')).json(); const fp = Object.fromEntries(meta.fps.map((f) => [f[0], f]));
  const sx = 1000 / 70, call = [['U1', 'ESP32-C3 – smegenys + BLE', 1], ['U4', 'DRV8833 – variklių valdiklis', -1], ['J1', 'USB-C – programavimui', -1], ['U3', 'HT7833 – 3,3 V maitinimas', -1],
    ['BZ1', 'Garsiakalbis', -1], ['J8', 'Jungtis griebtuvui', -1], ['J7', 'Ultragarso jutiklis', 1], ['SW1', 'Įjungimo jungiklis', -1]];
  const cs = call.map(([r, txt, side], i) => { const f = fp[r]; const x = 480 + (f[3] - 100) * sx, y = 270 + (f[4] - 100) * sx;
    const dot = el('', `left:${x}px;top:${y}px;z-index:6`, 'dot'); const lab = el(txt, 'z-index:6', 'lab'); const ln = document.createElementNS(svgNS, 'line');
    ln.setAttribute('stroke', '#0071e4'); ln.setAttribute('stroke-width', '2'); lines.appendChild(ln);
    return { x, y, side, dot, lab, ln, i }; });
  // spread labels in columns left/right of the board
  for (const side of [-1, 1]) { const L = cs.filter((c) => c.side === side).sort((a, b) => a.y - b.y); L.forEach((c, k) => { c.ly = side < 0 ? 330 + k * 105 : 420 + k * 230; c.lx = side < 0 ? 440 : 1515; }); }
  update = (t) => {
    const p = easeOut(prog(t, 0, 1.8)); card.style.transform = `rotateX(${(1 - p) * 48}deg) rotateZ(${(1 - p) * -8}deg) scale(${.9 + .1 * p})`; wrap.style.opacity = clamp(t * 2);
    for (const c of cs) { const a = easeOut(prog(t, 1.9 + c.i * .45, .5)); const w = c.lab.offsetWidth;
      c.lab.style.left = (c.side < 0 ? c.lx - w : c.lx) + 'px'; c.lab.style.top = c.ly - 22 + 'px';
      c.ln.setAttribute('x1', c.x); c.ln.setAttribute('y1', c.y); c.ln.setAttribute('x2', c.lx); c.ln.setAttribute('y2', c.ly);
      for (const e of [c.lab, c.dot]) e.style.opacity = a; c.ln.setAttribute('opacity', a); }
  };
};

S.app = async () => {
  draw3d = false;
  header('Programėlė', 'Programuok telefone.', 'Blokai, valdymas ir pamokos – vienoje programėlėje.', 110, 90, .2, 900);
  const ph = [['lesson', 1.0, 960], ['home', 1.35, 1270], ['drive_arm', 1.7, 1580]];
  const P = ph.map(([n, a, x]) => { const d = el(`<img src="../app/${n}.png">`, `left:${x}px;top:170px;width:308px`, 'phone'); return { d, a }; });
  const tab = el('<img src="../app/blockly_wide.png" style="width:100%;display:block;border-radius:18px">', 'left:110px;top:430px;width:740px;padding:12px;border-radius:28px;background:#0c0c0b;box-shadow:0 40px 80px rgba(0,0,0,.5),0 0 0 2px #3a3a35', 'blk');
  show(tab, 2.4, .8, 40);
  const cap = el('<span class="pill">Blockly</span> &nbsp;<span class="pill">Valdymas</span> &nbsp;<span class="pill">Pamokos</span> &nbsp;<span class="pill">Pasiekimai</span>', 'left:110px;top:960px'); show(cap, 3.2, .6, 16);
  update = (t) => { for (const { d, a } of P) { const p = easeOut(prog(t, a, .9)); d.style.opacity = p; d.style.transform = `translateY(${(1 - p) * 140 + Math.sin(t * .8 + a) * 6}px) rotate(${(1 - p) * 4}deg)`; } };
};

S.levels = async () => {
  draw3d = false;
  header('Mokymosi kelias', 'Nuo pirmo važiavimo iki autonomijos.', null, 110, 90, .2, 1700);
  const L = [['1', 'Pirmieji žingsniai', '5 veiklos'], ['2', 'Judėjimas', '6 veiklos'], ['3', 'Jutikliai', '6 veiklos'], ['4', 'Programavimas blokais', '6 veiklos'], ['5', 'Autonominė robotika', '5 veiklos']];
  L.forEach(([n, a, b], i) => { const c = el(`<div class="num" style="font-size:64px;line-height:1">${n}</div><div style="font-weight:600;font-size:27px;margin-top:14px">${a}</div><div class="sub" style="font-size:20px">${b}</div>`, `left:${110 + i * 345}px;top:330px;width:320px;height:250px`, 'card'); show(c, .7 + i * .25, .6, 30); });
  const arm = el('<div style="display:flex;gap:26px;align-items:center"><div class="num" style="font-size:54px">+</div><div><div style="font-weight:600;font-size:27px">Marso griebtuvas <span class="pill">priedas</span></div><div class="sub" style="font-size:20px">5 papildomos veiklos su griebtuvu: „Mėginių rinkėjas“</div></div></div>', 'left:110px;top:620px;width:1700px', 'card'); show(arm, 2.2, .6, 30);
  const st = [['33', 'veiklos'], ['20', 'pasiekimų'], ['1320', 'XP taškų']];
  st.forEach(([a, b], i) => { const s = el(`<span class="num" style="font-size:72px">${a}</span> <span class="sub" style="font-size:28px">${b}</span>`, `left:${110 + i * 520}px;top:840px`); show(s, 2.8 + i * .3, .6, 20); });
  update = () => {};
};

S.sketch = async () => {
  const rb = await buildRobot('rover', ['r_bumper']); sc.add(rb.root);
  header('Nuo eskizo iki modelio', 'Marsaeigis gimė ant popieriaus.', null, 110, 90, .2, 1700);
  const img = el('<img src="../concepts/07-mars-rover.png" style="width:100%;display:block;border-radius:18px">', 'left:110px;top:300px;width:720px;box-shadow:0 40px 80px rgba(0,0,0,.45)');
  const arrow = el('<svg width="160" height="60"><path d="M5 30 H130" stroke="#0071e4" stroke-width="5" stroke-linecap="round"/><path d="M118 12 L148 30 L118 48" fill="none" stroke="#0071e4" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>', 'left:870px;top:560px');
  const c1 = el('<span class="pill">Eskizas</span>', 'left:110px;top:900px'), c2 = el('<span class="pill">3D modelis, paruoštas spausdinti</span>', 'left:1440px;top:900px');
  show(arrow, 1.6, .6, 0); show(c1, 1.0, .6, 14); show(c2, 2.2, .6, 14);
  update = (t) => { const p = easeOut(prog(t, .3, 1.0)); img.style.opacity = p; img.style.transform = `translateX(${(1 - p) * -60}px) rotate(${(1 - p) * -3}deg)`;
    const q = easeOut(prog(t, 1.8, 1.4)); rb.root.scale.setScalar(.6 + .4 * q); rb.root.position.y = (1 - q) * -30;
    rb.root.rotation.y = Math.PI - 0.9 + t * 0.25; camOrbit(1000, 0, 18, [-290, 45, 0]); };
};

S.numbers = async () => {
  draw3d = false;
  header('Skaičiais', 'Pigu pagaminti. Lengva mokytis.', null, 110, 90, .2, 1600);
  const N = [['≈ 29 €', 'roboto savikaina*'], ['≈ 6 €', 'griebtuvo priedas'], ['285', 'automatiniai programinės įrangos testai'], ['0', 'plokštės dizaino klaidų (DRC)'], ['5', 'robotai vienoje partijoje'], ['2', 'kėbulai: traktorius ir marsaeigis']];
  N.forEach(([a, b], i) => { const c = el(`<div class="num" style="font-size:76px;line-height:1.05">${a}</div><div class="sub" style="font-size:23px;margin-top:8px">${b}</div>`, `left:${110 + (i % 3) * 570}px;top:${320 + Math.floor(i / 3) * 290}px;width:540px;height:250px`, 'card'); show(c, .6 + i * .3, .6, 30); });
  const f = el('* 5 robotų partija, užsakant 30 plokščių, be baterijų ir PVM atgavimo. Kainos – 2026 m. gruodžio įverčiai.', 'left:110px;top:950px;font-size:19px;color:#6f6f6a'); show(f, 2.6, .6, 10);
  update = () => {};
};

await S[scene]();
await document.fonts.ready;
window.draw = (t) => { for (const a of anims) a(t); update(t); if (draw3d) renderer.render(sc, cam); else renderer.clear(); return true; };
window.ready = true;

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

// ---------- shared polish ----------
const vig = el('', 'inset:0;background:radial-gradient(ellipse at 50% 45%,rgba(0,0,0,0) 55%,rgba(0,0,0,.38) 100%);z-index:1', 'blk');
const chapter = (n, name, a = .1) => { const c = el(`<span style="color:#0071e4;font-weight:700">${String(n).padStart(2, '0')}</span><span style="display:inline-block;width:36px;height:1px;background:#4a4a44;vertical-align:middle;margin:0 14px"></span>${name}`,
  'right:110px;top:62px;font-weight:600;font-size:15px;letter-spacing:.28em;text-transform:uppercase;color:#8f8f8a;z-index:7'); show(c, a, .8, 0); return c; };
// masked line-by-line title reveal (professional title motion)
const title = (kicker, lines, sub, x, y, a = .2, size = 64, w = 1100) => {
  const k = el(`<div class="kicker">${kicker}</div>`, `left:${x}px;top:${y}px;z-index:7`); show(k, a, .6, 0);
  const lh = Math.round(size * 1.16); const L = [];
  lines.forEach((ln, i) => { const box = el(`<div class="h1" style="font-size:${size}px;white-space:nowrap">${ln}</div>`, `left:${x}px;top:${y + 34 + i * lh}px;height:${lh + 8}px;overflow:hidden;width:${w}px;z-index:7`);
    const inner = box.firstChild; anims.push((t) => { const p = easeOut(prog(t, a + .12 + i * .12, .8)); inner.style.transform = `translateY(${(1 - p) * 105}%)`; }); L.push(box); });
  let s = null; if (sub) { s = el(`<div class="sub">${sub}</div>`, `left:${x}px;top:${y + 34 + lines.length * lh + 20}px;width:${w}px;z-index:7`); show(s, a + .45 + lines.length * .1, .8, 18); }
  const bar = el('', `left:${x}px;top:${y + 22}px;width:0;height:3px;background:#0071e4;z-index:7`); anims.push((t) => { bar.style.width = 44 * easeOut(prog(t, a, .7)) + 'px'; bar.style.top = (y - 14) + 'px'; });
  return { k, L, s };
};
const footage = (dir, n, style) => { const box = el('', style + ';overflow:hidden;border-radius:26px;box-shadow:0 40px 90px rgba(0,0,0,.5);z-index:3'); const img = document.createElement('img');
  img.style.cssText = 'width:100%;height:100%;object-fit:cover;display:block'; box.appendChild(img);
  return (t, dur) => { const f = Math.min(n, 1 + Math.floor(clamp(t / dur) * (n - 1))); img.src = `../foot/${dir}/${String(f).padStart(4, '0')}.jpg`; img.style.transform = `scale(${1.06 - .06 * clamp(t / dur)})`;
    box.style.opacity = easeOut(prog(t, .15, .7)); return img.decode().catch(() => {}); }; };
const waitImgs = () => Promise.all([...document.images].map((i) => i.decode().catch(() => {})));
const ROVER_LABELS = { r_body: 'Korpusas', r_pcb: 'Elektronika', r_aa: 'Baterijos', r_motorR: 'Varikliai', r_hubR: 'Ratai', r_eyeR: 'Jutikliai', r_chassis: 'Važiuoklė' };
const simpleLabels = (rb) => { for (const p of rb.parts) p.label = ROVER_LABELS[p.name] || null; };
const logoSVG = (s = 150, bg = '#fafaf7', fg = '#191916') => `<svg width="${s}" height="${s * 1.18}" viewBox="0 0 100 118"><circle cx="50" cy="7" r="6" fill="#0071e4"/><rect x="4" y="22" width="92" height="92" rx="24" fill="${bg}"/><path d="M28 50 L44 64 L28 78" fill="none" stroke="${fg}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/><path d="M52 80 H74" stroke="${fg}" stroke-width="8" stroke-linecap="round"/></svg>`;
const icon = {
  chip: '<path d="M9 9h14v14H9z M5 12h4 M5 16h4 M5 20h4 M23 12h4 M23 16h4 M23 20h4 M12 5v4 M16 5v4 M20 5v4 M12 23v4 M16 23v4 M20 23v4"/>',
  move: '<circle cx="9" cy="22" r="5"/><circle cx="23" cy="22" r="5"/><path d="M4 14h24"/>',
  eye: '<path d="M3 16s5-8 13-8 13 8 13 8-5 8-13 8S3 16 3 16z"/><circle cx="16" cy="16" r="4"/>',
  batt: '<rect x="4" y="9" width="22" height="14" rx="2"/><path d="M28 14v4 M9 16h6"/>',
  phone: '<rect x="9" y="3" width="14" height="26" rx="3"/><path d="M14 25h4"/>',
  shield: '<path d="M16 3l11 4v8c0 7-5 12-11 14C10 27 5 22 5 15V7z"/><path d="M11 16l4 4 7-8"/>',
  check: '<circle cx="16" cy="16" r="12"/><path d="M10 16l4 4 8-9"/>'
};
const ico = (k, s = 40) => `<svg width="${s}" height="${s}" viewBox="0 0 32 32" fill="none" stroke="#0071e4" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${icon[k]}</svg>`;

// ---------- scenes ----------
let draw3d = true; let update = () => {};
const S = {};

S.mission = async () => {
  draw3d = false; chapter(1, 'Misija');
  title('Kas mes esame', ['Mokome koduoti', 'per robotukus.'], 'Parašai komandą – o robotukas ją įvykdo.', 130, 250, .2, 76);
  const pts = [['8–14 m.', 'vaikams, kurie nori kurti'], ['Būreliai ir mokyklos', 'pamokos su paruoštu planu'], ['Nuo bloko iki autonomijos', '5 lygiai ir 33 veiklos']];
  pts.forEach(([a, b], i) => { const r = el(`<div style="font-weight:600;font-size:26px">${a}</div><div class="sub" style="font-size:21px">${b}</div>`, `left:${130 + i * 430}px;top:720px;width:400px;padding-top:22px;border-top:1px solid #3a3a35;z-index:7`); show(r, 1.5 + i * .3, .7, 20); });
  const lg = el(logoSVG(230), 'left:1470px;top:300px;z-index:7');
  update = (t) => { const p = easeOut(prog(t, .3, 1.2)); lg.style.opacity = p; lg.style.transform = `translateY(${(1 - p) * 40 + Math.sin(t * 1.2) * 6}px) scale(${.9 + .1 * p})`; };
};

S.problem = async () => {
  draw3d = false; chapter(1, 'Misija');
  title('Iššūkis', ['Kodas ekrane vaikui', 'dažnai lieka abstraktus.'], null, 130, 230, .2, 70);
  const sol = el(`<div class="kicker" style="margin-bottom:18px">Mūsų sprendimas</div><div style="font-weight:700;font-size:54px;line-height:1.15">M-Bot – kodas, kurį <span style="color:#0071e4">gali paliesti.</span></div>`,
    'left:130px;top:610px;width:1500px;padding-left:34px;border-left:4px solid #0071e4;z-index:7'); show(sol, 2.2, .9, 30);
  const sub = el('Vaikas surenka robotą, parašo programą ir iškart mato, ką ji daro realiame pasaulyje.', 'left:164px;top:790px;width:1300px;z-index:7', 'blk sub'); show(sub, 3.0, .8, 16);
  update = () => {};
};

S.hero = async () => {
  const rb = await buildRobot('rover', ['r_bumper']); sc.add(rb.root); chapter(2, 'Robotas');
  title('Pristatome', ['M-Bot', 'Marsaeigis.'], 'Edukacinis robotas, kurį vaikai surenka,<br>užprogramuoja ir išbando patys.', 130, 300, .5, 84, 800);
  update = (t) => { const p = easeOut(prog(t, 0, 2.2)); rb.root.rotation.y = Math.PI - 1.25 + t * 0.2; rb.root.position.y = (1 - p) * -30;
    camOrbit(800 - 60 * p, 0, 18 - 3 * p, [-240, 55, 0]); key.position.set(260 + Math.sin(t * .4) * 120, 520, 380); };
};

S.specs = async () => {
  const rb = await buildRobot('rover', ['r_bumper']); sc.add(rb.root); chapter(2, 'Robotas');
  title('Specifikacija', ['Kas viduje?'], null, 960, 170, .1, 60, 820);
  const rows = [['chip', 'Smegenys', 'ESP32-C3 mikrovaldiklis su Bluetooth'], ['move', 'Judėjimas', '2 varikliai ir ratai'], ['eye', 'Jutikliai', 'atstumo ir linijos jutikliai'],
    ['batt', 'Maitinimas', '4 × AA baterijos'], ['phone', 'Valdymas', 'programėlė telefone ar planšetėje']];
  rows.forEach(([ic, a, b], i) => { const r = el(`<div style="display:flex;gap:26px;align-items:center">${ico(ic, 46)}<div><div style="font-weight:600;font-size:30px">${a}</div><div class="sub" style="font-size:22px">${b}</div></div></div>`,
    `left:960px;top:${330 + i * 118}px;width:840px;padding-bottom:18px;border-bottom:1px solid #33332e;z-index:7`); show(r, .8 + i * .4, .7, 22); });
  update = (t) => { rb.root.rotation.y = Math.PI + 0.85 - t * 0.22; camOrbit(820, 0, 18, [250, 50, 0]); };
};

async function explodeScene(group, kicker, lines, opts = {}) {
  const rb = await buildRobot(group, opts.skip || []); sc.add(rb.root); simpleLabels(rb); chapter(opts.ch, opts.chName);
  title(kicker, lines, null, 110, 120, .2, 60, 1300);
  const L = makeLabels(rb, W / 2);
  const tl = opts.tl;
  const caption = el('', 'left:110px;bottom:70px;font-weight:600;font-size:22px;letter-spacing:.2em;text-transform:uppercase;color:#8f8f8a;z-index:7');
  update = (t) => {
    const k = ease(prog(t, tl[0], tl[1])) * (1 - ease(prog(t, tl[2], tl[3])));
    setExplode(rb, k, opts.mult);
    rb.root.rotation.y = Math.PI - 0.7 + t * .07;
    camOrbit(760 + 260 * k, 0, 22, [0, 45 + 75 * k, 0]);
    rb.root.updateMatrixWorld(true);
    placeLabels(L, clamp((k - .6) / .3));
    caption.innerHTML = t < tl[2] ? '<span style="color:#0071e4">●</span>&nbsp; Išardome' : '<span style="color:#0071e4">●</span>&nbsp; Surenkame';
    caption.style.opacity = clamp(Math.min((t - tl[0]) * 2, (tl[2] + tl[3] + .4 - t) * 2));
  };
}
S.explode = () => explodeScene('rover', 'Iš ko jis sudarytas', ['Išardom ir vėl surenkam.'], { skip: ['r_bumper'], tl: [1.4, 2.4, 7.2, 2.2], mult: 0.95, ch: 2, chName: 'Robotas' });

S.pcb = async () => {
  draw3d = false; chapter(2, 'Robotas');
  title('Elektronika', ['Mūsų suprojektuota plokštė.'], '70 × 50 mm · surenkama gamykloje', 110, 120, .2, 60, 1500);
  const cv = await pcbCanvas(16); cv.style.cssText = 'position:absolute;left:0;top:0;width:1000px;height:714px;border-radius:18px;box-shadow:0 50px 90px rgba(0,0,0,.55)';
  const wrap = el('', 'left:480px;top:300px;width:1000px;height:714px;perspective:1600px;z-index:3'); const card = document.createElement('div');
  card.style.cssText = 'position:absolute;inset:0;transform-style:preserve-3d'; card.appendChild(cv); wrap.appendChild(card);
  const meta = await (await fetch('../pcb/pcb.json')).json(); const fp = Object.fromEntries(meta.fps.map((f) => [f[0], f]));
  const sx = 1000 / 70, call = [['U1', 'Smegenys + Bluetooth', 1], ['U4', 'Variklių valdymas', -1], ['J1', 'USB-C programavimui', -1], ['BZ1', 'Garsas', -1], ['J7', 'Jutikliai', 1], ['J8', 'Griebtuvo jungtis', -1]];
  const cs = call.map(([r, txt, side], i) => { const f = fp[r]; const x = 480 + (f[3] - 100) * sx, y = 300 + (f[4] - 100) * sx;
    const dot = el('', `left:${x}px;top:${y}px;z-index:6`, 'dot'); const lab = el(txt, 'z-index:6', 'lab'); const ln = document.createElementNS(svgNS, 'line');
    ln.setAttribute('stroke', '#0071e4'); ln.setAttribute('stroke-width', '2'); lines.appendChild(ln); return { x, y, side, dot, lab, ln, i }; });
  for (const side of [-1, 1]) { const L = cs.filter((c) => c.side === side).sort((a, b) => a.y - b.y); L.forEach((c, k) => { c.ly = side < 0 ? 400 + k * 150 : 500 + k * 230; c.lx = side < 0 ? 440 : 1515; }); }
  update = (t) => {
    const p = easeOut(prog(t, 0, 1.8)); card.style.transform = `rotateX(${(1 - p) * 48}deg) rotateZ(${(1 - p) * -8}deg) scale(${.9 + .1 * p})`; wrap.style.opacity = clamp(t * 2);
    for (const c of cs) { const a = easeOut(prog(t, 2.0 + c.i * .45, .6)); const w = c.lab.offsetWidth;
      c.lab.style.left = (c.side < 0 ? c.lx - w : c.lx) + 'px'; c.lab.style.top = c.ly - 22 + 'px';
      c.ln.setAttribute('x1', c.x); c.ln.setAttribute('y1', c.y); c.ln.setAttribute('x2', c.lx); c.ln.setAttribute('y2', c.ly);
      for (const e of [c.lab, c.dot]) e.style.opacity = a; c.ln.setAttribute('opacity', a); }
  };
};

S.workshop = async () => {
  draw3d = false; chapter(2, 'Robotas');
  const F = footage('surenkame', 162, 'left:1090px;top:120px;width:700px;height:840px');
  title('Kūryba', ['Robotukus', 'surenkame patys.'], 'Lituojame, projektuojame, bandome.', 130, 230, .2, 70, 900);
  const li = ['Plokštes surenka gamykla, detales spausdiname 3D spausdintuvu', 'Kiekvieną robotą patikriname prieš atiduodami', 'Vaikai patys sujungia jutiklius ir variklius'];
  li.forEach((s, i) => { const r = el(`<div style="display:flex;gap:18px;align-items:flex-start">${ico('check', 30)}<div style="font-size:23px;line-height:1.45;color:#d8d8d2">${s}</div></div>`, `left:130px;top:${600 + i * 92}px;width:860px;z-index:7`); show(r, 1.5 + i * .35, .7, 18); });
  update = (t) => F(t, 7.0);
};

S.arm = async () => {
  const rb = await buildRobot('rover', ['r_bumper']); sc.add(rb.root); chapter(3, 'Veikimas');
  const inner = rb.inner, A = {};
  for (const p of manifest.arm) A[p.name] = { ...p, g: await loadPart(p.name) };
  const mk = (n) => { const m = new THREE.Mesh(A[n].g, mat(A[n].color)); m.castShadow = true; return m; };
  for (const n of ['a_frame', 'a_cam', 'a_deck', 'a_servo']) inner.add(mk(n));
  const pivot = new THREE.Group(); pivot.position.set(0, 151, 54); inner.add(pivot);
  const off = new THREE.Group(); off.position.set(0, -151, -54); pivot.add(off); off.add(mk('a_yoke'));
  const jaws = [];
  for (const sx of [1, -1]) { const w = new THREE.Group(); w.scale.x = sx; off.add(w); const j = new THREE.Group(); j.position.set(14, 180, 0); w.add(j); j.add(mk('a_jaw')); j.add(mk('a_pad')); jaws.push(j); }
  const ball = new THREE.Mesh(new THREE.SphereGeometry(20, 48, 32), new THREE.MeshStandardMaterial({ color: 0xff5a1f, roughness: .5 })); ball.castShadow = true; inner.add(ball);
  const phiT = [[0, 44], [3.75, 31.46], [7.5, 18.57], [11.25, 5], [75, 5]];
  const lerpT = (T, x) => { for (let i = 1; i < T.length; i++) if (x <= T[i][0]) { const [a, b] = [T[i - 1], T[i]]; return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]); } return T[T.length - 1][1]; };
  const rot = (y, z, a) => { const c = Math.cos(a), s = Math.sin(a), dy = y - 151, dz = z - 54; return [151 + dy * c - dz * s, 54 + dy * s + dz * c]; };
  title('Priedas', ['Griebtuvas –', 'papildomas modulis.'], null, 110, 120, .2, 60, 900);
  const facts = [['1 servo', 'pakelia ir suspaudžia vienu judesiu'], ['20–45 mm', 'kamuoliukai ir „Marso akmenys“'], ['Švelnus', 'suspaudžia spyruoklė, ne variklis']];
  facts.forEach(([a, b], i) => { const r = el(`<div style="font-weight:700;font-size:38px;color:#0071e4">${a}</div><div class="sub" style="font-size:21px">${b}</div>`, `left:110px;top:${430 + i * 150}px;width:470px;padding-left:24px;border-left:2px solid #33332e;z-index:7`); show(r, 2.6 + i * .45, .7, 20); });
  update = (t) => {
    const pos = 100 * (ease(prog(t, 1.6, 2.6)) * (1 - ease(prog(t, 7.0, 1.8))));
    const th = pos * .75; pivot.rotation.x = th * Math.PI / 180;
    let phi = lerpT(phiT, th); if (th >= 3.5 && t < 8.2) phi = Math.max(phi, 32.3);
    for (const j of jaws) j.rotation.z = -phi * Math.PI / 180;
    const ga = th >= 3.5 && t < 8.2 ? (th - 3.5) * Math.PI / 180 : 0; const [by, bz] = rot(216, 20, ga); ball.position.set(0, by, bz);
    rb.root.rotation.y = Math.PI - 1.15 + Math.sin(t * .3) * .1; rb.root.position.x = 280; camOrbit(600, 0, 15, [190, 70, 0]);
  };
};

S.steps = async () => {
  const rb = await buildRobot('rover', ['r_bumper']); sc.add(rb.root); chapter(3, 'Veikimas');
  title('Kaip tai veikia', ['Kodas, kurį matai veikiant.'], null, 110, 120, .2, 60, 1500);
  const cols = [['1', 'Rašai kodą', 'Pats sugalvoji, ką robotukas turi daryti.'], ['2', 'Robotukas juda', 'Rezultatą matai ne ekrane, o realiame pasaulyje.'], ['3', 'Supranti logiką', 'Klaida? Pamatai, kur susipainiojo komanda.']];
  cols.forEach(([n, a, b], i) => { const c = el(`<div style="font-weight:700;font-size:92px;line-height:1;color:#0071e4">${n}</div><div style="font-weight:600;font-size:34px;margin-top:16px">${a}</div><div class="sub" style="font-size:22px;margin-top:6px">${b}</div>`,
    `left:${110 + i * 580}px;top:720px;width:520px;z-index:7`); show(c, .8 + i * .9, .8, 26); });
  const shot = el('<img src="../app/blockly_wide.png" style="width:100%;display:block;border-radius:14px">', 'left:110px;top:280px;width:520px;padding:8px;border-radius:20px;background:#0c0c0b;box-shadow:0 30px 60px rgba(0,0,0,.5);z-index:7'); show(shot, 1.0, .8, 30);
  const bug = el(`<div style="font-family:monospace;font-size:22px;line-height:1.7;color:#cfcfc8"><div>važiuok pirmyn 1000 ms</div><div style="color:#ff6b5a">pasisuk kairėn 900°  ✗</div><div style="color:#5cd68a">pasisuk kairėn 90°  ✓</div></div>`,
    'left:1270px;top:330px;width:520px;padding:26px 30px;border-radius:20px;background:#22221e;border:1px solid #33332e;z-index:7'); show(bug, 2.8, .8, 26);
  update = (t) => { const p = ease(prog(t, 1.8, 2.5)); rb.root.rotation.y = Math.PI / 2 + .15; rb.root.position.x = -90 + p * 140; rb.root.scale.setScalar(.72); camOrbit(1000, 0, 14, [0, -20, 0]); };
};

S.coding = async () => {
  draw3d = false; chapter(3, 'Veikimas');
  const F = footage('programa', 162, 'left:130px;top:120px;width:700px;height:840px');
  title('Kodas', ['O tada –', 'programa.'], 'Kiekviena eilutė virsta judesiu.', 960, 230, .2, 70, 860);
  const code = ['važiuok pirmyn 1000 ms', 'griebk ir pakelk', 'važiuok atgal 1000 ms', 'nuleisk ir paleisk'];
  const box = el('', 'left:960px;top:610px;width:820px;padding:28px 32px;border-radius:20px;background:#22221e;border:1px solid #33332e;font-family:monospace;font-size:25px;line-height:1.75;z-index:7');
  show(box, 1.2, .7, 20);
  update = (t) => { const pr = F(t, 7.0); const chars = Math.floor(Math.max(0, t - 1.6) * 26); let left = chars, html = '';
    code.forEach((ln, i) => { const s = ln.slice(0, Math.max(0, left)); left -= ln.length + 4; html += `<div><span style="color:#6f6f6a">${i + 1}&nbsp;&nbsp;</span>${s}${s.length < ln.length && s.length > 0 ? '<span style="color:#0071e4">▍</span>' : ''}</div>`; });
    box.innerHTML = html; return pr; };
};

S.app = async () => {
  draw3d = false; chapter(4, 'Mokymasis');
  title('Programėlė', ['Programuok telefone.'], 'Blokai, valdymas ir pamokos – vienoje programėlėje.', 110, 120, .2, 60, 900);
  const en = el('Prototipo sąsaja – anglų k.; lietuviška versija ruošiama.', 'left:110px;top:1000px;font-size:19px;color:#6f6f6a;z-index:7'); show(en, 2.8, .6, 10);
  const ph = [['lesson', 1.0, 960], ['home', 1.35, 1270], ['drive_arm', 1.7, 1580]];
  const P = ph.map(([n, a, x]) => ({ d: el(`<img src="../app/${n}.png">`, `left:${x}px;top:190px;width:308px;z-index:7`, 'phone'), a }));
  const tab = el('<img src="../app/blockly_wide.png" style="width:100%;display:block;border-radius:18px">', 'left:110px;top:450px;width:740px;padding:12px;border-radius:28px;background:#0c0c0b;box-shadow:0 40px 80px rgba(0,0,0,.5),0 0 0 2px #3a3a35;z-index:7'); show(tab, 2.4, .8, 40);
  update = (t) => { for (const { d, a } of P) { const p = easeOut(prog(t, a, .9)); d.style.opacity = p; d.style.transform = `translateY(${(1 - p) * 140 + Math.sin(t * .8 + a) * 6}px)`; } };
};

S.levels = async () => {
  draw3d = false; chapter(4, 'Mokymasis');
  title('Mokymosi kelias', ['Nuo pirmo važiavimo', 'iki autonomijos.'], null, 110, 120, .2, 60, 1500);
  const L = [['1', 'Pirmieji žingsniai'], ['2', 'Judėjimas'], ['3', 'Jutikliai'], ['4', 'Programavimas blokais'], ['5', 'Autonominė robotika']];
  const line = el('', 'left:150px;top:452px;height:2px;width:0;background:#0071e4;z-index:6'); anims.push((t) => { line.style.width = 1500 * ease(prog(t, .8, 2.0)) + 'px'; });
  L.forEach(([n, a], i) => { const c = el(`<div style="width:56px;height:56px;border-radius:50%;background:#0071e4;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:26px">${n}</div><div style="font-weight:600;font-size:26px;margin-top:22px;width:250px">${a}</div>`,
    `left:${125 + i * 375}px;top:425px;z-index:7`); show(c, .9 + i * .38, .6, 20); });
  const arm = el(`<div style="display:flex;gap:22px;align-items:center"><div style="font-weight:700;font-size:40px;color:#0071e4">+</div><div><div style="font-weight:600;font-size:26px">Marso griebtuvas · papildomas kursas</div><div class="sub" style="font-size:21px">Užduotis „Mėginių rinkėjas“: rask, paimk ir parnešk akmenį</div></div></div>`, 'left:110px;top:640px;width:1700px;z-index:7', 'card'); show(arm, 2.9, .7, 24);
  const st = [['33', 'veiklos'], ['20', 'pasiekimų'], ['6', 'lygiai su priedu']];
  st.forEach(([a, b], i) => { const s = el(`<span style="font-weight:700;font-size:66px;color:#0071e4">${a}</span>&nbsp; <span class="sub" style="font-size:26px">${b}</span>`, `left:${110 + i * 520}px;top:850px;z-index:7`); show(s, 3.4 + i * .3, .6, 16); });
  update = () => {};
};

S.trust = async () => {
  draw3d = false; chapter(5, 'Sauga ir kokybė');
  title('Sauga ir kokybė', ['Saugu vaikams.', 'Patikrinta kodu.'], null, 110, 120, .2, 60, 1500);
  const colA = [['shield', 'Be ličio akumuliatorių', 'Maitinimas iš 4 × AA baterijų'], ['shield', 'Švelnus griebtuvas', 'Spaudimas ribojamas spyruokle'], ['shield', 'Saugios vaikų paskyros', 'Tėvų sutikimas, duomenys ES (BDAR)']];
  const colB = [['check', '285', 'automatiniai programinės įrangos testai'], ['check', '91', 'programėlės ir duomenų bazės testai'], ['check', '0', 'klaidų plokštės dizaino patikroje']];
  [colA, colB].forEach((col, ci) => col.forEach(([ic, a, b], i) => { const r = el(`<div style="display:flex;gap:22px;align-items:center">${ico(ic, 44)}<div><div style="font-weight:600;font-size:29px">${a}</div><div class="sub" style="font-size:21px">${b}</div></div></div>`,
    `left:${110 + ci * 860}px;top:${400 + i * 140}px;width:800px;z-index:7`); show(r, 1.0 + ci * 1.2 + i * .3, .7, 20); }));
  const note = el('Prototipas: modeliai ir elektronika patikrinti kompiuteriu; fiziniai bandymai su vaikais – kitas žingsnis.', 'left:110px;top:900px;width:1700px;font-size:20px;color:#7a7a74;z-index:7'); show(note, 3.6, .7, 10);
  update = () => {};
};

S.sketch = async () => {
  const rb = await buildRobot('rover', ['r_bumper']); sc.add(rb.root); chapter(2, 'Robotas');
  title('Dizainas', ['Nuo eskizo iki modelio.'], null, 110, 120, .2, 60, 1500);
  const img = el('<img src="../concepts/07-mars-rover.png" style="width:100%;display:block;border-radius:18px">', 'left:110px;top:320px;width:720px;box-shadow:0 40px 80px rgba(0,0,0,.45);z-index:7');
  const arrow = el('<svg width="160" height="60"><path d="M5 30 H130" stroke="#0071e4" stroke-width="5" stroke-linecap="round"/><path d="M118 12 L148 30 L118 48" fill="none" stroke="#0071e4" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>', 'left:870px;top:580px;z-index:7');
  show(arrow, 1.6, .6, 0);
  update = (t) => { const p = easeOut(prog(t, .3, 1.0)); img.style.opacity = p; img.style.transform = `translateX(${(1 - p) * -60}px)`;
    const q = easeOut(prog(t, 1.8, 1.4)); rb.root.scale.setScalar(.6 + .4 * q); rb.root.position.y = (1 - q) * -30;
    rb.root.rotation.y = Math.PI - 0.9 + t * 0.25; camOrbit(1000, 0, 18, [-290, 60, 0]); };
};

S.numbers = async () => {
  draw3d = false; chapter(6, 'Verslas');
  title('Verslas', ['Pigu pagaminti.', 'Prieinama mokykloms.'], null, 110, 120, .2, 60, 1600);
  const N = [['≈ 29 €', 'roboto savikaina*'], ['≈ 6 €', 'griebtuvo priedo savikaina*'], ['119 €', 'planuojama rinkinio kaina']];
  N.forEach(([a, b], i) => { const c = el(`<div style="font-weight:700;font-size:84px;line-height:1.05;color:#0071e4">${a}</div><div class="sub" style="font-size:24px;margin-top:10px">${b}</div>`, `left:${110 + i * 580}px;top:460px;width:540px;padding-top:30px;border-top:1px solid #3a3a35;z-index:7`); show(c, .8 + i * .35, .7, 24); });
  const f = el('* 5 robotų partija, užsakant 30 plokščių, be baterijų. Kainos – 2026 m. gruodžio įverčiai.', 'left:110px;top:900px;font-size:19px;color:#6f6f6a;z-index:7'); show(f, 2.4, .6, 10);
  update = () => {};
};

S.roadmap = async () => {
  draw3d = false; chapter(6, 'Verslas');
  title('Kas toliau', ['Mūsų kelias.'], null, 110, 120, .2, 60, 1500);
  const R = [['Bandomoji partija', '5 robotai surenkami ir išbandomi'], ['Bandymai su vaikais', 'būreliuose ir pamokose'], ['Saugos sertifikavimas', 'CE ženklinimas prieš prekybą'], ['Mokyklos', 'rinkiniai ir mokytojo medžiaga']];
  const line = el('', 'left:138px;top:497px;height:2px;width:0;background:#3a3a35;z-index:6'); anims.push((t) => { line.style.width = 1560 * ease(prog(t, .6, 2.4)) + 'px'; });
  R.forEach(([a, b], i) => { const c = el(`<div style="width:24px;height:24px;border-radius:50%;background:${i === 0 ? '#0071e4' : '#191916'};border:3px solid #0071e4"></div><div style="font-weight:700;font-size:20px;color:#0071e4;margin-top:26px;letter-spacing:.2em">0${i + 1}</div><div style="font-weight:600;font-size:30px;margin-top:8px">${a}</div><div class="sub" style="font-size:21px;width:360px">${b}</div>`,
    `left:${126 + i * 430}px;top:485px;z-index:7`); show(c, .9 + i * .5, .7, 20); });
  const cta = el(`<div style="display:flex;gap:30px;align-items:center">${logoSVG(70)}<div><div style="font-weight:700;font-size:34px">Ieškome mokyklų ir būrelių bandymams.</div><div class="sub" style="font-size:22px">Susisiekite – parodysime robotą gyvai.</div></div></div>`, 'left:110px;top:820px;z-index:7');
  show(cta, 3.2, .8, 20);
  update = () => {};
};

S.autonomy = async () => {
  const rb = await buildRobot('rover', ['r_bumper']); sc.add(rb.root); chapter(3, 'Veikimas');
  title('Autonomija', ['Važiuoja pats.'], 'Seka liniją ir sustoja prieš kliūtį.', 110, 120, .2, 60, 900);
  const mat0 = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000), new THREE.MeshStandardMaterial({ color: 0x24241f, roughness: .95 }));
  mat0.rotation.x = -Math.PI / 2; mat0.position.y = 0.2; mat0.receiveShadow = true; sc.add(mat0);
  const curve = new THREE.CatmullRomCurve3([[-650, 0, 330], [-420, 0, 250], [-200, 0, 60], [40, 0, 120], [260, 0, -40], [420, 0, -210], [520, 0, -330]].map((a) => new THREE.Vector3(...a)));
  const pos = [], idx = [], M = 240;
  for (let i = 0; i <= M; i++) { const u = i / M, pt = curve.getPointAt(u), tg = curve.getTangentAt(u), n = new THREE.Vector3(tg.z, 0, -tg.x).multiplyScalar(9);
    pos.push(pt.x + n.x, 1, pt.z + n.z, pt.x - n.x, 1, pt.z - n.z); if (i < M) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2); }
  const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); lg.setIndex(idx); lg.computeVertexNormals();
  sc.add(new THREE.Mesh(lg, new THREE.MeshStandardMaterial({ color: 0xf2f2ec, roughness: .6, side: THREE.DoubleSide })));
  const uStop = 0.80, pStop = curve.getPointAt(uStop), tStop = curve.getTangentAt(uStop);
  const obst = new THREE.Mesh(new THREE.BoxGeometry(70, 70, 70), new THREE.MeshStandardMaterial({ color: 0xc2410c, roughness: .7 }));
  obst.position.copy(pStop.clone().add(tStop.clone().multiplyScalar(205))).setY(35); obst.castShadow = true; sc.add(obst);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(Math.tan(15 * Math.PI / 180) * 380, 380, 40, 1, true), new THREE.MeshBasicMaterial({ color: 0x0071e4, transparent: true, opacity: .16, depthWrite: false, side: THREE.DoubleSide }));
  cone.rotation.x = Math.PI / 2; cone.position.set(0, 42, -95 - 190); rb.root.add(cone);
  const hud = el('', 'left:1380px;top:690px;width:430px;padding:30px 34px;border-radius:22px;background:rgba(25,25,22,.86);border:1px solid #3a3a35;z-index:7'); show(hud, .9, .7, 20);
  const front = new THREE.Vector3();
  update = (t) => {
    const u = uStop * ease(prog(t, 1.0, 5.6)); const pt = curve.getPointAt(u), tg = curve.getTangentAt(u);
    rb.root.position.set(pt.x, 0, pt.z); rb.root.rotation.y = Math.atan2(-tg.x, -tg.z);
    rb.root.updateMatrixWorld(true); front.set(0, 35, -95).applyMatrix4(rb.root.matrixWorld);
    const d = Math.max(0, front.distanceTo(obst.position) - 35) / 10; const stop = t > 6.6;
    cone.material.opacity = .12 + .08 * (0.5 + 0.5 * Math.sin(t * 6)) + (stop ? .1 : 0); cone.material.color.set(stop ? 0xff5a3c : 0x0071e4);
    const near = d < 30;
    hud.innerHTML = `<div class="kicker" style="margin-bottom:18px">Jutikliai</div>
      <div style="display:flex;justify-content:space-between;font-size:24px;margin:10px 0"><span style="color:#a8a8a2">Linija</span><span style="font-weight:600;color:#5cd68a">seka ✓</span></div>
      <div style="display:flex;justify-content:space-between;font-size:24px;margin:10px 0"><span style="color:#a8a8a2">Atstumas</span><span style="font-weight:600;color:${near ? '#ffb347' : '#fafaf7'}">${d > 99 ? '> 99' : d.toFixed(0)} cm</span></div>
      <div style="margin-top:22px;padding:14px 18px;border-radius:12px;font-weight:700;font-size:26px;text-align:center;background:${stop ? '#d93a26' : '#2a2a26'};color:${stop ? '#fff' : '#6f6f6a'}">${stop ? 'STOP · kliūtis' : 'Važiuoja…'}</div>`;
    camOrbit(1150, 25, 38, [pt.x * .6 + 60, 0, pt.z * .6]);
  };
};

await S[scene]();
if (draw3d) { const tg = el('3D vizualizacija', 'right:110px;bottom:62px;font-weight:600;font-size:14px;letter-spacing:.24em;text-transform:uppercase;color:#6f6f6a;padding:8px 14px;border:1px solid #3a3a35;border-radius:999px;z-index:7'); show(tg, .4, .6, 0); }
await document.fonts.ready; await waitImgs();
window.draw = async (t) => { for (const a of anims) a(t); await update(t); if (draw3d) renderer.render(sc, cam); else renderer.clear(); return true; };
window.ready = true;

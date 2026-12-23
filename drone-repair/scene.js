// The 3D drone. It hovers in the first section and comes apart in the second.
{
const canvas = document.querySelector(".sky canvas"), T = window.THREE;
let renderer;
try { renderer = new T.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: "high-performance" }); }
catch { canvas.hidden = true; const i = document.querySelector(".sky img"); i.src = "drone.png"; i.hidden = false; document.querySelector(".tags").hidden = true; }
if (renderer) {
const still = matchMedia("(prefers-reduced-motion:reduce)").matches;
const mix = T.MathUtils.lerp, ease = (a, b, x) => T.MathUtils.smoothstep(x, a, b), V = (x, y, z) => new T.Vector3(x, y, z);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap;
renderer.toneMapping = T.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
const scene = new T.Scene(), camera = new T.PerspectiveCamera(30, 1, .1, 60);

/* Studio reflections: a soft room with three light panels */
{
  const room = new T.Scene();
  room.add(new T.Mesh(new T.SphereGeometry(20, 24, 16), new T.MeshBasicMaterial({ color: 0x8c9196, side: T.BackSide })));
  const panel = (w, h, p, v) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(v, v, v), side: T.DoubleSide })); m.position.copy(p); m.lookAt(0, 0, 0); room.add(m); };
  panel(14, 8, V(0, 12, 2), 6); panel(4, 10, V(-12, 4, 5), 5); panel(3, 9, V(12, 3, -4), 3); panel(24, 6, V(0, -12, 0), .15);
  const pm = new T.PMREMGenerator(renderer); scene.environment = pm.fromScene(room, .03).texture; pm.dispose();
}
const sun = new T.DirectionalLight(0xfff3e6, 2.4); sun.position.set(-3.5, 8, 3.5); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 5; sun.shadow.bias = -.0004; sun.shadow.normalBias = .02;
Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 18 }); scene.add(sun);

/* Materials. Each part gets its own copies so it can be highlighted alone. */
const M = {
  body: { color: 0xd3d7d8, roughness: .42, metalness: .08 }, dark: { color: 0x2b2f33, roughness: .5, metalness: .2 },
  black: { color: 0x0d0f11, roughness: .32, metalness: .1 }, metal: { color: 0xa9aeb3, roughness: .25, metalness: .9 },
  glass: { color: 0x07090f, roughness: .03, metalness: .3, clearcoat: 1 }, pcb: { color: 0x0f4d3f, roughness: .5, metalness: .1 },
  gold: { color: 0xd8a640, roughness: .3, metalness: .9 }, prop: { color: 0x34393d, roughness: .45, metalness: .05, side: 2 },
  tip: { color: 0xf4f5f5, roughness: .4, side: 2 }, shell: { color: 0xd3d7d8, roughness: .42, metalness: .08, side: 2 }
};
const parts = {}, drone = new T.Group(); scene.add(drone);
const piece = (id, off) => {
  const g = new T.Group(); drone.add(g);
  const p = parts[id] ||= { groups: [], mats: {}, glow: 0 }; p.groups.push({ g, off });
  g.put = (geo, mat, x = 0, y = 0, z = 0, parent = g) => {
    if (!p.mats[mat]) { p.mats[mat] = new T.MeshPhysicalMaterial(M[mat]); p.mats[mat].userData.base = p.mats[mat].color.clone(); }
    const m = new T.Mesh(geo, p.mats[mat]); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent.add(m); return m;
  };
  return g;
};

/* Shapes */
// Skin a row of rounded cross-sections: [z, width, height, y]
const loft = (rows, a0 = 0, a1 = Math.PI * 2, n = 3.2, steps = 56) => {
  const pos = [], idx = [], seg = 56, pw = v => Math.sign(v) * Math.abs(v) ** (2 / n);
  const c1 = new T.CatmullRomCurve3(rows.map(r => V(r[1], r[2], r[3]))), c2 = new T.CatmullRomCurve3(rows.map(r => V(r[0], 0, 0)));
  for (let i = 0; i <= steps; i++) {
    const s = c1.getPoint(i / steps), z = c2.getPoint(i / steps).x;
    for (let j = 0; j <= seg; j++) { const a = mix(a0, a1, j / seg); pos.push(pw(Math.cos(a)) * Math.max(s.x, .001) / 2, s.z + pw(Math.sin(a)) * Math.max(s.y, .001) / 2, z); }
  }
  for (let i = 0; i < steps; i++) for (let j = 0; j < seg; j++) { const a = i * (seg + 1) + j, b = a + seg + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  return g;
};
const box = (w, h, d, r = .04) => {
  r = Math.min(r, h / 2 - .001, w / 2 - .001); const s = new T.Shape(), x = w / 2 - r, y = d / 2 - r, c = Math.min(r * 2, x, y);
  s.moveTo(-x + c, -y); s.lineTo(x - c, -y); s.quadraticCurveTo(x, -y, x, -y + c); s.lineTo(x, y - c); s.quadraticCurveTo(x, y, x - c, y);
  s.lineTo(-x + c, y); s.quadraticCurveTo(-x, y, -x, y - c); s.lineTo(-x, -y + c); s.quadraticCurveTo(-x, -y, -x + c, -y);
  const g = new T.ExtrudeGeometry(s, { depth: h - 2 * r, bevelSize: r, bevelThickness: r, bevelSegments: 4, curveSegments: 8 });
  g.translate(0, 0, -h / 2 + r); g.rotateX(-Math.PI / 2); return g;
};
const cyl = (r1, r2, h, n = 48) => new T.CylinderGeometry(r1, r2, h, n);

/* Shell */
const hull = [[-1.3, .3, .16, .06], [-1.25, .62, .4, .05], [-.95, .78, .54, .05], [-.2, .84, .6, .05], [.5, .8, .56, .05], [.95, .7, .46, .07], [1.18, .54, .32, .1], [1.22, .3, .14, .1]];
const top = piece("shell", V(0, 1.35, 0)), low = piece("shell", V(0, -.55, 0));
top.put(loft(hull, 0, Math.PI), "shell"); low.put(loft(hull, Math.PI, Math.PI * 2), "shell");
low.put(box(.5, .05, 1.1, .02), "dark", 0, -.25, -.25);
for (let i = 0; i < 5; i++) top.put(box(.34 - i * .02, .02, .03, .008), "dark", 0, .345 - i * .004, -.35 - i * .08);
top.put(box(.2, .02, .2, .009), "dark", 0, .345, .1); top.put(cyl(.05, .05, .03), "metal", 0, .355, .1);
for (const s of [-1, 1]) top.put(box(.02, .05, .7, .009), "dark", s * .413, .12, -.25);

/* Battery */
const bat = piece("battery", V(0, .72, -.75));
bat.put(box(.6, .3, 1.15, .07), "dark", 0, .1, -.55); bat.put(box(.46, .012, .7, .005), "body", 0, .255, -.55);
for (let i = 0; i < 4; i++) bat.put(cyl(.018, .018, .012, 16), "tip", -.12 + i * .08, .264, -.98);
for (let i = 0; i < 5; i++) bat.put(box(.04, .12, .03, .01), "gold", -.16 + i * .08, .08, .035);
for (const s of [-1, 1]) bat.put(box(.04, .12, .26, .015), "metal", s * .31, .12, -.95);

/* Main board */
const pcb = piece("board", V(0, .3, .1));
pcb.put(box(.6, .03, 1.5, .012), "pcb", 0, -.09, .05);
[[0, .42, .24, .24], [-.13, -.05, .17, .2], [.15, -.02, .14, .14], [.02, -.42, .3, .16], [-.18, .3, .1, .1], [.2, .62, .08, .14]].forEach(([x, z, w, d], i) => pcb.put(box(w, .05, d, .012), i ? "black" : "metal", x, -.05, z));
for (let i = 0; i < 14; i++) pcb.put(box(.025, .025, .05, .008), "gold", (i % 2 ? .26 : -.26), -.065, -.55 + i * .085);
pcb.put(box(.16, .06, .16, .02), "tip", 0, -.04, .72);

/* Vision sensors */
const sen = piece("sensor", V(0, .32, .75));
sen.put(box(.54, .16, .14, .05), "black", 0, .15, 1.19);
for (const s of [-1, 1]) { const r = sen.put(cyl(.058, .058, .05), "metal", s * .17, .15, 1.25); r.rotation.x = Math.PI / 2; const l = sen.put(new T.SphereGeometry(.045, 24, 16), "glass", s * .17, .15, 1.275); l.scale.z = .5; }

/* Gimbal and camera */
const gim = piece("gimbal", V(0, -.3, .85));
gim.put(box(.34, .07, .3, .03), "dark", 0, -.1, 1.1); gim.put(cyl(.07, .07, .12), "metal", 0, -.16, 1.1);
gim.put(box(.46, .05, .1, .022), "body", 0, -.2, 1.1); for (const s of [-1, 1]) { gim.put(box(.05, .24, .12, .022), "body", s * .225, -.31, 1.12); const c = gim.put(cyl(.065, .065, .05), "dark", s * .245, -.37, 1.14); c.rotation.z = Math.PI / 2; }
const cam = new T.Group(); cam.position.set(0, -.37, 1.14); gim.add(cam);
gim.put(box(.36, .27, .26, .06), "dark", 0, 0, 0, cam);
for (const [r, h, z, m] of [[.125, .08, .15, "black"], [.13, .02, .185, "metal"], [.1, .03, .19, "black"]]) gim.put(cyl(r, r, h), m, 0, .01, z, cam).rotation.x = Math.PI / 2;
const lens = gim.put(new T.SphereGeometry(.088, 32, 20), "glass", 0, .01, .19, cam); lens.scale.z = .38;

/* Arms, motors, propellers */
const blade = (() => {
  const s = new T.Shape(); s.moveTo(.03, -.03); s.bezierCurveTo(.2, -.13, .4, -.13, .9, -.045); s.quadraticCurveTo(.94, -.01, .9, .015); s.bezierCurveTo(.6, .06, .25, .07, .03, .03);
  const g = new T.ExtrudeGeometry(s, { depth: .008, bevelEnabled: true, bevelSize: .004, bevelThickness: .004, bevelSegments: 1, curveSegments: 18 }); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const t = mix(.42, .1, Math.min(1, p.getX(i) / .9)), y = p.getY(i), z = p.getZ(i); p.setY(i, y * Math.cos(t) + z * Math.sin(t)); p.setZ(i, z * Math.cos(t) - y * Math.sin(t)); }
  g.computeVertexNormals(); return g;
})();
const spins = [], discs = [];
for (const [x, y, z, ax, ay, az] of [[1.5, .2, 1.18, .34, .1, .72], [-1.5, .2, 1.18, -.34, .1, .72], [1.42, .06, -1.22, .36, -.05, -.72], [-1.42, .06, -1.22, -.36, -.05, -.72]]) {
  const sx = Math.sign(x), sz = Math.sign(z), from = V(ax, ay, az), to = V(x, y - .12, z), L = from.distanceTo(to);
  const arm = piece("arm", V(sx * .42, 0, sz * .14));
  const a = arm.put(loft([[0, .24, .2, 0], [L * .1, .26, .22, 0], [L * .5, .19, .15, 0], [L * .92, .17, .13, 0], [L, .15, .12, 0]], 0, Math.PI * 2, 3), "body", ax, ay, az); a.lookAt(to);
  arm.put(cyl(.13, .13, .27), "dark", ax, ay, az); arm.put(cyl(.17, .15, .16), "body", x, y - .12, z);
  if (sz > 0) { const leg = arm.put(loft([[0, .14, .14, 0], [.35, .1, .09, 0], [.72, .08, .05, 0]], 0, Math.PI * 2, 3), "body", x, y - .16, z); leg.lookAt(x, y - 1, z - .06); }
  else arm.put(cyl(.05, .04, .3), "body", x, y - .3, z);
  arm.put(box(.09, .03, .12, .012), sz > 0 ? "tip" : "dark", x, y - .2, z + sz * .13);
  const mot = piece("motor", V(sx * .42, .34, sz * .14));
  mot.put(cyl(.125, .125, .05), "metal", x, y - .02, z); mot.put(cyl(.14, .14, .11), "black", x, y + .06, z); mot.put(cyl(.1, .14, .03), "metal", x, y + .13, z);
  const pr = piece("motor", V(sx * .42, .72, sz * .14)), rot = new T.Group(); rot.position.set(x, y + .19, z); pr.add(rot);
  pr.put(cyl(.06, .075, .06), "dark", 0, 0, 0, rot);
  const dir = sx * sz;
  for (const k of [0, Math.PI]) { const h = new T.Group(); h.rotation.y = k; h.scale.z = dir; rot.add(h); pr.put(blade, "prop", 0, 0, 0, h); pr.put(box(.05, .014, .06, .006), "tip", .875, .01, .012, h); }
  rot.rotation.y = .5 + x + z; spins.push({ rot, dir, rest: sx * sz * .55 });
  const d = new T.Mesh(new T.RingGeometry(.1, .93, 64), new T.MeshBasicMaterial({ color: 0x22262a, transparent: true, opacity: .13, side: 2, depthWrite: false })); d.rotation.x = -Math.PI / 2; d.position.set(x, y + .2, z); drone.add(d); discs.push(d);
}

/* Landing pad and shadow */
const pc = document.createElement("canvas"); pc.width = pc.height = 1024; const q = pc.getContext("2d");
q.fillStyle = "#1238c9"; q.beginPath(); q.arc(512, 512, 508, 0, 7); q.fill();
q.strokeStyle = "#fff"; q.lineWidth = 26; q.beginPath(); q.arc(512, 512, 440, 0, 7); q.stroke();
q.fillStyle = "#fff"; q.fillRect(330, 290, 86, 444); q.fillRect(608, 290, 86, 444); q.fillRect(330, 470, 364, 84);
const pt = new T.CanvasTexture(pc); pt.colorSpace = T.SRGBColorSpace; pt.anisotropy = renderer.capabilities.getMaxAnisotropy();
const pad = new T.Mesh(new T.CircleGeometry(2.5, 96), new T.MeshBasicMaterial({ map: pt, transparent: true, toneMapped: false })); pad.rotation.x = -Math.PI / 2; pad.position.y = -1.5; scene.add(pad);
const floor = new T.Mesh(new T.PlaneGeometry(16, 16), new T.ShadowMaterial({ opacity: .34 })); floor.rotation.x = -Math.PI / 2; floor.position.y = -1.49; floor.receiveShadow = true; scene.add(floor);

/* View per selected part: turn, height, and where its label sits */
const VIEW = {
  gimbal: [-.5, .16, [0, -.45, 1.3]], motor: [-.75, .42, [-1.5, .4, 1.18]], arm: [-1.05, .3, [1, -.02, -1]],
  board: [-.8, .5, [.3, -.05, .2]], battery: [-2.3, .4, [0, .28, -.9]], sensor: [-.3, .28, [.2, .2, 1.2]], shell: [-.75, .4, [0, .36, -.2]]
};
const ANCHOR = { arm: 2, shell: 0, motor: 3 };
let chosen = "gimbal", yaw = -.62, pitch = .4, drag = 0, dragTo = 0, mx = 0, my = 0, boom = 0, seen = true, W = 1, H = 1;
addEventListener("part", e => { chosen = e.detail; dragTo = 0; kick(); });
const stage = document.querySelector(".stage"), hero = document.querySelector(".hero");
let hold = null;
stage.addEventListener("pointerdown", e => { if (!e.target.closest("a,button,p,h1,h2,h3")) hold = [e.clientX, dragTo]; });
addEventListener("pointermove", e => { if (hold) dragTo = hold[1] + (e.clientX - hold[0]) / 170; else if (e.pointerType === "mouse") { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; } if (still) kick(); }, { passive: true });
for (const n of ["pointerup", "pointercancel"]) addEventListener(n, () => hold = null);

const size = () => { W = canvas.clientWidth; H = canvas.clientHeight; renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setSize(W, H, false); camera.aspect = W / H; kick(); };
const hot = new T.Color(0xff5b1a), v = V(0, 0, 0), tagEls = [...document.querySelectorAll(".tags button")];
let last = 0, raf = 0;
const frame = now => {
  raf = 0; const dt = Math.min(.05, (now - last) / 1000 || .016); last = now; const t = now / 1000, k = still ? 1 : 1 - Math.exp(-dt * 5);
  const p = T.MathUtils.clamp(scrollY / hero.offsetHeight, 0, 1.3), e = ease(.2, .95, p), narrow = W <= 860;
  boom = mix(boom, e, still ? 1 : 1 - Math.exp(-dt * 9)); drag = mix(drag, dragTo, k);
  const view = VIEW[chosen], lift = 1 - boom;
  yaw = mix(yaw, mix(-.62, view[0], e), k); pitch = mix(pitch, mix(narrow ? .5 : .4, view[1], e), k);
  for (const id in parts) {
    const o = parts[id]; o.glow = mix(o.glow, id === chosen ? e : 0, k);
    for (const { g, off } of o.groups) g.position.copy(off).multiplyScalar(boom);
    for (const m in o.mats) { const mat = o.mats[m]; mat.color.copy(mat.userData.base).lerp(hot, o.glow * (m === "glass" ? 0 : .9)); mat.emissive.copy(hot).multiplyScalar(o.glow * .16); }
  }
  for (const s of spins) { if (!still && lift > .02) s.rot.rotation.y += s.dir * dt * 34 * lift ** 2; else if (still) s.rot.rotation.y = s.rest; }
  for (const d of discs) { d.material.opacity = still ? 0 : .13 * lift ** 3; d.visible = d.material.opacity > .004; }
  const bob = still ? 0 : lift;
  drone.position.y = bob * Math.sin(t * 1.3) * .06; drone.rotation.z = bob * Math.sin(t * .9) * .025 - mx * .12 * lift; drone.rotation.x = bob * Math.sin(t * 1.1) * .02 + my * .1 * lift;
  cam.rotation.x = still ? 0 : Math.sin(t * .7) * .12 * lift;
  pad.material.opacity = 1 - ease(.05, .55, p); floor.material.opacity = .34 * pad.material.opacity; pad.visible = floor.visible = pad.material.opacity > .01;
  pad.position.y = -1.5 + p * 1.2; floor.position.y = pad.position.y + .01;

  const ang = yaw + drag + mx * .25, dist = narrow ? mix(12.5, 17.5, e) * Math.max(1, .52 / (W / H)) : mix(10, 12, e) * Math.max(1, 1.45 / (W / H));
  camera.position.set(Math.sin(-ang) * Math.cos(pitch) * dist, Math.sin(pitch) * dist, Math.cos(ang) * Math.cos(pitch) * dist); camera.lookAt(0, mix(-.35, .3, e), 0);
  narrow ? camera.setViewOffset(W, H, 0, mix(-H * .28, H * .13, e), W, H) : camera.setViewOffset(W, H, -W * .235, 0, W, H);
  camera.updateProjectionMatrix(); renderer.render(scene, camera);

  for (const b of tagEls) {
    const id = b.dataset.p, g = parts[id].groups[ANCHOR[id] || 0].g; v.set(...VIEW[id][2]).applyMatrix4(g.matrixWorld).project(camera);
    b.style.visibility = boom > .9 && !narrow ? "visible" : "hidden";
    b.style.transform = `translate(${Math.min((v.x + 1) / 2 * W + 14, W - 120)}px,${(1 - v.y) / 2 * H - 18}px)`;
  }
  if (!still) kick();
};
function kick() { if (seen && !raf) raf = requestAnimationFrame(frame); }
const eye = new IntersectionObserver(([x]) => { seen = x.isIntersecting; kick(); }); eye.observe(stage);
const fit = new ResizeObserver(size); fit.observe(canvas);
addEventListener("scroll", kick, { passive: true }); size();
}
}

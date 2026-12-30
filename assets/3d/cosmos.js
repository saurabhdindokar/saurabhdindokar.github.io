// Full-screen live background for every page. Three.js is self-hosted.
// Home page: the globe sits on #globeSpot. Other pages: it stays dim at the right edge.
import * as THREE from "../vendor/three/three.module.min.js";

const GROUPS = {
  build:   { color: "#38bdf8", logos: { git: "Git", github: "GitHub", gitlab: "GitLab", jenkins: "Jenkins", docker: "Docker" } },
  deploy:  { color: "#a78bfa", logos: { argo: "Argo CD", helm: "Helm", terraform: "Terraform", ansible: "Ansible" } },
  run:     { color: "#ff9900", logos: { aws: "AWS", kubernetes: "Kubernetes", linux: "Linux", nginx: "Nginx" } },
  observe: { color: "#34d399", logos: { prometheus: "Prometheus", grafana: "Grafana", elasticsearch: "Elasticsearch" } },
  protect: { color: "#f472b6", logos: { mongodb: "MongoDB", renovate: "Renovate" } }
};
const phone = matchMedia("(max-width: 760px)").matches;
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const root = document.documentElement, spot = document.getElementById("globeSpot");
const canvas = Object.assign(document.createElement("canvas"), { id: "cosmos" });
canvas.setAttribute("aria-hidden", "true");
document.body.prepend(canvas);

let renderer = null;
try { renderer = new THREE.WebGLRenderer({ canvas, antialias: !phone, alpha: true, powerPreference: phone ? "low-power" : "high-performance" }); }
catch (e) { root.classList.add("no-webgl"); }
if (renderer) start();

function start() {
  renderer.setPixelRatio(Math.min(devicePixelRatio, phone ? 1.4 : 1.75));
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(45, 1, 0.1, 400);
  camera.position.z = 24;
  const world = new THREE.Group(), spin = new THREE.Group();
  world.add(spin); scene.add(world);
  const ADD = THREE.AdditiveBlending, V = (x, y, z) => new THREE.Vector3(x, y, z);

  function paint(size, fn) {
    const c = document.createElement("canvas"); c.width = c.height = size;
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    fn(c.getContext("2d"), size, t); return t;
  }
  const glowTex = paint(128, (x, s) => {
    const g = x.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
    g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(.25, "rgba(255,255,255,.45)"); g.addColorStop(1, "rgba(255,255,255,0)");
    x.fillStyle = g; x.fillRect(0, 0, s, s);
  });
  const glow = (color, size, opacity) => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color, transparent: true, opacity, blending: ADD, depthWrite: false }));
    s.scale.setScalar(size); return s;
  };

  // ---- deep space: two star layers and three slow nebula clouds
  const stars = [phone ? 500 : 1300, phone ? 120 : 320].map((n, k) => {
    const p = new Float32Array(n * 3);
    for (let i = 0; i < n * 3; i++) p[i] = (Math.random() - .5) * (i % 3 === 2 ? 120 : 220) - (i % 3 === 2 ? 60 : 0);
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3));
    const m = new THREE.Points(g, new THREE.PointsMaterial({ map: glowTex, color: k ? "#ffd9a0" : "#bfd4ff", size: k ? .95 : .5, transparent: true, opacity: .9, blending: ADD, depthWrite: false }));
    scene.add(m); return m;
  });
  const clouds = [["#ff8a00", -34, 16, .2], ["#7c3aed", 36, -14, .34], ["#0891b2", 22, 22, .2]].map(([c, x, y, o]) => {
    const s = glow(c, 74, o); s.position.set(x, y, -50); scene.add(s); return s;
  });

  // ---- globe: glowing dots, wire core, orbits
  const R = 5, dots = phone ? 900 : 2400, dp = new Float32Array(dots * 3), dc = new Float32Array(dots * 3);
  const cA = new THREE.Color("#22d3ee"), cB = new THREE.Color("#8b5cf6"), cC = new THREE.Color("#ff9900"), tmp = new THREE.Color();
  const fib = (i, n, r) => { const y = 1 - 2 * (i + .5) / n, q = Math.sqrt(1 - y * y), a = i * 2.399963; return V(Math.cos(a) * q * r, y * r, Math.sin(a) * q * r); };
  for (let i = 0; i < dots; i++) {
    const v = fib(i, dots, R * .86); dp.set([v.x, v.y, v.z], i * 3);
    const h = v.y / R; tmp.copy(cA).lerp(h > 0 ? cC : cB, Math.min(Math.abs(h) * 1.25, 1)); dc.set([tmp.r, tmp.g, tmp.b], i * 3);
  }
  const dg = new THREE.BufferGeometry(); dg.setAttribute("position", new THREE.BufferAttribute(dp, 3)); dg.setAttribute("color", new THREE.BufferAttribute(dc, 3));
  spin.add(new THREE.Points(dg, new THREE.PointsMaterial({ map: glowTex, size: .17, vertexColors: true, transparent: true, opacity: .8, blending: ADD, depthWrite: false })));
  const core = new THREE.Mesh(new THREE.IcosahedronGeometry(1.7, 1), new THREE.MeshBasicMaterial({ color: "#ffb547", wireframe: true, transparent: true, opacity: .55 }));
  const heart = glow("#ff9900", 6.5, .75), halo = glow("#1d4ed8", 17, .3);
  world.add(halo, core, heart);
  const orbits = [["#22d3ee", 6.7, 1.25, .2], ["#ff9900", 7.3, 1.75, -.55], ["#a78bfa", 7.9, 1.45, .75]].map(([c, r, rx, ry], i) => {
    const o = new THREE.Group(); o.rotation.set(rx, ry, 0);
    o.add(new THREE.Mesh(new THREE.TorusGeometry(r, .022, 6, 160), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: .5, blending: ADD, depthWrite: false })));
    const sat = glow(c, 1.1, 1); o.add(sat); world.add(o); return { sat, r, speed: .35 + i * .13, a: i * 2 };
  });
  const wave = new THREE.Mesh(new THREE.RingGeometry(.988, 1, 120), new THREE.MeshBasicMaterial({ color: "#ffb547", transparent: true, side: THREE.DoubleSide, blending: ADD, depthWrite: false }));
  world.add(wave);

  // ---- tool badges: one texture for each logo
  const list = [];
  for (const [g, d] of Object.entries(GROUPS)) Object.entries(d.logos).forEach(([f, n], i) => { if (!phone || i < 3) list.push({ g, f, n, c: d.color }); });
  const badges = list.map((b, i) => {
    const map = paint(256, (x, s, t) => {
      const draw = img => {
        x.clearRect(0, 0, s, s);
        const g = x.createRadialGradient(128, 128, 84, 128, 128, 128); g.addColorStop(0, b.c); g.addColorStop(1, b.c + "00");
        x.fillStyle = g; x.fillRect(0, 0, s, s);
        const f = x.createLinearGradient(0, 40, 0, 216); f.addColorStop(0, "#ffffff"); f.addColorStop(1, "#dbe4f5");
        x.beginPath(); x.arc(128, 128, 88, 0, 7); x.fillStyle = f; x.fill(); x.lineWidth = 7; x.strokeStyle = b.c; x.stroke();
        if (img) { const k = 108 / Math.max(img.width || 1, img.height || 1), w = (img.width || 1) * k, h = (img.height || 1) * k; x.drawImage(img, 128 - w / 2, 128 - h / 2, w, h); }
        t.needsUpdate = true; if (still) requestAnimationFrame(frame);
      };
      draw(); const img = new Image(); img.onload = () => draw(img); img.src = new URL("../logos/" + b.f + ".svg", import.meta.url).href;
    });
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, depthWrite: false }));
    s.position.copy(fib(i, list.length, R * 1.12)); s.userData = { ...b, k: 1 }; spin.add(s); return s;
  });

  // ---- arcs in pipeline order, with data packets
  const arcs = [];
  const link = (a, b) => {
    const mid = a.position.clone().add(b.position); if (mid.length() < 1) mid.set(0, 1, 0);
    const curve = new THREE.QuadraticBezierCurve3(a.position, mid.normalize().multiplyScalar(R * 1.62), b.position);
    const mesh = new THREE.Mesh(new THREE.TubeGeometry(curve, 28, .024, 5), new THREE.MeshBasicMaterial({ color: a.userData.c, transparent: true, opacity: .42, blending: ADD, depthWrite: false }));
    spin.add(mesh); const n = phone ? 2 : 4;
    const packet = Array.from({ length: n }, (_, i) => { const p = glow(a.userData.c, .95 - i * .17, 1 - i * .22); spin.add(p); return p; });
    arcs.push({ curve, mesh, packet, t: Math.random(), v: .16 + Math.random() * .16, g: a.userData.g });
  };
  badges.forEach((b, i) => { link(b, badges[(i + 1) % badges.length]); if (!phone && i % 2) link(b, badges[(i + 7) % badges.length]); });

  // ---- input
  const m = { x: 0, y: 0, tx: 0, ty: 0, px: -1, py: -1 }; let focus = "", hover = null, dim = 1; const rest = phone ? .12 : .32;
  addEventListener("pointermove", e => { m.tx = e.clientX / innerWidth * 2 - 1; m.ty = e.clientY / innerHeight * 2 - 1; m.px = e.clientX; m.py = e.clientY; }, { passive: true });
  const tip = document.createElement("div"); tip.className = "tool-tip"; tip.hidden = true; document.body.append(tip);
  const legend = [...document.querySelectorAll("[data-stage]")];
  const setFocus = g => { focus = g; legend.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.stage === g))); if (still) requestAnimationFrame(frame); };
  legend.forEach(b => b.addEventListener("click", () => setFocus(focus === b.dataset.stage ? "" : b.dataset.stage)));

  let W, H, unit; const pos = V(0, 0, 0); let size = 1, first = true;
  function resize() { W = innerWidth; H = innerHeight; renderer.setSize(W, H, false); camera.aspect = W / H; camera.updateProjectionMatrix(); unit = 2 * 24 * Math.tan(Math.PI / 8) / H; if (still) requestAnimationFrame(frame); }
  addEventListener("resize", resize); if (still) addEventListener("scroll", () => requestAnimationFrame(frame), { passive: true });

  let last = 0, T = 0, id = 0; const w = V(0, 0, 0);
  function frame(now = 0) {
    const dt = still ? 0 : Math.min((now - last) / 1000, .05); last = now; T += dt;
    // follow #globeSpot while it is visible, then move to the right edge and dim
    const r = spot && spot.getBoundingClientRect(), show = r ? Math.max(0, Math.min(1, r.bottom / (r.height * .75))) : 0;
    const e = show * show * (3 - 2 * show), sx = r ? r.left + r.width / 2 : 0, sy = r ? r.top + r.height / 2 : 0, ss = r ? Math.min(r.width, r.height) * unit / 16.6 : 0;
    const bx = (W * .97 - W / 2) * unit, tx = (sx - W / 2) * unit * e + bx * (1 - e), ty = (H / 2 - sy) * unit * e - 1.5 * (1 - e), ts = ss * e + (phone ? .6 : 1.05) * (1 - e);
    const k = first || still ? 1 : 1 - Math.pow(.0015, dt); first = false;
    pos.x += (tx - pos.x) * k; pos.y += (ty - pos.y) * Math.min(1, k * 2.2); size += (ts - size) * k; dim += ((rest + (1 - rest) * e) - dim) * k;
    canvas.style.opacity = dim.toFixed(3); world.position.copy(pos); world.scale.setScalar(size);
    m.x += (m.tx - m.x) * .05; m.y += (m.ty - m.y) * .05;
    spin.rotation.set(.18 + m.y * .22, T * .11 + m.x * .4, 0);
    camera.position.x = m.x * .7; camera.position.y = -m.y * .5;
    stars.forEach((s, i) => { s.rotation.y = T * (.004 + i * .004); s.position.y = scrollY * (.004 + i * .006); });
    clouds.forEach((c, i) => { c.position.x += Math.sin(T * .11 + i * 2) * dt * .9; });
    core.rotation.set(T * .25, T * .35, 0); heart.scale.setScalar(6.3 + Math.sin(T * 2) * .7);
    orbits.forEach(o => { const a = o.a + T * o.speed; o.sat.position.set(Math.cos(a) * o.r, Math.sin(a) * o.r, 0); });
    const q = T % 5 / 5; wave.scale.setScalar(1 + q * 9); wave.material.opacity = (1 - q) * .42; wave.quaternion.copy(camera.quaternion);
    // hover
    let hit = null; world.updateMatrixWorld();
    for (const b of badges) {
      b.getWorldPosition(w); const depth = (w.z / (R * size) + 1) / 2; w.project(camera);
      const x = (w.x + 1) / 2 * W, y = (1 - w.y) / 2 * H, on = !focus || focus === b.userData.g;
      if (e > .8 && depth > .45 && Math.hypot(x - m.px, y - m.py) < 30) hit = { b, x, y };
      const goal = (hover === b ? 1.4 : 1) * (focus && on ? 1.2 : 1); b.userData.k += (goal - b.userData.k) * (still ? 1 : .15);
      b.scale.setScalar((phone ? 2.5 : 2.15) * b.userData.k); b.material.opacity = (on ? .22 + .78 * Math.min(1, Math.max(0, depth * 1.5)) : .1); b.renderOrder = Math.round(depth * 100);
    }
    hover = hit && hit.b; tip.hidden = !hit;
    if (hit) { tip.textContent = hit.b.userData.n; tip.style.transform = `translate(${hit.x}px, ${hit.y + 34}px) translateX(-50%)`; }
    for (const a of arcs) {
      const on = !focus || focus === a.g; a.mesh.material.opacity = on ? .42 : .06; a.t = (a.t + a.v * dt) % 1;
      a.packet.forEach((p, i) => { a.curve.getPoint(Math.max(0, a.t - i * .022), p.position); p.material.opacity = on ? (1 - i * .22) * Math.sin(a.t * Math.PI) : 0; });
    }
    renderer.render(scene, camera);
    if (!still && !document.hidden) id = requestAnimationFrame(frame); else id = 0;
  }
  document.addEventListener("visibilitychange", () => { if (!document.hidden && !still && !id) { last = performance.now(); id = requestAnimationFrame(frame); } });
  canvas.addEventListener("webglcontextlost", e => { e.preventDefault(); root.classList.add("no-webgl"); });
  resize(); if (!still) id = requestAnimationFrame(frame);
}

// Soft light that follows the pointer on glass cards
if (!still && matchMedia("(hover: hover)").matches) document.addEventListener("pointermove", e => {
  const c = e.target.closest && e.target.closest(".prow, .acc, .card, .featured, .view-panel, .stat");
  if (c) { const r = c.getBoundingClientRect(); c.style.setProperty("--mx", e.clientX - r.left + "px"); c.style.setProperty("--my", e.clientY - r.top + "px"); }
}, { passive: true });
// Work cards start open on large screens
if (matchMedia("(min-width: 901px)").matches) document.querySelectorAll(".status-groups .acc").forEach(d => { d.open = true; });

// Built Like That – 3D sets (three.js), rendered headless in Chromium.  Units: metres, floor y = 0, camera looks toward -z.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";

// ------------------------------------------------------------------ helpers
const rng = (seed) => { let s = seed * 9301 + 49297; return () => ((s = (s * 16807) % 2147483647) / 2147483647); };
function hexShade(hex, k) {
  const c = new THREE.Color(hex);
  if (k < 1) c.multiplyScalar(k); else c.lerp(new THREE.Color(1, 1, 1), k - 1);
  return "#" + c.getHexString();
}
function mat(color, o = {}) {
  return new THREE.MeshStandardMaterial({
    color, roughness: o.r ?? 0.72, metalness: o.m ?? 0, map: o.map || null, transparent: !!o.t, opacity: o.o ?? 1,
    emissive: o.e ?? 0x000000, emissiveIntensity: o.ei ?? 1, emissiveMap: o.emap || null, side: o.side ?? THREE.FrontSide,
    depthWrite: o.dw ?? true, alphaMap: o.amap || null,
  });
}
function basic(color, o = {}) { return new THREE.MeshBasicMaterial({ color, map: o.map || null, side: o.side ?? THREE.FrontSide, transparent: !!o.t, opacity: o.o ?? 1, fog: false }); }
function mesh(geo, m, cast = true) { const x = new THREE.Mesh(geo, m); x.castShadow = cast; x.receiveShadow = true; return x; }
function rbox(w, h, d, color, o = {}) {
  const r = Math.min(o.rad ?? 0.03, Math.min(w, h, d) / 2.05);
  return mesh(new RoundedBoxGeometry(w, h, d, 3, r), o.material || mat(color, o), o.cast ?? true);
}
function cyl(rt, rb, h, color, o = {}) { return mesh(new THREE.CylinderGeometry(rt, rb, h, o.seg ?? 32, 1, !!o.open), o.material || mat(color, o), o.cast ?? true); }
function sph(r, color, o = {}) { return mesh(new THREE.SphereGeometry(r, o.seg ?? 32, o.seg2 ?? 20), o.material || mat(color, o), o.cast ?? true); }
function plane(w, h, m, cast = false) { return mesh(new THREE.PlaneGeometry(w, h), m, cast); }
function put(o, x, y, z, ry = 0, rx = 0, rz = 0) { o.position.set(x, y, z); o.rotation.set(rx, ry, rz); return o; }
function add(parent, ...objs) { for (const o of objs) parent.add(o); return objs[0]; }

function canvasTex(w, h, draw, rep = [1, 1], srgb = true) {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h;
  const g = cv.getContext("2d"); draw(g, w, h);
  const t = new THREE.CanvasTexture(cv);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.anisotropy = 8;
  return t;
}
function noise(g, w, h, n, a, seed = 1, dark = true) {
  const r = rng(seed);
  for (let i = 0; i < n; i++) { g.fillStyle = `rgba(${dark ? "0,0,0" : "255,255,255"},${a * r()})`; g.fillRect(r() * w, r() * h, 1 + r() * 3, 1 + r() * 3); }
}

const TEX = {
  planks: (base = "#b9875c", rep = [3, 3]) => canvasTex(512, 512, (g, w, h) => {
    const r = rng(3), n = 8;
    for (let i = 0; i < n; i++) {
      const y0 = (i * h) / n; g.fillStyle = hexShade(base, 0.88 + r() * 0.22); g.fillRect(0, y0, w, h / n);
      g.strokeStyle = "rgba(70,35,10,0.13)"; g.lineWidth = 1.5;
      for (let k = 0; k < 7; k++) { g.beginPath(); const y = y0 + r() * h / n; g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + r() * 6 - 3, w * 0.7, y + r() * 6 - 3, w, y); g.stroke(); }
      g.fillStyle = "rgba(40,20,5,0.55)"; g.fillRect(0, y0, w, 2.5); g.fillRect(r() * w, y0, 2.5, h / n);
    }
  }, rep),
  tiles: (a = "#e9ecef", b = "#d7dce2", rep = [6, 6]) => canvasTex(256, 256, (g, w, h) => {
    for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { g.fillStyle = (i + j) % 2 ? a : b; g.fillRect(i * w / 2, j * h / 2, w / 2, h / 2); }
    g.strokeStyle = "rgba(90,100,110,0.35)"; g.lineWidth = 3; for (let i = 0; i <= 2; i++) { g.strokeRect(0, 0, w, h); g.beginPath(); g.moveTo(w / 2, 0); g.lineTo(w / 2, h); g.moveTo(0, h / 2); g.lineTo(w, h / 2); g.stroke(); }
    noise(g, w, h, 900, 0.05);
  }, rep),
  concrete: (base = "#b9bcc1", rep = [4, 4]) => canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = base; g.fillRect(0, 0, w, h); noise(g, w, h, 6000, 0.08, 2); noise(g, w, h, 3000, 0.08, 5, false);
    g.strokeStyle = "rgba(0,0,0,0.12)"; g.lineWidth = 2; g.strokeRect(0, 0, w, h);
  }, rep),
  blocks: (base = "#c9ced6", rep = [5, 3]) => canvasTex(512, 256, (g, w, h) => {
    const r = rng(8); const bw = w / 4, bh = h / 4;
    for (let j = 0; j < 4; j++) for (let i = -1; i < 5; i++) {
      const x = i * bw + (j % 2 ? bw / 2 : 0); g.fillStyle = hexShade(base, 0.94 + r() * 0.1); g.fillRect(x + 3, j * bh + 3, bw - 6, bh - 6);
    }
    g.globalCompositeOperation = "destination-over"; g.fillStyle = hexShade(base, 0.78); g.fillRect(0, 0, w, h); g.globalCompositeOperation = "source-over";
    noise(g, w, h, 4000, 0.06, 4);
  }, rep),
  siding: (base = "#efe2c8", rep = [4, 6]) => canvasTex(256, 256, (g, w, h) => {
    const n = 8; for (let i = 0; i < n; i++) { const y = i * h / n; const gr = g.createLinearGradient(0, y, 0, y + h / n); gr.addColorStop(0, hexShade(base, 1.03)); gr.addColorStop(1, hexShade(base, 0.86)); g.fillStyle = gr; g.fillRect(0, y, w, h / n); }
  }, rep),
  bubbles: (bg = "#f7c9de", ring = "rgba(255,255,255,0.9)", rep = [6, 6], alpha = false) => canvasTex(256, 256, (g, w, h) => {
    if (!alpha) { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
    const step = w / 4;
    for (let j = 0; j < 5; j++) for (let i = -1; i < 5; i++) {
      const x = i * step + (j % 2 ? step / 2 : 0) + step / 2, y = j * step * 0.87 + step / 2 * 0.6, rr = step * 0.36;
      const gr = g.createRadialGradient(x - rr * 0.35, y - rr * 0.4, rr * 0.1, x, y, rr);
      gr.addColorStop(0, "rgba(255,255,255,0.95)"); gr.addColorStop(0.35, alpha ? "rgba(225,240,255,0.55)" : hexShade(bg, 1.08)); gr.addColorStop(1, alpha ? "rgba(190,215,245,0.45)" : hexShade(bg, 0.9));
      g.fillStyle = gr; g.beginPath(); g.arc(x, y, rr, 0, Math.PI * 2); g.fill();
      g.strokeStyle = ring; g.lineWidth = 3; g.stroke();
    }
  }, rep),
  curtain: (a = "#33476e", rep = [8, 1]) => canvasTex(256, 64, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, 0);
    for (let i = 0; i <= 8; i++) { gr.addColorStop(i / 8, i % 2 ? hexShade(a, 0.7) : hexShade(a, 1.15)); }
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
  }, rep),
  sky: (top = "#78b4ee", bottom = "#e4f1fb") => canvasTex(64, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, top); gr.addColorStop(1, bottom); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  }),
  city: (night = false) => canvasTex(1024, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, night ? "#1d2950" : "#7fb6ec"); gr.addColorStop(1, night ? "#4b4f8a" : "#dbeefb");
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const r = rng(11); let x = -20;
    for (let layer = 0; layer < 2; layer++) {
      x = -20;
      while (x < w) {
        const bw = 50 + r() * 90, bh = (0.3 + r() * 0.6) * h * (layer ? 1 : 0.8);
        g.fillStyle = layer ? (night ? "#3a4775" : "#8ea7c8") : (night ? "#2b355e" : "#b3c6de"); g.fillRect(x, h - bh, bw, bh);
        for (let wy = h - bh + 10; wy < h - 8; wy += 18) for (let wx = x + 8; wx < x + bw - 10; wx += 16)
          if (r() < (night ? 0.45 : 0.75)) { g.fillStyle = night ? "#ffe08a" : "rgba(235,245,255,0.85)"; g.fillRect(wx, wy, 8, 10); }
        x += bw + 6 + r() * 16;
      }
    }
  }),
  label: (txt, bg, fg, w = 1024, h = 256, font = "bold 150px Poppins, Arial") => canvasTex(w, h, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.font = font; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, w / 2, h / 2 + 6);
  }),
  calendar: (year) => canvasTex(256, 320, (g, w, h) => {
    g.fillStyle = "#fbfbf6"; g.fillRect(0, 0, w, h); g.fillStyle = "#d9433e"; g.fillRect(0, 0, w, 80);
    g.fillStyle = "#fff"; g.font = "bold 44px Arial"; g.textAlign = "center"; g.fillText("JUNE", w / 2, 56);
    g.fillStyle = "#222"; g.font = "bold 92px Arial"; g.fillText(year, w / 2, 200);
    g.fillStyle = "#999"; for (let i = 0; i < 7; i++) for (let j = 0; j < 2; j++) g.fillRect(22 + i * 31, 240 + j * 30, 20, 18);
  }),
  globe: () => canvasTex(1024, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#2f7fd0"); gr.addColorStop(0.5, "#3e9be4"); gr.addColorStop(1, "#2f7fd0"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const r = rng(21); g.fillStyle = "#5cbf6a";
    const blobs = [[160, 150, 110], [230, 330, 80], [500, 160, 120], [540, 330, 90], [760, 170, 150], [850, 360, 70], [330, 90, 60]];
    for (const [x, y, s] of blobs) for (let k = 0; k < 14; k++) { g.beginPath(); g.arc(x + (r() - 0.5) * s * 1.4, y + (r() - 0.5) * s * 0.9, s * (0.3 + r() * 0.4), 0, 7); g.fill(); }
    g.fillStyle = "#f4f7fb"; g.fillRect(0, 0, w, 26); g.fillRect(0, h - 26, w, 26);
  }),
  cardboard: () => canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#c9925a"; g.fillRect(0, 0, w, h); noise(g, w, h, 2500, 0.07, 9);
    g.fillStyle = "#e8c98f"; g.fillRect(w * 0.42, 0, w * 0.16, h);
  }),
};

function lights(scene, o = {}) {
  const hemi = new THREE.HemisphereLight(o.sky ?? 0xe6efff, o.ground ?? 0x9c8b78, (o.hemi ?? 0.9) * 0.75); scene.add(hemi);
  const sun = new THREE.DirectionalLight(o.sunColor ?? 0xfff2df, o.sunI ?? 2.4);
  const s = o.sun ?? [3, 7, 5]; sun.position.set(...s); sun.target.position.set(...(o.target ?? [0, 0, -1]));
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  const b = o.box ?? 8; Object.assign(sun.shadow.camera, { left: -b, right: b, top: b, bottom: -b, near: 0.5, far: 40 });
  sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 5; sun.shadow.blurSamples = 16;
  scene.add(sun); scene.add(sun.target);
  scene.environmentIntensity = (o.env ?? 0.55) * 0.75;
  return { hemi, sun };
}
function backdrop(scene, tex, z = -30, w = 120, h = 60, y = 10) {
  const m = plane(w, h, basic(0xffffff, { map: tex })); put(m, 0, y, z); m.receiveShadow = false; scene.add(m); return m;
}

// ------------------------------------------------------------------ props
function bubbleMat(opacity = 0.8) {
  return mat(0xdbeaff, { map: TEX.bubbles("#cfe3fb", "rgba(255,255,255,0.95)", [3, 3], true), t: true, o: opacity, r: 0.18, dw: false });
}
function bubbleRoll(r = 0.22, h = 1.0) {
  const g = new THREE.Group();
  const m = bubbleMat(0.92); m.map.repeat.set(4, 4);
  const body = cyl(r, r, h, 0xdbeaff, { material: m }); body.position.y = h / 2; g.add(body);
  const capT = canvasTex(256, 256, (c, w) => { c.fillStyle = "#e3efff"; c.fillRect(0, 0, w, w); c.strokeStyle = "rgba(120,150,190,0.8)"; c.lineWidth = 4; c.beginPath(); for (let a = 0; a < 40; a += 0.1) { const rr = a * 3; c.lineTo(w / 2 + Math.cos(a) * rr, w / 2 + Math.sin(a) * rr); } c.stroke(); c.fillStyle = "#8a96a8"; c.beginPath(); c.arc(w / 2, w / 2, 18, 0, 7); c.fill(); });
  const cap = mesh(new THREE.CircleGeometry(r, 32), mat(0xffffff, { map: capT, r: 0.4 })); put(cap, 0, h + 0.001, 0, 0, -Math.PI / 2); g.add(cap);
  return g;
}
function cardboardBox(w, h, d) {
  const g = new THREE.Group();
  const b = rbox(w, h, d, 0xffffff, { material: mat(0xffffff, { map: TEX.cardboard(), r: 0.9 }), rad: 0.015 }); b.position.y = h / 2; g.add(b);
  return g;
}
function paintCan(color) {
  const g = new THREE.Group();
  const c = cyl(0.1, 0.1, 0.24, color, { r: 0.4, m: 0.2 }); c.position.y = 0.12; g.add(c);
  const lid = cyl(0.102, 0.102, 0.02, 0xb8bcc4, { m: 0.8, r: 0.3 }); lid.position.y = 0.245; g.add(lid);
  return g;
}
function plant(scale = 1) {
  const g = new THREE.Group();
  const pot = cyl(0.17, 0.12, 0.26, 0xc8683f, { r: 0.85 }); pot.position.y = 0.13; g.add(pot);
  const soil = cyl(0.155, 0.155, 0.02, 0x4a3426); soil.position.y = 0.255; g.add(soil);
  const leaves = [];
  for (let i = 0; i < 6; i++) {
    const piv = new THREE.Group(); piv.position.y = 0.26; piv.rotation.y = i * 1.05;
    const stem = cyl(0.012, 0.012, 0.32, 0x4f8f3e); stem.position.y = 0.16; piv.add(stem);
    const leaf = sph(0.09, 0x5fb04f, { seg: 16, seg2: 10 }); leaf.scale.set(0.55, 1.2, 0.3); leaf.position.y = 0.36; piv.add(leaf);
    piv.rotation.z = 0.35; leaves.push({ piv, leaf }); g.add(piv);
  }
  g.scale.setScalar(scale);
  g.userData.droop = (k) => {
    for (const { piv, leaf } of leaves) {
      piv.rotation.z = 0.35 + k * 1.25; leaf.material.color.set(new THREE.Color(0x5fb04f).lerp(new THREE.Color(0x9c8a45), k));
    }
  };
  return g;
}
function mainframe() {
  const g = new THREE.Group();
  const body = rbox(0.95, 1.95, 0.7, 0xb5bfcc, { r: 0.45, m: 0.15, rad: 0.04 }); body.position.y = 0.975; g.add(body);
  const panel = rbox(0.8, 0.22, 0.04, 0x2d3444, { rad: 0.01 }); put(panel, 0, 1.75, 0.36); g.add(panel);
  const leds = [];
  for (let i = 0; i < 8; i++) {
    const l = sph(0.022, 0x000000, { material: mat(0x222222, { e: i % 3 ? 0x6cff8a : 0xff5a48, ei: 2.2 }), seg: 10, seg2: 8 }); put(l, -0.3 + i * 0.086, 1.75, 0.385); g.add(l); leds.push(l);
  }
  const reels = [];
  for (const [x, y] of [[-0.2, 1.33], [0.2, 1.33], [-0.2, 0.88], [0.2, 0.88]]) {
    const rim = cyl(0.17, 0.17, 0.03, 0x30343d, { r: 0.4 }); put(rim, x, y, 0.36, 0, Math.PI / 2); g.add(rim);
    const tape = cyl(0.13, 0.13, 0.035, 0x6a4a35, { r: 0.6 }); put(tape, x, y, 0.365, 0, Math.PI / 2); g.add(tape);
    const hub = new THREE.Group(); put(hub, x, y, 0.39); g.add(hub);
    for (let k = 0; k < 3; k++) { const sp = rbox(0.2, 0.025, 0.01, 0xd9dde3, { rad: 0.004 }); sp.rotation.z = k * 2.094; hub.add(sp); }
    hub.add(sph(0.03, 0xe0e3e8, { m: 0.6, r: 0.3, seg: 12, seg2: 8 }));
    reels.push(hub);
  }
  const vent = rbox(0.8, 0.28, 0.03, 0x9aa4b2, { rad: 0.01 }); put(vent, 0, 0.3, 0.36); g.add(vent);
  for (let i = 0; i < 6; i++) { const s = rbox(0.74, 0.012, 0.01, 0x6b7482, { rad: 0.004 }); put(s, 0, 0.2 + i * 0.04, 0.38); g.add(s); }
  g.userData.tick = (t) => { reels.forEach((r, i) => (r.rotation.z = t * (i % 2 ? -2.2 : 2.6))); leds.forEach((l, i) => (l.visible = Math.sin(t * 6 + i * 1.7) > -0.3)); };
  return g;
}
function truck() {
  const g = new THREE.Group();
  const chassis = rbox(4.2, 0.25, 1.6, 0x3b3f4a, { rad: 0.05 }); put(chassis, 0, 0.62, 0); g.add(chassis);
  const cab = rbox(1.25, 1.35, 1.6, 0xd9473e, { r: 0.35, m: 0.2, rad: 0.12 }); put(cab, 1.55, 1.38, 0); g.add(cab);
  const win = rbox(0.06, 0.55, 1.4, 0x9fd3f5, { material: mat(0x9fd3f5, { r: 0.05, m: 0.3, e: 0x334455, ei: 0.4 }), rad: 0.02 }); put(win, 2.17, 1.65, 0); g.add(win);
  const sideWin = rbox(0.7, 0.5, 0.04, 0x9fd3f5, { material: mat(0x9fd3f5, { r: 0.05, m: 0.3 }), rad: 0.02 }); put(sideWin, 1.6, 1.68, 0.8); g.add(sideWin);
  const bed = rbox(2.7, 0.12, 1.6, 0x8a6a4a, { rad: 0.02 }); put(bed, -0.5, 0.8, 0); g.add(bed);
  for (const z of [-0.78, 0.78]) { const rail = rbox(2.7, 0.35, 0.06, 0xe6e6e0, { rad: 0.02 }); put(rail, -0.5, 1.03, z); g.add(rail); }
  const wheels = [];
  for (const x of [-1.3, -0.5, 1.5]) for (const z of [-0.8, 0.8]) {
    const w = new THREE.Group(); put(w, x, 0.42, z, 0, Math.PI / 2); g.add(w);
    w.add(cyl(0.42, 0.42, 0.32, 0x202228, { r: 0.9 }));
    const hub = cyl(0.2, 0.2, 0.34, 0xc7cbd2, { m: 0.7, r: 0.3 }); w.add(hub);
    wheels.push(w);
  }
  const cargo = new THREE.Group(); put(cargo, -0.5, 0.86, 0); g.add(cargo);
  const box = cardboardBox(1.5, 1.1, 1.2); cargo.add(box);
  const lamp = sph(0.1, 0xfff3c4, { material: mat(0xfff3c4, { e: 0xfff0b0, ei: 1.5 }) }); put(lamp, 2.2, 0.95, 0.6); g.add(lamp);
  g.userData.tick = (t, bounce) => {
    wheels.forEach((w) => (w.children[1].rotation.y = -t * 8));
    g.position.y = Math.abs(Math.sin(t * 9)) * 0.05 * bounce;
    cargo.position.y = 0.86 + Math.max(0, Math.sin(t * 9 + 0.6)) * 0.22 * bounce;
    cargo.rotation.z = Math.sin(t * 7.3) * 0.08 * bounce; cargo.rotation.x = Math.sin(t * 5.1) * 0.05 * bounce;
  };
  return g;
}

// ------------------------------------------------------------------ sets

// closed sedan, front = +x; fuel door on the right (+z, capSide 1) or left (-z, capSide -1)
function sedan(color, capSide = 1) {
  const g = new THREE.Group();
  add(g, put(rbox(3.0, 0.55, 1.45, color, { r: 0.35, m: 0.25, rad: 0.12 }), 0, 0.62, 0));
  add(g, put(rbox(1.5, 0.55, 1.3, color, { r: 0.35, m: 0.25, rad: 0.12 }), -0.2, 1.15, 0));
  add(g, put(rbox(1.36, 0.4, 1.32, 0, { material: mat(0x2a3440, { r: 0.1, m: 0.3 }), rad: 0.08 }), -0.2, 1.17, 0));
  for (const x of [-1.0, 1.0]) for (const z of [-0.72, 0.72]) { const w = cyl(0.34, 0.34, 0.24, 0x202228, { r: 0.9 }); put(w, x, 0.34, z, 0, Math.PI / 2); g.add(w); add(g, put(cyl(0.17, 0.17, 0.26, 0xd9dde3, { m: 0.8, r: 0.2 }), x, 0.34, z, 0, Math.PI / 2)); }
  for (const z of [-0.5, 0.5]) { add(g, put(sph(0.1, 0xfff3c4, { material: mat(0xfff3c4, { e: 0xfff0b0, ei: 0.8 }) }), 1.5, 0.72, z)); add(g, put(sph(0.08, 0xd03030, { material: mat(0xd03030, { e: 0xd03030, ei: 0.6 }) }), -1.5, 0.75, z)); }
  const capZ = capSide * 0.735;
  const door = new THREE.Group(); put(door, -1.05, 0.82, capZ); g.add(door);
  const cap = rbox(0.24, 0.2, 0.03, 0, { material: mat(new THREE.Color(color).multiplyScalar(0.8).getHex(), { r: 0.35, m: 0.25 }), rad: 0.02 }); put(cap, 0.12, 0, capSide * 0.012); door.add(cap);
  add(g, put(rbox(0.26, 0.22, 0.02, 0x15161a), -0.93, 0.82, capZ));
  g.userData.open = (k) => { door.rotation.y = -capSide * k * 1.6; };
  return g;
}

function slinkyMesh(scene, color = 0xc8ccd2, N = 70, R = 0.07) {
  // Slinky as N rings along a cubic bezier pts = [a, c1, c2, b] (each [x,y,z]); rings face along the curve tangent.
  const im = new THREE.InstancedMesh(new THREE.TorusGeometry(R, R * 0.09, 6, 28), mat(color, { m: 0.9, r: 0.25 }), N);
  im.castShadow = true; im.frustumCulled = false; scene.add(im);
  const d = new THREE.Object3D(), P = new THREE.Vector3(), T = new THREE.Vector3(), Z = new THREE.Vector3(0, 0, 1);
  const V = (p) => new THREE.Vector3(p[0], p[1], p[2]);
  return {
    set(pts) {
      im.visible = !!pts; if (!pts) return;
      const [a, c1, c2, b] = pts.map(V);
      for (let i = 0; i < N; i++) {
        const u = i / (N - 1), v = 1 - u;
        P.set(0, 0, 0).addScaledVector(a, v * v * v).addScaledVector(c1, 3 * v * v * u).addScaledVector(c2, 3 * v * u * u).addScaledVector(b, u * u * u);
        T.set(0, 0, 0).addScaledVector(c1.clone().sub(a), 3 * v * v).addScaledVector(c2.clone().sub(c1), 6 * v * u).addScaledVector(b.clone().sub(c2), 3 * u * u);
        if (T.lengthSq() < 1e-8) T.set(0, 1, 0);
        d.position.copy(P); d.quaternion.setFromUnitVectors(Z, T.normalize()); d.updateMatrix(); im.setMatrixAt(i, d.matrix);
      }
      im.instanceMatrix.needsUpdate = true;
    },
  };
}

const SETS = {
  garage(scene) {
    scene.background = new THREE.Color(0xb9c4d0);
    lights(scene, { sun: [-6, 6, 2], target: [0, 0, -2], sunI: 2.6, hemi: 0.8, env: 0.5 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.concrete("#a3a7ae", [5, 5]), r: 0.85 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const oil = mesh(new THREE.CircleGeometry(0.5, 32), mat(0x55585e, { t: true, o: 0.25, r: 0.3 }), false); put(oil, -1.6, 0.003, 0.6, 0, -Math.PI / 2); oil.scale.set(1.6, 1, 1); scene.add(oil);
    const wm = mat(0xffffff, { map: TEX.blocks("#b4bfcc", [3, 2]), r: 0.9 });
    // back wall with an opening (garage door) on the left
    add(scene, put(mesh(new THREE.BoxGeometry(5.2, 4.6, 0.2), wm), 2.4, 2.3, -3.6));
    add(scene, put(mesh(new THREE.BoxGeometry(3.4, 4.6, 0.2), wm), -6.3, 2.3, -3.6));
    add(scene, put(mesh(new THREE.BoxGeometry(3.2, 1.9, 0.2), wm), -3.0, 3.65, -3.6));
    const door = rbox(3.3, 0.45, 0.3, 0xe7e7ea, { rad: 0.05 }); put(door, -3.0, 2.55, -3.45); scene.add(door);
    for (let i = 0; i < 3; i++) add(scene, put(rbox(3.3, 0.03, 0.32, 0xc5c7cc, { rad: 0.01 }), -3.0, 2.38 + i * 0.12, -3.44));
    // outside
    const grass = plane(40, 30, mat(0x8cc26c, { r: 1 })); put(grass, 0, -0.01, -18, 0, -Math.PI / 2); scene.add(grass);
    const drive = plane(3.0, 12, mat(0xffffff, { map: TEX.concrete("#d6d6d4", [1, 4]) })); put(drive, -3, 0.0, -9.5, 0, -Math.PI / 2); scene.add(drive);
    for (let i = 0; i < 6; i++) add(scene, put(sph(0.9 + (i % 2) * 0.4, 0x6aa957, { r: 0.9 }), -10 + i * 2.6, 0.5, -14 - (i % 3)));
    const house = rbox(5, 3, 3, 0xf1e3c6, { rad: 0.05 }); put(house, 2.5, 1.5, -16); scene.add(house);
    const roof = mesh(new THREE.ConeGeometry(3.9, 1.6, 4), mat(0x8e4a3c)); put(roof, 2.5, 3.8, -16, Math.PI / 4); scene.add(roof);
    backdrop(scene, TEX.sky(), -26, 100, 50, 12);
    // workbench + pegboard
    const top = rbox(2.8, 0.1, 0.85, 0xffffff, { material: mat(0xffffff, { map: TEX.planks("#a87448", [1, 1]) }), rad: 0.02 }); put(top, 1.9, 0.95, -3.05); scene.add(top);
    for (const x of [0.6, 3.2]) for (const z of [-3.4, -2.7]) add(scene, put(rbox(0.08, 0.92, 0.08, 0x7a5133), x, 0.46, z));
    const peg = rbox(2.4, 1.2, 0.04, 0xd9c09a, { rad: 0.01 }); put(peg, 1.9, 1.9, -3.48); scene.add(peg);
    const tools = [[1.1, 1.95, 0.05, 0.55, 0xd23f3f], [1.4, 2.0, 0.07, 0.45, 0x3a73c9], [1.75, 1.9, 0.05, 0.6, 0x9aa0aa], [2.1, 2.05, 0.3, 0.06, 0x9aa0aa], [2.5, 1.95, 0.06, 0.5, 0xf0b532], [2.8, 1.9, 0.05, 0.55, 0x3b9a57]];
    for (const [x, y, w, h, c] of tools) add(scene, put(rbox(w, h, 0.04, c, { r: 0.4, m: 0.3, rad: 0.015 }), x, y, -3.44));
    const vise = rbox(0.3, 0.2, 0.25, 0x4a6fa5, { m: 0.4, r: 0.4 }); put(vise, 3.0, 1.1, -3.0); scene.add(vise);
    // shelf + cans
    const shelf = rbox(2.4, 0.06, 0.4, 0x8d6240); put(shelf, -0.6, 2.35, -3.3); scene.add(shelf);
    [0xd9473e, 0x3a73c9, 0xf0c03a, 0x4aa863, 0xe38a3a].forEach((c, i) => add(scene, put(paintCan(c), -1.5 + i * 0.45, 2.38, -3.3)));
    // lamp
    const cord = cyl(0.01, 0.01, 1.6, 0x222222); put(cord, 0.4, 4.0, -1.2); scene.add(cord);
    const shade = mesh(new THREE.ConeGeometry(0.32, 0.3, 32, 1, true), mat(0x3f7d5c, { side: THREE.DoubleSide, r: 0.5 })); put(shade, 0.4, 3.1, -1.2); scene.add(shade);
    const bulb = sph(0.08, 0xffffff, { material: mat(0xfff7d6, { e: 0xfff1c0, ei: 3 }) }); put(bulb, 0.4, 2.98, -1.2); scene.add(bulb);
    const pl = new THREE.PointLight(0xffe2b0, 6, 9, 1.6); pl.position.set(0.4, 2.85, -1.2); scene.add(pl);
    // calendar
    const cal = plane(0.55, 0.69, mat(0xffffff, { map: TEX.calendar("1957"), r: 0.8 })); put(cal, -0.1, 1.55, -3.49); cal.name = "calendar"; scene.add(cal);
    // boxes
    add(scene, put(cardboardBox(0.7, 0.55, 0.6), -1.2, 0, -3.0, 0.2));
    add(scene, put(cardboardBox(0.55, 0.45, 0.5), -1.25, 0.55, -3.0, -0.1));
    // rolls (shown by state.rolls)
    const rolls = []; const rr = rng(4);
    for (let i = 0; i < 18; i++) {
      const r = bubbleRoll(0.22 + rr() * 0.04, 0.95 + rr() * 0.25);
      put(r, -2.8 + (i % 6) * 0.95 + rr() * 0.1, 0, -2.6 + Math.floor(i / 6) * 0.75, rr() * 6); r.visible = false; scene.add(r); rolls.push(r);
    }
    const bench = new THREE.Group(); scene.add(bench);
    add(bench, put(cardboardBox(0.75, 0.5, 0.6), -0.45, 0, 0, 0.05)); add(bench, put(cardboardBox(0.75, 0.5, 0.6), 0.45, 0, 0.02, -0.04));
    const BT = []; for (let i = 0; i < 24; i++) { const g = new THREE.Group(); put(g, 0.85 + (i % 8) * 0.27, 1.0, -2.78 - Math.floor(i / 8) * 0.2); g.add(put(cyl(0.07, 0.07, 0.13, 0xfdfdfb, { r: 0.15 }), 0, 0.065, 0)); g.add(put(cyl(0.03, 0.038, 0.12, 0x17181c, { r: 0.3 }), 0, 0.19, 0)); g.add(put(cyl(0.0715, 0.0715, 0.05, 0x2f6fb0), 0, 0.06, 0)); g.visible = false; scene.add(g); BT.push(g); }
    return { update(s) { BT.forEach((g, i) => (g.visible = i < (s.bottles ?? 0))); vise.visible = !s.bottles; rolls.forEach((r, i) => (r.visible = i < (s.rolls ?? 0))); cal.visible = s.calendar ?? true;
      bench.visible = !!s.bench; if (s.bench) bench.position.set(...s.bench); } };
  },

  livingroom(scene) {
    scene.background = new THREE.Color(0xf3e6ee);
    lights(scene, { sun: [-4, 5, 4], target: [0, 0, -2], sunI: 2.0, hemi: 1.0, env: 0.6 });
    const fl = plane(14, 12, mat(0xffffff, { map: TEX.planks("#a86c40", [4, 4]) })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const wp = mat(0xffffff, { map: TEX.bubbles("#f0a9c8", "rgba(255,255,255,1)", [9, 5]), r: 0.55 });
    add(scene, put(mesh(new THREE.BoxGeometry(14, 4.4, 0.2), wp), 0, 2.2, -3.2));
    add(scene, put(mesh(new THREE.BoxGeometry(0.2, 4.4, 10), wp), -4.2, 2.2, 1.6));
    add(scene, put(rbox(14, 0.14, 0.05, 0xf8f4ef, { rad: 0.01 }), 0, 0.07, -3.08));
    // sofa
    const sc = 0x5e9c8f;
    add(scene, put(rbox(2.8, 0.5, 0.95, sc, { rad: 0.12, r: 0.9 }), 0, 0.42, -2.45));
    add(scene, put(rbox(2.8, 0.7, 0.3, sc, { rad: 0.12, r: 0.9 }), 0, 0.95, -2.85));
    for (const x of [-1.5, 1.5]) add(scene, put(rbox(0.3, 0.75, 0.95, sc, { rad: 0.12, r: 0.9 }), x, 0.55, -2.45));
    for (const x of [-0.7, 0.7]) add(scene, put(rbox(1.25, 0.18, 0.75, 0x6fb0a2, { rad: 0.08, r: 0.9 }), x, 0.73, -2.38));
    add(scene, put(rbox(0.45, 0.45, 0.15, 0xf2b84b, { rad: 0.1 }), -0.95, 0.98, -2.62, 0.2, 0, 0.2));
    // picture
    const art = canvasTex(256, 192, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#8ec5f0"); gr.addColorStop(1, "#e7f3fb"); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = "#6aa65a"; g.beginPath(); g.moveTo(0, h); g.lineTo(80, 90); g.lineTo(140, 140); g.lineTo(200, 70); g.lineTo(w, h); g.fill(); g.fillStyle = "#ffd65a"; g.beginPath(); g.arc(200, 45, 20, 0, 7); g.fill(); });
    add(scene, put(rbox(1.25, 0.95, 0.06, 0x8a5c3a, { rad: 0.02 }), 0, 2.25, -3.08));
    add(scene, put(plane(1.1, 0.8, mat(0xffffff, { map: art })), 0, 2.25, -3.045));
    // lamp + plant + rug + table
    add(scene, put(cyl(0.03, 0.03, 1.5, 0x333333, { m: 0.6 }), 2.4, 0.75, -2.6));
    add(scene, put(mesh(new THREE.CylinderGeometry(0.22, 0.32, 0.35, 32, 1, true), mat(0xfff1d0, { side: THREE.DoubleSide, e: 0xffe4a8, ei: 0.6 })), 2.4, 1.6, -2.6));
    const pl = new THREE.PointLight(0xffdca0, 4, 6, 1.6); pl.position.set(2.4, 1.6, -2.4); scene.add(pl);
    add(scene, put(plant(1.6), -2.6, 0, -2.6));
    add(scene, put(mesh(new THREE.CylinderGeometry(1.6, 1.6, 0.02, 48), mat(0xc99a6a, { r: 1 }), false), 0, 0.01, -1.0));
    add(scene, put(rbox(1.2, 0.08, 0.6, 0x8a5c3a), 0, 0.42, -1.2));
    for (const x of [-0.5, 0.5]) for (const z of [-1.4, -1.0]) add(scene, put(rbox(0.05, 0.4, 0.05, 0x6d462c), x, 0.2, z));
    return { update() {} };
  },

  doorstep(scene) {
    scene.background = new THREE.Color(0x9fcaf0);
    lights(scene, { sun: [5, 8, 6], target: [0, 0, -2], sunI: 2.8, hemi: 0.9, env: 0.5 });
    backdrop(scene, TEX.sky(), -30, 120, 60, 12);
    const grass = plane(40, 30, mat(0x86bf64, { r: 1 })); put(grass, 0, 0, -2, 0, -Math.PI / 2); scene.add(grass);
    const path = plane(1.6, 8, mat(0xffffff, { map: TEX.concrete("#bdb7ad", [1, 4]) })); put(path, 0.9, 0.005, 2.0, 0, -Math.PI / 2); scene.add(path);
    const sid = mat(0xffffff, { map: TEX.siding("#f0e1c4", [6, 8]), r: 0.85 });
    add(scene, put(mesh(new THREE.BoxGeometry(5.0, 5, 0.3), sid), -2.1, 2.5, -2.2));
    add(scene, put(mesh(new THREE.BoxGeometry(5.0, 5, 0.3), sid), 3.9, 2.5, -2.2));
    add(scene, put(mesh(new THREE.BoxGeometry(1.4, 2.6, 0.3), sid), 0.9, 3.7, -2.2));
    const inside = rbox(1.3, 2.3, 0.1, 0x2a221f); put(inside, 0.9, 1.2, -2.45); scene.add(inside);
    for (const x of [0.18, 1.62]) add(scene, put(rbox(0.12, 2.5, 0.36, 0xfbfbf8, { rad: 0.02 }), x, 1.25, -2.05));
    add(scene, put(rbox(1.56, 0.14, 0.36, 0xfbfbf8, { rad: 0.02 }), 0.9, 2.45, -2.05));
    const hinge = new THREE.Group(); put(hinge, 0.27, 0, -2.12); scene.add(hinge);
    const dm = mat(0x3f78a8, { r: 0.45 });
    const dr = rbox(1.25, 2.3, 0.08, 0, { material: dm, rad: 0.02 }); put(dr, 0.625, 1.18, 0); hinge.add(dr);
    for (const y of [0.65, 1.7]) add(hinge, put(rbox(0.9, 0.75, 0.03, 0, { material: mat(0x356a96, { r: 0.45 }), rad: 0.02 }), 0.625, y, 0.05));
    add(hinge, put(sph(0.045, 0xf1c34a, { m: 0.8, r: 0.25 }), 1.1, 1.15, 0.09));
    for (const [x, y] of [[-1.7, 2.0], [3.6, 2.0]]) {
      add(scene, put(rbox(1.5, 1.4, 0.14, 0xfbfbf8, { rad: 0.03 }), x, y, -2.02));
      add(scene, put(rbox(1.3, 1.2, 0.05, 0, { material: mat(0x9fcfee, { r: 0.05, m: 0.2, e: 0x203040, ei: 0.3 }) }), x, y, -1.96));
      add(scene, put(rbox(0.05, 1.2, 0.07, 0xfbfbf8), x, y, -1.94)); add(scene, put(rbox(1.3, 0.05, 0.07, 0xfbfbf8), x, y, -1.94));
    }
    add(scene, put(rbox(2.4, 0.18, 1.0, 0xc8c2b8, { rad: 0.03 }), 0.9, 0.09, -1.6));
    add(scene, put(rbox(2.0, 0.12, 0.6, 0xd6d0c6, { rad: 0.03 }), 0.9, 0.06, -0.85));
    for (const [x, z, r] of [[-2.0, -1.5, 0.55], [-1.3, -1.4, 0.45], [2.7, -1.5, 0.55], [3.5, -1.45, 0.5], [-3.3, -1.5, 0.5]]) add(scene, put(sph(r, 0x5d9e4e, { r: 0.9 }), x, r * 0.75, z));
    const roof = rbox(12, 0.25, 1.4, 0x7d3f35, { rad: 0.05 }); put(roof, 0.9, 5.05, -1.8, 0, 0.25); scene.add(roof);
    return { update(s) { hinge.rotation.y = -(s.door ?? 0) * 1.35; } };
  },

  seal(scene) {
    scene.background = new THREE.Color(0x40454f);
    lights(scene, { sun: [-2, 5, 3], target: [0, 0, 0], sunI: 2.6, hemi: 0.7, box: 3, env: 0.8 });
    const top = rbox(4.4, 0.12, 2.4, 0xffffff, { material: mat(0xffffff, { map: TEX.planks("#7e4f2e", [2, 1]) }), rad: 0.02 }); put(top, 0, -0.06, 0); scene.add(top);
    const back = plane(20, 10, mat(0xffffff, { map: TEX.blocks("#9aa2ae", [6, 4]), r: 1 })); put(back, 0, 2, -3.5); scene.add(back);
    const fl = plane(20, 20, mat(0x6a6e76)); put(fl, 0, -1.0, 0, 0, -Math.PI / 2); scene.add(fl);
    const sheetM = mat(0x9fd2ff, { t: true, o: 0.62, r: 0.08, dw: false, side: THREE.DoubleSide, e: 0x4f86b8, ei: 0.25 });
    const bottom = rbox(2.6, 0.01, 1.2, 0, { material: sheetM, rad: 0.004, cast: false }); put(bottom, 0, 0.006, 0); scene.add(bottom);
    const upper = rbox(2.6, 0.01, 1.2, 0, { material: mat(0xbfe2ff, { t: true, o: 0.55, r: 0.06, dw: false, side: THREE.DoubleSide, e: 0x4f86b8, ei: 0.2 }), rad: 0.004 }); scene.add(upper);
    for (const z of [-0.6, 0.6]) add(scene, put(rbox(2.62, 0.012, 0.03, 0xffffff, { material: mat(0xeaf4ff, { r: 0.2 }) }), 0, 0.012, z));
    const geo = new THREE.SphereGeometry(0.055, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2);
    const bm = new THREE.MeshPhysicalMaterial({ color: 0xb7dcff, roughness: 0.04, metalness: 0, transparent: true, opacity: 0.82, clearcoat: 1, clearcoatRoughness: 0.04, depthWrite: false, emissive: 0x3d6f9e, emissiveIntensity: 0.25 });
    const cols = 20, rows = 9; const inst = new THREE.InstancedMesh(geo, bm, cols * rows); inst.castShadow = true; scene.add(inst);
    const P = [];
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) P.push([-1.2 + i * 0.125 + (j % 2) * 0.0625, -0.5 + j * 0.125]);
    const roller = new THREE.Group(); scene.add(roller);
    add(roller, put(cyl(0.11, 0.11, 1.45, 0x8f98a6, { m: 0.7, r: 0.25 }), 0, 0.11, 0, 0, Math.PI / 2));
    add(roller, put(rbox(0.06, 0.6, 0.06, 0x2f343d), 0, 0.45, -0.75, 0, 0.6));
    add(roller, put(rbox(0.06, 0.6, 0.06, 0x2f343d), 0, 0.45, 0.75, 0, -0.6));
    add(roller, put(rbox(0.08, 0.08, 1.0, 0xd9473e, { rad: 0.03 }), 0, 0.72, 0));
    const dummy = new THREE.Object3D();
    return {
      update(s) {
        const down = s.down ?? 0, sw = s.sweep ?? 0;
        put(upper, 0, 0.02 + (1 - down) * 0.75, (1 - down) * -0.2, 0, (1 - down) * 0.25);
        upper.visible = down < 0.999 || sw <= 0;
        const rx = -1.35 + sw * 2.7;
        P.forEach(([x, z], k) => {
          const on = x < rx - 0.05 ? 1 : 0.0001;
          dummy.position.set(x, 0.006, z); dummy.scale.setScalar(on); dummy.updateMatrix(); inst.setMatrixAt(k, dummy.matrix);
        });
        inst.instanceMatrix.needsUpdate = true;
        roller.visible = sw > 0 && sw < 1; roller.position.set(rx, 0, 0);
      },
    };
  },

  greenhouse(scene) {
    scene.background = new THREE.Color(0xa9d1f2);
    lights(scene, { sun: [3, 8, 2], target: [0, 0, -2], sunI: 3.0, hemi: 1.0, env: 0.6 });
    backdrop(scene, TEX.sky("#6fb0ec", "#e8f4fc"), -30, 120, 60, 12);
    const grass = plane(40, 30, mat(0x86bf64, { r: 1 })); put(grass, 0, -0.01, -10, 0, -Math.PI / 2); scene.add(grass);
    const fl = plane(9, 9, mat(0xffffff, { map: TEX.concrete("#9b8468", [3, 3]), r: 1 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    for (let i = 0; i < 7; i++) add(scene, put(sph(1.4, 0x74b25c, { r: 1 }), -12 + i * 4, 0.2, -16));
    const frameM = mat(0xf7f7f5, { r: 0.4 });
    const glassM = mat(0xcfe7ff, { t: true, o: 0.22, r: 0.05, dw: false, side: THREE.DoubleSide });
    const bubM = mat(0xffffff, { map: TEX.bubbles("#cfe3fb", "rgba(255,255,255,0.95)", [2, 3], true), t: true, o: 0.95, r: 0.15, dw: false, side: THREE.DoubleSide });
    const sheets = [];
    const pane = (x, y, z, w, h, ry) => {
      add(scene, put(plane(w, h, glassM), x, y, z, ry));
      const sh = plane(w * 0.96, h * 0.96, bubM); put(sh, x + Math.sin(ry) * 0.02, y, z + Math.cos(ry) * 0.02, ry); scene.add(sh); sheets.push(sh);
    };
    for (let i = -3; i <= 3; i++) for (let j = 0; j < 2; j++) pane(i * 1.1, 0.6 + j * 1.25 + 0.6, -3.0, 1.1, 1.25, 0);
    for (let i = -3; i <= 4; i++) add(scene, put(rbox(0.07, 2.9, 0.07, 0, { material: frameM }), i * 1.1 - 0.55, 1.45, -3.0));
    for (let j = 0; j < 3; j++) add(scene, put(rbox(7.8, 0.07, 0.07, 0, { material: frameM }), 0, 0.6 + j * 1.25, -3.0));
    for (const side of [-1, 1]) for (let k = 0; k < 3; k++) {
      pane(side * 3.85, 1.8, -2.3 + k * 1.2, 1.2, 2.4, side * -Math.PI / 2);
      add(scene, put(rbox(0.07, 2.9, 0.07, 0, { material: frameM }), side * 3.85, 1.45, -1.7 + k * 1.2));
    }
    const roof = plane(8, 3.5, glassM); put(roof, 0, 3.4, -1.6, 0, -Math.PI / 2 + 0.25); scene.add(roof);
    const bench = rbox(5.2, 0.1, 0.9, 0xffffff, { material: mat(0xffffff, { map: TEX.planks("#9c6c44", [2, 1]) }) }); put(bench, 0, 0.8, -2.2); scene.add(bench);
    for (const x of [-2.4, 2.4]) for (const z of [-2.55, -1.85]) add(scene, put(rbox(0.07, 0.8, 0.07, 0x6d4a30), x, 0.4, z));
    const plants = [];
    for (let i = 0; i < 6; i++) { const p = plant(1.3); put(p, -2.1 + i * 0.84, 0.85, -2.2, i); scene.add(p); plants.push(p); }
    return { update(s) { plants.forEach((p) => p.userData.droop(s.droop ?? 0)); sheets.forEach((x) => (x.visible = s.bubbles ?? true)); } };
  },

  computer_room(scene) {
    scene.background = new THREE.Color(0xdfe6ee);
    lights(scene, { sun: [-3, 7, 4], target: [0, 0, -2], sunI: 2.2, hemi: 1.0, env: 0.7 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.tiles("#e2e6eb", "#b9c1cc", [7, 6]), r: 0.35 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const wm = mat(0xcdd6e0, { r: 0.9 });
    add(scene, put(mesh(new THREE.BoxGeometry(16, 0.9, 0.2), wm), 0, 0.45, -3.8));
    add(scene, put(mesh(new THREE.BoxGeometry(16, 0.6, 0.2), wm), 0, 4.0, -3.8));
    add(scene, put(mesh(new THREE.BoxGeometry(0.2, 4.4, 12), wm), -5.0, 2.2, 1.0));
    backdrop(scene, TEX.city(false), -10, 30, 15, 3.5);
    for (let i = -6; i <= 6; i++) add(scene, put(rbox(0.12, 2.8, 0.22, 0x2f3542, { m: 0.4, r: 0.4 }), i * 1.3, 2.3, -3.75));
    add(scene, put(rbox(16, 0.12, 0.25, 0x2f3542, { m: 0.4 }), 0, 0.92, -3.75));
    const cabs = [];
    for (let i = 0; i < 3; i++) { const m = mainframe(); put(m, -2.2 + i * 1.25, 0, -2.6); scene.add(m); cabs.push(m); }
    const hero = mainframe(); put(hero, 0, 0, -1.2); scene.add(hero);
    const wrapM = mat(0xffffff, { map: TEX.bubbles("#cfe3fb", "rgba(255,255,255,0.95)", [2, 4], true), t: true, o: 0.95, r: 0.12, dw: false });
    const wrap = rbox(1.05, 2.05, 0.8, 0, { material: wrapM, rad: 0.06, cast: false }); scene.add(wrap);
    const crate = new THREE.Group(); scene.add(crate);
    const cm = mat(0xffffff, { map: TEX.cardboard(), r: 0.9 });
    const sides = [];
    for (const [x, z, ry] of [[0, 0.5, 0], [0, -0.5, 0], [0.62, 0, Math.PI / 2], [-0.62, 0, Math.PI / 2]]) {
      const p = rbox(ry ? 1.0 : 1.24, 0.9, 0.03, 0, { material: cm, rad: 0.01 }); put(p, x, 0.45, z, ry); crate.add(p); sides.push(p);
    }
    put(crate, 0, 0, -1.2);
    const desk = rbox(1.6, 0.08, 0.8, 0x8a5c3a); put(desk, 3.0, 0.78, -2.6); scene.add(desk);
    add(scene, put(rbox(0.6, 0.45, 0.4, 0xe9e4d8, { rad: 0.05 }), 3.0, 1.05, -2.7));
    for (const x of [2.3, 3.7]) add(scene, put(rbox(0.06, 0.78, 0.6, 0x6d462c), x, 0.39, -2.6));
    return {
      update(s) {
        const t = s.t ?? 0;
        cabs.forEach((c, i) => { c.visible = i < (s.cabs ?? 3); c.userData.tick(t + i); });
        hero.visible = s.hero ?? false; hero.userData.tick(t);
        const w = s.wrap ?? 0; wrap.visible = hero.visible && w > 0.01; wrap.scale.set(1, Math.max(0.01, w), 1); wrap.position.set(0, 1.025 * w, -1.2);
        crate.visible = (s.crate ?? 0) > 0; crate.position.y = -(s.crate ?? 0) * 0.0;
        if (crate.visible) { const k = s.crate; sides[0].rotation.x = k * 1.4; sides[0].position.set(0, 0.45 - k * 0.42, 0.5 + k * 0.45); }
      },
    };
  },

  road(scene) {
    scene.background = new THREE.Color(0x9fcaf0);
    lights(scene, { sun: [4, 9, 6], target: [0, 0, 0], sunI: 3.0, hemi: 1.0, box: 12, env: 0.5 });
    backdrop(scene, TEX.sky(), -60, 240, 90, 20);
    const grass = plane(200, 120, mat(0x86bf64, { r: 1 })); put(grass, 0, -0.01, -20, 0, -Math.PI / 2); scene.add(grass);
    const road = plane(200, 4.2, mat(0xffffff, { map: TEX.concrete("#5c5f66", [60, 2]), r: 0.9 })); put(road, 0, 0, 0, 0, -Math.PI / 2); scene.add(road);
    for (let i = -60; i < 60; i++) add(scene, put(plane(1.2, 0.14, mat(0xf4f1e6)), i * 2.4, 0.004, 0, 0, -Math.PI / 2));
    for (let i = -20; i < 20; i++) add(scene, put(mesh(new THREE.CircleGeometry(0.35, 24), mat(0x3b3d42, { r: 1 }), false), i * 5.3 + 1.7, 0.006, 0.9 - (i % 2) * 1.6, 0, -Math.PI / 2));
    const r = rng(7);
    for (let i = 0; i < 26; i++) {
      const x = -40 + i * 3.4 + r() * 1.5, z = -6 - r() * 10;
      add(scene, put(cyl(0.12, 0.16, 1.4, 0x7a5236), x, 0.7, z));
      add(scene, put(sph(0.9 + r() * 0.5, 0x5d9e4e, { r: 0.9 }), x, 1.9, z));
    }
    for (let i = 0; i < 10; i++) add(scene, put(sph(6 + r() * 4, 0x7cb866, { r: 1 }), -50 + i * 12, -3, -30 - r() * 6));
    for (let i = 0; i < 6; i++) { const c = new THREE.Group(); for (const [dx, rr] of [[0, 1.2], [1.3, 1.6], [2.8, 1.1]]) c.add(put(sph(rr, 0xffffff, { material: basic(0xffffff), cast: false }), dx, 0, 0)); put(c, -40 + i * 16, 16 + (i % 3) * 3, -50); c.scale.set(1.4, 0.8, 0.6); scene.add(c); }
    const tr = truck(); put(tr, 0, 0, -0.6); scene.add(tr);
    return { update(s) { tr.position.x = s.x ?? 0; tr.userData.tick(s.t ?? 0, s.bounce ?? 1); } };
  },

  factory(scene) {
    scene.background = new THREE.Color(0xd5dce5);
    lights(scene, { sun: [-5, 9, 2], target: [0, 0, -3], sunI: 2.6, hemi: 1.0, box: 10, env: 0.6 });
    const fl = plane(30, 20, mat(0xffffff, { map: TEX.concrete("#a8adb5", [8, 6]), r: 0.6 })); put(fl, 0, 0, -2, 0, -Math.PI / 2); scene.add(fl);
    for (const x of [-4.5, 4.5]) add(scene, put(plane(0.12, 14, mat(0xf2c230)), x, 0.004, -2, 0, -Math.PI / 2));
    const wm = mat(0xdfe4ea, { r: 0.9 });
    add(scene, put(mesh(new THREE.BoxGeometry(30, 7, 0.3), wm), 0, 3.5, -8));
    for (let i = -3; i <= 3; i++) {
      add(scene, put(rbox(1.8, 3.2, 0.1, 0, { material: mat(0xbfe0fb, { e: 0xbfe0fb, ei: 0.55 }) }), i * 2.6, 3.8, -7.82));
      for (const y of [3.0, 4.6]) add(scene, put(rbox(1.8, 0.06, 0.14, 0x55606e), i * 2.6, y, -7.78));
    }
    for (let i = -3; i <= 3; i++) add(scene, put(rbox(0.25, 7, 0.25, 0x7a8696, { m: 0.5, r: 0.4 }), i * 2.6 + 1.3, 3.5, -7.7));
    const sign = new THREE.Group(); put(sign, 0, 5.9, -7.6); scene.add(sign);
    add(sign, rbox(5.2, 1.2, 0.15, 0xd9473e, { rad: 0.08 }));
    const signFace = add(sign, put(plane(4.9, 1.0, mat(0xffffff, { map: TEX.label("SEALED AIR", "#d9473e", "#ffffff"), r: 0.6 })), 0, 0, 0.08)); let signTxt = "SEALED AIR";
    const rolls = []; const r = rng(12);
    for (let i = 0; i < 30; i++) {
      const rl = bubbleRoll(0.32, 1.5); const row = Math.floor(i / 10), col = i % 10;
      put(rl, -5.2 + col * 1.15 + (row % 2) * 0.5, 0, -6.6 + row * 1.0, r() * 6); rl.visible = false; scene.add(rl); rolls.push(rl);
    }
    const belt = rbox(8, 0.12, 1.0, 0x30343c, { rad: 0.03 }); put(belt, 0, 0.85, -2.2); scene.add(belt);
    for (let i = -3; i <= 3; i++) add(scene, put(rbox(0.1, 0.8, 0.9, 0x7a8696), i * 1.3, 0.4, -2.2));
    const boxes = [];
    for (let i = 0; i < 7; i++) { const b = cardboardBox(0.6, 0.45, 0.5); scene.add(b); boxes.push(b); }
    return {
      update(s) {
        rolls.forEach((x, i) => (x.visible = i < (s.rolls ?? 30)));
        const k = s.sign ?? 1; sign.scale.set(Math.max(0.001, k), Math.max(0.001, k), 1);
        if (s.label && s.label !== signTxt) { signTxt = s.label; signFace.material.map = TEX.label(s.label, "#d9473e", "#ffffff"); signFace.material.needsUpdate = true; }
        boxes.forEach((b, i) => { const x = ((i * 1.2 + (s.t ?? 0) * 0.8) % 8.4) - 4.2; put(b, x, 0.91, -2.2); });
      },
    };
  },

  office(scene) {
    scene.background = new THREE.Color(0xdfe7ef);
    lights(scene, { sun: [-3, 6, 5], target: [0, 0, -2], sunI: 2.1, hemi: 1.0, env: 0.7 });
    const carpet = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#7f93a8"; g.fillRect(0, 0, w, h); noise(g, w, h, 5000, 0.08, 3); noise(g, w, h, 2000, 0.06, 6, false); }, [6, 6]);
    const fl = plane(16, 14, mat(0xffffff, { map: carpet, r: 0.95 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const wm = mat(0xeef0ec, { r: 0.9 });
    add(scene, put(mesh(new THREE.BoxGeometry(16, 1.0, 0.2), wm), 0, 0.5, -3.4));
    add(scene, put(mesh(new THREE.BoxGeometry(16, 0.9, 0.2), wm), 0, 3.95, -3.4));
    for (let i = -6; i <= 6; i++) add(scene, put(rbox(0.1, 2.6, 0.22, 0x39414f, { m: 0.4, r: 0.4 }), i * 1.25, 2.3, -3.35));
    add(scene, put(mesh(new THREE.BoxGeometry(0.2, 4.4, 12), wm), -4.6, 2.2, 1.0));
    backdrop(scene, TEX.city(false), -12, 34, 16, 3.5);
    const deskM = mat(0xf1ede6, { r: 0.5 });
    const desks = [];
    for (const x of [-2.4, 0, 2.4]) {
      const top = rbox(1.9, 0.06, 0.8, 0, { material: deskM, rad: 0.02 }); put(top, x, 0.76, -2.75); scene.add(top);
      for (const dx of [-0.88, 0.88]) add(scene, put(rbox(0.05, 0.74, 0.7, 0x5c6573, { m: 0.5 }), x + dx, 0.37, -2.75));
      const mon = rbox(0.75, 0.46, 0.04, 0x1f232b, { rad: 0.02 }); put(mon, x - 0.25, 1.18, -2.95); scene.add(mon);
      const scr = plane(0.69, 0.4, mat(0x9fd0ff, { e: 0x4d86c8, ei: 0.7, r: 0.2 })); put(scr, x - 0.25, 1.18, -2.925); scene.add(scr);
      add(scene, put(cyl(0.02, 0.02, 0.22, 0x1f232b), x - 0.25, 0.9, -2.97));
      add(scene, put(rbox(0.32, 0.02, 0.24, 0xffffff), x + 0.35, 0.8, -2.65, 0.2));
      desks.push(top);
    }
    // pen cup on the middle desk
    const cup = cyl(0.09, 0.08, 0.2, 0xd9473e, { r: 0.5 }); put(cup, 0.55, 0.89, -2.55); scene.add(cup);
    [0x2a62c9, 0x222222, 0xd9473e, 0x2a62c9, 0x3b9a57].forEach((c, i) => {
      const p = cyl(0.012, 0.012, 0.32, c, { r: 0.4 }); put(p, 0.55 + Math.cos(i * 1.3) * 0.04, 1.02, -2.55 + Math.sin(i * 1.3) * 0.04, 0, Math.cos(i) * 0.25, Math.sin(i * 2) * 0.25); scene.add(p);
    });
    add(scene, put(plant(1.4), -3.7, 0, -2.6)); add(scene, put(plant(1.1), 3.7, 0, -2.6));
    // Dave's chair
    const chair = new THREE.Group(); scene.add(chair);
    add(chair, put(rbox(0.6, 0.1, 0.55, 0x2d3440, { rad: 0.04 }), 0, 0.5, 0));
    add(chair, put(rbox(0.56, 0.62, 0.08, 0x2d3440, { rad: 0.05 }), 0, 0.88, -0.3));
    add(chair, put(cyl(0.035, 0.035, 0.42, 0x9aa0aa, { m: 0.7 }), 0, 0.25, 0));
    for (let k = 0; k < 5; k++) add(chair, put(rbox(0.32, 0.04, 0.05, 0x3a404a), Math.cos(k * 1.257) * 0.14, 0.05, Math.sin(k * 1.257) * 0.14, -k * 1.257));
    for (let k = 0; k < 6; k++) add(scene, put(rbox(1.0, 0.03, 0.5, 0xffffff, { material: mat(0xffffff, { e: 0xffffff, ei: 0.8 }) }), -3 + k * 1.2, 4.38, -1.2 + (k % 2) * 0.8));
    const NOTES = []; const nr = rng(77); const noteM = [0xffe45c, 0xffd84a, 0xfff07a].map((c) => mat(c, { r: 0.8, e: c, ei: 0.12, side: THREE.DoubleSide }));
    const addNote = (x, y, z, ry = 0, sz = 0.11) => { const n = plane(sz, sz, noteM[NOTES.length % 3]); put(n, x, y, z, ry, 0, (nr() - 0.5) * 0.35); n.visible = false; scene.add(n); NOTES.push(n); };
    for (const x of [-2.4, 0, 2.4]) {
      for (let k = 0; k < 9; k++) addNote(x - 0.25 + (nr() - 0.5) * 0.66, 1.18 + (nr() - 0.5) * 0.36, -2.9);
      for (let k = 0; k < 3; k++) addNote(x - 0.6 + k * 0.17, 1.38 + nr() * 0.04, -2.9);
      for (let k = 0; k < 5; k++) { const n = plane(0.11, 0.11, noteM[k % 3]); put(n, x + 0.1 + (nr() - 0.5) * 1.3, 0.795, -2.75 + (nr() - 0.5) * 0.5, nr() * 3, -Math.PI / 2); n.visible = false; scene.add(n); NOTES.push(n); }
    }
    for (let k = 0; k < 40; k++) addNote(-4 + nr() * 8, 0.15 + nr() * 0.8, -3.28, 0, 0.14);
    for (let i = NOTES.length - 1; i > 0; i--) { const j = Math.floor(nr() * (i + 1)); [NOTES[i], NOTES[j]] = [NOTES[j], NOTES[i]]; }
    return { update(s) { chair.visible = !!s.chair; if (s.chair) chair.position.set(...s.chair); const k = Math.round((s.notes ?? 0) * NOTES.length); NOTES.forEach((n, i) => (n.visible = i < k)); } };
  },

  classroom(scene) {
    scene.background = new THREE.Color(0xf3ead8);
    lights(scene, { sun: [-4, 6, 4], target: [0, 0, -2], sunI: 2.2, hemi: 1.0, env: 0.6 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.planks("#c08a58", [4, 4]) })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const wm = mat(0xf4e9cf, { r: 0.9 });
    add(scene, put(mesh(new THREE.BoxGeometry(16, 4.4, 0.2), wm), 0, 2.2, -3.4));
    add(scene, put(mesh(new THREE.BoxGeometry(16, 1.0, 0.06), mat(0x9bc3a6, { r: 0.9 })), 0, 0.5, -3.28));
    const board = canvasTex(1024, 420, (g, w, h) => {
      g.fillStyle = "#2f5a45"; g.fillRect(0, 0, w, h); noise(g, w, h, 4000, 0.06, 7, false);
      g.fillStyle = "rgba(255,255,255,0.88)"; g.font = "bold 96px 'Comic Sans MS', Arial"; g.fillText("2 + 2 = 4", 80, 150);
      g.font = "bold 70px 'Comic Sans MS', Arial"; g.fillText("A  B  C", 640, 140); g.fillText("7 x 3 = 21", 120, 320);
      g.strokeStyle = "rgba(255,255,255,0.8)"; g.lineWidth = 6; g.beginPath(); g.arc(800, 290, 70, 0, 7); g.stroke();
    });
    add(scene, put(rbox(4.3, 1.85, 0.08, 0x8a5c3a, { rad: 0.03 }), 0, 2.15, -3.27));
    add(scene, put(plane(4.1, 1.68, mat(0xffffff, { map: board, r: 0.95 })), 0, 2.15, -3.225));
    const clock = cyl(0.25, 0.25, 0.05, 0xffffff, { r: 0.4 }); put(clock, 3.2, 3.2, -3.27, 0, Math.PI / 2); scene.add(clock);
    add(scene, put(rbox(0.03, 0.18, 0.02, 0x222222), 3.2, 3.26, -3.23)); add(scene, put(rbox(0.13, 0.03, 0.02, 0x222222), 3.25, 3.2, -3.23));
    const desks = [];
    const kd = (x, z) => {
      const g = new THREE.Group(); put(g, x, 0, z); scene.add(g);
      add(g, put(rbox(0.75, 0.05, 0.5, 0xe8c48a, { rad: 0.015 }), 0, 0.62, 0));
      for (const dx of [-0.33, 0.33]) for (const dz of [-0.2, 0.2]) add(g, put(cyl(0.018, 0.018, 0.6, 0x5b8fd1, { m: 0.5 }), dx, 0.3, dz));
      add(g, put(rbox(0.26, 0.015, 0.2, 0xffffff), -0.12, 0.655, 0.02, 0.15));
      add(g, put(cyl(0.008, 0.008, 0.16, 0x2a62c9), 0.15, 0.655, 0.05, 0.6, 0, Math.PI / 2));
      desks.push(g);
    };
    for (const x of [-2.2, -0.75, 0.75, 2.2]) kd(x, -2.2);
    for (const x of [-2.2, 2.2]) kd(x, -0.9);
    add(scene, put(plant(1.2), -3.6, 0, -2.9));
    const dough = [];
    desks.forEach((g, i) => {
      const d = new THREE.Group(); put(d, 0.05, 0.66, 0.0); g.add(d); dough.push(d);
      const dm = mat(0xf3ecd9, { r: 0.95 });
      add(d, put(sph(0.06, 0, { material: dm }), -0.22, 0.04, 0.08));
      const sn = mesh(new THREE.CapsuleGeometry(0.025, 0.22, 6, 12), dm); put(sn, 0.05, 0.025, 0.1, 0.4 + i, 0, Math.PI / 2); d.add(sn);
      add(d, put(sph(0.05, 0, { material: dm }), 0.22, 0.05, -0.05)); add(d, put(sph(0.032, 0, { material: dm }), 0.25, 0.12, -0.03));
    });
    return { update(s) { const k = s.dough ?? 0; dough.forEach((d) => { d.visible = k > 0.01; d.scale.setScalar(Math.max(0.001, k)); }); } };
  },

  macro(scene) {
    scene.background = new THREE.Color(0xcfe3f5);
    lights(scene, { sun: [-2.5, 5, 4], target: [0, 0.8, 0], sunI: 2.4, hemi: 1.0, env: 0.8, box: 4 });
    const bg = canvasTex(64, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#9cc7ef"); gr.addColorStop(1, "#eef5fb"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
    backdrop(scene, bg, -8, 40, 24, 4);
    const desk = plane(14, 10, mat(0xffffff, { map: TEX.planks("#b98a5e", [3, 3]) })); put(desk, 0, 0, -1, 0, -Math.PI / 2); scene.add(desk);
    // big pen lying on the desk
    const pen = new THREE.Group(); put(pen, -0.2, 0.13, 1.1, 0.35, 0, Math.PI / 2); scene.add(pen);
    add(pen, cyl(0.12, 0.12, 2.2, 0xf1f4f8, { material: mat(0xe9f1fb, { t: true, o: 0.75, r: 0.15 }) }));
    add(pen, put(cyl(0.03, 0.03, 2.0, 0x2a62c9), 0, 0, 0));
    add(pen, put(mesh(new THREE.ConeGeometry(0.12, 0.35, 32), mat(0xf1f4f8, { r: 0.3 })), 0, -1.27, 0, 0, Math.PI));
    add(pen, put(sph(0.035, 0x888888, { m: 0.9, r: 0.2 }), 0, -1.45, 0));
    // the cap (open end down, hole on top)
    const cap = new THREE.Group(); scene.add(cap);
    const capM = mat(0x2a62c9, { r: 0.3, m: 0.05 });
    add(cap, put(cyl(0.24, 0.27, 1.2, 0, { material: capM, open: true, side: THREE.DoubleSide }), 0, 0.6, 0));
    capM.side = THREE.DoubleSide;
    const dome = sph(0.24, 0, { material: capM }); dome.scale.set(1, 0.45, 1); put(dome, 0, 1.2, 0); cap.add(dome);
    for (let k = 0; k < 10; k++) add(cap, put(rbox(0.03, 0.9, 0.03, 0x1f4da3, { rad: 0.012 }), Math.cos(k * 0.628) * 0.262, 0.62, Math.sin(k * 0.628) * 0.262));
    const clip = rbox(0.09, 0.95, 0.05, 0x1f4da3, { rad: 0.02 }); put(clip, 0, 0.82, 0.31); cap.add(clip);
    add(cap, put(sph(0.06, 0x1f4da3), 0, 0.36, 0.33));
    const hole = new THREE.Group(); put(hole, 0, 1.305, 0); cap.add(hole);
    add(hole, put(cyl(0.075, 0.075, 0.03, 0x05070c, { material: basic(0x05070c) }), 0, 0.012, 0));
    const ring = mesh(new THREE.TorusGeometry(0.08, 0.018, 12, 40), mat(0x173b80, { r: 0.4 })); put(ring, 0, 0.02, 0, 0, Math.PI / 2); hole.add(ring);
    // airway tube (schematic)
    const tube = new THREE.Group(); scene.add(tube);
    add(tube, put(cyl(0.36, 0.36, 5.2, 0, { material: mat(0xf4a7a9, { t: true, o: 0.33, r: 0.25, side: THREE.DoubleSide, dw: false }), open: true, cast: false }), 0, 1.4, 0));
    for (let k = 0; k < 9; k++) add(tube, put(mesh(new THREE.TorusGeometry(0.365, 0.025, 10, 40), mat(0xe9898d, { r: 0.5 }), false), 0, -1.0 + k * 0.6, 0, 0, Math.PI / 2));
    // air particles
    const N = 170, inst = new THREE.InstancedMesh(new THREE.SphereGeometry(0.028, 10, 8), mat(0xffffff, { e: 0xbfe2ff, ei: 0.9 }), N);
    inst.castShadow = false; scene.add(inst);
    const dummy = new THREE.Object3D(), R = rng(17), P = [];
    for (let i = 0; i < N; i++) P.push([R(), R() * 6.283, Math.sqrt(R()) * 0.27, 0.8 + R() * 0.4]);
    // gauge
    const gauge = new THREE.Group(); put(gauge, 1.05, 1.55, 0.1, -0.35); scene.add(gauge);
    const face = canvasTex(512, 512, (g, w, h) => {
      g.fillStyle = "#fbfbf7"; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill();
      const ang = (v) => Math.PI * (0.75 + 1.5 * v / 10);
      g.lineWidth = 34; g.strokeStyle = "#e45a4f"; g.beginPath(); g.arc(256, 256, 200, ang(0), ang(8)); g.stroke();
      g.strokeStyle = "#45b866"; g.beginPath(); g.arc(256, 256, 200, ang(8), ang(10)); g.stroke();
      g.fillStyle = "#222"; g.font = "bold 46px Arial"; g.textAlign = "center"; g.textBaseline = "middle";
      for (let v = 0; v <= 10; v += 2) { const a = ang(v); g.fillText(String(v), 256 + Math.cos(a) * 140, 256 + Math.sin(a) * 140); }
      g.font = "bold 44px Arial"; g.fillText("L / min", 256, 400);
    }, [1, 1]);
    add(gauge, put(cyl(0.42, 0.42, 0.08, 0x30343d, { m: 0.6, r: 0.3 }), 0, 0, 0, 0, Math.PI / 2));
    add(gauge, put(mesh(new THREE.CircleGeometry(0.38, 48), mat(0xffffff, { map: face, r: 0.6 })), 0, 0, 0.045));
    const needle = new THREE.Group(); put(needle, 0, 0, 0.06); gauge.add(needle);
    add(needle, put(rbox(0.3, 0.025, 0.012, 0xd9333a, { rad: 0.006 }), 0.13, 0, 0));
    add(gauge, put(sph(0.035, 0x222222), 0, 0, 0.065));
    const stand = cyl(0.03, 0.03, 1.55, 0x9aa0aa, { m: 0.7 }); put(stand, 1.05, 0.77, 0.05); scene.add(stand);
    return {
      update(s) {
        const t = s.t ?? 0, mode = s.mode ?? "desk", tubeOn = mode === "tube";
        tube.visible = tubeOn; desk.visible = !tubeOn; pen.visible = !tubeOn;
        const capY = tubeOn ? (s.capY ?? 1.0) : 0; cap.position.set(0, capY, 0); cap.rotation.y = s.spin ?? 0.35;
        hole.visible = (s.hole ?? 1) > 0.5; const hs = Math.min(1, s.hole ?? 1); hole.scale.setScalar(Math.max(0.01, hs));
        gauge.visible = stand.visible = !!s.gauge; needle.rotation.z = -(Math.PI * (0.75 + 1.5 * (s.needle ?? 0))) ;
        const air = s.air ?? 0; inst.visible = air > 0;
        if (air > 0) {
          const bot = capY - 0.05, top = capY + 1.33, open = hole.visible && hs > 0.5;
          for (let i = 0; i < N; i++) {
            const [ph, a, r0, sp] = P[i];
            let y = -1.0 + ((ph + t * 0.45 * sp) % 1) * 5.0, r = r0;
            if (tubeOn) {
              if (y > bot - 0.25 && y < top + 0.3) r = r0 * (open ? Math.max(0.12, Math.abs(y - (bot + top) / 2) / ((top - bot) / 2 + 0.3)) : 1);
              if (!open && y > bot - 0.06) { y = bot - 0.06 - (i % 9) * 0.045 - Math.abs(Math.sin(t * 9 + i)) * 0.03; }
              if (open && y > bot && y < top) r = Math.min(r, 0.05);
            } else { y = capY + 1.33 + ((ph + t * 0.5 * sp) % 1) * 1.6; r = r0 * 0.25 * (1 + (y - capY - 1.33)); }
            const show = i < N * air;
            dummy.position.set(Math.cos(a + t * 0.6) * r, y, Math.sin(a + t * 0.6) * r); dummy.scale.setScalar(show ? 1 : 0.0001); dummy.updateMatrix(); inst.setMatrixAt(i, dummy.matrix);
          }
          inst.instanceMatrix.needsUpdate = true;
        }
      },
    };
  },

  lab(scene) {
    scene.background = new THREE.Color(0xc9d2d8);
    lights(scene, { sun: [-4, 7, 4], target: [0, 0, -2], sunI: 2.3, hemi: 0.9, env: 0.55 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.concrete("#9ea3a0", [5, 5]), r: 0.85 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const wm = mat(0xffffff, { map: TEX.blocks("#b9c2b4", [4, 2]), r: 0.9 });
    add(scene, put(mesh(new THREE.BoxGeometry(16, 4.6, 0.2), wm), 0, 2.3, -3.4));
    add(scene, put(mesh(new THREE.BoxGeometry(0.2, 4.6, 12), wm), -4.4, 2.3, 1.0));
    const warn = plane(0.9, 0.45, mat(0xffffff, { map: TEX.label("DANGER  HIGH VOLTAGE", "#f0c03a", "#222222", 1024, 512, "bold 92px Arial"), r: 0.7 })); put(warn, 1.9, 2.3, -3.29); scene.add(warn);
    const cal = plane(0.55, 0.69, mat(0xffffff, { map: TEX.calendar("1945"), r: 0.8 })); put(cal, -1.7, 2.1, -3.29); scene.add(cal); let calY = "1945";
    // bench
    const top = rbox(4.2, 0.1, 0.9, 0xffffff, { material: mat(0xffffff, { map: TEX.planks("#8d6440", [2, 1]) }), rad: 0.02 }); put(top, 0, 0.92, -2.55); scene.add(top);
    for (const x of [-2.0, 2.0]) for (const z of [-2.9, -2.2]) add(scene, put(rbox(0.08, 0.9, 0.08, 0x4b4f55, { m: 0.5 }), x, 0.45, z));
    // oscilloscopes / radio boxes
    for (const [x, w, h] of [[-1.7, 0.6, 0.45], [1.6, 0.7, 0.55]]) {
      add(scene, put(rbox(w, h, 0.45, 0x5d6b5a, { r: 0.6, rad: 0.03 }), x, 0.97 + h / 2, -2.75));
      add(scene, put(cyl(0.12, 0.12, 0.02, 0x7fe08a, { material: mat(0x2c4a30, { e: 0x5fd070, ei: 0.8 }) }), x - w * 0.2, 0.97 + h / 2, -2.52, 0, Math.PI / 2));
      for (let k = 0; k < 3; k++) add(scene, put(cyl(0.03, 0.03, 0.03, 0xdddddd, { m: 0.6 }), x + w * 0.15 + k * 0.08, 0.97 + h * 0.3, -2.52, 0, Math.PI / 2));
    }
    // radar dish
    const dish = new THREE.Group(); put(dish, 3.1, 0, -2.6, -0.5); scene.add(dish);
    add(dish, put(cyl(0.04, 0.04, 1.7, 0x6b7482, { m: 0.6 }), 0, 0.85, 0));
    const bowl = mesh(new THREE.SphereGeometry(0.75, 32, 16, 0, Math.PI * 2, 0, 0.9), mat(0xc5ccd6, { m: 0.6, r: 0.3, side: THREE.DoubleSide })); put(bowl, 0, 1.9, 0, 0, -(Math.PI / 2 - 0.25)); dish.add(bowl); add(dish, put(cyl(0.015, 0.015, 0.6, 0x6b7482, { m: 0.6 }), 0, 1.95, 0.3, 0, Math.PI / 2 - 0.25)); add(dish, put(sph(0.05, 0xd9473e), 0, 2.0, 0.58));
    // magnetron
    const mag = new THREE.Group(); put(mag, -0.55, 0.97, -2.45, 0.35); scene.add(mag);
    const core = rbox(0.32, 0.3, 0.32, 0xc87533, { m: 0.85, r: 0.3, rad: 0.02 }); core.position.y = 0.17; mag.add(core);
    for (let k = 0; k < 7; k++) add(mag, put(rbox(0.46, 0.012, 0.46, 0xd9894a, { m: 0.85, r: 0.3, rad: 0.004 }), 0, 0.05 + k * 0.04, 0));
    const horse = mesh(new THREE.TorusGeometry(0.22, 0.06, 12, 32, Math.PI), mat(0xd23a32, { r: 0.4 })); put(horse, 0, 0.17, 0, 0, 0, -Math.PI / 2); mag.add(horse);
    const horn = mesh(new THREE.CylinderGeometry(0.05, 0.14, 0.32, 4, 1, true), mat(0xb0b6bf, { m: 0.8, r: 0.3, side: THREE.DoubleSide })); put(horn, 0, 0.17, 0.3, Math.PI / 4, Math.PI / 2); mag.add(horn);
    const glow = sph(0.09, 0xff9a4a, { material: basic(0xffa25a, { t: true, o: 0.0 }), cast: false }); put(glow, 0, 0.17, 0.45); mag.add(glow);
    const lampL = new THREE.PointLight(0xff8a40, 0, 3, 1.6); lampL.position.set(-0.55, 1.3, -2.0); scene.add(lampL);
    // popcorn bowl + kernels
    const pbowl = mesh(new THREE.SphereGeometry(0.16, 24, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), mat(0x3f7fd0, { r: 0.4, side: THREE.DoubleSide })); put(pbowl, 0.05, 1.13, -2.35); scene.add(pbowl);
    const PN = 90, pop = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.035, 1), mat(0xfff4d2, { r: 0.8 }), PN); pop.castShadow = true; scene.add(pop);
    const dmy = new THREE.Object3D(), R = rng(31), PV = [];
    for (let i = 0; i < PN; i++) PV.push([(R() - 0.5) * 3.2, 2.2 + R() * 2.2, (R() - 0.1) * 2.6, R() * 0.25, 0.7 + R() * 0.8]);
    // egg
    const egg = sph(0.07, 0xf6efe0, { r: 0.5 }); egg.scale.set(1, 1.3, 1); put(egg, 0.55, 1.06, -2.35); scene.add(egg);
    const cup = cyl(0.06, 0.045, 0.07, 0xffffff, { r: 0.4 }); put(cup, 0.55, 1.0, -2.35); scene.add(cup);
    const EN = 40, splat = new THREE.InstancedMesh(new THREE.SphereGeometry(0.03, 8, 6), mat(0xffffff, { r: 0.3 }), EN); scene.add(splat);
    const EV = []; for (let i = 0; i < EN; i++) EV.push([1.2 + R() * 2.4, 1.0 + R() * 1.8, 0.6 + R() * 1.8, i % 3 ? 0xf5c030 : 0xffffff]);
    for (let i = 0; i < EN; i++) splat.setColorAt(i, new THREE.Color(EV[i][3]));
    // radarange
    const rr = new THREE.Group(); put(rr, -2.6, 0, -2.2, 0.25); scene.add(rr);
    add(rr, put(rbox(1.0, 1.8, 0.75, 0xd9dde2, { m: 0.3, r: 0.4, rad: 0.04 }), 0, 0.9, 0));
    add(rr, put(rbox(0.7, 0.45, 0.04, 0x2d3444, { rad: 0.02 }), 0, 1.15, 0.39));
    add(rr, put(plane(0.8, 0.2, mat(0xffffff, { map: TEX.label("RADARANGE", "#2a62c9", "#ffffff"), r: 0.6 })), 0, 1.6, 0.38));
    for (let k = 0; k < 4; k++) add(rr, put(cyl(0.035, 0.035, 0.03, 0xe6e6e6, { m: 0.6 }), -0.25 + k * 0.17, 0.75, 0.39, 0, Math.PI / 2));
    add(rr, put(rbox(0.85, 0.3, 0.03, 0x9aa4b2, { rad: 0.01 }), 0, 0.3, 0.38));
    return {
      update(s) {
        const t = s.t ?? 0, on = s.on ?? 0;
        if (s.year && s.year !== calY) { calY = s.year; cal.material.map = TEX.calendar(s.year); cal.material.needsUpdate = true; }
        glow.material.opacity = on * (0.45 + 0.25 * Math.sin(t * 20)); lampL.intensity = on * 5;
        const p = s.pop ?? 0; pop.visible = p > 0;
        if (p > 0) {
          for (let i = 0; i < PN; i++) {
            const [vx, vy, vz, d, sp] = PV[i]; const u = Math.max(0, p * 1.6 - d) * sp;
            const x = 0.05 + vx * u, z = -2.35 + vz * u; let y = 1.15 + vy * u - 4.9 * u * u;
            const floorY = (Math.abs(x) < 2.1 && z < -2.1 && z > -3.0) ? 1.0 : 0.035;
            if (y < floorY) y = floorY;
            dmy.position.set(x, y, z); dmy.rotation.set(i, u * 6, i * 2); dmy.scale.setScalar(u > 0 ? 1 : 0.0001); dmy.updateMatrix(); pop.setMatrixAt(i, dmy.matrix);
          }
          pop.instanceMatrix.needsUpdate = true;
        }
        const e = s.egg ?? 0; egg.visible = e <= 0.02; cup.visible = s.cup ?? true; splat.visible = e > 0.02;
        if (e > 0.02) {
          for (let i = 0; i < EN; i++) { const [vx, vy, vz] = EV[i]; const u = Math.min(e, 1) * 0.55;
            dmy.position.set(0.55 + vx * u * (0.6 + (i % 5) * 0.1), 1.06 + vy * u - 2.0 * u * u, -2.35 + vz * u); dmy.rotation.set(0, 0, 0); dmy.scale.setScalar(1 + (i % 4) * 0.4); dmy.updateMatrix(); splat.setMatrixAt(i, dmy.matrix); }
          splat.instanceMatrix.needsUpdate = true;
        }
        rr.visible = !!s.radarange; mag.visible = s.mag ?? true;
      },
    };
  },

  kitchen(scene) {
    scene.background = new THREE.Color(0xf2ece2);
    lights(scene, { sun: [-3, 6, 5], target: [0, 0, -2], sunI: 2.2, hemi: 1.0, env: 0.7 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.tiles("#f1ede6", "#d9d2c6", [8, 7]), r: 0.4 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const tiles = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#d8ebe6"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(255,255,255,0.9)"; g.lineWidth = 6; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(0, i * h / 4); g.lineTo(w, i * h / 4); g.moveTo(i * w / 4 + (i % 2) * 0, 0); g.lineTo(i * w / 4, h); g.stroke(); } }, [6, 3]);
    add(scene, put(mesh(new THREE.BoxGeometry(16, 4.4, 0.2), mat(0xffffff, { map: tiles, r: 0.5 })), 0, 2.2, -3.2));
    const cab = 0x5f8fa8, wood = mat(0xffffff, { map: TEX.planks("#e3c79e", [2, 1]), r: 0.5 });
    add(scene, put(rbox(7, 0.9, 0.7, cab, { rad: 0.03, r: 0.5 }), 0, 0.45, -2.75));
    add(scene, put(rbox(7.1, 0.06, 0.75, 0, { material: wood, rad: 0.01 }), 0, 0.93, -2.72));
    for (let i = -3; i <= 3; i++) add(scene, put(rbox(0.25, 0.03, 0.02, 0xd8dde3, { m: 0.8 }), i * 0.95, 0.72, -2.39));
    add(scene, put(rbox(7, 0.75, 0.45, cab, { rad: 0.03, r: 0.5 }), 0, 2.75, -2.95));
    const fr = rbox(0.9, 2.1, 0.75, 0xe6e9ee, { m: 0.4, r: 0.3, rad: 0.05 }); put(fr, 3.0, 1.05, -2.7); scene.add(fr);
    // microwave
    const mw = new THREE.Group(); put(mw, 0, 0.96, -2.65); scene.add(mw);
    add(mw, put(rbox(0.72, 0.42, 0.45, 0x2b2f36, { m: 0.4, r: 0.4, rad: 0.03 }), 0, 0.21, 0));
    const win = rbox(0.46, 0.3, 0.02, 0, { material: mat(0x10141a, { e: 0xffc96a, ei: 0, r: 0.1 }), rad: 0.015 }); put(win, -0.08, 0.21, 0.23); mw.add(win);
    add(mw, put(rbox(0.13, 0.3, 0.02, 0x3d434c, { rad: 0.01 }), 0.26, 0.21, 0.23));
    const disp = plane(0.09, 0.04, mat(0x103010, { e: 0x5fff7a, ei: 1.2 })); put(disp, 0.26, 0.31, 0.245); mw.add(disp);
    const mlight = new THREE.PointLight(0xffc96a, 0, 2, 1.6); mlight.position.set(-0.08, 1.2, -2.3); scene.add(mlight);
    const mug = cyl(0.06, 0.05, 0.12, 0xd9473e, { r: 0.4 }); put(mug, -1.0, 1.02, -2.6); scene.add(mug);
    add(scene, put(plant(0.9), -2.6, 0.96, -2.75));
    const bowl = cyl(0.16, 0.1, 0.09, 0xf2f2f2, { r: 0.3 }); put(bowl, 0.9, 1.01, -2.55); scene.add(bowl);
    const bl = new THREE.Group(); put(bl, 0, 0.96, -2.5); scene.add(bl); bl.visible = false;
    bl.add(put(cyl(0.09, 0.12, 0.16, 0xd9473e, { r: 0.3 }), 0, 0.08, 0)); const paint = cyl(0.096, 0.076, 0.17, 0xffffff, { r: 0.3, e: 0xffffff, ei: 0.45 }); bl.add(put(paint, 0, 0.26, 0)); bl.add(put(cyl(0.105, 0.075, 0.3, 0, { open: true, cast: false, material: mat(0x7fb4d6, { t: true, o: 0.4, r: 0.05, side: THREE.DoubleSide, dw: false }) }), 0, 0.32, 0)); bl.add(put(cyl(0.107, 0.107, 0.03, 0x2b2f36), 0, 0.48, 0));
    const wisk = rbox(0.12, 0.012, 0.02, 0xc9d6de); bl.add(put(wisk, 0, 0.352, 0));
    return { update(s) { const on = s.on ?? 0; win.material.emissiveIntensity = on * 0.9; mlight.intensity = on * 3; mw.visible = !s.blend; bl.visible = !!s.blend; if (s.blend) { wisk.rotation.y = (s.t ?? 0) * 26; bl.position.x = 0.004 * Math.sin((s.t ?? 0) * 70); } } };
  },

  crossroad(scene) {
    scene.background = new THREE.Color(0x9fcaf0);
    lights(scene, { sun: [5, 9, 6], target: [0, 0, -1], sunI: 2.7, hemi: 0.95, env: 0.55, box: 12 });
    backdrop(scene, TEX.sky(), -40, 160, 70, 14);
    const grass = plane(80, 80, mat(0x86bf64, { r: 1 })); put(grass, 0, -0.01, -10, 0, -Math.PI / 2); scene.add(grass);
    const asph = (w, h) => mat(0xffffff, { map: TEX.concrete("#5d6168", [w / 3, h / 3]), r: 0.9 });
    const ra = plane(80, 3.2, asph(80, 3.2)); put(ra, 0, 0.0, 0, 0, -Math.PI / 2); scene.add(ra);
    const rb = plane(3.2, 80, asph(3.2, 80)); put(rb, 0, 0.002, -10, 0, -Math.PI / 2); scene.add(rb);
    for (let i = -20; i <= 20; i++) if (Math.abs(i) > 1) {
      add(scene, put(plane(0.9, 0.1, mat(0xf2e9c0)), i * 2, 0.005, 0, 0, -Math.PI / 2));
      add(scene, put(plane(0.1, 0.9, mat(0xf2e9c0)), 0, 0.006, i * 2 - 10, 0, -Math.PI / 2));
    }
    add(scene, put(plane(1.6, 0.25, mat(0xf4f4f0)), 0.8, 0.007, 1.75, 0, -Math.PI / 2));   // stop line
    for (const [x, z] of [[-5, -5], [5.5, -5.5], [-6, 4], [6, 4.5], [-10, -9], [10, -10], [-3.2, -12], [3.5, -14]]) {
      add(scene, put(cyl(0.12, 0.16, 1.4, 0x7a5133), x, 0.7, z));
      add(scene, put(sph(0.9 + Math.abs(x) % 3 * 0.15, 0x5fa452, { r: 0.9 }), x, 2.0, z));
    }
    const house = (x, z, c, ry) => { const g = new THREE.Group(); put(g, x, 0, z, ry); scene.add(g);
      add(g, put(rbox(3.2, 2.4, 2.6, c, { rad: 0.05 }), 0, 1.2, 0)); const roof = mesh(new THREE.ConeGeometry(2.6, 1.4, 4), mat(0x8e4a3c)); put(roof, 0, 3.1, 0, Math.PI / 4); g.add(roof);
      add(g, put(rbox(0.7, 1.2, 0.05, 0x6d462c), 0, 0.6, 1.31)); for (const dx of [-1, 1]) add(g, put(rbox(0.6, 0.6, 0.05, 0xa9d6f5, { r: 0.1 }), dx, 1.5, 1.31)); };
    house(-6.5, -6.5, 0xf1e3c6, 0.2); house(6.8, -7.5, 0xd9e6f2, -0.2); house(-9, 5.5, 0xf2d6d0, 0.9);
    // ---- signs
    const metal = mat(0x9aa0a8, { m: 0.6, r: 0.4 });
    const faceTex = (shape, bg, fg, txt, rot = 0) => { const T = canvasTex(512, 512, (g, w, h) => {
      g.clearRect(0, 0, w, h); g.fillStyle = bg; g.fillRect(0, 0, w, h);
      g.strokeStyle = fg; g.lineWidth = 16;
      if (shape === "oct") { g.beginPath(); for (let k = 0; k < 8; k++) { const a = Math.PI / 8 + k * Math.PI / 4; g.lineTo(w / 2 + Math.cos(a) * 225, h / 2 + Math.sin(a) * 225); } g.closePath(); g.stroke(); }
      g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle";
      if (txt === "RR") { g.lineWidth = 36; g.beginPath(); g.moveTo(110, 110); g.lineTo(402, 402); g.moveTo(402, 110); g.lineTo(110, 402); g.stroke(); g.font = "bold 120px Arial"; g.fillText("R", 120, 256); g.fillText("R", 392, 256); }
      else if (txt === "!") { g.font = "bold 300px Arial"; g.fillText("!", 256, 270); }
      else { g.font = `bold ${txt.length > 4 ? 110 : 160}px Arial`; g.fillText(txt, 256, 262); }
    }, [1, 1]); T.center.set(0.5, 0.5); T.rotation = rot; return T; };
    const signPost = (h = 2.1) => cyl(0.035, 0.035, h, 0x9aa0a8, { m: 0.6, r: 0.4 });
    function octSign(scale = 1) {
      const g = new THREE.Group();
      add(g, put(signPost(), 0, 1.05, -0.04));
      const yel = mat(0xffffff, { map: faceTex("oct", "#f2c230", "#1a1a1a", "STOP", Math.PI / 2), r: 0.5 });
      const red = mat(0xffffff, { map: faceTex("oct", "#c8282c", "#ffffff", "STOP", Math.PI / 2), r: 0.45 });
      const geo = new THREE.CylinderGeometry(0.42 * scale, 0.42 * scale, 0.03, 8, 1, false, Math.PI / 8);
      const m = new THREE.Mesh(geo, [metal, yel, metal]); m.castShadow = true; m.receiveShadow = true;
      put(m, 0, 2.0, 0, 0, Math.PI / 2, 0); m.rotation.set(Math.PI / 2, 0, 0); g.add(m);
      g.userData.set = (red01) => { m.material[1] = red01 > 0.5 ? red : yel; };
      return g;
    }
    function circleSign() { const g = new THREE.Group(); add(g, put(signPost(), 0, 1.05, -0.04));
      const m = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.03, 40), [metal, mat(0xffffff, { map: faceTex("c", "#f2c230", "#1a1a1a", "RR", Math.PI / 2), r: 0.5 }), metal]);
      m.castShadow = true; m.rotation.set(Math.PI / 2, 0, 0); put(m, 0, 2.0, 0); m.rotation.set(Math.PI / 2, 0, 0); g.add(m); return g; }
    function diamondSign() { const g = new THREE.Group(); add(g, put(signPost(), 0, 1.05, -0.04));
      const m = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.6, 0.03), [metal, metal, metal, metal, mat(0xffffff, { map: faceTex("d", "#f2c230", "#1a1a1a", "!", -Math.PI / 4), r: 0.5 }), metal]);
      m.castShadow = true; put(m, 0, 2.0, 0, 0, 0, Math.PI / 4); g.add(m); return g; }
    function rectSign() { const g = new THREE.Group(); add(g, put(signPost(), 0, 1.05, -0.04));
      const tx = canvasTex(1024, 384, (c2, w, h) => { c2.fillStyle = "#f4f4f0"; c2.fillRect(0, 0, w, h); c2.strokeStyle = "#1a1a1a"; c2.lineWidth = 20; c2.strokeRect(16, 16, w - 32, h - 32); c2.fillStyle = "#1a1a1a"; c2.font = "bold 170px Arial"; c2.textAlign = "center"; c2.textBaseline = "middle"; c2.fillText("MAIN ST", w / 2, h / 2 + 8); });
      const m = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.36, 0.03), [metal, metal, metal, metal, mat(0xffffff, { map: tx, r: 0.5 }), metal]);
      m.castShadow = true; put(m, 0, 2.0, 0); g.add(m); return g; }
    const stop = octSign(); put(stop, 2.05, 0, 2.1); scene.add(stop);
    const lineup = new THREE.Group(); put(lineup, 10, 0, 0); scene.add(lineup);
    const LU = [circleSign(), octSign(), diamondSign(), rectSign()];
    LU.forEach((s, i) => { put(s, -1.7 + i * 1.13, 0, 0); lineup.add(s); });
    const luGrass = plane(8, 4, mat(0x7fbc5e, { r: 1 })); put(luGrass, 0, 0.003, 0, 0, -Math.PI / 2); lineup.add(luGrass);
    // ---- cars
    function car(color, open) {
      const g = new THREE.Group();
      add(g, put(rbox(3.0, 0.55, 1.45, color, { r: 0.35, m: 0.25, rad: 0.12 }), 0, 0.62, 0));
      add(g, put(rbox(1.1, 0.3, 1.25, color, { r: 0.35, m: 0.25, rad: 0.1 }), 0.95, 0.98, 0));
      for (const z of [-0.78, 0.78]) add(g, put(rbox(1.0, 0.12, 0.25, 0x2b2b2b, { rad: 0.05 }), 0.95, 0.42, z));
      if (open) { add(g, put(rbox(0.06, 0.4, 1.2, 0x9fd3f5, { material: mat(0x9fd3f5, { t: true, o: 0.5, r: 0.05 }) }), 0.3, 1.1, 0, 0, 0, 0.3)); add(g, put(rbox(0.5, 0.5, 1.2, 0x6d3a2a, { rad: 0.08 }), -0.55, 1.0, 0)); }
      else { add(g, put(rbox(1.5, 0.6, 1.3, color, { r: 0.35, m: 0.25, rad: 0.12 }), -0.35, 1.2, 0)); add(g, put(rbox(1.3, 0.42, 1.32, 0x9fd3f5, { material: mat(0x2a3440, { r: 0.1, m: 0.3 }), rad: 0.08 }), -0.35, 1.22, 0)); }
      for (const x of [-1.0, 1.0]) for (const z of [-0.72, 0.72]) { const w = cyl(0.36, 0.36, 0.24, 0x202228, { r: 0.9 }); put(w, x, 0.36, z, 0, Math.PI / 2); g.add(w); add(g, put(cyl(0.18, 0.18, 0.26, 0xd9dde3, { m: 0.8, r: 0.2 }), x, 0.36, z, 0, Math.PI / 2)); }
      for (const z of [-0.5, 0.5]) add(g, put(sph(0.11, 0xfff3c4, { material: mat(0xfff3c4, { e: 0xfff0b0, ei: 0.8 }) }), 1.52, 0.75, z));
      return g;
    }
    const gary = car(0xd9473e, true); scene.add(gary);
    const other = car(0x3a73c9, false); scene.add(other);
    return {
      update(s) {
        stop.userData.set(s.red ?? 0); stop.visible = s.stop ?? true;
        LU[1].userData.set(s.red ?? 0);
        // gary drives along road B toward -z (car faces -z), lane x=0.8
        const gz = s.gary ?? 99; gary.visible = gz < 50; put(gary, 0.8, Math.abs(Math.sin((s.t ?? 0) * 18)) * 0.02 * (s.bump ?? 0), gz, Math.PI / 2);
        gary.rotation.z = 0; gary.rotation.x = (s.brake ?? 0) * 0.06;
        const ox = s.other ?? 99; other.visible = ox < 50; put(other, ox, 0, -0.8, Math.PI);
      },
    };
  },

  globe(scene) {
    scene.background = new THREE.Color(0x232c58);
    const stars = new THREE.BufferGeometry(); const pts = []; const r = rng(5);
    for (let i = 0; i < 900; i++) pts.push((r() - 0.5) * 60, (r() - 0.5) * 60, -15 - r() * 20);
    stars.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
    scene.add(new THREE.Points(stars, new THREE.PointsMaterial({ color: 0xffffff, size: 0.09 })));
    lights(scene, { sun: [-4, 3, 6], target: [0, 0, 0], sunI: 3.2, hemi: 0.5, sky: 0xa8c4ff, ground: 0x2a2440, env: 0.4, box: 4 });
    const earth = sph(1.6, 0xffffff, { material: mat(0xffffff, { map: TEX.globe(), r: 0.6 }), seg: 64, seg2: 48 }); scene.add(earth);
    const glow = sph(1.75, 0x7fb8ff, { material: basic(0x7fb8ff, { t: true, o: 0.12 }), cast: false }); scene.add(glow);
    const boxes = [];
    for (let i = 0; i < 9; i++) { const b = cardboardBox(0.42, 0.32, 0.36); scene.add(b); boxes.push(b); }
    return {
      update(s) {
        const t = s.t ?? 0; earth.rotation.y = t * 0.35;
        boxes.forEach((b, i) => {
          const a = t * 0.7 + (i * Math.PI * 2) / 9;
          b.position.set(Math.cos(a) * 2.35, Math.sin(a * 1.0 + i) * 0.35 + Math.sin(a) * 0.9, Math.sin(a) * 2.35 * 0.6);
          b.rotation.set(t * 0.8 + i, t * 0.6 + i * 2, 0);
          b.visible = s.boxes ?? true;
        });
      },
    };
  },
  gluelab(scene) {
    scene.background = new THREE.Color(0xcfe0dc);
    lights(scene, { sun: [-4, 7, 4], target: [0, 0, -2], sunI: 2.3, hemi: 1.0, env: 0.6 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.tiles("#e6e2d6", "#cfc9b8", [8, 7]), r: 0.6 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const wm = mat(0xffffff, { map: TEX.blocks("#a9cfc6", [4, 2]), r: 0.9 });
    add(scene, put(mesh(new THREE.BoxGeometry(16, 4.6, 0.2), wm), 0, 2.3, -3.4));
    add(scene, put(mesh(new THREE.BoxGeometry(0.2, 4.6, 12), wm), -4.4, 2.3, 1.0));
    const cal = plane(0.55, 0.69, mat(0xffffff, { map: TEX.calendar("1968"), r: 0.8 })); put(cal, -1.6, 2.1, -3.29); scene.add(cal); let calY = "1968";
    // refractometer (state.refr): base, column, eyepiece, two glass prisms; state.prism = open angle (0 = glued shut)
    const rf = new THREE.Group(); put(rf, 1.55, 0.97, -2.45, -0.35); scene.add(rf);
    add(rf, put(rbox(0.5, 0.1, 0.34, 0x3a3f48, { m: 0.5, r: 0.4 }), 0, 0.05, 0));
    add(rf, put(rbox(0.08, 0.42, 0.08, 0x4b5260, { m: 0.6 }), -0.14, 0.31, -0.08));
    const tube = cyl(0.035, 0.035, 0.34, 0x22262c, { m: 0.6 }); put(tube, -0.02, 0.5, -0.08, 0, 0, -1.0); rf.add(tube);
    add(rf, put(cyl(0.045, 0.045, 0.05, 0x111316), 0.13, 0.6, -0.08, 0, 0, -1.0));
    const glassP = mat(0xbfe6ff, { r: 0.05, m: 0.1, t: true, o: 0.75 });
    add(rf, put(rbox(0.22, 0.05, 0.16, 0, { material: glassP, rad: 0.008 }), 0.08, 0.13, 0.05));
    const hinge = new THREE.Group(); put(hinge, -0.03, 0.155, 0.05); rf.add(hinge);
    add(hinge, put(rbox(0.22, 0.05, 0.16, 0, { material: glassP, rad: 0.008 }), 0.11, 0.025, 0));
    add(hinge, put(rbox(0.24, 0.02, 0.18, 0x3a3f48, { m: 0.5 }), 0.11, 0.06, 0));
    // shelf with bottles
    add(scene, put(rbox(2.6, 0.05, 0.3, 0x8d6440), 1.1, 2.0, -3.15));
    const R = rng(41);
    for (let i = 0; i < 9; i++) { const c = [0x5aa7d6, 0xd6a35a, 0x7cc48a, 0xe07a6a][i % 4]; add(scene, put(cyl(0.07, 0.07, 0.18 + R() * 0.12, c, { r: 0.2, t: true, o: 0.8 }), 0.0 + i * 0.27, 2.12, -3.15)); }
    // bench
    const top = rbox(4.2, 0.1, 0.9, 0xffffff, { material: mat(0xffffff, { map: TEX.planks("#3c4a52", [2, 1]), r: 0.5 }), rad: 0.02 }); put(top, 0, 0.92, -2.55); scene.add(top);
    for (const x of [-2.0, 2.0]) for (const z of [-2.9, -2.2]) add(scene, put(rbox(0.08, 0.9, 0.08, 0x4b4f55, { m: 0.5 }), x, 0.45, z));
    // beakers
    const glass = mat(0xdff4ff, { r: 0.05, t: true, o: 0.35, side: THREE.DoubleSide });
    for (const [x, h, c] of [[-1.5, 0.26, 0x7cc48a], [-1.2, 0.2, 0x5aa7d6], [1.3, 0.3, 0xe0a85a]]) {
      add(scene, put(cyl(0.08, 0.08, h, 0, { material: glass, open: true, cast: false }), x, 0.97 + h / 2, -2.6));
      add(scene, put(cyl(0.075, 0.075, h * 0.55, c, { r: 0.2, cast: false }), x, 0.97 + h * 0.28, -2.6));
    }
    // glue jar
    const jar = new THREE.Group(); put(jar, -0.55, 0.97, -2.45); scene.add(jar);
    add(jar, put(cyl(0.13, 0.13, 0.26, 0, { material: glass, open: true, cast: false }), 0, 0.13, 0));
    add(jar, put(cyl(0.125, 0.125, 0.2, 0xf2efe4, { r: 0.3, cast: false }), 0, 0.1, 0));
    add(jar, put(cyl(0.14, 0.14, 0.04, 0x3a3f48, { r: 0.4 }), 0, 0.28, 0));
    add(jar, put(plane(0.2, 0.08, mat(0xffffff, { map: TEX.label("ADHESIVE", "#ffffff", "#2a62c9", 512, 200, "bold 90px Arial"), r: 0.6 })), 0, 0.12, 0.132));
    const stick = cyl(0.01, 0.01, 0.34, 0xc9a06a); put(stick, 0.04, 0.3, 0, 0, 0, -0.35); jar.add(stick);
    // test card on a stand + strip that peels (state.peel)
    const stand = new THREE.Group(); put(stand, 0.2, 0.97, -2.5); scene.add(stand);
    add(stand, put(rbox(0.5, 0.36, 0.02, 0xffffff, { r: 0.7 }), 0, 0.26, 0, 0, -0.12));
    add(stand, put(rbox(0.04, 0.3, 0.12, 0x4b4f55), 0, 0.12, -0.08));
    const strip = new THREE.Group(); put(strip, 0, 0.42, 0.03, 0, -0.12); stand.add(strip);
    const sm = plane(0.3, 0.22, mat(0xfff07a, { r: 0.8, side: THREE.DoubleSide })); put(sm, 0, -0.11, 0.005); strip.add(sm);
    // yellow scrap paper stack (state.stack)
    const stack = new THREE.Group(); put(stack, 1.0, 0.97, -2.4, 0.2); scene.add(stack);
    for (let k = 0; k < 14; k++) add(stack, put(rbox(0.36, 0.012, 0.28, [0xfff07a, 0xffe45c][k % 2], { r: 0.8 }), (R() - 0.5) * 0.03, 0.006 + k * 0.013, (R() - 0.5) * 0.03, (R() - 0.5) * 0.2));
    add(scene, put(plant(1.2), 3.4, 0, -2.6));
    return { update(s) { if (s.year && s.year !== calY) { calY = s.year; cal.material.map = TEX.calendar(s.year); cal.material.needsUpdate = true; } rf.visible = !!s.refr; hinge.rotation.set(0, 0, s.prism ?? 0.5); const p = s.peel ?? 0; strip.rotation.set(-0.12 - p * 1.1, 0, p * 0.7); strip.position.set(-p * 0.06, 0.42 - Math.max(0, p - 0.45) * 0.5, 0.03 + p * 0.06); stack.visible = !!s.stack; } };
  },

  church(scene) {
    scene.background = new THREE.Color(0xe9dcc6);
    lights(scene, { sun: [-3, 7, 4], target: [0, 0, -2], sunI: 2.0, hemi: 1.0, env: 0.6, sunColor: 0xffe8c8 });
    const fl = plane(16, 16, mat(0xffffff, { map: TEX.planks("#9a6a42", [5, 5]) })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const wm = mat(0xf1e6d0, { r: 0.9 });
    add(scene, put(mesh(new THREE.BoxGeometry(16, 6, 0.2), wm), 0, 3, -3.6));
    const glassTex = canvasTex(256, 512, (g, w, h) => {
      const cols = ["#d94a4a", "#3d7fd6", "#f2c84a", "#4aa86a", "#8a5ad6"]; const r = rng(5);
      for (let y = 0; y < 8; y++) for (let x = 0; x < 4; x++) { g.fillStyle = cols[Math.floor(r() * 5)]; g.fillRect(x * 64, y * 64, 64, 64); }
      g.strokeStyle = "#2a2a2a"; g.lineWidth = 6; for (let i = 0; i <= 8; i++) { g.beginPath(); g.moveTo(0, i * 64); g.lineTo(w, i * 64); g.stroke(); } for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, h); g.stroke(); }
    });
    for (const x of [-2.6, 0, 2.6]) {
      const win = plane(0.9, 1.9, mat(0xffffff, { map: glassTex, e: 0xffffff, ei: 0.0, emap: glassTex, r: 0.4 }));
      win.material.emissiveMap = glassTex; win.material.emissive = new THREE.Color(0xffffff); win.material.emissiveIntensity = 0.85;
      put(win, x, 2.9, -3.48); scene.add(win);
      add(scene, put(sph(0.45, 0xffffff, { material: mat(0xf2c84a, { e: 0xf2c84a, ei: 0.6 }), seg2: 12 }), x, 3.85, -3.52)).scale.set(1, 0.6, 0.1);
      add(scene, put(rbox(1.04, 0.08, 0.12, 0x6b4a30), x, 1.92, -3.45));
    }
    // choir pews (rows behind) and front pew
    const pew = (x, z, w = 3.0) => { const g = new THREE.Group(); put(g, x, 0, z); scene.add(g);
      add(g, put(rbox(w, 0.08, 0.42, 0x7a4a2a, { rad: 0.02 }), 0, 0.48, 0)); add(g, put(rbox(w, 0.55, 0.06, 0x7a4a2a, { rad: 0.02 }), 0, 0.78, -0.2));
      for (const dx of [-w / 2 + 0.06, w / 2 - 0.06]) add(g, put(rbox(0.08, 1.0, 0.5, 0x6b3f22, { rad: 0.02 }), dx, 0.5, -0.02)); return g; };
    pew(-1.8, -2.7); pew(1.8, -2.7); pew(-1.8, 1.4); pew(1.8, 1.4);
    // lectern with open hymnal
    const lec = new THREE.Group(); put(lec, 0, 0, -2.2); scene.add(lec);
    add(lec, put(rbox(0.12, 1.05, 0.12, 0x6b3f22), 0, 0.52, 0)); add(lec, put(rbox(0.5, 0.06, 0.4, 0x6b3f22), 0, 0.02, 0));
    const deskG = new THREE.Group(); put(deskG, 0, 1.08, 0, 0, 0.42); lec.add(deskG);
    add(deskG, put(rbox(0.66, 0.04, 0.48, 0x7a4a2a, { rad: 0.01 }), 0, 0, 0));
    const page = canvasTex(256, 360, (g, w, h) => { g.fillStyle = "#f8f2e2"; g.fillRect(0, 0, w, h); g.fillStyle = "#555";
      for (let i = 0; i < 5; i++) { for (let k = 0; k < 5; k++) g.fillRect(16, 40 + i * 64 + k * 7, w - 32, 1.5); for (let n = 0; n < 6; n++) g.fillRect(28 + n * 36, 42 + i * 64 + (n * 13 % 5) * 7, 8, 6); } });
    for (const side of [-1, 1]) { const pg = plane(0.28, 0.38, mat(0xffffff, { map: page, r: 0.9, side: THREE.DoubleSide })); put(pg, side * 0.145, 0.035, 0, side * 0.08, -Math.PI / 2); deskG.add(pg); }
    add(deskG, put(rbox(0.6, 0.02, 0.4, 0x8a2a2a), 0, 0.022, 0));
    const note = new THREE.Group(); put(note, 0.2, 0.04, -0.08); deskG.add(note);
    const nm = plane(0.1, 0.1, mat(0xfff07a, { r: 0.8, side: THREE.DoubleSide, e: 0xfff07a, ei: 0.15 })); put(nm, 0, 0, 0.05, 0, -Math.PI / 2); note.add(nm);
    const flower = new THREE.Group(); put(flower, 2.9, 0, -2.9); scene.add(flower); add(flower, put(plant(1.3), 0, 0, 0));
    return { update(s) { note.visible = !!s.note; note.rotation.x = -(s.peel ?? 0) * 1.3; note.position.y = 0.04 + (s.peel ?? 0) * 0.03; } };
  },

  store(scene) {
    scene.background = new THREE.Color(0xeef1f4);
    lights(scene, { sun: [-3, 7, 5], target: [0, 0, -2], sunI: 2.1, hemi: 1.1, env: 0.7 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.tiles("#f4f4f2", "#dcdcd8", [10, 8]), r: 0.35 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    add(scene, put(mesh(new THREE.BoxGeometry(16, 4.6, 0.2), mat(0xf6efe0, { r: 0.9 })), 0, 2.3, -3.5));
    add(scene, put(mesh(new THREE.BoxGeometry(16, 0.5, 0.06), mat(0x2a62c9, { r: 0.6 })), 0, 3.5, -3.38));
    const sign = new THREE.Group(); put(sign, 0, 2.9, -3.3); scene.add(sign);
    add(sign, rbox(2.7, 0.56, 0.08, 0xd9473e, { rad: 0.05 }));
    const SL = (x) => TEX.label(x, "#d9473e", "#ffffff", 1024, 220, "bold 104px Poppins, Arial");
    const signFace = add(sign, put(plane(2.56, 0.5, mat(0xffffff, { map: SL("PRESS 'N PEEL"), r: 0.6 })), 0, 0, 0.05)); let signTxt = "PRESS 'N PEEL";
    // shelf unit
    const shelf = new THREE.Group(); put(shelf, 0, 0, -3.0); scene.add(shelf);
    add(shelf, put(rbox(4.0, 2.2, 0.06, 0xd8dde3), 0, 1.1, -0.2));
    for (const y of [0.35, 0.85, 1.35, 1.85]) add(shelf, put(rbox(4.0, 0.05, 0.45, 0xc4ccd6), 0, y, 0));
    for (const x of [-2.0, 2.0]) add(shelf, put(rbox(0.06, 2.2, 0.45, 0xb0b8c4), x, 1.1, 0));
    const PN = 64, pads = new THREE.InstancedMesh(new THREE.BoxGeometry(0.2, 0.06, 0.2), mat(0xffffff, { r: 0.8 }), PN); pads.castShadow = true; shelf.add(pads);
    const dmy = new THREE.Object3D(), R = rng(9), PV = [];
    for (let i = 0; i < PN; i++) { const row = i % 4, col = Math.floor(i / 4); PV.push([-1.85 + col * 0.245, [0.35, 0.85, 1.35, 1.85][row] + 0.055, (R() - 0.5) * 0.08, R()]); pads.setColorAt(i, new THREE.Color([0xfff07a, 0xffe45c, 0xffd84a][i % 3])); }
    // sample table
    const table = new THREE.Group(); put(table, 0, 0, -1.2); scene.add(table);
    add(table, put(rbox(1.8, 0.06, 0.7, 0xffffff, { material: mat(0xffffff, { map: TEX.planks("#d8b48a", [2, 1]) }), rad: 0.02 }), 0, 0.78, 0));
    add(table, put(rbox(1.78, 0.6, 0.02, 0xd9473e), 0, 0.46, 0.34));
    add(table, put(plane(1.4, 0.3, mat(0xffffff, { map: TEX.label("FREE!", "#d9473e", "#ffffff"), r: 0.6 })), 0, 0.5, 0.36));
    for (let k = 0; k < 10; k++) add(table, put(rbox(0.2, 0.06, 0.2, [0xfff07a, 0xffe45c][k % 2], { r: 0.8 }), -0.6 + (k % 5) * 0.3, 0.84 + Math.floor(k / 5) * 0.065, (R() - 0.5) * 0.2, R() - 0.5));
    add(scene, put(plant(1.2), -3.4, 0, -2.8)); add(scene, put(plant(1.0), 3.4, 0, -2.8));
    const CN = 60, cans = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.1, 0.1, 0.2, 24), mat(0xffffff, { r: 0.45 }), CN); cans.castShadow = true; shelf.add(cans);
    const CV = []; for (let i = 0; i < CN; i++) { const row = i % 4, col = Math.floor(i / 4); CV.push([-1.82 + col * 0.26, [0.35, 0.85, 1.35, 1.85][row] + 0.125, 0.02, R()]); }
    const CC = [0xe2483d, 0xf2c230, 0x3d7fe2, 0xf3ecd9]; let cMode = -1;
    return {
      update(s) {
        const cm = s.color ? 1 : 0;
        if (cm !== cMode) { cMode = cm; for (let i = 0; i < CN; i++) cans.setColorAt(i, new THREE.Color(cm ? CC[(i + Math.floor(i / 4)) % 4] : 0xf3ecd9)); cans.instanceColor.needsUpdate = true; }
        const cs = s.cans ?? 0;
        for (let i = 0; i < CN; i++) { const [x, y, z, r] = CV[i]; dmy.position.set(x, y, z); dmy.rotation.set(0, 0, 0); dmy.scale.setScalar(r < cs ? 1 : 0.0001); dmy.updateMatrix(); cans.setMatrixAt(i, dmy.matrix); }
        cans.instanceMatrix.needsUpdate = true;
        if (s.label && s.label !== signTxt) { signTxt = s.label; signFace.material.map = SL(s.label); signFace.material.needsUpdate = true; }
        const st = s.stock ?? 1;
        for (let i = 0; i < PN; i++) { const [x, y, z, r] = PV[i]; dmy.position.set(x, y, z); dmy.rotation.set(0, (r - 0.5) * 0.3, 0); dmy.scale.setScalar(r < st ? 1 : 0.0001); dmy.updateMatrix(); pads.setMatrixAt(i, dmy.matrix); }
        pads.instanceMatrix.needsUpdate = true; table.visible = !!s.table;
      },
    };
  },

  parlor(scene) {
    // 1950s room: patterned wallpaper, coal stove, soot (state.soot 0..1), wiped clean bands (state.wipe 0..3) with a dough blob,
    // side table with a wallpaper-cleaner can (state.can), dough gets dirty while wiping.
    scene.background = new THREE.Color(0xefe3cf);
    lights(scene, { sun: [-3, 6, 5], target: [0, 0, -2], sunI: 2.1, hemi: 1.0, env: 0.6 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.planks("#9c6a42", [4, 4]) })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const REP = [7, 2.2];
    const paper = (rep) => canvasTex(256, 256, (g, w, h) => {
      g.fillStyle = "#efe0c0"; g.fillRect(0, 0, w, h);
      g.strokeStyle = "rgba(160,120,80,0.35)"; g.lineWidth = 3; for (const x of [0, w / 2]) { g.beginPath(); g.moveTo(x + 2, 0); g.lineTo(x + 2, h); g.stroke(); }
      for (const [x, y] of [[w / 4, h / 4], [3 * w / 4, 3 * h / 4]]) {
        g.fillStyle = "#c9695a"; for (let k = 0; k < 5; k++) { g.beginPath(); g.arc(x + Math.cos(k * 1.26) * 14, y + Math.sin(k * 1.26) * 14, 11, 0, 7); g.fill(); }
        g.fillStyle = "#f2c94c"; g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill();
        g.fillStyle = "#6f9a5a"; g.beginPath(); g.ellipse(x + 26, y + 22, 14, 6, 0.7, 0, 7); g.fill(); g.beginPath(); g.ellipse(x - 26, y + 22, 14, 6, -0.7, 0, 7); g.fill();
      }
    }, rep);
    const wallTex = paper(REP);
    add(scene, put(mesh(new THREE.BoxGeometry(14, 4.4, 0.2), mat(0xffffff, { map: wallTex, r: 0.85 })), 0, 2.2, -3.2));
    add(scene, put(rbox(14, 0.16, 0.05, 0x6d462c, { rad: 0.01 }), 0, 0.08, -3.08));
    add(scene, put(rbox(14, 0.06, 0.06, 0x6d462c, { rad: 0.01 }), 0, 0.95, -3.07));
    // picture
    add(scene, put(rbox(0.9, 0.7, 0.05, 0x6d462c, { rad: 0.02 }), -2.3, 2.3, -3.07));
    add(scene, put(plane(0.76, 0.56, mat(0xb9d4e4)), -2.3, 2.3, -3.04));
    // soot layer
    const sootA = canvasTex(512, 256, (g, w, h) => {
      g.fillStyle = "#000"; g.fillRect(0, 0, w, h); const r = rng(77);
      for (let i = 0; i < 90; i++) { const x = r() * w, y = r() * h * 0.9, rr = 20 + r() * 70; const gr = g.createRadialGradient(x, y, 0, x, y, rr);
        gr.addColorStop(0, "rgba(255,255,255,0.55)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(x - rr, y - rr, 2 * rr, 2 * rr); }
      const top = g.createLinearGradient(0, 0, 0, h); top.addColorStop(0, "rgba(255,255,255,0.6)"); top.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = top; g.fillRect(0, 0, w, h);
    }, [1, 1], false);
    const soot = plane(8, 3.4, mat(0x1e1a17, { t: true, o: 0, amap: sootA, dw: false, r: 1 })); put(soot, 0, 2.3, -3.085); scene.add(soot);
    // clean bands
    const BANDS = [2.05, 1.55, 1.05], BH = 0.5, X0 = -0.9, BW = 1.8;
    const bands = BANDS.map((y) => { const t = paper(REP); const m = plane(1, BH, mat(0xffffff, { map: t, r: 0.85 })); m.userData.y = y; scene.add(m); return m; });
    const blob = sph(0.12, 0xf3ecd9, { r: 0.9 }); blob.scale.set(1, 0.85, 0.5); scene.add(blob);
    // coal stove
    const st = new THREE.Group(); put(st, 2.4, 0, -2.5); scene.add(st);
    add(st, put(rbox(0.8, 0.9, 0.6, 0x24262b, { m: 0.5, r: 0.4, rad: 0.06 }), 0, 0.55, 0));
    add(st, put(rbox(0.9, 0.06, 0.7, 0x34373e, { m: 0.5, r: 0.4 }), 0, 1.02, 0));
    for (const x of [-0.32, 0.32]) for (const z of [-0.22, 0.22]) add(st, put(cyl(0.04, 0.05, 0.12, 0x24262b), x, 0.06, z));
    const grate = plane(0.4, 0.22, mat(0x2a0d05, { e: 0xff6a1a, ei: 1.0 })); put(grate, 0, 0.5, 0.305); st.add(grate);
    add(st, put(cyl(0.08, 0.08, 3.4, 0x2b2d33, { m: 0.5 }), 0, 2.7, -0.15));
    const fire = new THREE.PointLight(0xff8a3a, 2.5, 3, 1.6); fire.position.set(2.4, 0.5, -2.0); scene.add(fire);
    const bucket = cyl(0.17, 0.14, 0.3, 0x3c3f46, { m: 0.5 }); put(bucket, 1.65, 0.15, -2.4); scene.add(bucket);
    for (let k = 0; k < 7; k++) add(scene, put(sph(0.06, 0x121214, { r: 0.5, seg: 8, seg2: 6 }), 1.6 + (k % 3) * 0.06 - 0.05, 0.3 + Math.floor(k / 3) * 0.03, -2.42 + (k % 2) * 0.05));
    // armchair + side table with can
    const ac = 0x8a4a5a;
    add(scene, put(rbox(1.0, 0.45, 0.85, ac, { rad: 0.1, r: 0.9 }), -2.5, 0.4, -2.4));
    add(scene, put(rbox(1.0, 0.85, 0.25, ac, { rad: 0.1, r: 0.9 }), -2.5, 0.85, -2.8));
    for (const x of [-3.0, -2.0]) add(scene, put(rbox(0.2, 0.6, 0.85, ac, { rad: 0.08, r: 0.9 }), x, 0.5, -2.4));
    const tab = new THREE.Group(); put(tab, 0.9, 0, -2.3); scene.add(tab);
    add(tab, put(cyl(0.32, 0.32, 0.04, 0x6d462c), 0, 0.7, 0)); add(tab, put(cyl(0.04, 0.05, 0.68, 0x6d462c), 0, 0.34, 0));
    const can = new THREE.Group(); put(can, 0, 0.72, 0.05); tab.add(can);
    add(can, put(cyl(0.11, 0.11, 0.2, 0xd8dde3, { m: 0.6, r: 0.3 }), 0, 0.1, 0));
    add(can, put(cyl(0.112, 0.112, 0.1, 0x2a62c9, { r: 0.5 }), 0, 0.1, 0));
    add(can, put(plane(0.17, 0.08, mat(0xffffff, { map: TEX.label("KUTOL", "#2a62c9", "#ffffff", 512, 220, "bold 140px Arial"), r: 0.6 })), 0, 0.1, 0.114));
    const dcan = new THREE.Group(); put(dcan, 0.25, 0.72, 0.0); tab.add(dcan);
    const scope = new THREE.Group(); put(scope, 0, 0.72, 0, -0.5); tab.add(scope); scope.visible = false;
    add(scope, put(rbox(0.22, 0.03, 0.18, 0x2a2d33, { rad: 0.01 }), 0, 0.015, 0));
    add(scope, put(rbox(0.05, 0.28, 0.05, 0x2a2d33, { rad: 0.01 }), -0.07, 0.16, 0, 0, 0, -0.15));
    add(scope, put(rbox(0.14, 0.015, 0.12, 0x3a3d44), 0.02, 0.12, 0));
    add(scope, put(cyl(0.028, 0.028, 0.24, 0x3c4048, { m: 0.6, r: 0.3 }), 0.0, 0.3, 0, 0, 0, 0.35));
    add(scope, put(cyl(0.018, 0.018, 0.06, 0xb0b6bf, { m: 0.8 }), 0.04, 0.17, 0, 0, 0, 0.35));
    add(scope, put(cyl(0.03, 0.03, 0.05, 0x111111), -0.045, 0.43, 0, 0, 0, 0.35));
    add(dcan, put(sph(0.09, 0xf3ecd9, { r: 0.9 }), 0, 0.06, 0)); dcan.children[0].scale.set(1, 0.6, 1);
    return {
      update(s) {
        soot.material.opacity = (s.soot ?? 0) * 0.92;
        const w = s.wipe ?? 0;
        bands.forEach((b, k) => {
          const f = Math.max(0, Math.min(1, w - k)); b.visible = f > 0.001 && (s.soot ?? 0) > 0;
          const bw = Math.max(0.001, f * BW); b.scale.set(bw, 1, 1); b.position.set(X0 + bw / 2, b.userData.y, -3.08);
          const t = b.material.map; t.repeat.set(REP[0] * bw / 14, REP[1] * BH / 4.4); t.offset.set(REP[0] * (X0 + 7) / 14, REP[1] * (b.userData.y - BH / 2) / 4.4);
        });
        const k = Math.min(2, Math.floor(w)), f = Math.max(0, Math.min(1, w - k));
        blob.visible = !!s.blob; blob.position.set(X0 + f * BW, BANDS[k], -3.0);
        const d = Math.min(1, w / 3) * 0.55; blob.material.color.setRGB(0.95 - d, 0.92 - d, 0.85 - d * 0.9);
        can.visible = !!s.can; dcan.visible = !!s.can;
        scope.visible = !!s.scope;
        grate.material.emissiveIntensity = s.fire ?? 1; fire.intensity = 2.5 * (s.fire ?? 1);
      },
    };
  },

  coin(scene) {
    // one big coin standing on a desk.  state: face "old"|"new", ridges 0..1, clip 0..1 (flat shaved edge on the right),
    // spin (rad), shave (falling silver slivers), pair (penny next to a dime-size coin), x/y offset.
    scene.background = new THREE.Color(0x2b3550);
    lights(scene, { sun: [-3, 5, 5], target: [0, 1, 0], sunI: 2.6, hemi: 0.9, env: 1.0, box: 4 });
    const bg = canvasTex(64, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#26304a"); gr.addColorStop(1, "#56688f"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
    backdrop(scene, bg, -8, 40, 24, 4);
    const desk = plane(14, 10, mat(0xffffff, { map: TEX.planks("#6e4a2e", [3, 3]) })); put(desk, 0, 0, -1, 0, -Math.PI / 2); scene.add(desk);
    const faceTex = (kind) => canvasTex(1024, 1024, (g, w, h) => {
      const silver = kind === "old";
      const gr = g.createRadialGradient(w * 0.4, h * 0.35, 50, w / 2, h / 2, w * 0.55);
      gr.addColorStop(0, silver ? "#f4f6f8" : "#e9ecef"); gr.addColorStop(1, silver ? "#9ea6b0" : "#8e959e"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.strokeStyle = "rgba(60,64,72,0.55)"; g.lineWidth = 10; g.beginPath(); g.arc(w / 2, h / 2, w * 0.44, 0, 7); g.stroke();
      if (silver) { g.setLineDash([6, 14]); g.lineWidth = 8; g.beginPath(); g.arc(w / 2, h / 2, w * 0.47, 0, 7); g.stroke(); g.setLineDash([]); }
      // profile bust
      g.fillStyle = "rgba(70,74,84,0.55)";
      g.beginPath(); g.ellipse(w * 0.5, h * 0.46, w * 0.15, h * 0.18, 0, 0, 7); g.fill();
      g.beginPath(); g.moveTo(w * 0.36, h * 0.47); g.lineTo(w * 0.31, h * 0.5); g.lineTo(w * 0.36, h * 0.53); g.fill();
      g.beginPath(); g.ellipse(w * 0.52, h * 0.7, w * 0.17, h * 0.07, 0, 0, 7); g.fill();
      if (silver) for (let k = 0; k < 7; k++) { g.beginPath(); g.arc(w * (0.57 + (k % 2) * 0.04), h * (0.33 + k * 0.05), w * 0.04, 0, 7); g.fill(); }
      g.fillStyle = "rgba(50,54,62,0.8)"; g.font = `bold ${silver ? 92 : 100}px Georgia, serif`; g.textAlign = "center";
      g.save(); g.translate(w / 2, h / 2);
      const txt = silver ? "GVLIELMVS · III · DEI · GRA" : "LIBERTY", R0 = w * 0.36, span = silver ? 4.2 : 1.6;
      for (let i = 0; i < txt.length; i++) { const a = -Math.PI / 2 - span / 2 + (i + 0.5) * span / txt.length; g.save(); g.rotate(a + Math.PI / 2); g.fillText(txt[i], 0, -R0); g.restore(); }
      g.restore();
      g.font = "bold 96px Georgia, serif"; g.fillText(silver ? "1696" : "2026", w / 2, h * 0.9);
      noise(g, w, h, 6000, 0.05, silver ? 3 : 4);
    }, [0.5, 0.5]);
    const FT = { old: faceTex("old"), new: faceTex("new") }; for (const k in FT) FT[k].offset.set(0.5, 0.5);
    const faceM = mat(0xffffff, { map: FT.old, m: 0.75, r: 0.32 }), sideM = mat(0xc9ced6, { m: 0.85, r: 0.3 });
    const coin = new THREE.Group(); put(coin, 0, 1.15, 0); scene.add(coin);
    let body = null, lastClip = -1;
    const build = (clip) => {
      const xc = 1.0 - clip * 0.24, sh = new THREE.Shape();
      for (let i = 0; i <= 96; i++) { const a = (i / 96) * Math.PI * 2; const x = Math.min(Math.cos(a), xc), y = Math.sin(a); if (i === 0) sh.moveTo(x, y); else sh.lineTo(x, y); }
      const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.12, bevelEnabled: true, bevelThickness: 0.015, bevelSize: 0.015, bevelSegments: 2, curveSegments: 1 });
      geo.translate(0, 0, -0.06);
      if (body) { coin.remove(body); body.geometry.dispose(); }
      body = mesh(geo, [faceM, sideM]); coin.add(body);
    };
    build(0);
    const NR = 119, rid = new THREE.InstancedMesh(new THREE.BoxGeometry(0.03, 0.028, 0.13), sideM, NR); rid.castShadow = true; coin.add(rid);
    const dmy = new THREE.Object3D();
    // shavings
    const NS = 26, shv = new THREE.InstancedMesh(new THREE.BoxGeometry(0.06, 0.012, 0.03), mat(0xe3e7ec, { m: 0.9, r: 0.25 }), NS); scene.add(shv);
    const SR = rng(31), SP = []; for (let i = 0; i < NS; i++) SP.push([SR(), SR(), SR()]);
    // penny for the pair shot
    const penny = new THREE.Group(); put(penny, 1.05, 1.0, 0); scene.add(penny);
    add(penny, put(cyl(0.95, 0.95, 0.12, 0xb86a3c, { m: 0.8, r: 0.35, seg: 64 }), 0, 0, 0, 0, Math.PI / 2));
    const pf = plane(1.6, 1.6, mat(0xffffff, { map: canvasTex(512, 512, (g, w, h) => { g.fillStyle = "#b86a3c"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(90,40,20,0.5)"; g.beginPath(); g.ellipse(w * 0.5, h * 0.46, 80, 100, 0, 0, 7); g.fill(); g.font = "bold 54px Georgia"; g.textAlign = "center"; g.fillText("ONE CENT", w / 2, h * 0.86); noise(g, w, h, 3000, 0.06, 9); }), m: 0.7, r: 0.4, t: true, amap: canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#000"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; g.beginPath(); g.arc(w / 2, h / 2, w / 2 - 2, 0, 7); g.fill(); }, [1, 1], false) }));
    put(pf, 0, 0, 0.065); penny.add(pf);
    return {
      update(s) {
        const t = s.t ?? 0, clip = Math.round((s.clip ?? 0) * 50) / 50;
        if (clip !== lastClip) { build(clip); lastClip = clip; }
        faceM.map = FT[s.face === "new" ? "new" : "old"];
        const pair = !!s.pair, sc = pair ? 0.9 : 1;
        coin.position.set(pair ? -1.05 : (s.x ?? 0), 1.15 + (s.y ?? 0) - (pair ? 0.15 : 0), 0); coin.scale.setScalar(sc);
        coin.rotation.set(0, s.spin ?? 0, 0);
        const xc = 1.0 - clip * 0.24, rk = s.ridges ?? 0;
        for (let i = 0; i < NR; i++) {
          const a = (i / NR) * Math.PI * 2, x = Math.cos(a), y = Math.sin(a);
          const on = rk > 0 && x * 1.01 < xc && (i / NR) < rk * 1.0001;
          dmy.position.set(x * 1.0, y * 1.0, 0); dmy.rotation.set(0, 0, a); dmy.scale.setScalar(on ? 1 : 0.0001); dmy.updateMatrix(); rid.setMatrixAt(i, dmy.matrix);
        }
        rid.instanceMatrix.needsUpdate = true;
        const sv = s.shave ?? 0;
        for (let i = 0; i < NS; i++) {
          const [a, b, c] = SP[i], u = (t * 0.9 + a) % 1;
          dmy.position.set(coin.position.x + xc * sc + 0.05 + b * 0.15, 1.15 + (c - 0.5) * 0.8 - u * 1.2, 0.1); dmy.rotation.set(u * 6 + a * 3, b * 4, u * 5);
          dmy.scale.setScalar(sv > 0 && coin.position.y - u * 1.2 > 0.05 ? 1 : 0.0001); dmy.updateMatrix(); shv.setMatrixAt(i, dmy.matrix);
        }
        shv.instanceMatrix.needsUpdate = true;
        penny.visible = pair;
      },
    };
  },

  oldtown(scene) {
    // 1690s street: timber-framed houses, cobbles, bakery stall (state.stall), hanging sign (state.label), lamp.
    scene.background = new THREE.Color(0xbcd6ea);
    lights(scene, { sun: [-4, 7, 5], target: [0, 0, -2], sunI: 2.3, hemi: 1.0, env: 0.6, box: 9 });
    const cob = canvasTex(512, 512, (g, w, h) => { g.fillStyle = "#8d8476"; g.fillRect(0, 0, w, h); const r = rng(5);
      for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = hexShade("#a79e8f", 0.85 + r() * 0.3); g.beginPath(); g.ellipse(x * 64 + 32 + (y % 2) * 16, y * 64 + 32, 27, 24, r(), 0, 7); g.fill(); } }, [8, 7]);
    const fl = plane(20, 14, mat(0xffffff, { map: cob, r: 0.9 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const beam = 0x5a3b24, plaster = [0xf3ead6, 0xeedfc4, 0xf6efe2, 0xe9dcc0];
    for (let i = 0; i < 4; i++) {
      const x = -5.4 + i * 3.6, hz = 4.6 + (i % 2) * 0.6, g = new THREE.Group(); put(g, x, 0, -3.6); scene.add(g);
      add(g, put(rbox(3.5, hz, 1.2, plaster[i], { rad: 0.02, r: 0.95 }), 0, hz / 2, 0));
      for (const bx of [-1.7, -0.6, 0.6, 1.7]) add(g, put(rbox(0.12, hz, 0.06, beam), bx, hz / 2, 0.61));
      for (const by of [0.15, hz * 0.5, hz - 0.1]) add(g, put(rbox(3.5, 0.12, 0.06, beam), 0, by, 0.62));
      for (const d of [-1, 1]) add(g, put(rbox(0.1, 1.6, 0.06, beam), d * 1.15, hz * 0.75, 0.62, 0, 0, d * 0.6));
      const roof = mesh(new THREE.CylinderGeometry(0.01, 1.4, 3.7, 4, 1), mat(0x8e3b2c, { r: 0.8 })); put(roof, 0, hz + 0.7, 0, Math.PI / 4, 0, Math.PI / 2); roof.scale.set(1, 1, 0.55); g.add(roof);
      for (const wx of [-1.15, 1.15]) { add(g, put(rbox(0.7, 0.8, 0.05, 0x2f4a66, { r: 0.2, m: 0.3 }), wx, hz * 0.32 + 0.6, 0.63)); add(g, put(rbox(0.8, 0.08, 0.1, beam), wx, hz * 0.32 + 0.18, 0.64)); }
      add(g, put(rbox(0.9, 1.7, 0.06, 0x6b4426, { rad: 0.02 }), 0, 0.85, 0.63));
    }
    // hanging sign on the second house
    const sg = new THREE.Group(); put(sg, 1.6, 2.6, -2.75); scene.add(sg);
    add(sg, put(rbox(1.5, 0.06, 0.06, 0x2a2a2a, { m: 0.6 }), 0, 0.45, 0));
    for (const x of [-0.5, 0.5]) add(sg, put(cyl(0.01, 0.01, 0.3, 0x2a2a2a), x, 0.3, 0));
    const SL = (x) => TEX.label(x, "#2c3e63", "#f2d27a", 1024, 300, "bold 120px Georgia, serif");
    const board = add(sg, put(rbox(1.7, 0.5, 0.06, 0x2c3e63, { rad: 0.03 }), 0, 0, 0));
    const face = add(sg, put(plane(1.6, 0.45, mat(0xffffff, { map: SL("BAKERY"), r: 0.7 })), 0, 0, 0.035)); let txt = "BAKERY";
    // bakery stall
    const stall = new THREE.Group(); put(stall, -1.5, 0, -1.9); scene.add(stall);
    add(stall, put(rbox(2.0, 0.08, 0.8, 0x8a5c3a), 0, 0.95, 0));
    add(stall, put(rbox(2.0, 0.85, 0.05, 0x7a4f30), 0, 0.5, 0.38));
    for (const x of [-0.95, 0.95]) add(stall, put(rbox(0.07, 2.2, 0.07, 0x6b4426), x, 1.1, 0.35));
    const aw = canvasTex(256, 64, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#ffffff" : "#c8423a"; g.fillRect(i * w / 8, 0, w / 8, h); } });
    add(stall, put(plane(2.2, 0.9, mat(0xffffff, { map: aw, side: THREE.DoubleSide })), 0, 2.15, 0.1, 0, -1.0));
    for (let k = 0; k < 7; k++) { const b = mesh(new THREE.CapsuleGeometry(0.09, 0.22, 6, 12), mat(0xc98a45, { r: 0.8 })); put(b, -0.75 + k * 0.25, 1.08, (k % 2) * 0.2 - 0.1, 0.3 * k, 0, Math.PI / 2); stall.add(b); }
    add(scene, put(plant(1.0), 4.0, 0, -2.8));
    return {
      update(s) {
        if (s.label && s.label !== txt) { txt = s.label; face.material.map = SL(s.label); face.material.needsUpdate = true; }
        stall.visible = s.stall ?? true;
      },
    };
  },

  tvstudio(scene) {
    // 1950s live TV stage: curtain, spotlights, ON AIR sign, studio camera, metal bar on a cable (state.lift 0..1 raises it).
    scene.background = new THREE.Color(0x14141c);
    lights(scene, { sun: [-2, 7, 5], target: [0, 1, -1], sunI: 2.2, hemi: 0.6, env: 0.5, box: 6 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.planks("#4a3a32", [5, 5]), r: 0.5 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const cur = canvasTex(512, 256, (g, w, h) => { for (let i = 0; i < 32; i++) { const gr = g.createLinearGradient(i * 16, 0, i * 16 + 16, 0); gr.addColorStop(0, "#5e0f17"); gr.addColorStop(0.5, "#b3242f"); gr.addColorStop(1, "#5e0f17"); g.fillStyle = gr; g.fillRect(i * 16, 0, 16, h); } }, [3, 1]);
    add(scene, put(plane(16, 6, mat(0xffffff, { map: cur, r: 0.9 })), 0, 3, -3.4));
    add(scene, put(rbox(6, 0.3, 3, 0x2a2a34, { rad: 0.04 }), 0, 0.15, -1.6));
    const sign = new THREE.Group(); put(sign, 0, 3.6, -3.3); scene.add(sign);
    add(sign, rbox(1.8, 0.5, 0.1, 0x1a1a1a, { rad: 0.05 }));
    add(sign, put(plane(1.6, 0.38, mat(0xffffff, { map: TEX.label("ON AIR", "#d32f2f", "#ffffff", 1024, 256, "bold 150px Arial"), e: 0xff5555, ei: 0.5 })), 0, 0, 0.06));
    for (const x of [-2.6, 2.6]) {
      add(scene, put(cyl(0.04, 0.04, 4, 0x222222, { m: 0.6 }), x, 2, -2.9));
      const sp = mesh(new THREE.ConeGeometry(0.9, 3.4, 32, 1, true), basic(0xfff3c4, { t: true, o: 0.09, side: THREE.DoubleSide }), false); put(sp, x * 0.6, 2.6, -1.4, 0, 0, x > 0 ? -0.35 : 0.35); scene.add(sp);
      const L = new THREE.SpotLight(0xfff0d0, 30, 12, 0.5, 0.5, 1.2); L.position.set(x, 4.5, 1.5); L.target.position.set(0, 0.5, -1.6); scene.add(L, L.target);
    }
    // studio camera
    const cam = new THREE.Group(); put(cam, -2.8, 0, 0.4, 0.5); scene.add(cam);
    for (let k = 0; k < 3; k++) add(cam, put(cyl(0.02, 0.02, 1.3, 0x333333, { m: 0.6 }), Math.cos(k * 2.1) * 0.25, 0.6, Math.sin(k * 2.1) * 0.25, 0, Math.sin(k * 2.1) * 0.2, -Math.cos(k * 2.1) * 0.2));
    add(cam, put(rbox(0.45, 0.4, 0.7, 0x55595f, { m: 0.5, rad: 0.04 }), 0, 1.35, 0));
    add(cam, put(cyl(0.09, 0.09, 0.25, 0x111111, { m: 0.6 }), 0, 1.35, 0.45, 0, Math.PI / 2));
    // hoist: cable + metal bar
    const bar = new THREE.Group(); scene.add(bar);
    add(bar, put(cyl(0.035, 0.035, 1.6, 0xc9ced6, { m: 0.9, r: 0.25 }), 0, 0, 0, 0, 0, Math.PI / 2));
    const cable = cyl(0.012, 0.012, 1, 0x888888, { m: 0.6 }); scene.add(cable);
    const drop = sph(0.03, 0xeef8ff, { r: 0.05, t: true, o: 0.8 }); scene.add(drop);
    return {
      update(s) {
        const y = 2.05 + (s.lift ?? 0) * 0.9;
        put(bar, 0, y, -1.2); const top = 5.5; cable.scale.set(1, top - y, 1); put(cable, 0, (top + y) / 2, -1.2);
        drop.visible = !!s.drop; put(drop, 0, y + 0.04, -1.16);
      },
    };
  },

  jeans(scene) {
    // close-up of a pair of jeans hanging on a plank wall: copper rivets at the pocket corners (state.rivets 0..1),
    // crotch rivet at the base of the fly (state.crotch 0..1), torn pocket corner (state.rip 0/1), worn 1870s look (state.old).
    scene.background = new THREE.Color(0xd9c7a8);
    lights(scene, { sun: [-2.5, 5, 6], target: [0, 1.6, -1], sunI: 2.3, hemi: 1.0, env: 0.7, box: 5 });
    add(scene, put(plane(14, 8, mat(0xffffff, { map: TEX.planks("#a7794f", [3, 4]), r: 0.85 })), 0, 2.5, -1.25));
    const fl = plane(14, 10, mat(0xffffff, { map: TEX.planks("#8b5e3c", [4, 4]) })); put(fl, 0, 0, 1, 0, -Math.PI / 2); scene.add(fl);
    const W = 2.4, H = 3.4, Y0 = 3.3;            // panel top edge at Y0 (waistband), centre x = 0, z = -1.1
    const U = (u, v) => [(u - 0.5) * W, Y0 - v * H];
    const RIV = [[0.315, 0.1], [0.045, 0.33], [0.685, 0.1], [0.955, 0.33], [0.705, 0.115], [0.84, 0.115]];
    const CROTCH = [0.5, 0.415];
    const jeansTex = (rip, old) => canvasTex(1024, 1452, (g, w, h) => {
      const base = old ? "#2f4a78" : "#34558c", dark = old ? "#243a60" : "#27426f", st = "#e0a03a";
      // silhouette: waist + two legs
      g.fillStyle = base; g.beginPath();
      g.moveTo(0, 0); g.lineTo(w, 0); g.lineTo(w * 1.0, h * 0.5); g.lineTo(w * 0.98, h); g.lineTo(w * 0.54, h); g.lineTo(w * 0.5, h * 0.44);
      g.lineTo(w * 0.46, h); g.lineTo(w * 0.02, h); g.lineTo(0, h * 0.5); g.closePath(); g.fill();
      // twill lines
      g.save(); g.clip(); g.strokeStyle = "rgba(255,255,255,0.06)"; g.lineWidth = 2;
      for (let i = -h; i < w; i += 9) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i + h * 0.6, h); g.stroke(); }
      noise(g, w, h, 26000, 0.08, 3); noise(g, w, h, 9000, 0.07, 4, false);
      if (old) { const r = rng(8); for (let i = 0; i < 40; i++) { g.fillStyle = "rgba(200,215,235,0.10)"; g.beginPath(); g.ellipse(r() * w, h * 0.5 + r() * h * 0.5, 30 + r() * 60, 10 + r() * 20, 0, 0, 7); g.fill(); } }
      g.restore();
      const stitch = (pts, col = st, lw = 5) => { g.save(); g.setLineDash([16, 9]); g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); pts.forEach(([u, v], i) => i ? g.lineTo(u * w, v * h) : g.moveTo(u * w, v * h)); g.stroke(); g.restore(); };
      // waistband
      g.fillStyle = dark; g.fillRect(0, 0, w, h * 0.07); stitch([[0, 0.012], [1, 0.012]]); stitch([[0, 0.062], [1, 0.062]]);
      for (const u of [0.12, 0.36, 0.64, 0.88]) { g.fillStyle = dark; g.fillRect(u * w - 22, -4, 44, h * 0.095); stitch([[u - 0.016, 0.01], [u - 0.016, 0.085]], st, 3); stitch([[u + 0.016, 0.01], [u + 0.016, 0.085]], st, 3); }
      // button
      g.fillStyle = "#b8bcc4"; g.beginPath(); g.arc(w * 0.5, h * 0.035, 30, 0, 7); g.fill(); g.strokeStyle = "#6c717a"; g.lineWidth = 5; g.stroke();
      // fly (J-stitch)
      g.strokeStyle = "rgba(0,0,0,0.35)"; g.lineWidth = 4; g.beginPath(); g.moveTo(w * 0.5, h * 0.07); g.lineTo(w * 0.5, h * 0.4); g.stroke();
      stitch([[0.56, 0.075], [0.56, 0.36], [0.545, 0.395], [0.505, 0.41]]);
      // front pockets (opening curve) + coin pocket
      for (const sd of [-1, 1]) {
        const P = (u, v) => [0.5 + sd * (u - 0.5), v];
        const curve = []; for (let i = 0; i <= 20; i++) { const k = i / 20; curve.push(P(0.69 + 0.265 * Math.pow(k, 1.6), 0.075 + 0.255 * Math.sin(k * Math.PI / 2))); }
        g.fillStyle = "rgba(0,0,0,0.28)"; g.beginPath(); curve.forEach(([u, v], i) => i ? g.lineTo(u * w, v * h) : g.moveTo(u * w, v * h)); g.lineTo(P(1, 0.075)[0] * w, h * 0.075); g.closePath(); g.fill();
        g.strokeStyle = "rgba(0,0,0,0.45)"; g.lineWidth = 5; g.beginPath(); curve.forEach(([u, v], i) => i ? g.lineTo(u * w, v * h) : g.moveTo(u * w, v * h)); g.stroke();
        stitch(curve.map(([u, v]) => [u + sd * -0.012, v + 0.012]));
      }
      g.fillStyle = base; g.fillRect(w * 0.7, h * 0.115, w * 0.14, h * 0.105);
      stitch([[0.7, 0.115], [0.7, 0.22], [0.84, 0.22], [0.84, 0.115]], st, 4); stitch([[0.7, 0.125], [0.84, 0.125]], st, 4);
      // side seams + inseams
      stitch([[0.008, 0.33], [0.02, 1]], st, 4); stitch([[0.992, 0.33], [0.98, 1]], st, 4);
      if (rip) {
        // torn pocket corner on the left: dark gap + frayed threads
        g.fillStyle = "#121722"; g.beginPath(); g.moveTo(w * 0.03, h * 0.3); g.quadraticCurveTo(w * 0.1, h * 0.36, w * 0.06, h * 0.43); g.quadraticCurveTo(w * 0.02, h * 0.38, w * 0.03, h * 0.3); g.fill();
        g.strokeStyle = "#dfe6f2"; g.lineWidth = 3; const r = rng(4);
        for (let i = 0; i < 18; i++) { const v = 0.31 + r() * 0.11, u = 0.03 + r() * 0.05; g.beginPath(); g.moveTo(u * w, v * h); g.lineTo((u + (r() - 0.5) * 0.04) * w, (v + r() * 0.02) * h); g.stroke(); }
      }
    }, [1, 1]);
    const alpha = canvasTex(256, 363, (g, w, h) => { g.fillStyle = "#000"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; g.beginPath();
      g.moveTo(0, 0); g.lineTo(w, 0); g.lineTo(w, h * 0.5); g.lineTo(w * 0.98, h); g.lineTo(w * 0.54, h); g.lineTo(w * 0.5, h * 0.44); g.lineTo(w * 0.46, h); g.lineTo(w * 0.02, h); g.lineTo(0, h * 0.5); g.closePath(); g.fill(); }, [1, 1], false);
    const TX = {}; const tex = (rip, old) => (TX[`${rip}${old}`] ??= jeansTex(rip, old));
    const panelM = mat(0xffffff, { map: tex(0, 0), r: 0.95, t: true, amap: alpha });
    const panel = plane(W, H, panelM, true); put(panel, 0, Y0 - H / 2, -1.1); scene.add(panel);
    // hanger hooks
    for (const x of [-0.9, 0.9]) add(scene, put(cyl(0.03, 0.03, 0.25, 0x3a3a3a, { m: 0.7 }), x, Y0 + 0.05, -1.15, 0, Math.PI / 2));
    // rivets
    const rivM = mat(0xc77a45, { m: 0.85, r: 0.28 });
    const mk = ([u, v]) => { const g = new THREE.Group(); const [x, y] = U(u, v); put(g, x, y, -1.08); scene.add(g);
      const d = sph(0.045, 0, { material: rivM, seg: 24, seg2: 12 }); d.scale.set(1, 1, 0.45); g.add(d);
      add(g, put(cyl(0.055, 0.055, 0.008, 0, { material: rivM }), 0, 0, -0.005, 0, Math.PI / 2)); return g; };
    const rivs = RIV.map(mk), crotch = mk(CROTCH);
    let cur = "00";
    return {
      update(s) {
        const k = `${s.rip ? 1 : 0}${s.old ? 1 : 0}`; if (k !== cur) { cur = k; panelM.map = tex(s.rip ? 1 : 0, s.old ? 1 : 0); panelM.needsUpdate = true; }
        const rv = s.rivets ?? 1;
        rivs.forEach((g, i) => { const f = Math.max(0, Math.min(1, rv * RIV.length - i)); g.visible = f > 0.01; g.scale.setScalar(Math.max(0.01, f)); });
        const c = s.crotch ?? 0; crotch.visible = c > 0.01; crotch.scale.setScalar(Math.max(0.01, c));
      },
    };
  },

  tailor(scene) {
    // 1870s tailor shop in Reno: plank walls, shelves with fabric bolts, counter with a box of copper rivets (state.box),
    // horse blanket with riveted straps on a sawhorse (state.blanket), shop sign (state.label), pants on the counter (state.pants).
    scene.background = new THREE.Color(0xe8d9bd);
    lights(scene, { sun: [-3, 6, 5], target: [0, 0.8, -2], sunI: 2.2, hemi: 1.0, env: 0.6, box: 8 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.planks("#8f6340", [4, 4]) })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    add(scene, put(mesh(new THREE.BoxGeometry(14, 4.6, 0.2), mat(0xffffff, { map: TEX.planks("#b58a5e", [5, 2]), r: 0.85 })), 0, 2.3, -3.3));
    add(scene, put(rbox(14, 0.14, 0.06, 0x5e3d24, { rad: 0.01 }), 0, 0.07, -3.17));
    // window
    add(scene, put(rbox(1.5, 1.3, 0.08, 0x5e3d24, { rad: 0.02 }), -2.6, 2.2, -3.18));
    add(scene, put(plane(1.34, 1.14, basic(0xcfe6f5)), -2.6, 2.2, -3.13));
    add(scene, put(rbox(0.05, 1.2, 0.04, 0x5e3d24), -2.6, 2.2, -3.11)); add(scene, put(rbox(1.36, 0.05, 0.04, 0x5e3d24), -2.6, 2.2, -3.11));
    // shelves with fabric bolts
    const COLS = [0x2f4a78, 0x8a6a45, 0xd8cdb4, 0x3d5c3a, 0x6b2e2e, 0x34558c, 0xc9b48a];
    for (let r = 0; r < 3; r++) {
      add(scene, put(rbox(2.6, 0.06, 0.5, 0x6b4426), 0.6, 1.0 + r * 0.7, -3.0));
      for (let i = 0; i < 6; i++) add(scene, put(rbox(0.36, 0.42, 0.44, COLS[(i + r * 2) % COLS.length], { rad: 0.06, r: 0.95 }), -0.5 + i * 0.43, 1.24 + r * 0.7, -2.98));
    }
    // sign
    const SL = (x) => TEX.label(x, "#3b2a1a", "#f2d27a", 1024, 260, "bold 110px Georgia, serif");
    const face = add(scene, put(plane(2.0, 0.5, mat(0xffffff, { map: SL("J. DAVIS · TAILOR"), r: 0.7 })), 0.6, 3.35, -3.18)); let txt = "J. DAVIS · TAILOR";
    // counter
    const ct = new THREE.Group(); put(ct, -0.2, 0, -1.9); scene.add(ct);
    add(ct, put(rbox(2.6, 0.08, 0.9, 0x7a4f30), 0, 1.0, 0)); add(ct, put(rbox(2.5, 0.95, 0.8, 0x6b4426, { rad: 0.02 }), 0, 0.5, 0));
    const pants = new THREE.Group(); put(pants, 0.35, 1.05, 0.05); ct.add(pants);
    add(pants, put(rbox(0.7, 0.04, 0.55, 0x2f4a78, { r: 0.95 }), 0, 0, 0)); add(pants, put(rbox(0.3, 0.04, 0.5, 0x2f4a78, { r: 0.95 }), -0.15, 0.03, 0.02, 0.2));
    add(ct, put(cyl(0.03, 0.03, 0.06, 0xd6d0c4), 0.95, 1.08, 0.1)); add(ct, put(cyl(0.035, 0.035, 0.07, 0xc8423a), 1.05, 1.08, -0.05));
    // scissors
    add(ct, put(rbox(0.32, 0.015, 0.04, 0x9aa0a8, { m: 0.8 }), -0.6, 1.05, 0.15, 0.4)); add(ct, put(rbox(0.32, 0.015, 0.04, 0x9aa0a8, { m: 0.8 }), -0.6, 1.055, 0.15, -0.3));
    // rivet box
    const box = new THREE.Group(); put(box, -0.95, 1.04, -0.05); ct.add(box);
    add(box, put(rbox(0.36, 0.1, 0.26, 0x6e4a2e, { rad: 0.015 }), 0, 0.05, 0));
    const rivM = mat(0xc77a45, { m: 0.85, r: 0.28 }); const R = rng(12);
    for (let i = 0; i < 26; i++) { const d = sph(0.022, 0, { material: rivM, seg: 12, seg2: 8 }); d.scale.set(1, 0.5, 1); put(d, (R() - 0.5) * 0.3, 0.1 + R() * 0.02, (R() - 0.5) * 0.2); box.add(d); }
    // horse blanket on a sawhorse
    const bl = new THREE.Group(); put(bl, 2.3, 0, -2.2, -0.3); scene.add(bl);
    add(bl, put(rbox(1.3, 0.1, 0.12, 0x6b4426), 0, 0.85, 0));
    for (const x of [-0.55, 0.55]) for (const z of [-1, 1]) add(bl, put(rbox(0.07, 0.95, 0.07, 0x6b4426), x, 0.42, z * 0.18, 0, z * 0.25));
    const plaid = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#9c2f2b"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(30,20,20,0.35)";
      for (let i = 0; i < 4; i++) { g.fillRect(i * 64 + 20, 0, 18, h); g.fillRect(0, i * 64 + 20, w, 18); } g.fillStyle = "rgba(240,210,120,0.5)"; for (let i = 0; i < 4; i++) { g.fillRect(i * 64 + 50, 0, 4, h); g.fillRect(0, i * 64 + 50, w, 4); } }, [2, 2]);
    add(bl, put(rbox(1.25, 0.04, 0.9, 0, { material: mat(0xffffff, { map: plaid, r: 0.95 }) }), 0, 0.92, 0));
    for (const sd of [-1, 1]) {
      add(bl, put(rbox(1.15, 0.5, 0.03, 0, { material: mat(0xffffff, { map: plaid, r: 0.95 }) }), 0, 0.68, sd * 0.45));
      for (const x of [-0.35, 0.35]) {
        add(bl, put(rbox(0.09, 0.42, 0.02, 0x4a2e1a, { r: 0.6 }), x, 0.62, sd * 0.47));
        for (const y of [0.78, 0.5]) add(bl, put(cyl(0.022, 0.022, 0.02, 0, { material: rivM }), x, y, sd * 0.485, 0, Math.PI / 2));
      }
    }
    // lamp + stool
    add(scene, put(cyl(0.2, 0.2, 0.05, 0x6b4426), -2.4, 0.6, -2.4)); add(scene, put(cyl(0.04, 0.04, 0.6, 0x6b4426), -2.4, 0.3, -2.4));
    return {
      update(s) {
        if (s.label && s.label !== txt) { txt = s.label; face.material.map = SL(s.label); face.material.needsUpdate = true; }
        box.visible = s.box ?? true; bl.visible = s.blanket ?? true; pants.visible = s.pants ?? true;
      },
    };
  },

  campfire(scene) {
    // night camp: starry sky, pine silhouettes, tent, log seats, flickering fire (state.t drives the flicker, state.fire 0..1).
    scene.background = new THREE.Color(0x0e1530);
    const { hemi, sun } = lights(scene, { sun: [3, 6, 4], target: [0, 0, -1], sunI: 0.5, hemi: 0.5, env: 0.25, sky: 0x4a5a9a, ground: 0x1a1a22, sunColor: 0x9fb0ff });
    const stars = canvasTex(1024, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#070b1e"); gr.addColorStop(1, "#22305c"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      const r = rng(21); for (let i = 0; i < 380; i++) { g.fillStyle = `rgba(255,255,255,${0.3 + r() * 0.7})`; const s = r() < 0.08 ? 3 : 1.6; g.fillRect(r() * w, r() * h * 0.8, s, s); }
      g.fillStyle = "#f4f0d8"; g.beginPath(); g.arc(w * 0.78, h * 0.2, 26, 0, 7); g.fill(); });
    backdrop(scene, stars, -18, 80, 30, 8);
    const gr = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#2c3324"; g.fillRect(0, 0, w, h); noise(g, w, h, 4000, 0.2, 2); }, [8, 8]);
    const fl = plane(40, 30, mat(0xffffff, { map: gr, r: 1 })); put(fl, 0, 0, -6, 0, -Math.PI / 2); scene.add(fl);
    const R = rng(5);
    for (let i = 0; i < 16; i++) { const x = -9 + i * 1.2 + R() * 0.6, z = -7 - R() * 4, hh = 2.5 + R() * 2;
      add(scene, put(mesh(new THREE.ConeGeometry(0.7 + R() * 0.3, hh, 8), mat(0x101a18, { r: 1 })), x, hh / 2, z)); }
    // tent
    const tent = mesh(new THREE.ConeGeometry(1.3, 1.8, 4, 1), mat(0xc9b48a, { r: 0.9 })); put(tent, 2.6, 0.9, -3.2, Math.PI / 4); scene.add(tent);
    add(scene, put(plane(0.5, 0.9, basic(0x1a140e)), 2.6, 0.45, -2.27));
    // fire ring + logs
    const F = new THREE.Group(); put(F, 0, 0, -1.6); scene.add(F);
    for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; add(F, put(sph(0.1, 0x5c5c62, { r: 0.9, seg: 10, seg2: 8 }), Math.cos(a) * 0.45, 0.06, Math.sin(a) * 0.45)); }
    for (let i = 0; i < 4; i++) add(F, put(cyl(0.06, 0.06, 0.7, 0x4a2e1a), 0, 0.12, 0, i * Math.PI / 4, 0, Math.PI / 2 - 0.25));
    const fM = [mat(0xff6a1a, { e: 0xff5a10, ei: 2.2, r: 1 }), mat(0xffc23a, { e: 0xffb020, ei: 2.4, r: 1 })];
    const flames = []; for (let i = 0; i < 6; i++) { const f = mesh(new THREE.ConeGeometry(0.12 - (i % 2) * 0.04, 0.6, 10), fM[i % 2], false); F.add(f); flames.push(f); }
    const fire = new THREE.PointLight(0xff8a3a, 6, 7, 1.4); fire.position.set(0, 0.6, -1.6); fire.castShadow = true; scene.add(fire);
    // log seats
    for (const [x, z, r] of [[-1.5, -1.3, 0.3], [1.5, -1.3, -0.3]]) add(scene, put(cyl(0.17, 0.17, 1.2, 0x5a3a22), x, 0.17, z, r, 0, Math.PI / 2));
    return {
      update(s) {
        const t = s.t ?? 0, k = s.fire ?? 1;
        flames.forEach((f, i) => { const a = i / 6 * Math.PI * 2, j = 0.75 + 0.25 * Math.sin(t * 11 + i * 1.7) + 0.1 * Math.sin(t * 23 + i);
          f.position.set(Math.cos(a) * 0.12 * (i % 2 ? 0.4 : 1), 0.3 * j * k + 0.1, Math.sin(a) * 0.12 * (i % 2 ? 0.4 : 1)); f.scale.set(1, j * k + 0.01, 1); f.visible = k > 0.01; });
        fire.intensity = 6 * k * (0.85 + 0.15 * Math.sin(t * 13));
      },
    };
  },

  alps(scene) {
    // Swiss mountain meadow 1941: snowy peaks backdrop, pines, path, burdock bushes full of burrs (state.burrs 0..1 = how many).
    scene.background = new THREE.Color(0x9fcaf0);
    lights(scene, { sun: [4, 8, 5], target: [0, 0, -2], sunI: 2.8, hemi: 1.0, env: 0.55, box: 10 });
    const sky = canvasTex(1024, 512, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#7fb6ea"); gr.addColorStop(1, "#dcecf8"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      const peaks = [[0.0, 0.62], [0.12, 0.3], [0.24, 0.5], [0.38, 0.18], [0.52, 0.46], [0.66, 0.26], [0.8, 0.5], [0.92, 0.32], [1.0, 0.55]];
      g.fillStyle = "#8a9bb3"; g.beginPath(); g.moveTo(0, h); peaks.forEach(([x, y]) => g.lineTo(x * w, y * h)); g.lineTo(w, h); g.fill();
      g.fillStyle = "#f4f7fb"; for (let i = 1; i < peaks.length - 1; i++) { const [x, y] = peaks[i]; if (y > 0.4) continue;
        g.beginPath(); g.moveTo(x * w, y * h); g.lineTo(x * w - 46, y * h + 60); g.lineTo(x * w - 14, y * h + 48); g.lineTo(x * w + 10, y * h + 66); g.lineTo(x * w + 44, y * h + 56); g.closePath(); g.fill(); }
      g.fillStyle = "#6f8f5a"; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 32) g.lineTo(x, h * 0.72 + Math.sin(x * 0.012) * 18); g.lineTo(w, h); g.fill();
    });
    backdrop(scene, sky, -26, 90, 34, 8);
    const grass = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#79a85a"; g.fillRect(0, 0, w, h); const r = rng(9);
      for (let i = 0; i < 900; i++) { g.strokeStyle = `rgba(${40 + r() * 40},${100 + r() * 60},${30 + r() * 30},0.7)`; g.lineWidth = 2; const x = r() * w, y = r() * h; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 6, y - 8 - r() * 8); g.stroke(); } }, [10, 8]);
    const fl = plane(40, 30, mat(0xffffff, { map: grass, r: 1 })); put(fl, 0, 0, -6, 0, -Math.PI / 2); scene.add(fl);
    const path = plane(1.4, 30, mat(0xc9b08a, { r: 1 })); put(path, 0.3, 0.005, -6, 0.12, -Math.PI / 2); scene.add(path);
    const R = rng(3);
    for (let i = 0; i < 14; i++) { const x = (i % 2 ? 1 : -1) * (2.6 + R() * 5), z = -3 - R() * 10, hh = 2.2 + R() * 1.6;
      add(scene, put(cyl(0.08, 0.1, 0.6, 0x5a3a22), x, 0.3, z));
      for (let k = 0; k < 3; k++) add(scene, put(mesh(new THREE.ConeGeometry(0.85 - k * 0.22, hh * 0.5, 9), mat(0x2f5a3a, { r: 0.9 })), x, 0.6 + k * hh * 0.25 + hh * 0.2, z)); }
    // burdock bushes with burrs
    const burrM = mat(0x7a5a30, { r: 0.95 }), leafM = mat(0x4f8a3e, { r: 0.85, side: THREE.DoubleSide });
    const allBurrs = [];
    for (const [bx, bz, sc] of [[-1.3, -1.9, 1.0], [1.6, -2.3, 1.15], [-2.4, -3.2, 0.9], [2.6, -3.6, 1.0]]) {
      const b = new THREE.Group(); put(b, bx, 0, bz); b.scale.setScalar(sc); scene.add(b);
      for (let k = 0; k < 7; k++) { const lf = sph(0.32, 0, { material: leafM, seg: 12, seg2: 8 }); lf.scale.set(1.2, 0.35, 0.8); put(lf, Math.cos(k * 0.9) * 0.4, 0.15 + (k % 3) * 0.12, Math.sin(k * 0.9) * 0.3, k * 0.9, 0.2); b.add(lf); }
      for (let k = 0; k < 4; k++) add(b, put(cyl(0.015, 0.02, 0.9, 0x5c7a3a), Math.cos(k * 1.6) * 0.18, 0.45, Math.sin(k * 1.6) * 0.15, 0, 0, (k - 1.5) * 0.15));
      for (let k = 0; k < 14; k++) { const u = sph(0.05, 0, { material: burrM, seg: 8, seg2: 6 }); put(u, (R() - 0.5) * 0.6, 0.7 + R() * 0.3, (R() - 0.5) * 0.3); b.add(u); allBurrs.push(u); }
    }
    for (let i = 0; i < 6; i++) add(scene, put(sph(0.18 + R() * 0.15, 0x9a9a94, { r: 0.9, seg: 10, seg2: 8 }), (R() - 0.5) * 7, 0.08, -1 - R() * 5));
    return { update(s) { const k = s.burrs ?? 1; allBurrs.forEach((u, i) => (u.visible = i / allBurrs.length < k)); } };
  },

  burr(scene) {
    // microscope view: a giant burr covered in hook-tipped spines over a fabric full of loops.
    // state.press 0..1 lowers the burr into the loops; state.strip swaps to two flat strips (hooks above, loops below).
    scene.background = new THREE.Color(0x0e1a24);
    lights(scene, { sun: [-3, 5, 4], target: [0, 0.6, 0], sunI: 2.6, hemi: 0.8, env: 0.8, box: 4, sky: 0xcfe8ff, ground: 0x203040 });
    const vig = canvasTex(512, 512, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h / 2, 40, w / 2, h / 2, w / 2); gr.addColorStop(0, "#2d4c5e"); gr.addColorStop(1, "#071017"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
    backdrop(scene, vig, -10, 30, 30, 2);
    const fab = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#c9b48a"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(90,70,40,0.35)"; g.lineWidth = 3;
      for (let i = 0; i < w; i += 12) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke(); } }, [4, 4]);
    const base = plane(8, 6, mat(0xffffff, { map: fab, r: 0.95 })); put(base, 0, 0, -0.5, 0, -Math.PI / 2); scene.add(base);
    // loops (fur / fabric)
    const loopM = mat(0xe7d9b8, { r: 0.7 }), loops = new THREE.InstancedMesh(new THREE.TorusGeometry(0.09, 0.012, 6, 16, Math.PI * 1.3), loopM, 140);
    loops.castShadow = true; const d = new THREE.Object3D(), RL = rng(17);
    for (let i = 0; i < 140; i++) { d.position.set((RL() - 0.5) * 3.6, 0.07, -0.5 + (RL() - 0.5) * 2.4); d.rotation.set(0, RL() * Math.PI, -0.35 * Math.PI + (RL() - 0.5) * 0.6); d.updateMatrix(); loops.setMatrixAt(i, d.matrix); }
    scene.add(loops);
    // burr: core + spines with a hook at the tip
    const burr = new THREE.Group(); scene.add(burr);
    const spM = mat(0x9a7442, { r: 0.6 }), coreM = mat(0x6e5230, { r: 0.85 });
    add(burr, sph(0.38, 0, { material: coreM }));
    const N = 90, phi = Math.PI * (3 - Math.sqrt(5));
    for (let i = 0; i < N; i++) {
      const y = 1 - (i / (N - 1)) * 2, r = Math.sqrt(1 - y * y), th = phi * i, dir = new THREE.Vector3(Math.cos(th) * r, y, Math.sin(th) * r);
      const sp = new THREE.Group(); sp.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir); burr.add(sp);
      add(sp, put(cyl(0.008, 0.02, 0.36, 0, { material: spM, seg: 6 }), 0, 0.52, 0));
      const hk = mesh(new THREE.TorusGeometry(0.03, 0.008, 6, 10, Math.PI * 1.2), spM); put(hk, 0.03, 0.7, 0, 0, 0, 0); sp.add(hk);
    }
    // flat strips for the "idea" shot
    const strips = new THREE.Group(); scene.add(strips);
    const top = rbox(2.6, 0.06, 0.8, 0x2f5fb8, { rad: 0.02 }); strips.add(top);
    const hooksM = mat(0x2f5fb8, { r: 0.5 }), hooks = new THREE.InstancedMesh(new THREE.TorusGeometry(0.03, 0.007, 6, 10, Math.PI * 1.2), hooksM, 120);
    for (let i = 0; i < 120; i++) { d.position.set(-1.2 + (i % 20) * 0.126, -0.06, -0.3 + Math.floor(i / 20) * 0.12); d.rotation.set(0, 0, Math.PI); d.updateMatrix(); hooks.setMatrixAt(i, d.matrix); }
    top.add(hooks);
    const bot = rbox(2.6, 0.06, 0.8, 0xf1efe6, { rad: 0.02 }); put(bot, 0, 0.03, 0); strips.add(bot);
    return {
      update(s) {
        const p = s.press ?? 0, st = !!s.strip, t = s.t ?? 0;
        burr.visible = !st; loops.visible = !st;
        burr.position.set(0, 1.35 - p * 0.62, -0.5); burr.rotation.set(0.3, t * 0.25 * (1 - p), 0.1);
        strips.visible = st; put(strips, 0, 0.1, -0.5); top.position.set(0, 0.75 - p * 0.62, 0);
      },
    };
  },

  pacer(scene) {
    // 1950s electronics bench (Greatbatch). Bench surface y 1.0, z -0.95..-0.15. state: year, barn (red plank walls + hay),
    // rp 0..1 (hero resistor flies from the parts box into the chassis slot), bands "10k"|"1M", on 0..1 (scope glows),
    // dev 0..1 (1960 epoxy pacemaker on the bench), modern (titanium pacemaker on a stand), glow 0..1 (device pulse light).
    scene.background = new THREE.Color(0xc9d6d2);
    lights(scene, { sun: [-3, 7, 5], target: [0, 1, -1], sunI: 2.3, hemi: 0.95, env: 0.6, box: 5 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.concrete("#9ea3a0", [5, 5]), r: 0.85 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const labW = mat(0xffffff, { map: TEX.blocks("#bfd0c4", [4, 2]), r: 0.9 }), barnW = mat(0xffffff, { map: TEX.planks("#a3402f", [3, 2]), r: 0.9 });
    const wall = mesh(new THREE.BoxGeometry(14, 4.6, 0.2), labW); put(wall, 0, 2.3, -2.4); scene.add(wall);
    const cal = plane(0.5, 0.62, mat(0xffffff, { map: TEX.calendar("1956"), r: 0.8 })); put(cal, -0.85, 2.05, -2.29); scene.add(cal); let calY = "1956";
    const shelf = rbox(1.8, 0.05, 0.3, 0x8d6240); put(shelf, 0.6, 2.2, -2.15); scene.add(shelf);
    for (let i = 0; i < 6; i++) add(scene, put(rbox(0.18, 0.22 + (i % 3) * 0.05, 0.2, [0x6b7a62, 0x9aa4b2, 0xc8a050][i % 3], { rad: 0.02 }), -0.1 + i * 0.28, 2.34, -2.15));
    // hay + barn beams (barn mode)
    const barn = new THREE.Group(); scene.add(barn);
    for (const [x, z, r] of [[-2.0, -1.7, 0.2], [-1.4, -1.9, -0.1], [-1.7, -1.75, 0.1], [2.1, -1.6, -0.2]]) {
      const h = rbox(0.9, 0.45, 0.5, 0xe2c165, { r: 1, rad: 0.04 }); put(h, x, 0.225 + (x === -1.7 ? 0.45 : 0), z, r); barn.add(h);
    }
    for (const x of [-2.6, 2.6]) add(barn, put(rbox(0.2, 4.6, 0.2, 0x6e3a22), x, 2.3, -2.2));
    add(barn, put(rbox(5.4, 0.2, 0.2, 0x6e3a22), 0, 3.3, -2.2));
    // bench
    const top = rbox(2.6, 0.08, 0.8, 0xffffff, { material: mat(0xffffff, { map: TEX.planks("#8d6440", [2, 1]) }), rad: 0.02 }); put(top, 0, 0.96, -0.55); scene.add(top);
    for (const x of [-1.2, 1.2]) for (const z of [-0.9, -0.2]) add(scene, put(rbox(0.07, 0.92, 0.07, 0x4b4f55, { m: 0.5 }), x, 0.46, z));
    add(scene, put(rbox(2.5, 0.6, 0.04, 0x6d6f72, { r: 0.7 }), 0, 0.55, -0.18));
    // oscilloscope (screen centre 0.62, 1.27, -0.52, radius 0.13)
    const scope = new THREE.Group(); scene.add(scope);
    add(scope, put(rbox(0.6, 0.5, 0.45, 0x5d6b5a, { r: 0.55, rad: 0.03 }), 0.75, 1.25, -0.76));
    add(scope, put(cyl(0.155, 0.155, 0.03, 0x2b2f2c, { m: 0.5 }), 0.62, 1.27, -0.535, 0, Math.PI / 2));
    const scr = mesh(new THREE.CircleGeometry(0.13, 48), mat(0x1d3322, { e: 0x2f8a45, ei: 0.0, r: 0.3 })); put(scr, 0.62, 1.27, -0.518); scope.add(scr);
    for (let k = 0; k < 3; k++) add(scope, put(cyl(0.025, 0.025, 0.03, 0xdddddd, { m: 0.6 }), 0.92, 1.38 - k * 0.1, -0.53, 0, Math.PI / 2));
    const pilot = sph(0.015, 0, { material: mat(0x551111, { e: 0xff3b2f, ei: 0 }) }); put(pilot, 0.92, 1.1, -0.53); scope.add(pilot);
    // chassis with a few parts, slot for the hero resistor at (-0.15, 1.06, -0.5)
    add(scene, put(rbox(0.6, 0.03, 0.34, 0x9aa0a8, { m: 0.7, r: 0.35, rad: 0.01 }), -0.1, 1.015, -0.5));
    for (const [x, z, c] of [[-0.3, -0.6, 0x3a73c9], [0.05, -0.6, 0x222222], [0.1, -0.42, 0xd9473e], [-0.32, -0.4, 0xc8a050]])
      add(scene, put(cyl(0.025, 0.025, 0.06, c, { r: 0.4 }), x, 1.06, z));
    const tube = mesh(new THREE.CapsuleGeometry(0.03, 0.08, 8, 16), mat(0xdfe8ee, { t: true, o: 0.6, r: 0.1 })); put(tube, 0.08, 1.1, -0.58); scene.add(tube);
    for (const x of [-0.24, -0.06]) add(scene, put(rbox(0.012, 0.02, 0.012, 0xb8b8b8, { m: 0.9 }), x, 1.04, -0.5));
    // parts box with many small resistors
    const bx = new THREE.Group(); put(bx, -0.6, 1.0, -0.55); scene.add(bx);
    const bm = mat(0xc49a5e, { r: 0.8 });
    add(bx, put(rbox(0.34, 0.012, 0.26, 0, { material: bm }), 0, 0.006, 0));
    for (const [x, z, w, d] of [[0, -0.13, 0.34, 0.012], [0, 0.13, 0.34, 0.012], [-0.17, 0, 0.012, 0.26], [0.17, 0, 0.012, 0.26]]) add(bx, put(rbox(w, 0.08, d, 0, { material: bm }), x, 0.04, z));
    const RN = 46, rs = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.011, 0.04, 6, 10), mat(0xe2c79c, { r: 0.6 }), RN); bx.add(rs);
    const dm = new THREE.Object3D(), R = rng(13), BCOL = [0xc9483c, 0x8a5a2b, 0x3a73c9, 0x4aa863, 0xe38a3a, 0xe2c79c];
    for (let i = 0; i < RN; i++) { dm.position.set((R() - 0.5) * 0.28, 0.025 + R() * 0.03, (R() - 0.5) * 0.2); dm.rotation.set(Math.PI / 2 + (R() - 0.5) * 0.6, 0, R() * 6); dm.updateMatrix(); rs.setMatrixAt(i, dm.matrix); rs.setColorAt(i, new THREE.Color(BCOL[i % BCOL.length]).lerp(new THREE.Color(0xe2c79c), 0.55)); }
    // hero resistor (body along x)
    const hero = new THREE.Group(); scene.add(hero);
    add(hero, put(mesh(new THREE.CapsuleGeometry(0.026, 0.07, 8, 20), mat(0xe8cfa2, { r: 0.55 })), 0, 0, 0, 0, 0, Math.PI / 2));
    for (const sx of [-1, 1]) add(hero, put(cyl(0.004, 0.004, 0.07, 0xc8c8c8, { m: 0.9, r: 0.25 }), sx * 0.09, 0, 0, 0, 0, Math.PI / 2));
    const bands = [-0.03, -0.012, 0.006, 0.034].map((x) => { const b = cyl(0.0275, 0.0275, 0.008, 0x000000, { r: 0.5 }); put(b, x, 0, 0, 0, 0, Math.PI / 2); hero.add(b); return b; });
    const BANDS = { "10k": [0x8a4b1e, 0x111111, 0xe8742a, 0xd6b24a], "1M": [0x8a4b1e, 0x111111, 0x2f9a48, 0xd6b24a] };
    // 1960 epoxy pacemaker (puck, standing on edge, facing camera) + modern titanium one on a stand
    const dev = new THREE.Group(); put(dev, 0.35, 1.0, -0.25); scene.add(dev);
    const ep = cyl(0.06, 0.06, 0.035, 0, { material: mat(0xd8e6b8, { t: true, o: 0.72, r: 0.15 }) }); put(ep, 0, 0.062, 0, 0, Math.PI / 2); dev.add(ep);
    for (let k = 0; k < 5; k++) { const a = k * 1.2566; add(dev, put(cyl(0.013, 0.013, 0.02, 0xb9bec6, { m: 0.85, r: 0.25 }), Math.cos(a) * 0.033, 0.062 + Math.sin(a) * 0.033, 0, 0, Math.PI / 2)); }
    add(dev, put(rbox(0.03, 0.012, 0.012, 0x2b2b2b), 0, 0.062, 0.01));
    const lead = mesh(new THREE.TorusGeometry(0.05, 0.004, 6, 40, Math.PI * 1.4), mat(0x2a5bb8, { r: 0.4 })); put(lead, 0.08, 0.004, 0.03, 0, Math.PI / 2); dev.add(lead);
    const mod = new THREE.Group(); put(mod, 0.35, 1.0, -0.25); scene.add(mod);
    const can = rbox(0.1, 0.085, 0.018, 0x9aa2ad, { m: 0.8, r: 0.38, rad: 0.03 }); put(can, 0, 0.085, 0); mod.add(can);
    const hdr = rbox(0.06, 0.03, 0.019, 0xe9f3ff, { material: mat(0xe8f4ff, { t: true, o: 0.65, r: 0.1 }), rad: 0.01 }); put(hdr, -0.012, 0.137, 0); mod.add(hdr);
    add(mod, put(cyl(0.025, 0.035, 0.04, 0x30343d, { m: 0.5 }), 0, 0.02, 0));
    const wire = mesh(new THREE.TorusGeometry(0.035, 0.003, 6, 40, Math.PI * 1.2), mat(0x2a5bb8, { r: 0.4 })); put(wire, -0.035, 0.15, 0, 0, 0, Math.PI * 0.2); mod.add(wire);
    const dl = new THREE.PointLight(0x66ff99, 0, 0.6, 1.5); dl.position.set(0.35, 1.12, -0.1); scene.add(dl);
    return {
      update(s) {
        const t = s.t ?? 0, isBarn = !!s.barn;
        wall.material = isBarn ? barnW : labW; barn.visible = isBarn; shelf.visible = !isBarn;
        const y = s.year ?? "1956"; if (y !== calY) { calY = y; cal.material.map = TEX.calendar(y); cal.material.needsUpdate = true; }
        const on = s.on ?? 0; scr.material.emissiveIntensity = on * 0.9; pilot.material.emissiveIntensity = on * 2.5;
        const rp = s.rp ?? 1, a = [-0.6, 1.07, -0.55], b = [-0.15, 1.06, -0.5];
        hero.visible = s.hero ?? true;
        hero.position.set(a[0] + (b[0] - a[0]) * rp, a[1] + (b[1] - a[1]) * rp + Math.sin(rp * Math.PI) * 0.12, a[2] + (b[2] - a[2]) * rp);
        hero.rotation.set(0, (1 - rp) * 0.6, Math.sin(rp * Math.PI) * 0.3);
        const bc = BANDS[s.bands ?? "1M"]; bands.forEach((m, i) => m.material.color.setHex(bc[i]));
        const d = s.dev ?? 0; dev.visible = d > 0.01 && !s.modern; dev.scale.setScalar(Math.max(0.01, d));
        mod.visible = !!s.modern; dl.intensity = (s.glow ?? 0) * 0.25;
        ep.material.emissive = new THREE.Color(0x5fd070); ep.material.emissiveIntensity = (s.glow ?? 0) * 0.6;
      },
    };
  },

  cabin(scene) {
    // Airliner cabin side wall at z -1.0 with 3 oval windows (centres x -1.3 / 0 / 1.3, y 1.3). Each window: inner plastic pane
    // z -1.03, middle pane z -1.07 with the breather hole (x, 1.3 - 0.17), outer pane z -1.11. Clouds + wing outside.
    // state: t, fog 0..1 (frost on the hero window x 0), shade 0..1 (hero window blind down), pax (bool, not drawn here).
    scene.background = new THREE.Color(0x8fc3f0);
    lights(scene, { sun: [3, 8, -6], target: [0, 1, -1], sunI: 2.2, hemi: 1.1, env: 0.7, box: 6 });
    const W = 8, H = 3.2, WX = [-1.3, 0, 1.3], WY = 1.3, RX = 0.165, RY = 0.235;
    const wallTex = canvasTex(1024, 410, (g, w, h) => {
      g.fillStyle = "#eef0f2"; g.fillRect(0, 0, w, h); noise(g, w, h, 900, 0.04, 5);
      g.fillStyle = "#dfe3e8"; g.fillRect(0, h * 0.78, w, h * 0.22);
      g.globalCompositeOperation = "destination-out";
      for (const x of WX) { g.beginPath(); g.ellipse((x + W / 2) * 128, (3.0 - WY) * 128, RX * 128, RY * 128, 0, 0, 7); g.fill(); }
    }, [1, 1]);
    const wm = mat(0xffffff, { map: wallTex, r: 0.8 }); wm.alphaTest = 0.5;
    const wall = plane(W, H, wm); put(wall, 0, 1.4, -1.0); scene.add(wall);
    const back = plane(W, H, mat(0xd6dade)); put(back, 0, 1.4, -1.16, Math.PI); scene.add(back);   // outer skin (seen from outside only)
    back.visible = false;
    const fl = plane(10, 6, mat(0x5d6f8a, { r: 1 })); put(fl, 0, 0, 1.5, 0, -Math.PI / 2); scene.add(fl);
    const ceil = plane(10, 6, mat(0xf4f5f6)); put(ceil, 0, 2.75, 1.5, 0, Math.PI / 2); scene.add(ceil);
    add(scene, put(rbox(W, 0.45, 0.55, 0xf2f3f5, { rad: 0.06 }), 0, 2.25, -0.72));
    for (let i = -3; i <= 3; i++) add(scene, put(rbox(0.02, 0.4, 0.02, 0xc5c9ce), i * 1.3 + 0.65, 2.25, -0.44));
    // seats (rows perpendicular to the wall), backs on the left of each row
    const seatM = mat(0x2f4f86, { r: 0.85 }), headM = mat(0xeef0f2, { r: 0.9 });
    for (const x of WX) {
      add(scene, put(rbox(0.12, 0.8, 0.5, 0, { material: seatM, rad: 0.05 }), x + 0.44, 0.86, -0.6, 0, 0, 0.12));
      add(scene, put(rbox(0.13, 0.18, 0.46, 0, { material: headM, rad: 0.04 }), x + 0.39, 1.22, -0.6, 0, 0, 0.12));
      add(scene, put(rbox(0.55, 0.12, 0.5, 0, { material: seatM, rad: 0.05 }), x + 0.72, 0.46, -0.6));
      add(scene, put(rbox(0.06, 0.4, 0.06, 0x9aa0a8, { m: 0.6 }), x + 0.72, 0.2, -0.6));
      add(scene, put(rbox(0.5, 0.05, 0.06, 0x9aa0a8, { m: 0.6 }), x + 0.72, 0.66, -0.36));
    }
    const ell = (r1, r2) => { const g = new THREE.CircleGeometry(1, 48); g.scale(r1, r2, 1); return g; };
    let fogM = null, shade = null;
    for (const x of WX) {
      const rev = mesh(new THREE.CylinderGeometry(1, 1, 0.13, 48, 1, true), mat(0xe6e8eb, { side: THREE.DoubleSide, r: 0.7 }));
      rev.scale.set(RX, 1, RY); put(rev, x, WY, -1.065, 0, Math.PI / 2); scene.add(rev);
      add(scene, put(mesh(ell(RX * 0.98, RY * 0.98), mat(0xdff0ff, { t: true, o: 0.16, r: 0.05, dw: false }), false), x, WY, -1.03));
      add(scene, put(mesh(ell(RX * 0.9, RY * 0.9), mat(0xd6ecff, { t: true, o: 0.12, r: 0.05, dw: false }), false), x, WY, -1.07));
      add(scene, put(mesh(ell(RX * 0.9, RY * 0.9), mat(0xd0e8ff, { t: true, o: 0.1, r: 0.05, dw: false }), false), x, WY, -1.11));
      add(scene, put(cyl(0.0045, 0.0045, 0.004, 0x223344, { material: basic(0x2a3644) }), x, WY - 0.17, -1.068, 0, Math.PI / 2));
      add(scene, put(mesh(new THREE.TorusGeometry(0.006, 0.0015, 8, 20), mat(0x8a96a6, { m: 0.4 })), x, WY - 0.17, -1.066));
      if (x === 0) {
        fogM = mat(0xffffff, { t: true, o: 0, map: canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#e8eef3"; g.fillRect(0, 0, w, h); noise(g, w, h, 3000, 0.25, 7, false); for (let i = 0; i < 60; i++) { g.strokeStyle = "rgba(255,255,255,0.5)"; g.beginPath(); const a = i * 0.7, r = 20 + (i * 37) % 110; g.moveTo(128, 128); g.lineTo(128 + Math.cos(a) * r, 128 + Math.sin(a) * r); g.stroke(); } }), dw: false });
        add(scene, put(mesh(ell(RX * 0.98, RY * 0.98), fogM, false), x, WY, -1.026));
        shade = mesh(new THREE.PlaneGeometry(RX * 2.1, RY * 2.1), mat(0xe9ebee, { r: 0.8 }), false); put(shade, x, WY, -1.015); scene.add(shade);
      }
    }
    // outside: sky, cloud sea, wing
    backdrop(scene, TEX.sky("#5e9fe0", "#e9f4fc"), -60, 200, 90, 0);
    const CN = 60, cl = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 16, 12), mat(0xffffff, { r: 1, e: 0xffffff, ei: 0.25 }), CN); cl.castShadow = false; scene.add(cl);
    const dm = new THREE.Object3D(), R = rng(21), CP = [];
    for (let i = 0; i < CN; i++) CP.push([(R() - 0.5) * 90, -10 - R() * 3, -28 - R() * 35, 2.5 + R() * 3.5]);
    const wing = new THREE.Group(); put(wing, 1.6, 0.6, -3.2, -0.35); scene.add(wing);
    add(wing, put(rbox(9, 0.12, 1.6, 0xe9ecef, { m: 0.3, r: 0.4, rad: 0.05 }), 4.2, 0, 0));
    add(wing, put(rbox(0.6, 0.6, 0.08, 0x2f4f86, { rad: 0.04 }), 8.6, 0.32, 0.3));
    add(wing, put(cyl(0.45, 0.45, 1.6, 0xd7dbe0, { m: 0.4, r: 0.3 }), 2.6, -0.55, 0.2, 0, Math.PI / 2));
    return {
      update(s) {
        const t = s.t ?? 0;
        for (let i = 0; i < CN; i++) { const [x, y, z, r] = CP[i]; let xx = ((x - t * 1.2) % 90 + 135) % 90 - 45; dm.position.set(xx, y, z); dm.scale.set(r * 1.6, r * 0.55, r); dm.updateMatrix(); cl.setMatrixAt(i, dm.matrix); }
        cl.instanceMatrix.needsUpdate = true;
        fogM.opacity = 0.92 * (s.fog ?? 0);
        const sh = s.shade ?? 0; shade.visible = sh > 0.01; shade.scale.set(1, Math.max(0.01, sh), 1); shade.position.y = WY + RY * 1.05 * (1 - sh);
        wing.position.y = 0.6 + Math.sin(t * 1.3) * 0.02;
      },
    };
  },

  sky(scene) {
    // Airliner above a cloud sea, flying +x. state: t (clouds stream past, gentle bob).
    scene.background = new THREE.Color(0x6aa9e6);
    lights(scene, { sun: [4, 10, 6], target: [0, 0, 0], sunI: 2.6, hemi: 1.1, env: 0.7, box: 8 });
    backdrop(scene, TEX.sky("#3f86d6", "#dcecfa"), -80, 300, 120, 10);
    const pl = new THREE.Group(); scene.add(pl);
    const body = mesh(new THREE.CapsuleGeometry(0.6, 5.2, 10, 32), mat(0xf3f5f7, { r: 0.35, m: 0.2 })); put(body, 0, 0, 0, 0, 0, Math.PI / 2); body.scale.set(1, 1, 1); pl.add(body);
    add(pl, put(rbox(5.4, 0.1, 1.205, 0x2f4f86, { rad: 0.04 }), -0.2, -0.18, 0));
    for (let i = 0; i < 20; i++) add(pl, put(rbox(0.09, 0.13, 0.02, 0x22303f, { rad: 0.03 }), -2.3 + i * 0.23, 0.17, 0.585));
    add(pl, put(rbox(0.3, 0.16, 0.04, 0x22303f, { rad: 0.04 }), 3.05, 0.24, 0.45, -0.5));
    const wg = new THREE.Group(); put(wg, 0.2, -0.3, 0); pl.add(wg);
    for (const sd of [-1, 1]) {
      const w = rbox(1.3, 0.1, 5.2, 0xe4e8ec, { m: 0.3, r: 0.4, rad: 0.04 }); put(w, -0.8 * 1, 0, sd * 2.8, sd * -0.45); wg.add(w);
      add(wg, put(cyl(0.32, 0.32, 1.1, 0xd7dbe0, { m: 0.4, r: 0.3 }), 0.25, -0.45, sd * 1.8, 0, 0, Math.PI / 2));
      add(wg, put(rbox(0.5, 0.05, 1.6, 0xe4e8ec, { rad: 0.02 }), -3.0, 0.35, sd * 0.9, sd * -0.4));
    }
    add(pl, put(rbox(1.0, 1.4, 0.08, 0x2f4f86, { rad: 0.03 }), -2.95, 1.0, 0, 0, 0, -0.45));
    const CN = 90, cl = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 16, 12), mat(0xffffff, { r: 1, e: 0xffffff, ei: 0.25 }), CN); cl.castShadow = false; scene.add(cl);
    const dm = new THREE.Object3D(), R = rng(33), CP = [];
    for (let i = 0; i < CN; i++) CP.push([(R() - 0.5) * 80, -4.5 - R() * 2.5, -30 + R() * 34, 1.6 + R() * 3]);
    return {
      update(s) {
        const t = s.t ?? 0;
        for (let i = 0; i < CN; i++) { const [x, y, z, r] = CP[i]; const xx = ((x - t * 6) % 80 + 120) % 80 - 40; dm.position.set(xx, y, z); dm.scale.set(r * 1.7, r * 0.5, r); dm.updateMatrix(); cl.setMatrixAt(i, dm.matrix); }
        cl.instanceMatrix.needsUpdate = true;
        pl.position.y = Math.sin(t * 0.9) * 0.08; pl.rotation.z = Math.sin(t * 0.7) * 0.02;
      },
    };
  },

  flasklab(scene) {
    // Paris lab 1903. Bench top y 0.97 (z -2.55), shelf on the back wall (y 1.75). Hero round-bottom flask FL.
    // state: year, fall 0..1 (flask drops from the bench edge to the floor), crack 0..1 (crack net on the flask, shape kept),
    // film 0..1 (dried plastic skin inside glows), fpos [x,y,z] + frot (override flask pose, e.g. held), mask (WWI gas mask on bench),
    // lam 0..1 (glass | plastic | glass slabs slide together on a stand), lamv (stand visible).
    scene.background = new THREE.Color(0xd9ccb0);
    lights(scene, { sun: [-4, 7, 4], target: [0, 0.8, -2], sunI: 2.2, hemi: 1.0, env: 0.6 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.planks("#7a5638", [6, 5]), r: 0.8 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const wm = mat(0xffffff, { map: TEX.blocks("#d8c7a2", [4, 2]), r: 0.95 });
    add(scene, put(mesh(new THREE.BoxGeometry(16, 4.6, 0.2), wm), 0, 2.3, -3.4));
    add(scene, put(mesh(new THREE.BoxGeometry(0.2, 4.6, 12), wm), -4.4, 2.3, 1.0));
    const cal = plane(0.55, 0.69, mat(0xffffff, { map: TEX.calendar("1903"), r: 0.8 })); put(cal, -1.7, 2.15, -3.29); scene.add(cal); let calY = "1903";
    // shelf + bottles
    add(scene, put(rbox(3.0, 0.05, 0.3, 0x6b4a2e), 0.9, 1.75, -3.15));
    for (const x of [-0.5, 2.3]) add(scene, put(rbox(0.04, 0.2, 0.25, 0x5a3e26), x, 1.65, -3.18));
    const R = rng(51);
    for (let i = 0; i < 10; i++) { const c = [0x5aa7d6, 0xd6a35a, 0x7cc48a, 0xb06ad6, 0xe07a6a][i % 5]; const h = 0.16 + R() * 0.14;
      add(scene, put(cyl(0.06, 0.07, h, c, { r: 0.15, t: true, o: 0.78 }), -0.35 + i * 0.27, 1.775 + h / 2, -3.15));
      add(scene, put(cyl(0.025, 0.025, 0.05, 0x3a2a1c), -0.35 + i * 0.27, 1.8 + h, -3.15)); }
    // bench
    const top = rbox(4.2, 0.1, 0.9, 0xffffff, { material: mat(0xffffff, { map: TEX.planks("#8d6440", [2, 1]) }), rad: 0.02 }); put(top, 0, 0.92, -2.55); scene.add(top);
    for (const x of [-2.0, 2.0]) for (const z of [-2.9, -2.2]) add(scene, put(rbox(0.08, 0.9, 0.08, 0x4a3524), x, 0.45, z));
    const glass = mat(0xe6f6ff, { r: 0.05, t: true, o: 0.3, side: THREE.DoubleSide, dw: false });
    for (const [x, h, c] of [[-1.5, 0.26, 0x7cc48a], [-1.2, 0.2, 0xd6a35a], [1.6, 0.3, 0x5aa7d6]]) {
      add(scene, put(cyl(0.08, 0.08, h, 0, { material: glass, open: true, cast: false }), x, 0.97 + h / 2, -2.65));
      add(scene, put(cyl(0.075, 0.075, h * 0.5, c, { r: 0.2, cast: false }), x, 0.97 + h * 0.25, -2.65));
    }
    // burner + stand
    add(scene, put(cyl(0.05, 0.07, 0.16, 0xb08a3a, { m: 0.7, r: 0.3 }), 1.25, 1.05, -2.5));
    const ring_ = mesh(new THREE.TorusGeometry(0.1, 0.01, 8, 24), mat(0x333333, { m: 0.6 })); put(ring_, 1.25, 1.32, -2.5, 0, Math.PI / 2); scene.add(ring_);
    add(scene, put(cyl(0.008, 0.008, 0.4, 0x333333, { m: 0.6 }), 1.4, 1.17, -2.5));
    // bottle of "liquid plastic"
    const bot = new THREE.Group(); put(bot, 0.2, 0.97, -2.5); scene.add(bot);
    add(bot, put(cyl(0.09, 0.09, 0.26, 0x8a5a2a, { r: 0.15, t: true, o: 0.85 }), 0, 0.13, 0));
    add(bot, put(cyl(0.035, 0.035, 0.06, 0x3a2a1c), 0, 0.29, 0));
    add(bot, put(plane(0.14, 0.08, mat(0xffffff, { map: TEX.label("NITRATE", "#f4ead2", "#5a3a1a", 512, 260, "bold 96px Georgia"), r: 0.7 })), 0, 0.13, 0.092));
    // hero flask
    const FL = new THREE.Group(); scene.add(FL);
    const fg = mat(0xeaf8ff, { r: 0.04, t: true, o: 0.32, dw: false });
    add(FL, put(sph(0.13, 0, { material: fg, cast: false }), 0, 0, 0));
    add(FL, put(cyl(0.035, 0.035, 0.17, 0, { material: fg, open: true, cast: false }), 0, 0.2, 0));
    add(FL, put(mesh(new THREE.TorusGeometry(0.037, 0.008, 8, 20), fg, false), 0, 0.285, 0, 0, Math.PI / 2));
    const filmM = mat(0xffd98a, { t: true, o: 0.0, e: 0xffc860, ei: 0.0, r: 0.2, dw: false, side: THREE.DoubleSide });
    const film = sph(0.122, 0, { material: filmM, cast: false }); FL.add(film);
    const crackTex = canvasTex(512, 256, (g, w, h) => {
      g.clearRect(0, 0, w, h); const r = rng(77);
      g.strokeStyle = "rgba(255,255,255,0.9)"; g.lineCap = "round";
      for (let k = 0; k < 2; k++) { const cx = w * (0.25 + 0.5 * k), cy = h * 0.62;
        for (let i = 0; i < 11; i++) { let x = cx, y = cy, a = i / 11 * 6.28 + r() * 0.3; g.lineWidth = 2.2; g.beginPath(); g.moveTo(x, y);
          for (let s = 0; s < 6; s++) { a += (r() - 0.5) * 0.6; x += Math.cos(a) * 18; y += Math.sin(a) * 14; g.lineTo(x, y); } g.stroke(); }
        for (let rr = 1; rr <= 2; rr++) { g.lineWidth = 1.8; g.beginPath(); for (let i = 0; i <= 16; i++) { const a = i / 16 * 6.28, q = rr * 26 * (0.85 + 0.3 * r()); const x = cx + Math.cos(a) * q, y = cy + Math.sin(a) * q * 0.8; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); } }
    });
    const crackM = new THREE.MeshBasicMaterial({ map: crackTex, transparent: true, opacity: 0, depthWrite: false });
    const crack = mesh(new THREE.SphereGeometry(0.133, 32, 20), crackM, false); FL.add(crack);
    const F0 = [0.85, 0.97 + 0.13, -2.2], F1 = [1.0, 0.13, -1.7];
    // WWI gas mask
    const mask = new THREE.Group(); put(mask, 0.45, 1.17, -2.45, -0.15); scene.add(mask);
    const face = sph(0.17, 0x55603f, { r: 0.8 }); face.scale.set(1, 1.15, 0.6); mask.add(face);
    for (const sd of [-1, 1]) {
      add(mask, put(cyl(0.065, 0.065, 0.03, 0x8a7a4a, { m: 0.6, r: 0.4 }), sd * 0.075, 0.05, 0.085, 0, Math.PI / 2));
      add(mask, put(cyl(0.05, 0.05, 0.032, 0, { material: mat(0xcfeaff, { t: true, o: 0.6, r: 0.05, e: 0x9fd0ff, ei: 0.25 }), cast: false }), sd * 0.075, 0.05, 0.09, 0, Math.PI / 2));
    }
    add(mask, put(cyl(0.06, 0.07, 0.14, 0x6a6a5a, { m: 0.4 }), 0, -0.16, 0.08, 0, 0.5));
    // laminated sandwich on a stand (edge-on at an angle so the 3 layers read)
    const lam = new THREE.Group(); put(lam, 0.35, 0.97, -2.4, 1.0); scene.add(lam);
    add(lam, put(rbox(0.6, 0.04, 0.16, 0x3a2a1c), 0, 0.02, 0));
    const gm = mat(0xbfe6f6, { r: 0.05, t: true, o: 0.55, m: 0.1 }), pm = mat(0xffc24a, { r: 0.3, t: true, o: 0.85, e: 0xffa020, ei: 0.15 });
    const L1 = put(rbox(0.56, 0.4, 0.022, 0, { material: gm, rad: 0.004 }), 0, 0.24, 0); lam.add(L1);
    const L2 = put(rbox(0.56, 0.4, 0.012, 0, { material: pm, rad: 0.002 }), 0, 0.24, 0); lam.add(L2);
    const L3 = put(rbox(0.56, 0.4, 0.022, 0, { material: gm, rad: 0.004 }), 0, 0.24, 0); lam.add(L3);
    return {
      update(s) {
        if (s.year && s.year !== calY) { calY = s.year; cal.material.map = TEX.calendar(s.year); cal.material.needsUpdate = true; }
        const u = s.fall ?? 0;
        if (s.fpos) { FL.position.set(...s.fpos); FL.rotation.set(0, 0, s.frot ?? 0); }
        else {
          FL.position.set(F0[0] + (F1[0] - F0[0]) * u, F0[1] + (F1[1] - F0[1]) * u * u, F0[2] + (F1[2] - F0[2]) * u);
          FL.rotation.set(0, 0, -1.45 * Math.min(1, u * 1.1));
        }
        crackM.opacity = Math.min(1, s.crack ?? 0);
        const f = s.film ?? 0; filmM.opacity = 0.15 + 0.45 * f; filmM.emissiveIntensity = 0.9 * f; filmM.needsUpdate = true;
        mask.visible = !!s.mask; bot.visible = s.bottle ?? true;
        lam.visible = !!s.lamv; const g = (1 - (s.lam ?? 1)) * 0.11;
        L1.position.z = -0.018 - g; L3.position.z = 0.018 + g; L2.position.z = 0;
      },
    };
  },

  wind(scene) {
    // Driver's view through a windshield (glass plane centre (0, 1.3, -1.0), tilted back). Road + trees stream past with t.
    // state: t, web 0..1 (spiderweb crack spreads from the impact point, pane stays), shatter 0..1 (plain glass bursts into shards
    // flying at the camera, pane disappears), old (1900s car: brass frame, wooden dash).
    scene.background = new THREE.Color(0x9fcbee);
    lights(scene, { sun: [3, 9, -8], target: [0, 0, -10], sunI: 2.4, hemi: 1.1, env: 0.6, box: 14 });
    backdrop(scene, TEX.sky("#4f93dc", "#e6f2fb"), -80, 260, 100, 0);
    const ground = plane(200, 200, mat(0x7fae5a, { r: 1 })); put(ground, 0, -0.2, -60, 0, -Math.PI / 2); scene.add(ground);
    const road = plane(5, 200, mat(0x4a4d55, { r: 0.9 })); put(road, 0, -0.19, -60, 0, -Math.PI / 2); scene.add(road);
    const DN = 30, dash_ = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.15, 1.6), mat(0xf2f2e8), DN); dash_.rotation.x = 0; scene.add(dash_);
    const TN = 50, trees = new THREE.InstancedMesh(new THREE.ConeGeometry(1, 2.6, 10), mat(0x3f7a3a, { r: 0.9 }), TN); scene.add(trees);
    const dm = new THREE.Object3D(), R = rng(61), TP = [];
    for (let i = 0; i < TN; i++) TP.push([(R() < 0.5 ? -1 : 1) * (4.5 + R() * 9), -R() * 120, 0.7 + R() * 0.8]);
    // cabin: dash, pillars, roof
    const dashNew = rbox(3.2, 0.5, 1.0, 0x22252c, { r: 0.85, rad: 0.12 }); put(dashNew, 0, 0.72, -0.55); scene.add(dashNew);
    const dashOld = rbox(3.2, 0.5, 1.0, 0xffffff, { material: mat(0xffffff, { map: TEX.planks("#8a5a32", [2, 1]) }), rad: 0.05 }); put(dashOld, 0, 0.72, -0.55); scene.add(dashOld);
    const frameNew = new THREE.Group(), frameOld = new THREE.Group(); scene.add(frameNew, frameOld);
    for (const [grp, col, m] of [[frameNew, 0x1c1e24, 0.2], [frameOld, 0xc9a24a, 0.85]]) {
      for (const sd of [-1, 1]) add(grp, put(rbox(0.12, 1.1, 0.12, col, { m, r: 0.35 }), sd * 1.15, 1.42, -0.95, 0, -0.35 * 0, sd * 0.05));
      add(grp, put(rbox(2.5, 0.12, 0.14, col, { m, r: 0.35 }), 0, 1.95, -1.05));
      add(grp, put(rbox(2.5, 0.06, 0.1, col, { m, r: 0.35 }), 0, 0.97, -0.9));
    }
    add(scene, put(rbox(3.2, 0.06, 2.2, 0x2a2c33, { r: 0.9 }), 0, 2.02, 0.1));
    const wheel = mesh(new THREE.TorusGeometry(0.36, 0.04, 14, 40), mat(0x15161a, { r: 0.6 })); put(wheel, -0.55, 0.95, -0.05, 0, -0.45); scene.add(wheel);
    const paneM = mat(0xdff2ff, { t: true, o: 0.12, r: 0.04, dw: false });
    const pane = mesh(new THREE.PlaneGeometry(2.3, 0.96), paneM, false); put(pane, 0, 1.46, -0.98, 0, -0.32); scene.add(pane);
    const IMP = [0.28, 1.42, -0.965];
    const webTex = canvasTex(1024, 1024, (g, w, h) => {
      g.clearRect(0, 0, w, h); const r = rng(88), cx = w / 2, cy = h / 2; g.lineCap = "round";
      const rays = [];
      for (let i = 0; i < 18; i++) { let x = cx, y = cy, a = i / 18 * 6.28 + r() * 0.2; const pts = [[x, y]];
        for (let s = 0; s < 14; s++) { a += (r() - 0.5) * 0.35; x += Math.cos(a) * 36; y += Math.sin(a) * 36; pts.push([x, y]); } rays.push(pts); }
      for (const [lw, col] of [[5.5, "rgba(255,255,255,0.8)"], [2, "rgba(40,50,60,0.8)"]]) {
        g.lineWidth = lw; g.strokeStyle = col;
        for (const pts of rays) { g.beginPath(); pts.forEach(([x, y], k) => k ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); }
        for (let ring = 2; ring < 12; ring += 2) { g.beginPath(); rays.forEach((pts, k) => { const [x, y] = pts[Math.min(ring, pts.length - 1)]; const j = (r() - 0.5) * 10; k ? g.lineTo(x + j, y + j) : g.moveTo(x + j, y + j); }); g.closePath(); g.stroke(); }
      }
      g.fillStyle = "rgba(255,255,255,0.9)"; g.beginPath(); g.arc(cx, cy, 16, 0, 7); g.fill();
    });
    const webM = new THREE.MeshBasicMaterial({ map: webTex, transparent: true, opacity: 0, depthWrite: false });
    const web = mesh(new THREE.PlaneGeometry(1.1, 1.1), webM, false); put(web, IMP[0], IMP[1], IMP[2], 0, -0.32); scene.add(web);
    const SN = 90, shards = new THREE.InstancedMesh(new THREE.CircleGeometry(0.09, 3), mat(0xeef9ff, { t: true, o: 0.9, r: 0.05, m: 0.3, side: THREE.DoubleSide, e: 0xffffff, ei: 0.45 }), SN); shards.frustumCulled = false; scene.add(shards);
    const SV = []; for (let i = 0; i < SN; i++) SV.push([(R() - 0.5) * 2.2, (R() - 0.5) * 0.9, 0.6 + R() * 2.2, (R() - 0.5) * 1.5, R() * 6, 0.5 + R() * 1.3]);
    return {
      update(s) {
        const t = s.t ?? 0, old = !!s.old;
        for (let i = 0; i < DN; i++) { const z = -((i * 4 - t * 14) % 120 + 120) % 120 - 2; dm.position.set(0, -0.185, z); dm.rotation.set(-Math.PI / 2, 0, 0); dm.scale.setScalar(1); dm.updateMatrix(); dash_.setMatrixAt(i, dm.matrix); }
        dash_.instanceMatrix.needsUpdate = true;
        for (let i = 0; i < TN; i++) { const [x, z0, sc] = TP[i]; const z = -(((-z0) + t * 14) % 120) + 0 - 6; dm.position.set(x, 1.1 * sc - 0.2, z - 0); dm.rotation.set(0, 0, 0); dm.scale.setScalar(sc); dm.updateMatrix(); trees.setMatrixAt(i, dm.matrix); }
        trees.instanceMatrix.needsUpdate = true;
        dashNew.visible = !old; dashOld.visible = old; frameNew.visible = !old; frameOld.visible = old; wheel.visible = !old;
        const w = s.web ?? 0; webM.opacity = w > 0.01 ? 1 : 0; web.scale.setScalar(Math.max(0.01, 0.15 + 0.85 * w));
        const sh = s.shatter ?? 0; pane.visible = sh < 0.02; shards.visible = sh > 0.02;
        if (sh > 0.02) {
          for (let i = 0; i < SN; i++) { const [x, y, vz, vy, sp, sc] = SV[i]; const u = sh;
            dm.position.set(x * (1 + u * 0.6), 1.46 + y + vy * u - 1.2 * u * u, -0.98 + vz * u * 0.75); dm.rotation.set(sp * u * 3, sp * u * 2, sp); dm.scale.setScalar(sc); dm.updateMatrix(); shards.setMatrixAt(i, dm.matrix); }
          shards.instanceMatrix.needsUpdate = true;
        }
      },
    };
  },

  manhole(scene) {
    // Street with a manhole at (0, 0, 0). Asphalt has an alpha cut-out (round r 0.33 or square side 0.62 by state.shape).
    // Shaft 3 m deep with ladder. Lid group: state.lid = [x, y, z, rx, ry, rz, spin] (rotation order YXZ, spin = about the lid's
    // own axis, for rolling). Round lid r 0.36, square lid 0.66. state: t, shape "round"|"square", cones (bool).
    scene.background = new THREE.Color(0xa9d0f0);
    lights(scene, { sun: [-3, 8, 5], target: [0, 0, -1], sunI: 2.5, hemi: 1.0, env: 0.6, box: 8 });
    const GW = 14, GD = 14, GZ = -3;                                 // ground plane: x -7..7, z -10..4
    const holeTex = (sq) => canvasTex(1024, 1024, (g, w, h) => {
      g.fillStyle = "#55585f"; g.fillRect(0, 0, w, h); noise(g, w, h, 4000, 0.06, 9);
      g.fillStyle = "#e8e4d6"; for (let i = 0; i < 6; i++) g.fillRect(w * 0.5 - 6, h * (0.05 + i * 0.09), 12, h * 0.04);
      g.globalCompositeOperation = "destination-out";
      const cx = w * (0 + GW / 2) / GW, cy = h * (0 - (GZ - GD / 2)) / GD;
      if (sq) { const r = 0.31 / GW * w; g.fillRect(cx - r, cy - r, 2 * r, 2 * r); }
      else { g.beginPath(); g.arc(cx, cy, 0.33 / GW * w, 0, 7); g.fill(); }
    });
    const TR = holeTex(false), TS = holeTex(true);
    const gm = mat(0xffffff, { map: TR, r: 0.9 }); gm.alphaTest = 0.5;
    const ground = plane(GW, GD, gm); put(ground, 0, 0, GZ, 0, -Math.PI / 2); scene.add(ground);
    // sidewalk + buildings
    add(scene, put(rbox(GW, 0.15, 2.0, 0xc9c4b8, { r: 0.9 }), 0, 0.075, -4.6));
    add(scene, put(rbox(GW, 0.16, 0.12, 0x9a968c, { r: 0.9 }), 0, 0.08, -3.6));
    for (const [x, w, h, c] of [[-4.5, 3.2, 5, "#c98a6a"], [-1.2, 3.0, 6.5, "#d8c7a2"], [2.0, 3.2, 5.5, "#9fb4c8"], [5.2, 3.0, 6, "#c9a0a0"]])
      add(scene, put(rbox(w, h, 0.4, 0xffffff, { material: mat(0xffffff, { map: TEX.blocks(c, [2, 3]), r: 0.9 }) }), x, h / 2, -5.8));
    // cones
    const cones = new THREE.Group(); scene.add(cones);
    for (const [x, z] of [[-0.9, 0.5], [0.95, -0.6], [-0.7, -0.9]]) {
      add(cones, put(cyl(0.02, 0.16, 0.45, 0xf07a2a, { r: 0.6 }), x, 0.225, z));
      add(cones, put(cyl(0.11, 0.135, 0.07, 0xffffff, { r: 0.6 }), x, 0.2, z));
      add(cones, put(rbox(0.36, 0.03, 0.36, 0x2a2a2a), x, 0.015, z));
    }
    // shafts
    const cm = mat(0xffffff, { map: TEX.concrete("#6d6a64", [2, 3]), r: 0.95, side: THREE.BackSide });
    const shR = new THREE.Group(), shS = new THREE.Group(); scene.add(shR, shS);
    add(shR, put(mesh(new THREE.CylinderGeometry(0.33, 0.33, 3, 32, 1, true), cm), 0, -1.5, 0));
    add(shR, put(mesh(new THREE.TorusGeometry(0.345, 0.03, 10, 40), mat(0x3a3c40, { m: 0.6, r: 0.4 })), 0, 0.005, 0, 0, Math.PI / 2));
    const cmF = mat(0xffffff, { map: TEX.concrete("#6d6a64", [2, 3]), r: 0.95 });
    for (const [x, z, ry] of [[0, -0.31, 0], [0, 0.31, Math.PI], [-0.31, 0, Math.PI / 2], [0.31, 0, -Math.PI / 2]])
      add(shS, put(plane(0.62, 3, cmF), x, -1.5, z, ry));
    for (const [x, z, w, d] of [[0, -0.33, 0.7, 0.04], [0, 0.33, 0.7, 0.04], [-0.33, 0, 0.04, 0.7], [0.33, 0, 0.04, 0.7]])
      add(shS, put(rbox(w, 0.02, d, 0x3a3c40, { m: 0.6, r: 0.4 }), x, 0.005, z));
    const bottom = plane(0.8, 0.8, mat(0x3c3a36, { r: 1 })); put(bottom, 0, -3, 0, 0, -Math.PI / 2); scene.add(bottom);
    for (let k = 0; k < 9; k++) add(scene, put(cyl(0.012, 0.012, 0.3, 0x9aa0a8, { m: 0.7 }), 0, -0.25 - k * 0.3, -0.27, 0, 0, Math.PI / 2));
    const lamp = new THREE.PointLight(0xfff0d0, 3, 4, 1.5); lamp.position.set(0, -2.2, 0); scene.add(lamp);
    // lids
    const lidTex = canvasTex(512, 512, (g, w, h) => {
      g.fillStyle = "#4a4c52"; g.fillRect(0, 0, w, h); noise(g, w, h, 2500, 0.1, 3);
      g.strokeStyle = "#6c6f76"; g.lineWidth = 10;
      for (let r = 60; r < 250; r += 60) { g.beginPath(); g.arc(256, 256, r, 0, 7); g.stroke(); }
      for (let i = 0; i < 12; i++) { const a = i / 12 * 6.28; g.beginPath(); g.moveTo(256 + Math.cos(a) * 60, 256 + Math.sin(a) * 60); g.lineTo(256 + Math.cos(a) * 240, 256 + Math.sin(a) * 240); g.stroke(); }
      g.fillStyle = "#7a7e86"; g.font = "bold 64px Arial"; g.textAlign = "center"; g.fillText("SEWER", 256, 278);
    });
    const sqTex = canvasTex(512, 512, (g, w, h) => {
      g.fillStyle = "#4a4c52"; g.fillRect(0, 0, w, h); noise(g, w, h, 2500, 0.1, 4);
      g.strokeStyle = "#6c6f76"; g.lineWidth = 10; for (let k = 1; k < 8; k++) { g.beginPath(); g.moveTo(k * 64, 20); g.lineTo(k * 64, 492); g.stroke(); g.beginPath(); g.moveTo(20, k * 64); g.lineTo(492, k * 64); g.stroke(); }
      g.strokeRect(20, 20, 472, 472);
    });
    const LG = new THREE.Group(); LG.rotation.order = "YXZ"; scene.add(LG);
    const spin = new THREE.Group(); LG.add(spin);
    const iron = mat(0x4a4c52, { m: 0.55, r: 0.45 });
    const lidR = new THREE.Group(); spin.add(lidR);
    add(lidR, mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.05, 48), [iron, mat(0xffffff, { map: lidTex, m: 0.5, r: 0.45 }), iron]));
    const lidS = new THREE.Group(); spin.add(lidS);
    add(lidS, rbox(0.66, 0.05, 0.66, 0xffffff, { material: mat(0xffffff, { map: sqTex, m: 0.5, r: 0.45 }), rad: 0.01 }));
    return {
      update(s) {
        const sq = s.shape === "square";
        if (gm.map !== (sq ? TS : TR)) { gm.map = sq ? TS : TR; gm.needsUpdate = true; }
        shR.visible = !sq; shS.visible = sq; lidR.visible = !sq; lidS.visible = sq; cones.visible = s.cones ?? true;
        const l = s.lid ?? [0, 0.025, 0, 0, 0, 0, 0];
        LG.position.set(l[0], l[1], l[2]); LG.rotation.set(l[3], l[4], l[5]); spin.rotation.y = l[6] ?? 0;
      },
    };
  },

  springlab(scene) {
    // 1943 engineer workshop. Wall z -3.4, shelf (top y 1.45, x -0.6..0.6, z -3.05), desk (top y 0.92, x 0.2..2.2, z -2.7),
    // book steps on the desk, chair seat y 0.5 at x 2.0, floor.  Navy instrument box on the desk (x 1.8) on 4 springs.
    // state: year, sl / sl2 = slinky bezier [[a],[c1],[c2],[b]] (null hides), rock (instrument wobble, rad), coils (wire tests 0..1)
    scene.background = new THREE.Color(0xcfc3a8);
    lights(scene, { sun: [-3, 7, 4], target: [0.6, 0.8, -2.6], sunI: 2.2, hemi: 1.0, env: 0.6, box: 6 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.planks("#6f5034", [6, 5]), r: 0.8 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const wm = mat(0xffffff, { map: TEX.blocks("#9fb0a0", [4, 2]), r: 0.95 });
    add(scene, put(mesh(new THREE.BoxGeometry(16, 4.6, 0.2), wm), 0, 2.3, -3.5));
    const cal = plane(0.5, 0.63, mat(0xffffff, { map: TEX.calendar("1943"), r: 0.8 })); put(cal, -1.6, 2.0, -3.39); scene.add(cal); let calY = "1943";
    const NAVY = plane(0.9, 0.5, mat(0xffffff, { map: TEX.label("U.S. NAVY", "#1f3a68", "#f4e9c8", 1024, 560, "bold 170px Poppins, Arial"), r: 0.7 })); put(NAVY, 1.5, 2.05, -3.39); scene.add(NAVY);
    // shelf + spare springs
    add(scene, put(rbox(1.3, 0.05, 0.42, 0x5a3e26), 0, 1.425, -3.18));
    for (const x of [-0.55, 0.55]) add(scene, put(rbox(0.04, 0.22, 0.3, 0x4a3420), x, 1.3, -3.3));
    const springM = mat(0xc8ccd2, { m: 0.9, r: 0.28 });
    for (const x of [-0.45, -0.3]) { const g = new THREE.Group(); put(g, x, 1.45, -3.2); scene.add(g);
      for (let k = 0; k < 14; k++) add(g, put(mesh(new THREE.TorusGeometry(0.06, 0.006, 6, 24), springM), 0, 0.005 + k * 0.0105, 0, 0, Math.PI / 2)); }
    // desk + books
    add(scene, put(rbox(2.2, 0.08, 0.9, 0xffffff, { material: mat(0xffffff, { map: TEX.planks("#8d6440", [2, 1]) }), rad: 0.02 }), 1.2, 0.88, -2.75));
    for (const x of [0.2, 2.2]) for (const z of [-3.1, -2.4]) add(scene, put(rbox(0.07, 0.86, 0.07, 0x4a3524), x, 0.43, z));
    const BOOK = [[0.45, 0.24, 0x8a2f2a], [0.45, 0.24, 0x2f4a7a], [0.45, 0.06, 0x3f6a3a], [0.75, 0.1, 0x8a6a2a], [0.75, 0.06, 0x6a2a5a]];
    let by = 0.92; for (const [x, h, c] of BOOK.slice(0, 2)) { add(scene, put(rbox(0.34, h / 2, 0.26, c, { r: 0.7, rad: 0.01 }), 0.85, by + h / 4, -2.95)); by += h / 2; }
    add(scene, put(rbox(0.34, 0.1, 0.26, 0x8a6a2a, { r: 0.7, rad: 0.01 }), 1.22, 0.97, -2.9));
    // blueprint
    add(scene, put(plane(0.6, 0.4, mat(0x3a64a8, { r: 0.9 })), 1.3, 0.925, -2.6, 0.15, -Math.PI / 2));
    // instrument box on springs
    const ins = new THREE.Group(); put(ins, 1.85, 0.92, -2.85); scene.add(ins);
    add(ins, put(rbox(0.4, 0.03, 0.3, 0x2a2c30), 0, 0.015, 0));
    const box = new THREE.Group(); put(box, 0, 0.16, 0); ins.add(box);
    add(box, rbox(0.34, 0.16, 0.24, 0x3c4a3a, { m: 0.3, r: 0.5 }));
    add(box, put(cyl(0.07, 0.07, 0.02, 0xf3ecd9), 0, 0.03, 0.125, 0, Math.PI / 2));
    const needle = put(rbox(0.005, 0.06, 0.004, 0xd33), 0, 0.05, 0.137); box.add(needle);
    for (const [x, z] of [[-0.13, -0.08], [0.13, -0.08], [-0.13, 0.08], [0.13, 0.08]]) for (let k = 0; k < 6; k++)
      add(ins, put(mesh(new THREE.TorusGeometry(0.025, 0.004, 6, 16), springM), x, 0.03 + k * 0.012, z, 0, Math.PI / 2));
    // chair
    add(scene, put(rbox(0.45, 0.05, 0.45, 0x5a3e26), 2.0, 0.5, -2.05));
    add(scene, put(rbox(0.45, 0.5, 0.04, 0x5a3e26), 2.0, 0.75, -2.27));
    for (const x of [1.8, 2.2]) for (const z of [-2.25, -1.85]) add(scene, put(rbox(0.04, 0.5, 0.04, 0x4a3420), x, 0.25, z));
    // wire test coils on the desk
    const tests = new THREE.Group(); put(tests, 0.55, 0.92, -2.5); scene.add(tests);
    const TC = [0xb87333, 0xc8ccd2, 0x8a8f96, 0xd4af37];
    for (let i = 0; i < 4; i++) { const g = new THREE.Group(); put(g, i * 0.16, 0, (i % 2) * 0.05); tests.add(g);
      for (let k = 0; k < 10; k++) add(g, put(mesh(new THREE.TorusGeometry(0.05, 0.005, 6, 20), mat(TC[i], { m: 0.85, r: 0.3 })), 0, 0.005 + k * 0.011, 0, 0, Math.PI / 2)); }
    const S1 = slinkyMesh(scene), S2 = slinkyMesh(scene);
    return {
      update(s) {
        S1.set(s.sl); S2.set(s.sl2);
        const r = s.rock ?? 0; box.rotation.z = r; box.rotation.x = r * 0.5; needle.rotation.z = -r * 3;
        tests.visible = (s.coils ?? 0) > 0; tests.children.forEach((g, i) => g.visible = i < Math.ceil((s.coils ?? 0) * 4));
        if (s.year && String(s.year) !== calY) { calY = String(s.year); cal.material.map = TEX.calendar(calY); cal.material.needsUpdate = true; }
      },
    };
  },

  stairs(scene) {
    // Modern home staircase descending in +x: step k top y = 1.44 - 0.18k, x = k*0.3 .. (k+1)*0.3 (k = 0..7), z -1.6..-0.6.
    // Landing (k = -1) x -1..0 at y 1.62. Floor at y 0 from x 2.4.  state: sl, sl2, sl3 (slinky beziers)
    scene.background = new THREE.Color(0xf2ece2);
    lights(scene, { sun: [-2, 7, 5], target: [1.2, 0.8, -1.1], sunI: 2.3, hemi: 1.1, env: 0.7, box: 6 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.planks("#c79a6a", [6, 5]), r: 0.6 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    const wall = canvasTex(512, 512, (g, w, h) => { g.fillStyle = "#e9dfcf"; g.fillRect(0, 0, w, h); g.strokeStyle = "#ddd0bb"; g.lineWidth = 6;
      for (let x = 0; x < w; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } }, [6, 3]);
    add(scene, put(mesh(new THREE.BoxGeometry(16, 4.6, 0.2), mat(0xffffff, { map: wall, r: 0.9 })), 0, 2.3, -1.75));
    const wood = mat(0xffffff, { map: TEX.planks("#a8744a", [1, 1]), r: 0.6 }), run = mat(0x9c3b3b, { r: 0.95 });
    add(scene, put(rbox(1.2, 1.62, 1.0, 0, { material: wood, rad: 0.01 }), -0.6, 0.81, -1.1));
    for (let k = 0; k < 8; k++) { const y = 1.44 - 0.18 * k;
      add(scene, put(rbox(0.3, y, 1.0, 0, { material: wood, rad: 0.008 }), k * 0.3 + 0.15, y / 2, -1.1));
      add(scene, put(rbox(0.3, 0.008, 0.5, 0x9c3b3b, { material: run }), k * 0.3 + 0.15, y + 0.004, -1.1)); }
    // banister
    const ban = mat(0x6a4a30, { r: 0.5 });
    for (let k = 0; k < 8; k++) add(scene, put(cyl(0.015, 0.015, 0.8, 0, { material: mat(0xf4f1ea, { r: 0.6 }) }), k * 0.3 + 0.15, 1.44 - 0.18 * k + 0.4, -1.52));
    const rail = put(rbox(2.6, 0.05, 0.06, 0, { material: ban }), 1.2, 1.44 - 0.18 * 3.5 + 0.82, -1.52, 0, 0, -Math.atan2(0.18, 0.3)); scene.add(rail);
    // picture frames
    for (const [x, y, c] of [[0.3, 2.4, "#7fa8c9"], [1.2, 2.2, "#e0b05a"], [2.1, 2.0, "#9cc48a"]]) {
      add(scene, put(rbox(0.42, 0.34, 0.03, 0x3a2a1c), x, y, -1.64)); add(scene, put(plane(0.34, 0.26, mat(new THREE.Color(c).getHex(), { r: 0.8 })), x, y, -1.62)); }
    add(scene, put(plant(1.0), 3.2, 0, -1.3));
    const S = [slinkyMesh(scene, 0xd3d9e0), slinkyMesh(scene, 0xd94b8a), slinkyMesh(scene, 0x4a9ad9)];
    return { update(s) { S[0].set(s.sl); S[1].set(s.sl2); S[2].set(s.sl3); } };
  },

  toystore(scene) {
    // 1945 department-store toy counter. Counter top y 0.95 (x -1.4..1.4, z -1.6). Display stairs on the counter: 5 wooden
    // steps x -0.9..0.6, top y 0.95 + 0.1*(4-k).  Box pile at x 1.0 (state.stock 0..1).  Back wall with toy shelves + sign.
    // state: sl, sl2 (slinky beziers on the display stairs), stock, sign ("TOYS" or other)
    scene.background = new THREE.Color(0xe9dcc4);
    lights(scene, { sun: [-3, 7, 5], target: [0, 0.9, -1.8], sunI: 2.2, hemi: 1.1, env: 0.7, box: 7 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.tiles("#efe6d2", "#c9b994", [10, 8]), r: 0.4 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    add(scene, put(mesh(new THREE.BoxGeometry(16, 4.6, 0.2), mat(0xf2e6cc, { r: 0.9 })), 0, 2.3, -3.4));
    for (let i = -6; i <= 6; i++) add(scene, put(rbox(0.08, 4.6, 0.08, 0xd9c7a2), i * 1.2, 2.3, -3.28));
    const sign = new THREE.Group(); put(sign, 0, 2.9, -3.25); scene.add(sign);
    add(sign, rbox(2.6, 0.5, 0.08, 0x2a5a3a, { rad: 0.05 }));
    const SL = (x) => TEX.label(x, "#2a5a3a", "#f4e3a1", 1024, 200, "bold 110px Poppins, Arial");
    const signFace = add(sign, put(plane(2.5, 0.46, mat(0xffffff, { map: SL("TOYS · GAMES"), r: 0.6 })), 0, 0, 0.05)); let signTxt = "TOYS · GAMES";
    // shelves with toys
    const R = rng(17);
    for (const y of [1.3, 1.9]) { add(scene, put(rbox(5.0, 0.05, 0.4, 0x8a6440), 0, y, -3.1));
      for (let i = 0; i < 14; i++) { const c = [0xd9473e, 0xf2c230, 0x3d7fe2, 0x5aa36a, 0xe07a3a][i % 5], w = 0.18 + R() * 0.14, h = 0.16 + R() * 0.22;
        add(scene, put(rbox(w, h, 0.22, c, { r: 0.6, rad: 0.01 }), -2.3 + i * 0.35, y + 0.025 + h / 2, -3.1)); } }
    // counter
    add(scene, put(rbox(2.8, 0.9, 0.7, 0x7a5232, { rad: 0.02 }), 0, 0.45, -1.6));
    add(scene, put(rbox(2.9, 0.05, 0.8, 0xffffff, { material: mat(0xffffff, { map: TEX.planks("#a8744a", [2, 1]) }), rad: 0.01 }), 0, 0.925, -1.6));
    add(scene, put(plane(1.6, 0.34, mat(0xffffff, { map: TEX.label("$1", "#d9473e", "#ffffff", 1024, 220), r: 0.6 })), 0, 0.5, -1.24));
    const stepM = mat(0xffffff, { map: TEX.planks("#e2b98a", [1, 1]), r: 0.6 });
    for (let k = 0; k < 5; k++) { const h = 0.1 * (5 - k); add(scene, put(rbox(0.3, h, 0.36, 0, { material: stepM, rad: 0.006 }), -0.9 + k * 0.3 + 0.15, 0.95 + h / 2, -1.6)); }
    // box pile
    const pile = new THREE.Group(); put(pile, 0.85, 0.95, -1.72); scene.add(pile);
    const bxT = TEX.label("SLINKY", "#f2c230", "#2a2a2a", 512, 256, "bold 120px Poppins, Arial");
    const boxes = [];
    for (let i = 0; i < 12; i++) { const b = put(rbox(0.16, 0.08, 0.16, 0xffffff, { material: mat(0xffffff, { map: bxT, r: 0.6 }), rad: 0.005 }),
      ((i % 3) - 1) * 0.17, 0.04 + Math.floor(i / 3) * 0.082, 0, (R() - 0.5) * 0.2); pile.add(b); boxes.push(b); }
    const S1 = slinkyMesh(scene), S2 = slinkyMesh(scene);
    return {
      update(s) {
        S1.set(s.sl); S2.set(s.sl2);
        const st = s.stock ?? 1; boxes.forEach((b, i) => b.visible = i < Math.round(st * boxes.length));
        if (s.sign && s.sign !== signTxt) { signTxt = s.sign; signFace.material.map = SL(s.sign); signFace.material.needsUpdate = true; }
      },
    };
  },

  bakery(scene) {
    // Three stations on one long counter (top y 0.9, z -1.2..-0.4):
    //  A) plate at x -2.6 with a hero cracker (holes) + bowl of puffy oyster crackers at x -2.0
    //  B) open oven at x 0: interior floor y 0.95, tray y 1.0, hero cracker CR (0.5 m, displaced plane) at (0, 1.02, -0.85)
    //  C) docker line at x 2.6..4.4: belt y 0.95 (z -0.8), roller with pins at x 3.2, dough tiles move +x with state.roll
    // state: puff 0..1 (bubbles in the oven cracker), holes (bool), vent 0..1 (steam from holes), heat 0..1, burn 0..1,
    //        roll (belt offset, m), trapped 0..1 (steam glow under the bubbles)
    scene.background = new THREE.Color(0xf1e6d6);
    lights(scene, { sun: [-2, 7, 5], target: [0, 1.0, -0.8], sunI: 2.2, hemi: 1.1, env: 0.7, box: 8 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.tiles("#efe6d8", "#d8cbb4", [10, 8]), r: 0.5 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    add(scene, put(mesh(new THREE.BoxGeometry(16, 4.6, 0.2), mat(0xffffff, { map: TEX.tiles("#f6f2ea", "#e2dccf", [16, 8]), r: 0.6 })), 0, 2.3, -1.9));
    add(scene, put(rbox(10, 0.9, 0.9, 0x6a8a9a, { rad: 0.02 }), 0, 0.45, -0.9));
    add(scene, put(rbox(10.1, 0.05, 1.0, 0xffffff, { material: mat(0xffffff, { map: TEX.planks("#c9a27a", [8, 1]) }), rad: 0.01 }), 0, 0.925, -0.9));
    const dough = (holes, burn = 0, puffy = false) => canvasTex(512, 512, (g, w, h) => {
      g.fillStyle = puffy ? "#efd7a4" : "#e2b46a"; g.fillRect(0, 0, w, h); noise(g, w, h, 2500, 0.08, 7); noise(g, w, h, 900, 0.06, 9, false);
      const gr = g.createRadialGradient(w / 2, h / 2, w * 0.3, w / 2, h / 2, w * 0.75); gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(120,60,10,0.45)");
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      if (burn > 0) { const R = rng(5); for (let i = 0; i < 7; i++) { const x = (0.2 + 0.6 * R()) * w, y = (0.2 + 0.6 * R()) * h;
        const b = g.createRadialGradient(x, y, 0, x, y, 60); b.addColorStop(0, `rgba(70,35,10,${0.85 * burn})`); b.addColorStop(1, "rgba(70,35,10,0)"); g.fillStyle = b; g.fillRect(0, 0, w, h); } }
      if (holes) for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
        const x = w * (0.2 + i * 0.2), y = h * (0.2 + j * 0.2);
        g.fillStyle = "#5a3412"; g.beginPath(); g.arc(x, y, 11, 0, 7); g.fill();
        g.strokeStyle = "rgba(255,240,200,0.5)"; g.lineWidth = 3; g.beginPath(); g.arc(x - 2, y - 2, 12, 2.5, 4.2); g.stroke(); }
    });
    const T_PLAIN = dough(false), T_HOLES = dough(true), T_BURN = dough(false, 1), T_RAW = dough(false, 0, true), T_RAWH = dough(true, 0, true);
    // A) plate + bowl
    add(scene, put(cyl(0.3, 0.26, 0.03, 0xf8f8f4, { r: 0.3 }), -2.6, 0.965, -0.85));
    const plateCr = put(rbox(0.32, 0.012, 0.32, 0xffffff, { material: [0, 0, 0, 0, 0, 0].map((_, k) => k === 2 ? mat(0xffffff, { map: T_HOLES, r: 0.8 }) : mat(0xc8964e, { r: 0.8 })), rad: 0.004 }), -2.6, 0.99, -0.85, 0.3);
    scene.add(plateCr);
    add(scene, put(cyl(0.2, 0.13, 0.12, 0x3d6fb0, { r: 0.4 }), -1.95, 1.0, -0.95));
    const R = rng(23);
    for (let i = 0; i < 16; i++) { const a = R() * 6.28, r = R() * 0.13; const s = sph(0.035, 0xe9c88a, { r: 0.8 }); s.scale.set(1, 0.6, 1); put(s, -1.95 + Math.cos(a) * r, 1.07 + R() * 0.04, -0.95 + Math.sin(a) * r); scene.add(s); }
    // B) oven
    const ov = new THREE.Group(); put(ov, 0, 0.93, -0.95); scene.add(ov);
    const dark = mat(0x2a2c30, { m: 0.5, r: 0.4, side: THREE.DoubleSide });
    add(ov, put(rbox(1.3, 0.06, 0.9, 0x2a2c30), 0, 0.0, 0)); add(ov, put(rbox(1.3, 0.06, 0.9, 0x2a2c30), 0, 0.7, 0));
    add(ov, put(rbox(0.06, 0.76, 0.9, 0x2a2c30), -0.65, 0.35, 0)); add(ov, put(rbox(0.06, 0.76, 0.9, 0x2a2c30), 0.65, 0.35, 0));
    add(ov, put(rbox(1.3, 0.76, 0.04, 0x1e2024), 0, 0.35, -0.45));
    add(ov, put(rbox(1.4, 0.25, 0.92, 0xd9dde2, { m: 0.6, r: 0.3 }), 0, 0.85, 0));
    for (let k = 0; k < 3; k++) add(ov, put(cyl(0.04, 0.04, 0.03, 0x2a2c30), -0.4 + k * 0.4, 0.87, 0.47, 0, Math.PI / 2));
    const hm = mat(0x401a08, { r: 0.5 }); hm.emissive = new THREE.Color(0xff5a10); hm.emissiveIntensity = 0;
    for (const y of [0.06, 0.64]) for (let k = 0; k < 4; k++) add(ov, put(cyl(0.012, 0.012, 1.15, 0, { material: hm }), 0, y, -0.3 + k * 0.2, 0, 0, Math.PI / 2));
    const glow = new THREE.PointLight(0xff7a30, 0, 2.5, 1.5); glow.position.set(0, 0.4, 0); ov.add(glow);
    add(ov, put(rbox(0.9, 0.015, 0.7, 0x8a8f96, { m: 0.8, r: 0.35 }), 0, 0.1, 0));
    // hero cracker (displaced)
    const SEG = 60, CW = 0.5, geo = new THREE.PlaneGeometry(CW, CW, SEG, SEG); geo.rotateX(-Math.PI / 2);
    const base = geo.attributes.position.array.slice();
    const crM = mat(0xffffff, { map: T_PLAIN, r: 0.75, side: THREE.DoubleSide });
    const CR = new THREE.Mesh(geo, crM); CR.castShadow = true; put(CR, 0, 1.045, -0.95); scene.add(CR);
    const BUB = []; { const r2 = rng(31); for (let i = 0; i < 10; i++) BUB.push([(r2() - 0.5) * 0.34, (r2() - 0.5) * 0.34, 0.025 + r2() * 0.035, 0.03 + r2() * 0.02]); }
    let lastPuff = -1, lastHoles = null;
    // steam
    const SN = 160, steam = new THREE.InstancedMesh(new THREE.SphereGeometry(0.006, 8, 6), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.55, roughness: 1 }), SN);
    steam.frustumCulled = false; scene.add(steam);
    const d = new THREE.Object3D(), HP = []; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) HP.push([-0.15 + i * 0.1, -0.15 + j * 0.1]);
    // C) docker line
    add(scene, put(rbox(2.2, 0.05, 0.5, 0x33363c, { r: 0.7 }), 3.5, 0.975, -0.8));
    for (const x of [2.4, 4.6]) add(scene, put(cyl(0.04, 0.04, 0.52, 0x8a8f96, { m: 0.8 }), x, 0.975, -0.8, 0, Math.PI / 2));
    const roller = new THREE.Group(); put(roller, 3.2, 1.11, -0.8); scene.add(roller);
    add(roller, put(cyl(0.08, 0.08, 0.46, 0xc8ccd2, { m: 0.85, r: 0.3 }), 0, 0, 0, 0, Math.PI / 2));
    for (let a = 0; a < 12; a++) for (let z = 0; z < 5; z++) { const pin = cyl(0.003, 0.005, 0.03, 0x9aa0a8, { m: 0.9 }); const an = a / 12 * 6.28;
      pin.position.set(Math.cos(an) * 0.092, Math.sin(an) * 0.092, -0.18 + z * 0.09); pin.rotation.z = an - Math.PI / 2; roller.add(pin); }
    add(scene, put(rbox(0.06, 0.25, 0.04, 0x55606e), 3.2, 1.1, -1.07));
    const tiles = []; const tRaw = mat(0xffffff, { map: T_RAW, r: 0.8 }), tDoc = mat(0xffffff, { map: T_RAWH, r: 0.8 });
    for (let i = 0; i < 8; i++) { const t = put(rbox(0.3, 0.012, 0.3, 0xffffff, { material: tRaw, rad: 0.003 }), 0, 1.007, -0.8); scene.add(t); tiles.push(t); }
    return {
      update(s) {
        const puff = s.puff ?? 0, holes = !!s.holes, burn = s.burn ?? 0;
        if (puff !== lastPuff || holes !== lastHoles) {
          lastPuff = puff; lastHoles = holes;
          const p = geo.attributes.position.array;
          for (let i = 0; i < p.length; i += 3) {
            const x = base[i], z = base[i + 2]; let y = 0;
            for (const [bx, bz, bh, bs] of BUB) y += (holes ? 0.03 : 1) * puff * bh * Math.exp(-((x - bx) ** 2 + (z - bz) ** 2) / (2 * bs * bs));
            const edge = Math.max(Math.abs(x), Math.abs(z)) / (CW / 2); y *= Math.max(0, 1 - Math.pow(edge, 6));
            p[i + 1] = base[i + 1] + y;
          }
          geo.attributes.position.needsUpdate = true; geo.computeVertexNormals();
        }
        const want = holes ? T_HOLES : (burn > 0.5 ? T_BURN : T_PLAIN); if (crM.map !== want) { crM.map = want; crM.needsUpdate = true; }
        const heat = s.heat ?? 0; hm.emissiveIntensity = 1.8 * heat; glow.intensity = 0.9 * heat;
        const v = s.vent ?? 0, t = s.t ?? 0;
        for (let i = 0; i < SN; i++) {
          const [hx, hz] = HP[i % HP.length], ph = ((i * 0.618) % 1), u = (t * 0.7 + ph) % 1;
          d.position.set(hx + 0.01 * Math.sin(i + t * 3), 1.05 + u * 0.45, -0.95 + hz + 0.01 * Math.cos(i * 1.3 + t * 2));
          d.scale.setScalar(v > 0 ? v * (0.5 + 1.4 * u) : 0.0001); d.updateMatrix(); steam.setMatrixAt(i, d.matrix);
        }
        steam.instanceMatrix.needsUpdate = true;
        const roll = s.roll ?? 0; roller.rotation.z = -roll / 0.1;
        tiles.forEach((tl, i) => { const x = 2.45 + ((i * 0.36 + roll) % 2.88); tl.position.x = x; tl.visible = x < 4.5; tl.material = x > 3.2 ? tDoc : tRaw; });
      },
    };
  },

  porch(scene) {
    // Wooden porch, house wall at z -2.2, door at x 1.5, lit window at x -1.6. Crate table (top y 0.62) at (0, -1.1) with the
    // hero cup at (0, 0.62, -1.0).  state: night 0..1, frost 0..1 (cup + table), pull 0..1.. (ice pop lifted by pull * 0.3 m),
    // frozen (bool: liquid -> ice), stir (rad, stick angle), empty (bool: no pop in the cup), win 0..1 (window light)
    const L_ = lights(scene, { sun: [-3, 7, 5], target: [0, 0.6, -1], sunI: 2.4, hemi: 1.0, env: 0.6, box: 6 });
    const day = new THREE.Color(0xa9d3f4), nite = new THREE.Color(0x14204a), warm = new THREE.Color(0xfff2df), moonC = new THREE.Color(0x9fb8ff);
    scene.background = day.clone();
    const stars = new THREE.Group(); scene.add(stars);
    const R = rng(8), sm = basic(0xffffff, { t: true, o: 0 });
    for (let i = 0; i < 90; i++) stars.add(put(mesh(new THREE.SphereGeometry(0.04 + R() * 0.05, 6, 5), sm, false), (R() - 0.5) * 50, 2 + R() * 16, -20));
    const mm = basic(0xfdf6d8, { t: true, o: 0 }); stars.add(put(mesh(new THREE.SphereGeometry(1.1, 24, 16), mm, false), -4.5, 9, -19));
    const grass = plane(60, 30, mat(0x7fb05c, { r: 1 })); put(grass, 0, -0.35, -8, 0, -Math.PI / 2); scene.add(grass);
    add(scene, put(mesh(new THREE.BoxGeometry(9, 0.12, 4.6), mat(0xffffff, { map: TEX.planks("#b98f66", [4, 3]) })), 0, -0.06, 0.1));
    const sid = mat(0xffffff, { map: TEX.siding("#dfe8d2", [6, 8]), r: 0.85 });
    add(scene, put(mesh(new THREE.BoxGeometry(5.2, 3.4, 0.2), sid), 1.0, 1.7, -2.2));
    add(scene, put(rbox(1.0, 2.1, 0.08, 0x8a4b32, { rad: 0.02 }), 2.35, 1.05, -2.07));
    add(scene, put(sph(0.04, 0xf1c34a, { m: 0.8, r: 0.25 }), 1.98, 1.0, -2.0));
    add(scene, put(rbox(1.16, 1.16, 0.1, 0xfbfbf8, { rad: 0.02 }), 0.55, 1.75, -2.08));
    const wm = mat(0x9fcfee, { r: 0.1, e: 0xffc860, ei: 0 }); add(scene, put(rbox(1.0, 1.0, 0.04, 0, { material: wm }), 0.55, 1.75, -2.02));
    add(scene, put(rbox(0.04, 1.0, 0.06, 0xfbfbf8), 0.55, 1.75, -2.0), put(rbox(1.0, 0.04, 0.06, 0xfbfbf8), 0.55, 1.75, -2.0));
    for (const x of [-4.2, -1.75, 3.9]) add(scene, put(rbox(0.12, 3.2, 0.12, 0xfbfbf8), x, 1.6, -2.0));
    add(scene, put(rbox(2.4, 0.07, 0.09, 0xfbfbf8), -2.98, 0.85, -2.0), put(rbox(2.4, 0.06, 0.07, 0xfbfbf8), -2.98, 0.12, -2.0));
    for (let i = 0; i < 9; i++) add(scene, put(rbox(0.05, 0.72, 0.05, 0xfbfbf8), -4.0 + i * 0.26, 0.48, -2.0));
    // crate table
    const cm = mat(0xffffff, { map: TEX.planks("#a87a4d", [1, 1]) });
    add(scene, put(rbox(0.8, 0.05, 0.55, 0, { material: cm, rad: 0.01 }), 0, 0.595, -1.05));
    for (const y of [0.12, 0.3, 0.48]) for (const z of [-1.3, -0.8]) add(scene, put(rbox(0.74, 0.11, 0.02, 0, { material: cm, rad: 0.005 }), 0, y, z));
    for (const x of [-0.35, 0.35]) for (const z of [-1.28, -0.82]) add(scene, put(rbox(0.05, 0.58, 0.05, 0, { material: cm }), x, 0.29, z));
    const frM = mat(0xffffff, { t: true, o: 0, r: 1, map: canvasTex(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); const r = rng(4); for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(255,255,255,${0.2 + 0.6 * r()})`; g.beginPath(); g.arc(r() * w, r() * h, 1 + r() * 4, 0, 7); g.fill(); } }), dw: false });
    const fr = plane(0.8, 0.55, frM); put(fr, 0, 0.623, -1.05, 0, -Math.PI / 2); scene.add(fr);
    // powder tin + jug
    const tin = new THREE.Group(); put(tin, -0.24, 0.62, -1.12); scene.add(tin);
    add(tin, put(cyl(0.06, 0.06, 0.14, 0xd9433e, { r: 0.4 }), 0, 0.07, 0)); add(tin, put(cyl(0.063, 0.063, 0.02, 0xf1c34a, { m: 0.5 }), 0, 0.15, 0));
    add(tin, put(cyl(0.0605, 0.0605, 0.06, 0xfff4da), 0, 0.07, 0));
    // cup
    const CX = 0.02, CZ = -0.98, Y0 = 0.62;
    const cup = put(cyl(0.085, 0.066, 0.19, 0, { open: true, material: mat(0xe6f4ff, { t: true, o: 0.32, r: 0.05, side: THREE.DoubleSide, dw: false }), cast: false }), CX, Y0 + 0.095, CZ); scene.add(cup);
    add(scene, put(mesh(new THREE.TorusGeometry(0.085, 0.004, 10, 40), mat(0xffffff, { r: 0.1, t: true, o: 0.8 })), CX, Y0 + 0.19, CZ, 0, Math.PI / 2));
    const liq = put(cyl(0.078, 0.063, 0.15, 0xf0425a, { t: true, o: 0.88, r: 0.1 }), CX, Y0 + 0.08, CZ); scene.add(liq);
    const pop = new THREE.Group(); scene.add(pop);
    const iceM = mat(0xffffff, { r: 0.25, e: 0x801020, ei: 0.25, map: canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#f2506a"; g.fillRect(0, 0, w, h); noise(g, w, h, 1600, 0.45, 3, false); const r = rng(6); g.strokeStyle = "rgba(255,255,255,0.45)"; for (let i = 0; i < 22; i++) { g.lineWidth = 1 + r() * 2; g.beginPath(); const x = r() * w, y = r() * h; g.moveTo(x, y); g.lineTo(x + r() * 50 - 25, y + r() * 70 - 35); g.stroke(); } }) });
    const ice = cyl(0.077, 0.062, 0.155, 0, { material: iceM }); pop.add(put(ice, 0, 0.08, 0));
    const st = new THREE.Group(); pop.add(st); st.position.y = 0.03;
    const stick = rbox(0.022, 0.32, 0.009, 0xe2bd85, { rad: 0.004 }); st.add(put(stick, 0, 0.16, 0));
    return {
      update(s) {
        const n = s.night ?? 0, f = s.frost ?? 0;
        scene.background.copy(day).lerp(nite, n); sm.opacity = n * 0.9; mm.opacity = n;
        L_.sun.color.copy(warm).lerp(moonC, n); L_.sun.intensity = 2.4 - 1.5 * n; L_.hemi.intensity = 0.75 - 0.4 * n; scene.environmentIntensity = 0.45 - 0.28 * n;
        wm.emissiveIntensity = n * (s.win ?? 0.9); frM.opacity = 0.85 * f;
        const fz = !!s.frozen, emp = !!s.empty; liq.visible = !fz && !emp; ice.visible = fz; pop.visible = !emp; tin.visible = !fz && !s.notin;
        cup.material.opacity = 0.32 + 0.3 * f;
        pop.position.set(CX, Y0 + (s.pull ?? 0) * 0.3, CZ); pop.rotation.set(0, (s.spin ?? 0), 0);
        st.rotation.set(0, 0, fz ? 0 : 0.16 + 0.12 * Math.sin(s.stir ?? 0)); st.position.x = fz ? 0 : 0.03 * Math.cos(s.stir ?? 0);
      },
    };
  },
  popstand(scene) {
    // Seaside boardwalk: striped stand (counter top y 0.95, z -1.6), sea + sky behind, ice pops standing on the counter.
    // state: t (waves), n (visible pops 0..12), sign (string id 0 "FROZEN TREATS")
    scene.background = new THREE.Color(0x8fc9f2);
    lights(scene, { sun: [4, 8, 5], target: [0, 1, -1.5], sunI: 2.7, hemi: 1.0, env: 0.6, box: 7 });
    backdrop(scene, TEX.sky("#5fb0ee", "#e8f6ff"), -40, 160, 70, 18);
    const sea = plane(120, 26, mat(0x2f8fd0, { r: 0.25, m: 0.1 })); put(sea, 0, -0.5, -24, 0, -Math.PI / 2); scene.add(sea);
    const foam = []; for (let i = 0; i < 16; i++) { const w = plane(3 + (i % 4), 0.12, basic(0xffffff, { t: true, o: 0.6 })); put(w, -20 + i * 2.7, -0.48, -13 - (i % 5) * 1.6, 0, -Math.PI / 2); scene.add(w); foam.push(w); }
    const sand = plane(120, 8, mat(0xf0d9a4, { r: 1 })); put(sand, 0, -0.45, -8.2, 0, -Math.PI / 2); scene.add(sand);
    add(scene, put(mesh(new THREE.BoxGeometry(16, 0.12, 8), mat(0xffffff, { map: TEX.planks("#c39b6d", [6, 4]) })), 0, -0.06, 0));
    add(scene, put(rbox(2.2, 0.9, 0.6, 0xfdf6ea, { rad: 0.02 }), 0, 0.45, -1.7)); add(scene, put(rbox(2.36, 0.06, 0.76, 0xc98f55, { rad: 0.02 }), 0, 0.94, -1.68));
    for (let i = 0; i < 7; i++) add(scene, put(rbox(0.16, 0.84, 0.02, 0xe8505b, { rad: 0.004 }), -0.93 + i * 0.31, 0.44, -1.39));
    for (const x of [-1.08, 1.08]) add(scene, put(cyl(0.035, 0.035, 2.4, 0xfbfbf8), x, 1.2, -1.95));
    for (let i = 0; i < 10; i++) add(scene, put(rbox(0.25, 0.03, 1.15, i % 2 ? 0xffffff : 0xe8505b, { rad: 0.004 }), -1.125 + i * 0.25, 2.42, -1.55, 0, 0.28));
    add(scene, put(rbox(1.9, 0.42, 0.05, 0, { material: mat(0xffffff, { map: TEX.label("FROZEN TREATS", "#1f5fae", "#fff6d8", 1024, 230, "bold 116px Poppins, Arial") }), rad: 0.01 }), 0, 2.05, -1.2));
    const cols = [0xf2506a, 0xff9a3c, 0x7ac74f, 0x8b5fd0], pops = [];
    add(scene, put(rbox(1.9, 0.07, 0.34, 0xffffff, { r: 0.4 }), 0, 1.0, -1.55));
    for (let i = 0; i < 12; i++) { const g = new THREE.Group(); put(g, -0.82 + (i % 6) * 0.328, 1.03, i < 6 ? -1.64 : -1.46); scene.add(g);
      g.add(put(rbox(0.016, 0.12, 0.008, 0xe2bd85, { rad: 0.003 }), 0, 0.05, 0)); g.add(put(mesh(new THREE.CapsuleGeometry(0.045, 0.1, 8, 20), mat(cols[(i * 5 + (i > 5 ? 1 : 0)) % 4], { r: 0.25 })), 0, 0.19, 0)); pops.push(g); }
    return { update(s) { const t = s.t ?? 0, n = s.n ?? 12; foam.forEach((f, i) => { f.position.z = -13 - (i % 5) * 1.6 + 0.4 * Math.sin(t * 0.9 + i); }); pops.forEach((p, i) => { p.visible = i < n; }); } };
  },

  links(scene) {
    // Seaside golf links, fairway runs along -z.  Tee at (0.25, 0, -0.9); flags at z -11 (red, "half") and z -23 (yellow, "full").
    // state: t (waves, flags), f1 / f2 (flag visible), ball (bool: ball on the tee)
    scene.background = new THREE.Color(0x9fd0f4);
    lights(scene, { sun: [-5, 9, 4], target: [0, 0, -3], sunI: 2.7, hemi: 1.0, env: 0.6, box: 9 });
    backdrop(scene, TEX.sky("#66b2ee", "#eaf6ff"), -75, 260, 110, 30);
    const sea = plane(260, 30, mat(0x3b93cf, { r: 0.3 })); put(sea, 0, -0.7, -58, 0, -Math.PI / 2); scene.add(sea);
    const gT = (b, seed) => canvasTex(512, 512, (g, w, h) => { g.fillStyle = b; g.fillRect(0, 0, w, h); noise(g, w, h, 9000, 0.1, 2, true); noise(g, w, h, 5000, 0.1, 2, false); }, [10, 10]);
    const rough = plane(160, 70, mat(0xffffff, { r: 1, map: gT("#6aa247", 1) })); put(rough, 0, -0.02, -22, 0, -Math.PI / 2); scene.add(rough);
    const stripe = canvasTex(64, 512, (g, w, h) => { for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? "#8fcf5f" : "#7fc152"; g.fillRect(0, i * h / 16, w, h / 16 + 1); } });
    const fair = plane(6.5, 34, mat(0xffffff, { r: 1, map: stripe })); put(fair, 0, 0, -14, 0, -Math.PI / 2); scene.add(fair);
    const tee = plane(3.4, 2.6, mat(0x9ad86a, { r: 1 })); put(tee, 0, 0.004, -0.9, 0, -Math.PI / 2); scene.add(tee);
    const R = rng(12);
    for (const [x, z, w, h] of [[-16, -34, 15, 3.2], [15, -36, 17, 3.8], [-4, -42, 14, 2.4], [30, -30, 14, 3]]) { const m = sph(1, 0x5e9a45, { r: 1 }); m.scale.set(w, h, 6); add(scene, put(m, x, -0.5, z)); }
    for (const [x, z, r] of [[-5.6, -13, 1.1], [5.8, -17, 1.3]]) { const m = mesh(new THREE.CircleGeometry(1, 40), mat(0xf0dca8, { r: 1 }), false); m.scale.set(r, r * 1.6, 1); put(m, x * 0.92, 0.012, z, 0, -Math.PI / 2); scene.add(m); }
    for (let i = 0; i < 16; i++) { const s = i % 2 ? 1 : -1, x = s * (5 + R() * 5), z = -5 - R() * 24, k = 0.35 + R() * 0.45; add(scene, put(sph(k, R() < 0.3 ? 0xd9b832 : 0x4c8a3c, { r: 1, seg: 14 }), x, k * 0.6, z)); }
    for (let i = 0; i < 6; i++) { const g = new THREE.Group(); for (let j = 0; j < 4; j++) g.add(put(mesh(new THREE.SphereGeometry(1.6 + R(), 16, 12), basic(0xffffff), false), j * 1.9 - 3, R() * 0.7, 0)); put(g, -32 + i * 13, 15 + R() * 9, -70); scene.add(g); }
    const flag = (z, col) => { const g = new THREE.Group(); put(g, 0, 0, z); scene.add(g); g.add(put(cyl(0.05, 0.05, 2.6, 0xffffff), 0, 1.3, 0)); const f = plane(1.3, 0.75, mat(col, { side: THREE.DoubleSide, r: 0.8 }), true); g.add(put(f, 0.68, 2.2, 0)); const ho = mesh(new THREE.CircleGeometry(0.55, 32), mat(0xb9ec86, { r: 1 }), false); g.add(put(ho, 0, 0.015, 0, 0, -Math.PI / 2)); g.userData.f = f; return g; };
    const F1 = flag(-11, 0xe23b36), F2 = flag(-23, 0xf5c02a); F1.position.x = -1.5; F2.position.x = 1.75;
    const peg = new THREE.Group(); put(peg, 0.25, 0, -0.9); scene.add(peg);
    peg.add(put(cyl(0.012, 0.005, 0.07, 0xd08a45), 0, 0.035, 0)); const b = sph(0.034, 0xffffff, { r: 0.3 }); peg.add(put(b, 0, 0.1, 0));
    return { update(s) { F1.visible = !!s.f1; F2.visible = !!s.f2; b.visible = s.ball !== false; for (const F of [F1, F2]) F.userData.f.rotation.y = 0.25 * Math.sin((s.t ?? 0) * 4 + F.position.z); } };
  },
  golfball(scene) {
    // Macro golf balls (radius 0.3, centre y 0.5).  state: mode "tee" (grass + sky + wooden peg) | "lab" (dark blue, floating) | "bench"
    // (wood table, hammer); a = [kind, x], b = [kind, x] or null; kind smooth | scuffed | hammered | dimpled; spin (rad),
    // hm 0..1 (share of the hammer marks already made), ham 0..1 (hammer: 0 up, 1 hit)
    const L_ = lights(scene, { sun: [-3, 5, 4], target: [0, 0.5, 0], sunI: 2.6, hemi: 0.8, env: 0.5, box: 3 });
    const RB = 0.3, dirs = (n) => { const a = []; for (let i = 0; i < n; i++) { const y = 1 - 2 * (i + 0.5) / n, r = Math.sqrt(1 - y * y), p = i * Math.PI * (3 - Math.sqrt(5)); a.push([r * Math.cos(p), y, r * Math.sin(p)]); } return a; };
    const R = rng(21), rd = () => { const y = R() * 2 - 1, p = R() * 6.283, r = Math.sqrt(1 - y * y); return [r * Math.cos(p), y, r * Math.sin(p)]; };
    const dents = { smooth: [], dimpled: dirs(330).map(d => [d, 0.094, 0.0135]), hammered: dirs(150).map(d => { const j = rd(); const v = new THREE.Vector3(d[0] + j[0] * 0.05, d[1] + j[1] * 0.05, d[2] + j[2] * 0.05).normalize(); return [[v.x, v.y, v.z], 0.1 + R() * 0.03, 0.012 + R() * 0.005]; }), scuffed: [] };
    for (let i = 0; i < 130; i++) { const a = new THREE.Vector3(...rd()), ax = new THREE.Vector3(...rd()).cross(a).normalize(), n = 6 + Math.floor(R() * 16), w = 0.026 + R() * 0.024, dp = 0.01 + R() * 0.012; for (let k = 0; k < n; k++) { const v = a.clone().applyAxisAngle(ax, k * 0.022); dents.scuffed.push([[v.x, v.y, v.z], w * (0.6 + 0.4 * Math.sin(Math.PI * k / (n - 1))), dp]); } }
    for (let i = 0; i < 14; i++) dents.scuffed.push([rd(), 0.07 + R() * 0.07, 0.012 + R() * 0.008]);
    const COL = { smooth: [0.97, 0.96, 0.92], scuffed: [0.9, 0.85, 0.74], hammered: [0.95, 0.93, 0.87], dimpled: [1, 1, 1] };
    const make = (kind) => {
      const geo = new THREE.SphereGeometry(RB, 260, 130), p = geo.attributes.position, n = p.count, base = Float32Array.from(p.array), dep = new Float32Array(n), who = new Float32Array(n), D = dents[kind];
      for (let i = 0; i < n; i++) { const x = base[3 * i] / RB, y = base[3 * i + 1] / RB, z = base[3 * i + 2] / RB; for (let k = 0; k < D.length; k++) { const d = D[k][0], c = d[0] * x + d[1] * y + d[2] * z; if (c < 0.98) continue; const q = Math.acos(Math.min(1, c)) / D[k][1]; if (q < 1) { const v = D[k][2] * Math.pow(1 - q * q, kind === "dimpled" ? 0.8 : 1); if (v > dep[i]) { dep[i] = v; who[i] = ((k * 61) % D.length) / D.length; } } } }
      const col = new THREE.BufferAttribute(new Float32Array(3 * n), 3); geo.setAttribute("color", col);
      const m = mesh(geo, new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: kind === "scuffed" ? 0.75 : 0.32, clearcoat: kind === "scuffed" ? 0 : 0.5, clearcoatRoughness: 0.2 }));
      let last = -1; const set = (h) => { if (h === last) return; last = h; for (let i = 0; i < n; i++) { const e = who[i] <= h ? dep[i] : 0, k = 1 - e / RB; p.array[3 * i] = base[3 * i] * k; p.array[3 * i + 1] = base[3 * i + 1] * k; p.array[3 * i + 2] = base[3 * i + 2] * k; const sh = 1 - Math.min(0.62, e * (kind === "scuffed" ? 48 : 17)); for (let q = 0; q < 3; q++) col.array[3 * i + q] = COL[kind][q] * sh; } p.needsUpdate = true; col.needsUpdate = true; geo.computeVertexNormals(); };
      set(1); m.userData.set = set; return m;
    };
    const pool = {}; for (const sl of ["a", "b"]) for (const k in dents) { const m = make(k); m.visible = false; scene.add(m); pool[sl + k] = m; }
    const tee = new THREE.Group(), lab = new THREE.Group(), bench = new THREE.Group(); scene.add(tee, lab, bench);
    backdrop(tee, TEX.sky("#66b2ee", "#eaf6ff"), -14, 60, 26, 5);
    const gt = canvasTex(512, 512, (g, w, h) => { g.fillStyle = "#79bd4c"; g.fillRect(0, 0, w, h); noise(g, w, h, 9000, 0.12, 2, true); noise(g, w, h, 6000, 0.12, 2, false); }, [8, 8]);
    const gr = plane(40, 16, mat(0xffffff, { r: 1, map: gt })); put(gr, 0, -0.35, -5, 0, -Math.PI / 2); tee.add(gr);
    for (const [x, w, h] of [[-5, 6, 1.7], [4, 7, 2.1]]) { const m = sph(1, 0x5e9a45, { r: 1 }); m.scale.set(w, h, 2); tee.add(put(m, x, -0.5, -12)); }
    const im = new THREE.InstancedMesh(new THREE.ConeGeometry(0.012, 0.2, 4), mat(0x5fae3a, { r: 1 }), 1500), o3 = new THREE.Object3D(); for (let i = 0; i < 1500; i++) { put(o3, (R() - 0.5) * 5, -0.27, 0.6 - R() * 3.2, R() * 3, (R() - 0.5) * 0.5, (R() - 0.5) * 0.5); o3.scale.y = 0.6 + R() * 0.8; o3.updateMatrix(); im.setMatrixAt(i, o3.matrix); } im.receiveShadow = true; tee.add(im);
    const pegs = [0, 1].map(() => { const g = new THREE.Group(); g.add(put(cyl(0.12, 0.05, 0.1, 0xd99a55), 0, 0.17, 0)); g.add(put(cyl(0.05, 0.035, 0.6, 0xd99a55), 0, -0.16, 0)); tee.add(g); return g; });
    backdrop(lab, TEX.sky("#12305e", "#2f69a8"), -6, 40, 26, 0.5);
    const pl = mat(0xffffff, { map: TEX.planks("#a9713f", [3, 2]) }); bench.add(put(mesh(new THREE.BoxGeometry(6, 0.12, 3), pl), 0, 0.12, -0.3));
    const wall = plane(16, 9, mat(0xffffff, { map: TEX.planks("#80583a", [4, 4]) })); bench.add(put(wall, 0, 2, -3.2));
    bench.add(put(mesh(new THREE.TorusGeometry(0.17, 0.045, 16, 48), mat(0x5a3420, { r: 0.8 })), 0, 0.22, 0, 0, Math.PI / 2));
    for (const [x, z, r] of [[-0.95, -1.2, 0.16], [-0.6, -1.45, 0.16], [0.98, -1.35, 0.16]]) bench.add(put(sph(r, 0xf6f2e6, { r: 0.4 }), x, 0.18 + r, z));
    const ham = new THREE.Group(); put(ham, 1.0, 1.06, 0.05); bench.add(ham);
    ham.add(put(cyl(0.032, 0.026, 1.15, 0xc98a4b), -0.42, 0, 0, 0, 0, Math.PI / 2)); ham.add(put(cyl(0.075, 0.085, 0.3, 0x8b9099, { m: 0.8, r: 0.3 }), -0.95, -0.02, 0)); ham.add(put(cyl(0.05, 0.075, 0.08, 0x8b9099, { m: 0.8, r: 0.3 }), -0.95, -0.2, 0));
    return {
      update(s) {
        const m = s.mode ?? "tee"; tee.visible = m === "tee"; lab.visible = m === "lab"; bench.visible = m === "bench";
        scene.background = new THREE.Color(m === "tee" ? 0xa9d6f6 : m === "lab" ? 0x173a6c : 0x4a3222); L_.hemi.intensity = m === "lab" ? 0.55 : 0.8;
        for (const k in pool) pool[k].visible = false;
        [["a", s.a], ["b", s.b]].forEach(([sl, v], i) => { pegs[i].visible = !!v; if (!v) return; const x = pool[sl + v[0]]; x.visible = true; put(x, v[1], 0.5, 0, s.spin ?? 0, 0.35, 0.2); pegs[i].position.x = v[1]; if (v[0] === "hammered") x.userData.set(s.hm ?? 1); });
        ham.rotation.z = -0.42 * (1 - (s.ham ?? 0)) - 0.02;
      },
    };
  },
  typedesk(scene) {
    // 1950s bank office, seen from the typist's side.  Desk top y 0.78 (x -0.85..0.95, z -1.55..-0.75), typewriter at (0.2, 0.78, -1.2),
    // paper centre about (0.2, 1.17, -1.33), bottle at (-0.32, 0.78, -0.95).
    // state: page 0 typo "acount" | 1 white patch | 2 "account"; type 0..1 (keys moving), dab 0..1 (brush bottle -> typo), open (bool),
    // bot (bool: bottle visible), lab 0 "MISTAKE OUT" | 1 "LIQUID PAPER"
    scene.background = new THREE.Color(0xd9e2d3);
    lights(scene, { sun: [-3, 6, 5], target: [0, 0.8, -1.2], sunI: 2.3, hemi: 1.0, env: 0.65, box: 5 });
    const fl = plane(16, 14, mat(0xffffff, { map: TEX.tiles("#d8d2c0", "#b9b19a", [9, 8]), r: 0.4 })); put(fl, 0, 0, -1, 0, -Math.PI / 2); scene.add(fl);
    add(scene, put(mesh(new THREE.BoxGeometry(16, 4.6, 0.2), mat(0xb9cdb8, { r: 0.9 })), 0, 2.3, -3.2));
    add(scene, put(rbox(16, 1.0, 0.06, 0x8a6a48, { rad: 0.01 }), 0, 0.5, -3.08)); add(scene, put(rbox(16, 0.07, 0.1, 0x6e5236), 0, 1.02, -3.06));
    add(scene, put(rbox(1.5, 1.5, 0.08, 0xf4efe2), -1.7, 2.15, -3.07)); const wn = plane(1.36, 1.36, basic(0xffffff, { map: TEX.city(false) })); put(wn, -1.7, 2.15, -3.02); scene.add(wn);
    add(scene, put(rbox(0.05, 1.36, 0.05, 0xf4efe2), -1.7, 2.15, -3.0), put(rbox(1.36, 0.05, 0.05, 0xf4efe2), -1.7, 2.15, -3.0));
    for (let i = 0; i < 2; i++) { const x = 1.5 + i * 0.62; add(scene, put(rbox(0.58, 1.5, 0.5, 0x7d8b80, { m: 0.3, r: 0.5 }), x, 0.75, -2.75)); for (let k = 0; k < 4; k++) { add(scene, put(rbox(0.5, 0.31, 0.02, 0x8d9c90, { m: 0.3, r: 0.5 }), x, 0.21 + k * 0.36, -2.49)); add(scene, put(rbox(0.14, 0.03, 0.03, 0xd9dde0, { m: 0.8 }), x, 0.27 + k * 0.36, -2.47)); } }
    add(scene, put(cyl(0.26, 0.26, 0.05, 0x3a3f45), 1.2, 2.45, -3.05, 0, Math.PI / 2)); add(scene, put(cyl(0.23, 0.23, 0.06, 0xfdfbf2), 1.2, 2.45, -3.04, 0, Math.PI / 2));
    add(scene, put(rbox(0.02, 0.17, 0.01, 0x222222), 1.2, 2.52, -2.99), put(rbox(0.12, 0.02, 0.01, 0x222222), 1.25, 2.45, -2.99));
    const wood = mat(0xffffff, { map: TEX.planks("#9a6238", [2, 1]), r: 0.45 });
    add(scene, put(rbox(1.9, 0.06, 0.95, 0, { material: wood, rad: 0.02 }), 0.05, 0.75, -1.15)); for (const x of [-0.65, 0.75]) add(scene, put(rbox(0.42, 0.7, 0.8, 0, { material: wood, rad: 0.02 }), x, 0.36, -1.2));
    // typewriter
    const T = new THREE.Group(); put(T, 0.2, 0.78, -1.2); scene.add(T); const body = 0x2f8f8a;
    T.add(put(rbox(0.46, 0.07, 0.42, body, { r: 0.35, rad: 0.03 }), 0, 0.045, 0.02)); T.add(put(rbox(0.46, 0.13, 0.2, body, { r: 0.35, rad: 0.04 }), 0, 0.12, -0.09));
    T.add(put(rbox(0.4, 0.02, 0.2, 0x20302f, { rad: 0.01 }), 0, 0.083, 0.115, 0, 0.12)); T.add(put(rbox(0.2, 0.03, 0.01, 0xe9d9a0, { m: 0.6, r: 0.3 }), 0, 0.14, 0.015));
    const plat = new THREE.Group(); T.add(plat); plat.add(put(cyl(0.034, 0.034, 0.5, 0x23262b, { r: 0.6 }), 0, 0.215, -0.1, 0, 0, Math.PI / 2)); for (const x of [-0.27, 0.27]) plat.add(put(cyl(0.03, 0.03, 0.035, 0x111418), x, 0.215, -0.1, 0, 0, Math.PI / 2)); plat.add(put(rbox(0.12, 0.012, 0.012, 0xd9dde0, { m: 0.9, r: 0.2 }), -0.26, 0.25, -0.05, 0.6));
    const keys = []; for (let r = 0; r < 4; r++) for (let k = 0; k < 10; k++) { const q = cyl(0.0145, 0.0145, 0.014, 0xf6f1e0, { r: 0.4, seg: 16 }); put(q, -0.17 + k * 0.036 + r * 0.006, 0.122 - r * 0.012, 0.045 + r * 0.042); T.add(q); keys.push([q, q.position.y]); }
    T.add(put(rbox(0.22, 0.012, 0.025, 0xf6f1e0), 0, 0.075, 0.213));
    const page = (st) => canvasTex(780, 1000, (g, w, h) => { g.fillStyle = "#fffdf6"; g.fillRect(0, 0, w, h); g.fillStyle = "#26262c"; g.font = "bold 64px 'Courier New', monospace"; g.textBaseline = "alphabetic";
      g.fillText("Dear Mr. Smith,", 70, 190); g.fillText("Thank you for", 70, 340); g.fillText("choosing us.", 70, 430); g.fillText("Here is your", 70, 580);
      g.font = "bold 104px 'Courier New', monospace"; if (st === 0) { g.fillStyle = "#d22f27"; g.fillText("acount", 90, 730); g.fillStyle = "#26262c"; } if (st === 2) g.fillText("account", 90, 730);
      if (st > 0) { g.save(); g.globalCompositeOperation = "destination-over"; g.restore(); g.strokeStyle = "rgba(190,190,190,0.55)"; g.lineWidth = 5; g.beginPath(); g.ellipse(310, 700, 270, 74, -0.02, 0, 7); g.stroke(); } });
    const P_ = [0, 1, 2].map(page), pm = mat(0xffffff, { map: P_[0], r: 0.9, side: THREE.DoubleSide }); const pg = plane(0.36, 0.46, pm, true); plat.add(put(pg, 0, 0.42, -0.135, 0, -0.16));
    // bottle + brush
    const B = new THREE.Group(); put(B, -0.32, 0.78, -0.95); scene.add(B); const LB = ["MISTAKE OUT", "LIQUID PAPER"].map((s, i) => canvasTex(1024, 300, (g, w, h) => { g.fillStyle = i ? "#17181c" : "#f7f3e4"; g.fillRect(0, 0, w, h); g.fillStyle = i ? "#ffffff" : "#1f5f9e"; g.textAlign = "center"; g.font = "bold 80px Poppins, Arial"; const p = s.split(" "); for (const x of [0.25, 0.75]) { g.fillText(p[0], w * x, 128); g.fillText(p[1], w * x, 230); } }));
    B.add(put(cyl(0.05, 0.05, 0.1, 0xfdfdfb, { r: 0.12 }), 0, 0.05, 0)); B.add(put(cyl(0.024, 0.05, 0.03, 0xfdfdfb, { r: 0.12 }), 0, 0.115, 0)); const lm = mat(0xffffff, { map: LB[0], r: 0.5 }); B.add(put(cyl(0.0508, 0.0508, 0.066, 0, { material: lm, open: true }), 0, 0.05, 0, Math.PI / 2 + 0.22));
    const cap = new THREE.Group(); scene.add(cap); cap.add(put(cyl(0.022, 0.027, 0.09, 0x17181c, { r: 0.3 }), 0, 0.05, 0)); cap.add(put(cyl(0.004, 0.004, 0.07, 0xdddddd), 0, -0.03, 0)); cap.add(put(cyl(0.007, 0.004, 0.028, 0xffffff), 0, -0.075, 0));
    const a = new THREE.Vector3(-0.32, 0.905, -0.95), b = new THREE.Vector3(0.165, 1.148, -1.235);
    return { update(s) {
      const d = s.dab ?? 0, e = d * d * (3 - 2 * d); pm.map = P_[s.page ?? 0]; lm.map = LB[s.lab ? 1 : 0];
      const w = (s.t ?? 0) * 11, i0 = Math.floor(w); keys.forEach(([q, y], i) => (q.position.y = y - ((s.type ?? 0) && (i * 7 + 3) % 40 === (i0 * 13) % 40 ? 0.012 * (1 - (w - i0)) : 0))); plat.position.x = (s.type ?? 0) ? 0.05 - 0.012 * (i0 % 9) : 0;
      B.visible = s.bot !== false; cap.visible = B.visible; cap.position.lerpVectors(a, b, e); cap.position.y += 0.22 * Math.sin(Math.PI * e) + (s.lift ?? 0); cap.position.x += (s.rub ?? 0) * 0.07 * Math.sin((s.t ?? 0) * 16); cap.rotation.set(1.15 * e, 0, -0.35 * e);
    } };
  },
  bankwindow(scene) {
    // Street front of a bank: brick wall, big dark-blue painted glass (centre 0, 1.95, -2.0) with gold letters.  state: sign 0 "BAMK" | 1 patch | 2 "BANK"
    scene.background = new THREE.Color(0xa9cfee);
    lights(scene, { sun: [-4, 7, 5], target: [0, 1, -2], sunI: 2.6, hemi: 1.0, env: 0.6, box: 6 });
    const brick = canvasTex(512, 512, (g, w, h) => { g.fillStyle = "#d8cbb8"; g.fillRect(0, 0, w, h); const r = rng(3); for (let j = 0; j < 12; j++) for (let i = -1; i < 7; i++) { g.fillStyle = hexShade("#b5593f", 0.88 + r() * 0.24); g.fillRect(i * 80 + (j % 2) * 40 + 3, j * h / 12 + 3, 74, h / 12 - 6); } noise(g, w, h, 5000, 0.08, 4); }, [4, 2.4]);
    add(scene, put(mesh(new THREE.BoxGeometry(14, 6, 0.3), mat(0xffffff, { map: brick, r: 0.95 })), 0, 3, -2.3));
    const pav = plane(16, 9, mat(0xffffff, { map: TEX.concrete("#c9c7c0", [6, 4]) })); put(pav, 0, 0, 1.5, 0, -Math.PI / 2); scene.add(pav);
    add(scene, put(rbox(2.7, 1.7, 0.2, 0xe9dfc6, { rad: 0.03 }), 0, 2.45, -2.1)); add(scene, put(rbox(3.0, 0.14, 0.4, 0xe9dfc6, { rad: 0.03 }), 0, 1.54, -2.0));
    const T = [0, 1, 2].map(st => canvasTex(1250, 750, (g, w, h) => { g.fillStyle = "#1d3a66"; g.fillRect(0, 0, w, h); g.strokeStyle = "#f2c14e"; g.lineWidth = 16; g.strokeRect(40, 40, w - 80, h - 80); g.fillStyle = "#f2c14e"; g.textAlign = "center"; g.font = "bold 96px Georgia, serif"; g.fillText("TEXAS", w / 2, 210); g.font = "bold 290px Georgia, serif";
      const L = ["B", "A", st === 0 ? "M" : st === 1 ? "" : "N", "K"]; L.forEach((c, i) => { g.fillStyle = st === 0 && i === 2 ? "#ff6a4d" : "#f2c14e"; g.fillText(c, 215 + i * 275, 560); }); if (st === 1) { g.fillStyle = "#274a7e"; g.beginPath(); g.ellipse(765, 460, 165, 150, 0, 0, 7); g.fill(); } }));
    const pm = mat(0xffffff, { map: T[0], r: 0.25 }); add(scene, put(plane(2.5, 1.5, pm), 0, 2.45, -1.99));
    for (const [x, c] of [[1.55, 0xf2c14e], [1.85, 0x1d3a66]]) { add(scene, put(cyl(0.11, 0.1, 0.22, 0xb9bec6, { m: 0.6, r: 0.4 }), x, 0.11, -1.5)); add(scene, put(cyl(0.1, 0.1, 0.02, c, { r: 0.2 }), x, 0.215, -1.5)); }
    return { update(s) { pm.map = T[s.sign ?? 0]; } };
  },
  bottleline(scene) {
    // Factory line with white correction-fluid bottles.  state: t (belts move), lab 0/1
    scene.background = new THREE.Color(0xdfe8ee);
    lights(scene, { sun: [-4, 7, 5], target: [0, 0.8, -2], sunI: 2.3, hemi: 1.0, env: 0.7, box: 7 });
    const fl = plane(20, 16, mat(0xffffff, { map: TEX.tiles("#e7ebee", "#cfd6db", [10, 8]), r: 0.35 })); put(fl, 0, 0, -3, 0, -Math.PI / 2); scene.add(fl);
    add(scene, put(mesh(new THREE.BoxGeometry(20, 6, 0.2), mat(0x9fb9c9, { r: 0.9 })), 0, 3, -7)); for (let i = -3; i <= 3; i++) add(scene, put(rbox(1.5, 1.3, 0.05, 0xf6fbff, { material: mat(0xf6fbff, { e: 0xdff1ff, ei: 0.6 }) }), i * 2.1, 3.4, -6.87));
    const lab = canvasTex(1024, 300, (g, w, h) => { g.fillStyle = "#17181c"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; g.textAlign = "center"; g.font = "bold 92px Poppins, Arial"; for (const x of [0.25, 0.75]) { g.fillText("LIQUID", w * x, 128); g.fillText("PAPER", w * x, 230); } });
    const N = 14, rows = [-1.0, -1.9, -2.8, -3.8, -4.9], all = [], wm = mat(0xfdfdfb, { r: 0.15 }), cm = mat(0x17181c, { r: 0.3 }), lm = mat(0xffffff, { map: lab, r: 0.5 });
    rows.forEach((z, j) => { add(scene, put(rbox(14, 0.1, 0.5, 0x3b4048, { r: 0.8 }), 0, 0.72, z)); add(scene, put(rbox(14, 0.06, 0.04, 0xf0b532), 0, 0.79, z + 0.26)); for (let i = -3; i <= 3; i++) add(scene, put(rbox(0.08, 0.7, 0.4, 0x7b858f, { m: 0.5 }), i * 1.8, 0.35, z));
      for (let i = 0; i < N; i++) { const g = new THREE.Group(); g.add(put(cyl(0.12, 0.12, 0.24, 0, { material: wm }), 0, 0.12, 0)); g.add(put(cyl(0.058, 0.12, 0.06, 0, { material: wm }), 0, 0.27, 0)); g.add(put(cyl(0.052, 0.064, 0.2, 0, { material: cm }), 0, 0.4, 0)); g.add(put(cyl(0.122, 0.122, 0.16, 0, { material: lm, open: true }), 0, 0.12, 0, Math.PI / 2)); scene.add(g); all.push([g, i, j, z]); } });
    return { update(s) { const t = s.t ?? 0; for (const [g, i, j, z] of all) { const L = N * 0.5, x = (((i * 0.5 + t * 0.7 * (j % 2 ? -1 : 1)) % L) + L) % L - L / 2; g.position.set(x, 0.77, z); } } };
  },
  busstop(scene) {
    // Suburban street, school bus coming towards the camera (front bumper at z = s.z, body goes to -z).
    // state: col "#hex" body, txt "#hex" letters, z, x, dark 0..1 (dusk), lamp (bool), flash (bool), stop (bool), wagon (bool: horse cart instead), row (bool: 6 yellow buses), step (t of the horse)
    scene.background = new THREE.Color(0x9fcaf0);
    const Lg = lights(scene, { sun: [4, 8, 7], target: [0, 1, -2], sunI: 2.7, hemi: 1.0, env: 0.6, box: 10 }), H0 = Lg.hemi.intensity, S0 = Lg.sun.intensity, E0 = scene.environmentIntensity;
    const skyM = backdrop(scene, TEX.sky(), -60, 240, 90, 20).material, duskT = TEX.sky("#1a2348", "#c9786a"), dayT = skyM.map;
    const gr = plane(120, 90, mat(0x86bf64, { r: 1 })); put(gr, 0, -0.01, -25, 0, -Math.PI / 2); scene.add(gr);
    const rd = plane(7.4, 90, mat(0xffffff, { map: TEX.concrete("#6a6d74", [3, 30]), r: 0.9 })); put(rd, 0.2, 0, -25, 0, -Math.PI / 2); scene.add(rd);
    for (const x of [-3.6, 4.0]) add(scene, put(rbox(0.25, 0.14, 90, 0xd9d6cc), x, 0.05, -25)); for (const x of [-4.7, 5.1]) { const p = plane(2.0, 90, mat(0xffffff, { map: TEX.concrete("#c9c7c0", [2, 40]) })); put(p, x, 0.01, -25, 0, -Math.PI / 2); scene.add(p); }
    const winM = [], r = rng(5), HC = [0xf2e3c6, 0xc9dbe6, 0xe9b7a0, 0xd6e3c0];
    for (const sd of [-1, 1]) for (let i = 0; i < 6; i++) { const g = new THREE.Group(); put(g, sd * 9.2, 0, -9 - i * 7.5); scene.add(g); const c = HC[(i + (sd > 0 ? 2 : 0)) % 4];
      g.add(put(rbox(5, 3, 5, c, { r: 0.9 }), 0, 1.5, 0)); const rf = cyl(0.05, 3.9, 2, 0x7a4b3a, { seg: 4, r: 0.9 }); put(rf, 0, 4, 0, Math.PI / 4); g.add(rf);
      for (const x of [-1.3, 1.3]) { const m = mat(0xbfe0fb, { r: 0.2 }); winM.push(m); g.add(put(rbox(0.9, 1.0, 0.06, 0, { material: m }), x, 1.8, 2.53)); }
      g.add(put(rbox(0.8, 1.7, 0.06, 0x7a3c34), 0, 0.85, 2.53));
      const tx = sd * 6.1, tz = -5 - i * 7.5; add(scene, put(cyl(0.13, 0.18, 1.7, 0x7a5236), tx, 0.85, tz)); add(scene, put(sph(1.15 + r() * 0.3, 0x5d9e4e, { r: 0.9 }), tx, 2.6, tz)); }
    const txtT = canvasTex(1400, 300, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = "#ffffff"; g.font = "bold 232px Poppins, Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("SCHOOL BUS", w / 2, h / 2 + 12, w - 30); });
    const stopT = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#cf2f2a"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; g.font = "bold 92px Poppins, Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("STOP", w / 2, h / 2 + 6); });
    const bus = (full) => { const g = new THREE.Group(), bm = mat(0xffffff, { r: 0.4 }), tm = mat(0xffffff, { map: txtT, t: true, r: 0.85 }), bk = 0x1b1c20, hl = mat(0xf7f3df, { r: 0.2, e: 0xfff2c0, ei: 0 }), fl = [0, 1].map(() => mat(0xb02020, { r: 0.3, e: 0xff2a1a, ei: 0 })), gl = mat(0x33485c, { r: 0.08, m: 0.3 });
      g.add(put(rbox(1.55, 0.8, 1.4, 0, { material: bm, rad: 0.14 }), 0, 1.15, -0.75)); g.add(put(rbox(1.0, 0.56, 0.06, bk, { r: 0.4 }), 0, 1.08, -0.05)); for (let i = 0; i < 5; i++) g.add(put(rbox(0.94, 0.03, 0.03, 0xb9bec6, { m: 0.8, r: 0.3 }), 0, 0.87 + i * 0.105, -0.01));
      for (const x of [-0.93, 0.93]) { g.add(put(rbox(0.52, 0.42, 1.3, 0, { material: bm, rad: 0.16 }), x, 0.92, -0.75)); g.add(put(cyl(0.17, 0.17, 0.1, 0xc9ced6, { m: 0.7, r: 0.3 }), x, 1.0, -0.1, 0, Math.PI / 2)); g.add(put(cyl(0.14, 0.14, 0.12, 0, { material: hl }), x, 1.0, -0.08, 0, Math.PI / 2)); }
      g.add(put(rbox(2.4, 0.22, 0.2, bk), 0, 0.52, 0.02));
      g.add(put(rbox(2.45, 2.2, 6.6, 0, { material: bm, rad: 0.26 }), 0, 1.86, -4.65));
      g.add(put(rbox(2.06, 0.74, 0.06, bk), 0, 1.93, -1.35)); for (const x of [-0.5, 0.5]) g.add(put(rbox(0.94, 0.64, 0.04, 0, { material: gl }), x, 1.93, -1.31));
      g.add(put(rbox(2.2, 0.5, 0.2, 0, { material: bm, rad: 0.05 }), 0, 2.62, -1.33)); const tp = plane(2.1, 0.45, tm); put(tp, 0, 2.62, -1.222); g.add(tp);
      [-0.98, 0.98].forEach((x, i) => { g.add(put(cyl(0.13, 0.13, 0.1, bk), x, 3.0, -1.4, 0, Math.PI / 2)); g.add(put(cyl(0.1, 0.1, 0.12, 0, { material: fl[i] }), x, 3.0, -1.38, 0, Math.PI / 2)); });
      for (const x of [-1.235, 1.235]) { for (const y of [1.1, 1.45, 2.35]) g.add(put(rbox(0.03, 0.05, 6.3, bk), x, y, -4.65)); for (let i = 0; i < 7; i++) g.add(put(rbox(0.03, 0.6, 0.68, 0, { material: gl }), x, 1.9, -2.1 - i * 0.86)); }
      for (const x of [-0.98, 0.98]) for (const z of [-0.8, -6.2]) { g.add(put(cyl(0.47, 0.47, 0.32, 0x17181c, { r: 0.9 }), x, 0.47, z, 0, 0, Math.PI / 2)); g.add(put(cyl(0.2, 0.2, 0.34, 0xc9ced6, { m: 0.6 }), x, 0.47, z, 0, 0, Math.PI / 2)); }
      const st = new THREE.Group(); g.add(st); st.add(put(rbox(0.5, 0.06, 0.05, bk), 1.45, 1.75, -1.6)); st.add(put(cyl(0.36, 0.36, 0.03, 0xffffff, { seg: 8 }), 1.95, 1.75, -1.6, 0, Math.PI / 2, 0)); st.children[1].rotateY(Math.PI / 8); const sm = new THREE.Mesh(new THREE.CircleGeometry(0.32, 8, Math.PI / 8), mat(0xffffff, { map: stopT, r: 0.5 })); put(sm, 1.95, 1.75, -1.575); st.add(sm);
      g.userData = { bm, tm, hl, fl, st }; return g; };
    const A = bus(); scene.add(A); const ROW = []; for (let j = 0; j < 2; j++) for (let i = -1; i <= 1; i++) { const b = bus(); put(b, i * 2.75 + (j ? 1.35 : 0), 0, -j * 8.5); b.visible = false; b.userData.bm.color.set("#f5a800"); b.userData.tm.color.set("#0c0c0e"); b.userData.st.visible = false; scene.add(b); ROW.push(b); }
    // horse cart, side view, facing +x; rim of the cart at y 1.25
    const W = new THREE.Group(); scene.add(W); const wd = mat(0xffffff, { map: TEX.planks("#a8713f", [2, 1]), r: 0.8 }), hs = 0x8a5630;
    W.add(put(rbox(1.9, 0.5, 1.0, 0, { material: wd }), -0.85, 1.0, 0)); W.add(put(rbox(1.5, 0.06, 0.06, 0x6b4526), 0.75, 0.86, 0.36), put(rbox(1.5, 0.06, 0.06, 0x6b4526), 0.75, 0.86, -0.36)); const WH = [];
    for (const [x, z] of [[-1.45, 0.58], [-0.25, 0.58], [-1.45, -0.58], [-0.25, -0.58]]) { const w = new THREE.Group(); put(w, x, 0.45, z); w.add(mesh(new THREE.TorusGeometry(0.4, 0.045, 10, 30), mat(0x5b3a20))); for (let k = 0; k < 4; k++) w.add(put(rbox(0.78, 0.045, 0.035, 0x7a5230), 0, 0, 0, 0, 0, k * Math.PI / 4)); w.add(put(cyl(0.08, 0.08, 0.1, 0x3b2616), 0, 0, 0, 0, Math.PI / 2)); W.add(w); WH.push(w); }
    const HO = new THREE.Group(); put(HO, 1.35, 0, 0); W.add(HO); HO.add(put(rbox(1.15, 0.56, 0.46, hs, { rad: 0.22 }), 0, 1.12, 0)); HO.add(put(rbox(0.32, 0.8, 0.28, hs, { rad: 0.12 }), 0.62, 1.52, 0, 0, 0, -0.5)); HO.add(put(rbox(0.56, 0.27, 0.25, hs, { rad: 0.1 }), 0.96, 1.84, 0, 0, 0, -0.35)); HO.add(put(rbox(0.16, 0.7, 0.1, 0x33201a, { rad: 0.04 }), 0.46, 1.62, 0, 0, 0, -0.5)); for (const z of [-0.08, 0.08]) HO.add(put(cyl(0.01, 0.045, 0.15, hs), 0.76, 2.04, z)); HO.add(put(sph(0.032, 0x111111), 0.98, 1.92, 0.125)); HO.add(put(rbox(0.12, 0.62, 0.12, 0x33201a, { rad: 0.05 }), -0.62, 1.0, 0, 0, 0, -0.25));
    const LG = [[0.42, 0.15], [0.42, -0.15], [-0.42, 0.15], [-0.42, -0.15]].map(([x, z]) => { const l = new THREE.Group(); put(l, x, 0.95, z); l.add(put(cyl(0.085, 0.06, 0.85, hs), 0, -0.42, 0)); l.add(put(cyl(0.07, 0.085, 0.12, 0x2a1c14), 0, -0.88, 0)); HO.add(l); return l; });
    const dayS = new THREE.Color(1, 1, 1), nightS = new THREE.Color(0.75, 0.72, 0.85);
    return { update(s) { const t = s.t ?? 0, d = s.dark ?? 0, u = A.userData; A.visible = !s.wagon && !s.row; W.visible = !!s.wagon; ROW.forEach((b) => (b.visible = !!s.row));
      Lg.hemi.intensity = H0 * (1 - 0.8 * d); Lg.sun.intensity = S0 * (1 - 0.93 * d); scene.environmentIntensity = E0 * (1 - 0.8 * d); skyM.map = d > 0.35 ? duskT : dayT; skyM.color.lerpColors(dayS, nightS, d);
      winM.forEach((m, i) => { m.emissive.set(0xffc860); m.emissiveIntensity = d > 0.35 && i % 3 ? 0.9 * d : 0; });
      u.bm.color.set(s.col ?? "#f5a800"); u.tm.color.set(s.txt ?? "#0c0c0e"); A.position.set(s.x ?? 0, 0.015 * Math.sin(t * 23) * (s.bump ?? 0.4), s.z ?? 0); u.hl.emissiveIntensity = s.lamp ? 1.6 : 0; u.st.visible = !!s.stop;
      u.fl.forEach((m, i) => (m.emissiveIntensity = s.flash && Math.floor(t * 3) % 2 === i ? 2.2 : 0));
      if (s.wagon) { W.position.set(s.x ?? 0, 0, s.z ?? 0); WH.forEach((w) => (w.rotation.z = -t * 2.6)); LG.forEach((l, i) => (l.rotation.z = 0.42 * Math.sin(t * 6 + (i % 3 ? Math.PI : 0)))); HO.position.y = 0.03 * Math.abs(Math.sin(t * 6)); }
    } };
  },
  colorwall(scene) {
    // 1939 conference room: 50 paint strips (red -> lemon yellow) hang on the wall (centre 0, 2.2, -2.85; 10 x 5).
    // state: n (visible strips), sel 0..1 (the chosen strip grows, the others fade back)
    scene.background = new THREE.Color(0xd9d2c0);
    lights(scene, { sun: [-3, 6, 6], target: [0, 1.4, -2.5], sunI: 2.1, hemi: 1.0, env: 0.65, box: 6 });
    const fl = plane(14, 14, mat(0xffffff, { map: TEX.planks("#8d5a34", [4, 4]), r: 0.5 })); put(fl, 0, 0, 0, 0, -Math.PI / 2); scene.add(fl);
    add(scene, put(mesh(new THREE.BoxGeometry(14, 5.4, 0.2), mat(0xd3dccf, { r: 0.95 })), 0, 2.7, -3)); add(scene, put(rbox(14, 0.8, 0.06, 0x6e4a2e, { rad: 0.01 }), 0, 0.4, -2.88)); add(scene, put(rbox(14, 0.08, 0.1, 0x553720), 0, 0.82, -2.87));
    add(scene, put(rbox(2.72, 2.72, 0.05, 0xf4efe2, { rad: 0.02 }), 0, 2.26, -2.88)); const fr = 0x553720; for (const y of [0.88, 3.64]) add(scene, put(rbox(2.84, 0.07, 0.09, fr), 0, y, -2.86)); for (const x of [-1.4, 1.4]) add(scene, put(rbox(0.07, 2.8, 0.09, fr), x, 2.26, -2.86));
    const ST = [], SEL = 38, c0 = [[0, 0xb3202a], [0.25, 0xe0432a], [0.5, 0xf07a22], [0.77, 0xf5a800], [1, 0xf7ec4a]].map(([k, c]) => [k, new THREE.Color(c)]);
    for (let i = 0; i < 50; i++) { const k = i / 49; let a = 0; while (a < 3 && c0[a + 1][0] < k) a++; const c = c0[a][1].clone().lerp(c0[a + 1][1], (k - c0[a][0]) / (c0[a + 1][0] - c0[a][0])); const g = new THREE.Group(), m = mat(c, { r: 0.55 }); g.add(put(rbox(0.21, 0.42, 0.02, 0, { material: m, rad: 0.008 }), 0, -0.21, 0)); g.add(put(sph(0.018, 0xd9dde0, { m: 0.8, r: 0.3 }), 0, -0.02, 0.02)); const x = -1.17 + (i % 10) * 0.26, y = 3.54 - Math.floor(i / 10) * 0.52; put(g, x, y, -2.83); scene.add(g); ST.push([g, x, y, m, c.clone()]); }
    add(scene, put(rbox(2.6, 0.07, 0.8, 0x7a4f2e, { r: 0.4 }), 0, 0.78, -2.1)); for (const x of [-1.15, 1.15]) add(scene, put(rbox(0.09, 0.75, 0.6, 0x5f3c22), x, 0.38, -2.1)); for (let i = 0; i < 4; i++) add(scene, put(rbox(0.24, 0.008, 0.32, 0xfffdf4), -0.9 + i * 0.6, 0.82, -2.05, 0.3 * (i % 2 ? 1 : -1)));
    const grey = new THREE.Color(0xe9e4d6);
    return { update(s) { const t = s.t ?? 0, n = s.n ?? 50, k = s.sel ?? 0; ST.forEach(([g, x, y, m, c], i) => { const u = Math.max(0, Math.min(1, n - i)); g.visible = u > 0; const sc = u * (i === SEL ? 1 + 2.4 * k : 1); g.scale.setScalar(Math.max(0.001, sc)); g.rotation.z = 0.05 * Math.sin(t * 2.2 + i * 1.7) * (1 - k * (i === SEL ? 1 : 0)); m.color.copy(c); if (i !== SEL) m.color.lerp(grey, 0.75 * k); g.position.set(i === SEL ? x + (0 - x) * k : x, i === SEL ? y + (2.95 - y) * k : y, i === SEL ? -2.83 + 0.3 * k : -2.83); }); } };
  },
  timessq(scene) {
    // Night street canyon; tower at z -14 (roof y 6), flagpole up to y 10.4, ball centre from y 9.6 (b = 0) to 7.0 (b = 1).
    // state: b 0..1, lit 0..1 (bulbs), nb (visible bulbs 0..100), dim 0..1 (wartime dimout), ball (bool), ads (bool: modern billboards), yr (text on the tower, "" = off)
    scene.background = new THREE.Color(0x0c1230);
    const Lg = lights(scene, { sun: [3, 9, 8], target: [0, 2, -6], sunI: 1.1, sunColor: 0xbcd0ff, sky: 0x8ea2ff, ground: 0x6a4a3a, hemi: 1.1, env: 0.4, box: 12 }), H0 = Lg.hemi.intensity, S0 = Lg.sun.intensity;
    const skyT = canvasTex(1024, 1024, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#070b22"); gr.addColorStop(0.7, "#1c2a62"); gr.addColorStop(1, "#4a4c8c"); g.fillStyle = gr; g.fillRect(0, 0, w, h); const r = rng(4); for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(255,255,255,${0.3 + 0.7 * r()})`; g.fillRect(r() * w, r() * h * 0.75, 2, 2); } });
    backdrop(scene, skyT, -60, 120, 80, 22);
    const st = plane(9, 60, mat(0xffffff, { map: TEX.concrete("#3f4350", [4, 24]), r: 0.6 })); put(st, 0, 0, -18, 0, -Math.PI / 2); scene.add(st); for (const s of [-1, 1]) { const p = plane(4, 60, mat(0xffffff, { map: TEX.concrete("#6b6f7c", [2, 24]), r: 0.8 })); put(p, s * 6.5, 0.05, -18, 0, -Math.PI / 2); scene.add(p); add(scene, put(rbox(0.2, 0.14, 60, 0x8b8f9a), s * 4.5, 0.05, -18)); }
    const WM = [], winT = (seed, base) => { const pic = (em) => canvasTex(512, 1024, (g, w, h) => { g.fillStyle = em ? "#000" : base; g.fillRect(0, 0, w, h); const r = rng(seed); for (let j = 0; j < 16; j++) for (let i = 0; i < 7; i++) { const on = r() < 0.62, c = r(); g.fillStyle = on ? (c < 0.7 ? "#ffd98a" : "#fff0c4") : em ? "#000" : "#26304e"; g.fillRect(20 + i * 70, 18 + j * 63, 44, 42); } }); const m = mat(0xffffff, { map: pic(false), emap: pic(true), e: 0xffffff, ei: 0.75, r: 0.9 }); WM.push(m); return m; };
    const BM = [winT(3, "#5a4a5e"), winT(8, "#6e4b46"), winT(13, "#43506e")]; const r = rng(9);
    for (const s of [-1, 1]) for (let i = 0; i < 6; i++) { const h = 9 + r() * 8, b = mesh(new THREE.BoxGeometry(5, h, 5.2), BM[(i + (s > 0 ? 1 : 0)) % 3]); put(b, s * (9.6 + (i > 3 ? -1.2 : 0)), h / 2, -3 - i * 5.6); scene.add(b); add(scene, put(rbox(5.2, 0.3, 5.4, 0x3b3550), b.position.x, h, b.position.z)); }
    const AD = new THREE.Group(); scene.add(AD); [["WOW", "#ff3b6b", -7.5, 6.2], ["SHOW", "#ffb400", -7.5, 9.4], ["2027", "#2a7bff", 7.5, 5.2], ["LIVE", "#19c37d", 7.5, 8.4]].forEach(([tx, c, x, y]) => { AD.add(put(rbox(3.3, 2.4, 0.2, 0x15161c), x, y, -22.6)); AD.add(put(plane(3.05, 2.15, basic(0xffffff, { map: TEX.label(tx, c, "#ffffff", 512, 360, "bold 170px Poppins, Arial") })), x, y, -22.45)); });
    const tw = winT(21, "#8a7c74"), T = mesh(new THREE.BoxGeometry(4.2, 6, 4), tw); put(T, 0, 3, -14); scene.add(T); add(scene, put(rbox(4.6, 0.35, 4.4, 0xb5a596), 0, 6.0, -14)); add(scene, put(rbox(4.4, 0.2, 4.2, 0x9b8b7e), 0, 1.6, -14));
    const yrM = basic(0xffffff, { t: true }), yrP = plane(3.4, 1.15, yrM); put(yrP, 0, 5.05, -11.93); scene.add(yrP); const YT = {}; const yrTex = (s) => (YT[s] ||= canvasTex(1024, 340, (g, w, h) => { g.fillStyle = "#14151c"; g.fillRect(0, 0, w, h); g.fillStyle = "#ffe07a"; g.font = "bold 270px Poppins, Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(s, w / 2, h / 2 + 16); }));
    add(scene, put(cyl(0.06, 0.09, 4.4, 0xd9dde0, { m: 0.6, r: 0.3 }), 0, 8.2, -14)); add(scene, put(sph(0.13, 0xf2c14e, { m: 0.7, r: 0.3 }), 0, 10.45, -14));
    const B = new THREE.Group(); scene.add(B); const im = mat(0x4a3a32, { m: 0.55, r: 0.45 }); B.add(sph(0.96, 0, { material: im })); for (let i = 0; i < 6; i++) { const t = mesh(new THREE.TorusGeometry(1.0, 0.03, 8, 48), mat(0x8c6f4e, { m: 0.6, r: 0.35 })); t.rotation.y = (i * Math.PI) / 6; B.add(t); } for (const y of [-0.55, 0, 0.55]) { const t = mesh(new THREE.TorusGeometry(Math.sqrt(1 - y * y), 0.03, 8, 48), mat(0x8c6f4e, { m: 0.6, r: 0.35 })); put(t, 0, y, 0, 0, Math.PI / 2); B.add(t); }
    const bm = mat(0xfff3d0, { r: 0.3, e: 0xffdf8a, ei: 1 }), BU = []; for (let i = 0; i < 100; i++) { const y = 1 - (2 * (i + 0.5)) / 100, q = Math.sqrt(1 - y * y), a = i * 2.39996, b = sph(0.075, 0, { material: bm, seg: 12, seg2: 8, cast: false }); put(b, q * Math.cos(a) * 1.04, y * 1.04, q * Math.sin(a) * 1.04); B.add(b); BU.push(b); } const ord = BU.map((_, i) => (i * 37) % 100);
    const glow = new THREE.PointLight(0xffdf9a, 0, 14, 1.6); B.add(glow); put(glow, 0, 0, 1.8);
    return { update(s) { const d = s.dim ?? 0; Lg.hemi.intensity = H0 * (1 - 0.55 * d); Lg.sun.intensity = S0 * (1 - 0.35 * d); WM.forEach((m) => (m.emissiveIntensity = 0.75 * (1 - 0.97 * d))); WM.forEach((m) => m.color.setScalar(1 - 0.6 * d)); AD.visible = !!s.ads; B.visible = s.ball !== false; B.position.set(0, 9.6 - 2.6 * (s.b ?? 0), -14); B.rotation.y = (s.t ?? 0) * (s.spin ?? 0.25); const l = s.lit ?? 1; bm.emissiveIntensity = 0.05 + 1.6 * l; glow.intensity = 26 * l * (B.visible ? 1 : 0); const n = s.nb ?? 100; BU.forEach((b, i) => (b.visible = ord[i] < n)); yrP.visible = !!s.yr; if (s.yr) { yrM.map = yrTex(s.yr); yrM.needsUpdate = true; } } };
  },
  harbor(scene) {
    // 1800s harbour by day.  Wooden deck (floor y 0, z -1.5..4) with a railing at z -1.6; sea below; time-ball tower at (2.2, -15): roof y 6.2, ball y 9.0 (b = 0) -> 6.9 (b = 1);
    // sailing ship at (s.sx, -17).  state: b, deck (bool), ship (bool), sx, storm 0..1
    scene.background = new THREE.Color(0x9fcaf0);
    const Lg = lights(scene, { sun: [-4, 8, 6], target: [0, 1, -4], sunI: 2.7, hemi: 1.0, env: 0.6, box: 12 }), S0 = Lg.sun.intensity;
    const skyM = backdrop(scene, TEX.sky("#6fb1ee", "#eaf5fc"), -70, 260, 90, 24).material; for (let i = 0; i < 6; i++) { const c = new THREE.Group(); for (const [dx, rr] of [[0, 1.2], [1.3, 1.7], [2.9, 1.1]]) c.add(put(sph(rr, 0, { material: basic(0xffffff), cast: false }), dx, 0, 0)); put(c, -26 + i * 10, 15 + (i % 3) * 4, -55); c.scale.set(1.6, 0.8, 0.5); scene.add(c); }
    const seaT = canvasTex(512, 512, (g, w, h) => { g.fillStyle = "#2f86b8"; g.fillRect(0, 0, w, h); const r = rng(6); for (let i = 0; i < 90; i++) { g.strokeStyle = r() < 0.5 ? "rgba(255,255,255,0.35)" : "rgba(20,70,110,0.35)"; g.lineWidth = 3 + r() * 4; const x = r() * w, y = r() * h, l = 24 + r() * 50; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + l / 2, y - 9, x + l, y); g.stroke(); } }, [22, 12]);
    const sea = plane(200, 90, mat(0xffffff, { map: seaT, r: 0.35 })); put(sea, 0, -1.6, -40, 0, -Math.PI / 2); scene.add(sea);
    const hill = sph(1, 0x79b266, { r: 1 }); hill.scale.set(9, 3.6, 5); put(hill, 5.2, -1.8, -18); scene.add(hill); const h2 = sph(1, 0x8abf74, { r: 1 }); h2.scale.set(16, 3.2, 5); put(h2, 17, -1.9, -26); scene.add(h2);
    for (let i = 0; i < 5; i++) { const g = new THREE.Group(); put(g, 5.6 + i * 1.5, 1.4 - i * 0.18, -16.6 - (i % 2)); scene.add(g); g.add(put(rbox(1.1, 1.1, 1, [0xf2e3c6, 0xe9b7a0, 0xc9dbe6][i % 3]), 0, 0.4, 0)); const rf = cyl(0.03, 0.88, 0.6, 0x9c4a3a, { seg: 4 }); put(rf, 0, 1.24, 0, Math.PI / 4); g.add(rf); }
    const TW = new THREE.Group(); put(TW, 2.2, 0, -15); scene.add(TW); const bk = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#eadfcb"; g.fillRect(0, 0, w, h); const r = rng(3); for (let j = 0; j < 8; j++) for (let i = -1; i < 5; i++) { g.fillStyle = hexShade("#c98f6a", 0.9 + r() * 0.2); g.fillRect(i * 64 + (j % 2) * 32 + 2, j * 32 + 2, 60, 28); } }, [2, 4]);
    TW.add(put(cyl(1.05, 1.25, 5.4, 0, { material: mat(0xffffff, { map: bk, r: 0.95 }), seg: 8 }), 0, 3.2, 0, Math.PI / 8)); TW.add(put(cyl(1.35, 1.2, 0.3, 0xf4efe2, { seg: 8 }), 0, 5.95, 0, Math.PI / 8)); TW.add(put(rbox(0.6, 1.0, 0.1, 0x4a3426), 0, 1.4, 1.14)); for (const y of [3.4, 4.8]) TW.add(put(rbox(0.42, 0.6, 0.1, 0x3b5670), 0, y, 1.08));
    TW.add(put(cyl(0.05, 0.07, 3.9, 0xf4efe2), 0, 8.0, 0)); TW.add(put(rbox(0.9, 0.06, 0.06, 0xf2c14e, { m: 0.5 }), 0, 9.95, 0)); const ball = sph(0.72, 0xd6322a, { r: 0.35 }); TW.add(ball); const band = mesh(new THREE.TorusGeometry(0.725, 0.035, 8, 40), mat(0xf4efe2)); ball.add(put(band, 0, 0, 0, 0, Math.PI / 2));
    // ship
    const SH = new THREE.Group(); scene.add(SH); const hu = 0x5b3a24; SH.add(put(rbox(5.2, 1.0, 1.3, hu, { rad: 0.3 }), 0, -0.9, 0)); SH.add(put(rbox(5.3, 0.16, 1.36, 0xf2c14e), 0, -0.55, 0)); SH.add(put(rbox(1.3, 0.5, 1.2, hu, { rad: 0.1 }), -2.0, -0.2, 0)); SH.add(put(cyl(0.05, 0.08, 1.8, 0x7a5230), 3.2, -0.05, 0, 0, 0, -1.15));
    [-1.6, 0.1, 1.7].forEach((x, i) => { const H = [4.0, 4.7, 4.0][i]; SH.add(put(cyl(0.05, 0.08, H, 0x7a5230), x, H / 2 - 0.4, 0)); [0.85, 2.05, 3.05].forEach((y, k) => { const w = 1.45 - k * 0.28; const q = mesh(new THREE.CylinderGeometry(w * 0.95, w, 0.95 - k * 0.1, 20, 1, true, -0.62, 1.24), mat(0xfaf5e8, { r: 0.9, side: THREE.DoubleSide })); put(q, x, y + 0.2, -w * 0.72); SH.add(q); }); });
    // foreground deck
    const D = new THREE.Group(); scene.add(D); const pl = plane(9, 7, mat(0xffffff, { map: TEX.planks("#b07a48", [2, 2]), r: 0.8 })); put(pl, 0, 0, 1.9, Math.PI * 0, -Math.PI / 2); D.add(pl); D.add(put(rbox(9, 0.12, 0.2, 0x7a4b2a), 0, 0.92, -1.55), put(rbox(9, 0.16, 0.24, 0x7a4b2a), 0, 0.08, -1.55)); for (let i = -9; i <= 9; i++) D.add(put(cyl(0.05, 0.07, 0.8, 0x9c6a3c), i * 0.46, 0.5, -1.55));
    const d1 = new THREE.Color(1, 1, 1), d2 = new THREE.Color(0.42, 0.47, 0.58);
    return { update(s) { const t = s.t ?? 0, k = s.storm ?? 0; Lg.sun.intensity = S0 * (1 - 0.6 * k); skyM.color.lerpColors(d1, d2, k); seaT.offset.set(t * 0.03, t * 0.02); ball.position.y = 9.0 - 2.1 * (s.b ?? 0); D.visible = s.deck !== false; SH.visible = s.ship !== false; SH.position.set(s.sx ?? -3, 0.1 * Math.sin(t * 1.6), -17); SH.rotation.z = 0.035 * Math.sin(t * 1.3) * (1 + 3 * k); SH.scale.setScalar(1.15); TW.visible = s.tower !== false; hill.visible = h2.visible = TW.visible; } };
  },
  champ(scene) {
    // Giant champagne bottle (base y 0, cork top y ~5.0) at the origin.  Two rooms: cell = 0 party room at night, 1 = stone cellar with racks.
    // state: bot (bool), cage 0/1, lift (cage + plate go up), tw (key angle), plate 0/1, str 0..1 (string; < 1 = loose ends), cut 0..1 (grooves in the cork), fly (cork offset y), roll (cork spin), shk (shake 0..1), t
    scene.background = new THREE.Color(0x14183a);
    const Lg = lights(scene, { sun: [-4, 9, 8], target: [0, 2.4, 0], sunI: 2.2, sunColor: 0xffe6c0, sky: 0xc8d2ff, ground: 0x7a5a4a, hemi: 1.0, env: 0.6, box: 9 }), H0 = Lg.hemi.intensity, S0 = Lg.sun.intensity;
    const PA = new THREE.Group(), CE = new THREE.Group(), B = new THREE.Group(); scene.add(PA, CE, B);
    const bg = canvasTex(1024, 1024, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#1a1f4e"); gr.addColorStop(1, "#4a3a78"); g.fillStyle = gr; g.fillRect(0, 0, w, h); const r = rng(12), C = ["255,214,120", "255,140,120", "140,200,255", "200,150,255"]; for (let i = 0; i < 70; i++) { const x = r() * w, y = r() * h, q = 14 + r() * 40; g.fillStyle = `rgba(${C[i % 4]},${0.12 + 0.25 * r()})`; g.beginPath(); g.arc(x, y, q, 0, 7); g.fill(); } });
    PA.add(put(plane(26, 26, basic(0xffffff, { map: bg })), 0, 8, -9)); const fl = plane(26, 16, mat(0xffffff, { map: TEX.planks("#a9683c", [6, 4]), r: 0.45 })); PA.add(put(fl, 0, 0, -1, 0, -Math.PI / 2)); PA.add(put(rbox(26, 0.3, 0.2, 0x2c2f66), 0, 0.15, -8.8));
    for (let k = 0; k < 2; k++) for (let i = 0; i < 13; i++) { const x = -6 + i, y = 7.4 - k * 0.9 - 0.5 * Math.sin((i / 12) * Math.PI); PA.add(put(sph(0.11, 0, { material: basic([0xffd66e, 0xff8a78, 0x8cc8ff, 0xc896ff][(i + k) % 4]), cast: false }), x, y, -5 - k)); }
    // cellar
    const stT = canvasTex(512, 512, (g, w, h) => { g.fillStyle = "#6d6258"; g.fillRect(0, 0, w, h); const r = rng(5); for (let j = 0; j < 8; j++) for (let i = -1; i < 5; i++) { g.fillStyle = hexShade("#a89880", 0.82 + r() * 0.3); g.fillRect(i * 128 + (j % 2) * 64 + 4, j * 64 + 4, 120, 56); } }, [5, 3]);
    const sm = mat(0xffffff, { map: stT, r: 1 }); for (const s of [-1, 1]) CE.add(put(plane(20, 7, sm), s * 4.2, 3.5, -5, -s * Math.PI / 2)); CE.add(put(plane(8.4, 9, sm), 0, 4.5, -13)); const v = mesh(new THREE.CylinderGeometry(4.2, 4.2, 20, 32, 1, true, 0, Math.PI), mat(0xffffff, { map: stT, r: 1, side: THREE.DoubleSide })); put(v, 0, 5.2, -5, 0, Math.PI / 2, Math.PI / 2); v.rotation.set(0, Math.PI / 2, Math.PI / 2, "YXZ"); CE.add(v);
    const cf = plane(8.4, 20, mat(0xffffff, { map: TEX.concrete("#8a7a68", [3, 8]), r: 0.95 })); CE.add(put(cf, 0, 0.0, -5, 0, -Math.PI / 2));
    const gm = mat(0x24573a, { r: 0.2 }), pm = mat(0x163a26, { r: 0.4 }); for (const s of [-1, 1]) for (let q = 0; q < 3; q++) { const z = -2.6 - q * 3.4; for (const y of [0.1, 1.25, 2.4, 3.55]) CE.add(put(rbox(1.2, 0.12, 3.1, 0x54351f), s * 3.5, y, z)); for (const dz of [-1.5, 1.5]) CE.add(put(rbox(1.2, 3.7, 0.14, 0x64402a), s * 3.5, 1.8, z + dz)); for (let j = 0; j < 3; j++) for (let i = 0; i < 5; i++) { const b = cyl(0.24, 0.24, 1.1, 0, { material: gm, seg: 16 }); CE.add(put(b, s * 3.45, 0.45 + j * 1.15, z - 1.12 + i * 0.56, 0, 0, Math.PI / 2)); CE.add(put(cyl(0.13, 0.13, 0.03, 0, { material: pm, seg: 14 }), s * 2.89, 0.45 + j * 1.15, z - 1.12 + i * 0.56, 0, 0, Math.PI / 2)); } }
    for (const s of [-1, 1]) { CE.add(put(sph(0.16, 0, { material: basic(0xffd88a), cast: false }), s * 2.6, 4.9, -4.2)); CE.add(put(cyl(0.02, 0.02, 1.6, 0x2a2420), s * 2.6, 5.8, -4.2)); const pl = new THREE.PointLight(0xffb860, 22, 13, 1.5); CE.add(put(pl, s * 2.3, 4.7, -3.6)); }
    // bottle
    const pr = [[0, 0], [0.9, 0], [0.97, 0.08], [0.97, 2.0], [0.93, 2.35], [0.78, 2.8], [0.55, 3.2], [0.4, 3.6], [0.35, 4.0], [0.35, 4.08], [0.43, 4.12], [0.43, 4.26], [0.36, 4.3], [0.36, 4.36], [0.26, 4.36]].map((p) => new THREE.Vector2(p[0], p[1]));
    B.add(mesh(new THREE.LatheGeometry(pr, 64), mat(0x1d5a37, { r: 0.12, m: 0.05 }))); const fo = pr.slice(5, 9).map((p) => new THREE.Vector2(p.x + 0.015, p.y)); B.add(mesh(new THREE.LatheGeometry(fo, 64), mat(0xe3b64a, { m: 0.55, r: 0.35, side: THREE.DoubleSide })));
    const lb = canvasTex(1024, 512, (g, w, h) => { g.fillStyle = "#f7eed6"; g.fillRect(0, 0, w, h); g.strokeStyle = "#c9973a"; g.lineWidth = 16; g.strokeRect(22, 22, w - 44, h - 44); g.fillStyle = "#5a2430"; g.textAlign = "center"; g.font = "bold 118px Georgia, serif"; g.fillText("CHAMPAGNE", w / 2, 250); g.fillStyle = "#c9973a"; g.font = "bold 70px Georgia, serif"; g.fillText("★  ★  ★", w / 2, 390); });
    const lab = mesh(new THREE.CylinderGeometry(0.985, 0.985, 1.05, 48, 1, true, -1.0, 2.0), mat(0xffffff, { map: lb, r: 0.8 })); B.add(put(lab, 0, 1.25, 0));
    const CK = new THREE.Group(); B.add(CK); const cm = mat(0xffffff, { map: canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#dcae74"; g.fillRect(0, 0, w, h); const r = rng(3); for (let i = 0; i < 260; i++) { g.fillStyle = r() < 0.5 ? "rgba(140,90,45,0.5)" : "rgba(245,215,165,0.5)"; g.fillRect(r() * w, r() * h, 3 + r() * 9, 2 + r() * 4); } }, [2, 1]), r: 0.95 });
    const cp = [[0, -0.75], [0.3, -0.75], [0.25, -0.1], [0.25, 0], [0.41, 0.06], [0.44, 0.2], [0.43, 0.42], [0.34, 0.56], [0, 0.6]].map((p) => new THREE.Vector2(p[0], p[1])); CK.add(mesh(new THREE.LatheGeometry(cp, 40), cm));
    const CUT = new THREE.Group(); CK.add(CUT); 
    const wire = (pts, r, m) => mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))), 40, r, 8, false), m), wm = mat(0xd4d8de, { m: 0.7, r: 0.28 }), rm = mat(0xe8d3a0, { r: 1 });
    for (let i = 0; i < 2; i++) { const a = (i * Math.PI) / 2 + Math.PI / 4, q = (r, y) => [r * Math.cos(a), y, r * Math.sin(a)]; CUT.add(wire([q(0.435, 0.12), q(0.435, 0.42), q(0.34, 0.565), q(0, 0.6), q(-0.34, 0.565), q(-0.435, 0.42), q(-0.435, 0.12)], 0.05, mat(0x3a1f0e, { r: 1 }))); }
    const CG = new THREE.Group(); B.add(CG); for (let i = 0; i < 4; i++) { const a = Math.PI / 4 + (i * Math.PI) / 2, q = (r, y) => [r * Math.cos(a), y, r * Math.sin(a)]; CG.add(wire([q(0.46, 4.08), q(0.5, 4.4), q(0.5, 4.72), q(0.4, 4.95), q(0.2, 5.0)], 0.028, wm)); } const rg = mesh(new THREE.TorusGeometry(0.46, 0.032, 8, 48), wm); CG.add(put(rg, 0, 4.08, 0, 0, Math.PI / 2)); const r2 = mesh(new THREE.TorusGeometry(0.2, 0.026, 8, 36), wm); CG.add(put(r2, 0, 5.01, 0, 0, Math.PI / 2));
    const KY = new THREE.Group(); CG.add(put(KY, 0.12, 4.08, 0.46)); KY.add(put(cyl(0.035, 0.035, 0.26, 0, { material: wm }), 0, 0, 0.12, 0, Math.PI / 2)); const lp = mesh(new THREE.TorusGeometry(0.13, 0.03, 8, 30), wm); KY.add(put(lp, 0, 0, 0.36, Math.PI / 2));
    const PL = new THREE.Group(); B.add(PL); PL.add(put(cyl(0.36, 0.4, 0.05, 0xd23b36, { m: 0.35, r: 0.35, seg: 40 }), 0, 4.98, 0)); PL.add(put(cyl(0.24, 0.24, 0.02, 0xf2c14e, { m: 0.5, r: 0.3, seg: 40 }), 0, 5.01, 0));
    const SG = new THREE.Group(), SL = new THREE.Group(); B.add(SG, SL); for (let i = 0; i < 2; i++) { const a = (i * Math.PI) / 2 + Math.PI / 4, q = (r, y) => [r * Math.cos(a), y, r * Math.sin(a)]; SG.add(wire([q(0.47, 4.04), q(0.5, 4.5), q(0.38, 4.94), q(0, 4.99), q(-0.38, 4.94), q(-0.5, 4.5), q(-0.47, 4.04)], 0.045, rm)); SL.add(wire([q(0.47, 4.04), q(0.56, 4.3), q(0.7, 4.42)], 0.045, rm), wire([q(-0.47, 4.04), q(-0.58, 4.26), q(-0.76, 4.32)], 0.045, rm)); } const sr = () => { const t = mesh(new THREE.TorusGeometry(0.47, 0.05, 8, 40), rm); return put(t, 0, 4.04, 0, 0, Math.PI / 2); }; SG.add(sr()); SL.add(sr());
    return { update(s) { const c = s.cell ?? 0, t = s.t ?? 0; PA.visible = !c; CE.visible = !!c; Lg.hemi.intensity = H0 * (c ? 0.75 : 1); Lg.sun.intensity = S0 * (c ? 0.55 : 1); B.visible = s.bot !== false; const k = s.shk ?? 0; B.position.set(0.05 * k * Math.sin(t * 61), 0, 0.03 * k * Math.sin(t * 47)); B.rotation.z = 0.02 * k * Math.sin(t * 53); B.rotation.y = s.ry ?? 0;
      const f = s.fly ?? 0; CK.position.set(f * 0.06, 4.36 + f, 0); CK.rotation.z = -(s.roll ?? 0); CK.visible = f < 30; CUT.visible = (s.cut ?? 0) > 0.1; CUT.scale.setScalar(0.93 + 0.07 * (s.cut ?? 0)); const l = s.lift ?? 0; CG.visible = !!(s.cage ?? 1); CG.position.y = l; PL.visible = !!(s.plate ?? 1); PL.position.y = l + (s.pl ?? 0); KY.rotation.z = s.tw ?? 0; const st = s.str ?? 0; SG.visible = st >= 1; SL.visible = st > 0 && st < 1; } };
  },
  gym(scene) {
    // room: "gym" (three treadmills x -1.45/0/1.45, night city window) or "home" (one treadmill, 1960s living room).  Treadmills face the camera: belt y 0.2, z -1.5..0.5, console y ~1.12 at z 0.55.
    // state: room, v (belt offset), n (number of treadmills in the gym), t
    scene.background = new THREE.Color(0x20263c);
    const Lg = lights(scene, { sun: [-3, 8, 7], target: [0, 1, -1], sunI: 2.3, hemi: 1.1, env: 0.6, box: 8 });
    const GY = new THREE.Group(), HO = new THREE.Group(); scene.add(GY, HO);
    const gf = plane(18, 14, mat(0xffffff, { map: TEX.concrete("#5b6272", [6, 5]), r: 0.6 })); GY.add(put(gf, 0, 0, -1, 0, -Math.PI / 2)); GY.add(put(plane(18, 7, mat(0x39415e, { r: 0.9 })), 0, 3.5, -4.6)); GY.add(put(plane(11, 3.2, basic(0xffffff, { map: TEX.city(true) })), 0, 3.0, -4.55)); for (let i = -3; i <= 3; i++) GY.add(put(rbox(0.1, 3.3, 0.12, 0x20253a), i * 1.83, 3.0, -4.5)); for (const y of [1.4, 4.6]) GY.add(put(rbox(11.2, 0.12, 0.14, 0x20253a), 0, y, -4.5));
    for (let i = 0; i < 3; i++) { GY.add(put(rbox(2.4, 0.08, 0.3, 0, { material: basic(0xf4f8ff) }), -3.4 + i * 3.4, 5.7, -2.6)); } GY.add(put(rbox(18, 0.5, 0.1, 0xff7a3c), 0, 0.85, -4.5));
    for (const s of [-1, 1]) { const rk = new THREE.Group(); put(rk, s * 3.3, 0, -3.4); GY.add(rk); for (const y of [0.45, 0.95]) { rk.add(put(rbox(1.7, 0.08, 0.5, 0x22252e), 0, y, 0)); for (let i = 0; i < 4; i++) { const c = [0xff5a4a, 0x3c8cff, 0x35c37a, 0xffc13c][(i + (y > 0.5 ? 1 : 0)) % 4]; for (const q of [-0.13, 0.13]) rk.add(put(cyl(0.11, 0.11, 0.1, c, { seg: 14 }), -0.62 + i * 0.42 + q, y + 0.16, 0, 0, 0, Math.PI / 2)); rk.add(put(cyl(0.035, 0.035, 0.2, 0xc9ced6, { m: 0.6 }), -0.62 + i * 0.42, y + 0.16, 0, 0, 0, Math.PI / 2)); } } for (const x of [-0.8, 0.8]) rk.add(put(rbox(0.08, 1.1, 0.5, 0x22252e), x, 0.55, 0)); }
    const hf = plane(18, 14, mat(0xffffff, { map: TEX.planks("#b5763f", [5, 4]), r: 0.6 })); HO.add(put(hf, 0, 0, -1, 0, -Math.PI / 2)); const wp = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#e9b765"; g.fillRect(0, 0, w, h); for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) { const x = i * 128 + 64, y = j * 128 + 64; for (const [r, c] of [[54, "#d9853b"], [38, "#f6dc9c"], [22, "#a94f2c"]]) { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } } }, [9, 4]); HO.add(put(plane(18, 7, mat(0xffffff, { map: wp, r: 0.95 })), 0, 3.5, -4.0)); HO.add(put(rbox(18, 0.24, 0.1, 0x7a4b2a), 0, 0.12, -3.93));
    const wd = 0x7a4b2a; HO.add(put(rbox(2.3, 1.7, 0.1, wd), -1.7, 2.9, -3.92)); HO.add(put(plane(2.0, 1.4, basic(0xffffff, { map: TEX.sky("#7cc0f4", "#eaf6fd") })), -1.7, 2.9, -3.86)); HO.add(put(rbox(0.07, 1.5, 0.06, wd), -1.7, 2.9, -3.84)); const rug = cyl(1.75, 1.75, 0.03, 0xc8553d, { seg: 48 }); HO.add(put(rug, 0, 0.015, -0.4)); HO.add(put(cyl(1.35, 1.35, 0.035, 0xf2d7a0, { seg: 48 }), 0, 0.02, -0.4));
    const sb = new THREE.Group(); put(sb, 1.9, 0, -3.3); HO.add(sb); sb.add(put(rbox(2.3, 0.75, 0.6, wd), 0, 0.62, 0)); for (const x of [-0.95, 0.95]) sb.add(put(cyl(0.04, 0.03, 0.3, 0x3a2416), x, 0.14, 0)); const tv = rbox(1.15, 0.85, 0.55, 0x5a3620); sb.add(put(tv, -0.25, 1.45, 0)); sb.add(put(rbox(0.75, 0.62, 0.05, 0x8fb0a8, { rad: 0.1 }), -0.37, 1.45, 0.28)); for (const s of [-1, 1]) sb.add(put(cyl(0.012, 0.012, 0.7, 0xc9ced6), -0.25 + s * 0.2, 2.15, 0, 0, 0, -s * 0.5)); sb.add(put(cyl(0.05, 0.12, 0.5, 0xd9853b), 0.75, 1.25, 0)); sb.add(put(cyl(0.18, 0.32, 0.4, 0xf6e2b0), 0.75, 1.65, 0));
    const bT = canvasTex(128, 512, (g, w, h) => { g.fillStyle = "#24262e"; g.fillRect(0, 0, w, h); g.fillStyle = "#4a4e5c"; for (let i = 0; i < 8; i++) g.fillRect(0, i * 64, w, 9); g.fillStyle = "#e8eaf0"; g.fillRect(w / 2 - 14, 30, 28, 60); }), bm = mat(0xffffff, { map: bT, r: 0.8 });
    const tm = (body, acc) => { const g = new THREE.Group(); g.add(put(rbox(0.98, 0.16, 2.2, body), 0, 0.1, -0.5)); const b = plane(0.72, 2.1, bm); g.add(put(b, 0, 0.2, -0.5, 0, -Math.PI / 2)); for (const s of [-1, 1]) { g.add(put(rbox(0.1, 0.05, 2.15, acc), s * 0.42, 0.2, -0.5)); g.add(put(rbox(0.09, 1.05, 0.12, body), s * 0.46, 0.66, 0.52, 0, -0.08)); g.add(put(rbox(0.07, 0.07, 0.8, 0x2a2d36), s * 0.46, 1.04, 0.14)); } g.add(put(rbox(1.02, 0.26, 0.12, body), 0, 1.16, 0.58, 0, -0.2)); g.add(put(rbox(0.34, 0.08, 0.05, acc), 0, 1.16, 0.65, 0, -0.2)); g.add(put(rbox(1.0, 0.24, 0.3, body), 0, 0.14, 0.62)); return g; };
    const T3 = [-1.45, 0, 1.45].map((x) => { const g = tm(0xe9ecf2, 0xff7a3c); put(g, x, 0, 0); GY.add(g); return g; }); const TH = tm(0x9a5f34, 0xe9d9b8); HO.add(TH);
    return { update(s) { const h = s.room === "home"; GY.visible = !h; HO.visible = h; TH.visible = s.mill !== false; bT.offset.y = (s.v ?? 0) % 1; T3.forEach((g, i) => (g.visible = (s.n ?? 3) >= [2, 1, 3][i])); } };
  },
  treadwheel(scene) {
    // Prison hall.  Wheel: axis along x, centre (0, 0.9, -2.0), radius 1.7, 24 steps, angle a (steps on the front side move down).  Climbers stand at y 1.5, z -0.35, x -1.3/0/1.3; rail y 2.95.
    // state: a, wheel (bool), part (bool: partitions), bench (bool), t
    scene.background = new THREE.Color(0x2a2a30);
    lights(scene, { sun: [-3, 9, 7], target: [0, 1.5, -2], sunI: 2.0, sunColor: 0xfff0d8, sky: 0xc4cede, ground: 0x5a524a, hemi: 0.95, env: 0.4, box: 9 });
    const bT = canvasTex(512, 512, (g, w, h) => { g.fillStyle = "#7d7a78"; g.fillRect(0, 0, w, h); const r = rng(17); for (let j = 0; j < 12; j++) for (let i = -1; i < 7; i++) { g.fillStyle = hexShade("#a59a90", 0.8 + r() * 0.28); g.fillRect(i * 85 + (j % 2) * 42 + 3, j * 42.7 + 3, 79, 37); } }, [5, 3]);
    scene.add(put(plane(20, 9, mat(0xffffff, { map: bT, r: 1 })), 0, 4.5, -5.2)); for (const s of [-1, 1]) scene.add(put(plane(14, 9, mat(0xffffff, { map: bT, r: 1 })), s * 4.6, 4.5, 1, -s * Math.PI / 2)); scene.add(put(plane(20, 14, mat(0xffffff, { map: TEX.concrete("#7c7872", [6, 4]), r: 0.95 })), 0, 0, 1.5, 0, -Math.PI / 2));
    for (const x of [-2.1, 2.1]) { scene.add(put(rbox(1.15, 1.5, 0.12, 0x4a4642), x, 5.5, -5.16)); scene.add(put(plane(1.0, 1.35, basic(0xcfe4f4)), x, 5.5, -5.08)); for (let i = -2; i <= 2; i++) scene.add(put(cyl(0.035, 0.035, 1.4, 0x26282e), x + i * 0.2, 5.5, -5.02)); scene.add(put(cyl(0.03, 0.03, 1.0, 0x26282e), x, 5.5, -5.02, 0, 0, Math.PI / 2)); }
    const WH = new THREE.Group(); put(WH, 0, 0.9, -2.0); scene.add(WH); const wood = mat(0xffffff, { map: TEX.planks("#8a5a34", [1, 3]), r: 0.9 }), dk = mat(0x6a4326, { r: 0.9 }), st = mat(0xb98250, { r: 0.85 });
    const dr = mesh(new THREE.CylinderGeometry(1.5, 1.5, 5.0, 48), wood); dr.rotation.z = Math.PI / 2; WH.add(dr); for (let i = 0; i < 24; i++) { const a = (i / 24) * 2 * Math.PI, b = mesh(new THREE.BoxGeometry(5.0, 0.055, 0.34), i % 2 ? st : mat(0xa87444, { r: 0.85 })); put(b, 0, 1.6 * Math.sin(a), 1.6 * Math.cos(a)); b.rotation.x = -a; WH.add(b); } for (const x of [-2.54, 2.54]) { const q = Math.sign(x); WH.add(put(mesh(new THREE.CylinderGeometry(1.5, 1.5, 0.08, 48), mat(0xc08a55, { r: 0.9 })), x, 0, 0, 0, 0, Math.PI / 2)); const rm = mesh(new THREE.TorusGeometry(1.72, 0.09, 10, 60), dk); WH.add(put(rm, x, 0, 0, Math.PI / 2)); for (let i = 0; i < 6; i++) { const b = mesh(new THREE.BoxGeometry(0.1, 3.4, 0.17), dk); b.position.set(x + q * 0.07, 0, 0); b.rotation.x = (i * Math.PI) / 6; WH.add(b); } WH.add(put(cyl(0.26, 0.26, 0.3, 0x3a3f48, { m: 0.5, r: 0.4 }), x + q * 0.1, 0, 0, 0, 0, Math.PI / 2)); }
    const FR = new THREE.Group(); scene.add(FR); FR.add(put(cyl(0.055, 0.055, 5.5, 0x3a3f48, { m: 0.5, r: 0.4 }), 0, 2.95, -0.75, 0, 0, Math.PI / 2)); for (const x of [-2.85, 2.85]) FR.add(put(rbox(0.22, 4.3, 0.22, 0x5a3a24), x, 2.15, -0.75)); FR.add(put(rbox(5.9, 0.2, 0.2, 0x5a3a24), 0, 4.2, -0.75)); FR.add(put(rbox(5.6, 0.7, 0.14, 0x6a4326), 0, 0.35, 0.25));
    const PT = new THREE.Group(); scene.add(PT); for (const x of [-1.95, -0.65, 0.65, 1.95]) PT.add(put(rbox(0.07, 2.4, 0.95, 0x7a5230), x, 2.75, -0.6));
    const BE = new THREE.Group(); scene.add(BE); BE.add(put(rbox(4.4, 0.1, 0.5, 0x7a5230), 0, 0.5, -0.4)); for (const x of [-1.9, 1.9]) BE.add(put(rbox(0.12, 0.5, 0.44, 0x5a3a24), x, 0.25, -0.4));
    return { update(s) { const w = s.wheel !== false; WH.visible = FR.visible = w; PT.visible = !!s.part && w; BE.visible = !!s.bench; WH.rotation.x = s.a ?? 0; } };
  },
  escal(scene) {
    // Escalator seen from the front, going up and away (-z).  Step n (real number): top y = n*0.22, z = -n*0.42 .. -n*0.42-0.42; width x +-0.85.  Floor y 0 in front of z 0.
    // state: era "mall" | "old" (1898 store, smooth leather ramp), v (step offset 0..1, moves down), br (brushes), run (false hides the escalator), t
    scene.background = new THREE.Color(0xdfe9f2);
    lights(scene, { sun: [-3, 9, 7], target: [0, 1.5, -2], sunI: 2.2, hemi: 1.0, env: 0.6, box: 9 });
    const MA = new THREE.Group(), OL = new THREE.Group(), EM = new THREE.Group(), EO = new THREE.Group(); scene.add(MA, OL, EM, EO); const TH = Math.atan2(0.22, 0.42);
    MA.add(put(plane(20, 17, mat(0xffffff, { map: TEX.concrete("#cfd6de", [6, 3]), r: 0.35 })), 0, -0.01, 0.4, 0, -Math.PI / 2)); MA.add(put(plane(22, 14, mat(0xbfd2e2, { r: 0.9 })), 0, 5, -8.2)); MA.add(put(rbox(22, 0.5, 2.0, 0xf4f6f9), 0, 3.15, -7.6)); MA.add(put(rbox(22, 0.12, 0.1, 0xff8a3c), 0, 3.15, -6.55));
    const sh = (x, y, w, c, n) => { MA.add(put(rbox(w, 1.9, 0.15, 0x3a4256), x, y + 1.1, -8.05)); MA.add(put(plane(w - 0.3, 1.5, basic(0xfff0cf)), x, y + 0.95, -7.96)); MA.add(put(rbox(w, 0.42, 0.3, c), x, y + 2.1, -7.95)); for (let i = 0; i < 3; i++) MA.add(put(rbox(0.24, 0.5 + 0.25 * ((i + n) % 3), 0.1, [0xe2574c, 0x3c8cd8, 0x35b37a][(i + n) % 3]), x - w * 0.28 + i * w * 0.28, y + 0.6, -7.9)); };
    sh(-3.6, 3.4, 2.6, 0xe2574c, 0); sh(0, 3.4, 2.8, 0x3c8cd8, 1); sh(3.6, 3.4, 2.6, 0x35b37a, 2); sh(-4.0, 0, 2.6, 0x8a5ad0, 1); sh(4.6, 0, 2.6, 0xffb13c, 0); for (let i = -2; i <= 2; i++) MA.add(put(rbox(0.14, 0.14, 5, 0, { material: basic(0xffffff) }), i * 2.2, 7.6, -5));
    for (const s of [-1, 1]) { MA.add(put(cyl(0.34, 0.28, 0.5, 0xd98a4a), s * 2.5, 0.25, 0.3)); for (let i = 0; i < 7; i++) { const l = sph(0.3, [0x3f9a56, 0x57b568][i % 2]); l.scale.set(0.55, 1.25, 0.55); MA.add(put(l, s * 2.5 + 0.22 * Math.cos(i * 0.9), 0.85 + 0.1 * (i % 3), 0.3 + 0.2 * Math.sin(i * 0.9), 0.3 * Math.sin(i), 0, 0.5 * Math.cos(i * 0.9))); } }
    OL.add(put(plane(20, 15, mat(0xffffff, { map: TEX.planks("#8a5632", [6, 5]), r: 0.5 })), 0, -0.01, 1.4, 0, -Math.PI / 2)); const wp = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#2f5a4c"; g.fillRect(0, 0, w, h); g.fillStyle = "#3d7060"; for (let i = 0; i < 4; i++) g.fillRect(i * 64, 0, 30, h); g.fillStyle = "#c9a04e"; for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(i * 64 + 15, 128, 7, 0, 7); g.fill(); } }, [8, 4]); OL.add(put(plane(22, 14, mat(0xffffff, { map: wp, r: 0.95 })), 0, 5, -6.0)); OL.add(put(rbox(22, 1.5, 0.15, 0x6a3f24), 0, 0.75, -5.9)); OL.add(put(rbox(22, 0.12, 0.22, 0xc9a04e), 0, 1.55, -5.88));
    for (const s of [-1, 1]) { OL.add(put(rbox(0.5, 8, 0.5, 0xe9dcc2), s * 3.3, 4, -5.5)); OL.add(put(rbox(0.75, 0.35, 0.75, 0xc9a04e), s * 3.3, 0.18, -5.5)); OL.add(put(rbox(0.75, 0.3, 0.75, 0xc9a04e), s * 3.3, 5.8, -5.5)); } const ch = new THREE.Group(); put(ch, 0, 5.1, -4.2); OL.add(ch); ch.add(cyl(0.9, 0.9, 0.08, 0xc9a04e, { m: 0.6, r: 0.3 })); ch.add(put(cyl(0.03, 0.03, 3, 0xc9a04e), 0, 1.5, 0)); for (let i = 0; i < 8; i++) ch.add(put(mesh(new THREE.SphereGeometry(0.14, 16, 12), basic(0xfff2c0)), 0.9 * Math.cos(i * 0.785), 0.2, 0.9 * Math.sin(i * 0.785)));
    const sT = canvasTex(512, 64, (g, w, h) => { g.fillStyle = "#8b93a2"; g.fillRect(0, 0, w, h); g.fillStyle = "#5c6474"; for (let i = 0; i < 32; i++) g.fillRect(i * 16, 0, 7, h); g.fillStyle = "#ffc832"; g.fillRect(0, h - 10, w, 10); g.fillRect(0, 0, 16, h); g.fillRect(w - 16, 0, 16, h); }), sm = mat(0xffffff, { map: sT, m: 0.25, r: 0.5 }), rT = canvasTex(512, 64, (g, w, h) => { g.fillStyle = "#4b5260"; g.fillRect(0, 0, w, h); g.fillStyle = "#343a46"; for (let i = 0; i < 32; i++) g.fillRect(i * 16, 0, 7, h); g.fillStyle = "#ffc832"; g.fillRect(0, 0, w, 8); }), rm = mat(0xffffff, { map: rT, m: 0.2, r: 0.6 }), BR = [];
    const side = (G, s, old) => { const g = new THREE.Group(); g.rotation.x = TH; put(g, s * 0.92, 0, 0); G.add(g); const L = 9.5, zc = -L / 2 + 0.2; if (old) { g.add(put(rbox(0.16, 0.95, L, 0x7a3f22), 0, 0.3, zc)); g.add(put(rbox(0.2, 0.1, L, 0xc9a04e), 0, 0.8, zc)); for (let i = 0; i < 11; i++) g.add(put(rbox(0.19, 0.6, 0.06, 0xa5602f), 0, 0.35, -0.3 - i * 0.85)); return; }
      g.add(put(rbox(0.1, 0.62, L, 0xd6dce6, { m: 0.5, r: 0.3 }), 0, 0.06, zc)); g.add(put(rbox(0.16, 0.07, L, 0xaab3c2, { m: 0.5 }), 0, 0.39, zc)); g.add(put(rbox(0.04, 0.62, L, 0xbfe2f2, { m: 0.1, r: 0.1 }), 0, 0.72, zc)); g.add(put(rbox(0.17, 0.11, L, 0x22252e), 0, 1.06, zc)); const b = new THREE.Group(); b.add(put(rbox(0.05, 0.06, L, 0x22252e), -s * 0.06, 0.27, zc)); b.add(put(rbox(0.1, 0.035, L, 0xffb52e), -s * 0.11, 0.27, zc)); g.add(b); BR.push(b); };
    for (const s of [-1, 1]) { side(EM, s, false); side(EO, s, true); EM.add(put(rbox(0.24, 1.25, 0.7, 0xd6dce6, { m: 0.4, r: 0.3 }), s * 0.92, 0.55, 0.45)); EM.add(put(cyl(0.3, 0.3, 0.18, 0x22252e), s * 0.92, 1.0, 0.78, 0, 0, Math.PI / 2)); EO.add(put(rbox(0.34, 1.35, 0.34, 0x6a3f24), s * 0.92, 0.66, 0.35)); EO.add(put(sph(0.2, 0xc9a04e, { m: 0.6, r: 0.3 }), s * 0.92, 1.48, 0.35)); }
    EM.add(put(rbox(2.1, 0.06, 0.9, 0x9aa3b2, { m: 0.5, r: 0.4 }), 0, 0.02, 0.45)); const ST = []; for (let i = 0; i < 24; i++) { const g = new THREE.Group(), tp = plane(1.7, 0.42, sm), ri = plane(1.7, 0.24, rm); g.add(put(tp, 0, 0, -0.21, 0, -Math.PI / 2)); g.add(put(ri, 0, -0.12, 0)); EM.add(g); ST.push(g); }
    const lT = canvasTex(128, 512, (g, w, h) => { g.fillStyle = "#6b4630"; g.fillRect(0, 0, w, h); g.fillStyle = "#55351f"; for (let i = 0; i < 12; i++) g.fillRect(0, i * 42.7, w, 10); }, [1, 3]); const rp = plane(1.7, 10.5, mat(0xffffff, { map: lT, r: 0.85 })); rp.rotation.x = -Math.PI / 2 + TH; put(rp, 0, 5.25 * Math.sin(TH) - 0.02, -5.25 * Math.cos(TH), 0, -Math.PI / 2 + TH); EO.add(rp);
    return { update(s) { const o = s.era === "old", r = s.run !== false, v = (((s.v ?? 0) % 1) + 1) % 1; MA.visible = !o; OL.visible = o; EM.visible = !o && r; EO.visible = o && r; BR.forEach((b) => (b.visible = s.br !== false)); ST.forEach((g, i) => { const n = i - v; g.position.set(0, n * 0.22, -n * 0.42); g.visible = n > -0.9; }); lT.offset.y = v; } };
  },
  escgap(scene) {
    // Macro: step top y 0 (x -3.4..0), gap x 0..0.2, fixed side wall from x 0.2.  Riser faces the camera at z 1.0.  Brush rows on the wall at y 0.55 / 0.85, bristles reach x -0.35.
    // state: dy (step moves up/down), br (0..1 brush slides in from the wall), bend (bristles near z 0.3 bend up), gap (glow in the gap 0..1), cl (gap closed 0..1), t
    scene.background = new THREE.Color(0xa9bccd);
    lights(scene, { sun: [-4, 7, 6], target: [0, 0, 0], sunI: 2.3, hemi: 1.0, env: 0.7, box: 6 });
    scene.add(put(plane(24, 14, basic(0xffffff, { map: TEX.sky("#8fa9c2", "#dbe6ef") })), 0, 3, -7.5));
    const sT = canvasTex(1024, 256, (g, w, h) => { g.fillStyle = "#98a1b1"; g.fillRect(0, 0, w, h); g.fillStyle = "#616a7b"; for (let i = 0; i < 26; i++) g.fillRect(i * 39.4 + 8, 0, 17, h); g.fillStyle = "#ffc832"; g.fillRect(0, h - 26, w, 26); g.fillRect(w - 46, 0, 46, h); }), rT = canvasTex(1024, 256, (g, w, h) => { g.fillStyle = "#596173"; g.fillRect(0, 0, w, h); g.fillStyle = "#3d4454"; for (let i = 0; i < 26; i++) g.fillRect(i * 39.4 + 8, 0, 17, h); });
    const SG = new THREE.Group(); scene.add(SG); const step = (y, z) => { const g = new THREE.Group(); put(g, 0, y, z); SG.add(g); g.add(put(mesh(new THREE.BoxGeometry(3.4, 1.9, 3.2), mat(0x596173, { m: 0.2, r: 0.5 })), -1.7, -0.96, -1.6)); g.add(put(plane(3.4, 3.2, mat(0xffffff, { map: sT, m: 0.2, r: 0.5 })), -1.7, 0.005, -1.6, 0, -Math.PI / 2)); g.add(put(plane(3.4, 1.9, mat(0xffffff, { map: rT, m: 0.2, r: 0.6 })), -1.7, -0.95, 0.006)); }; step(0, 1.0); step(1.25, -2.2); step(2.5, -5.4);
    for (const [y, z] of [[0, 1.0], [1.25, -2.2], [2.5, -5.4]]) scene.add(put(mesh(new THREE.BoxGeometry(0.24, 4, 3.2), basic(0x0c0d13)), 0.1, y - 2.22, z - 1.66)); const gl = put(mesh(new THREE.BoxGeometry(0.19, 0.02, 3.0), basic(0xff4632, { transparent: true, opacity: 0 })), 0.1, 0.05, -0.55); gl.material.transparent = true; scene.add(gl);
    const W = new THREE.Group(); scene.add(W); W.add(put(mesh(new THREE.BoxGeometry(1.5, 12, 10.2), mat(0xdbe1ea, { m: 0.35, r: 0.35 })), 0.95, -1.6, -3.9)); for (const y of [2.0, 3.1]) W.add(put(rbox(0.06, 0.06, 10.2, 0xaab3c2, { m: 0.5 }), 0.19, y, -3.9));
    const B = new THREE.Group(); scene.add(B); const bm = [mat(0x2a2d36, { r: 0.9 }), mat(0x3b3f4c, { r: 0.9 })], BL = []; for (const y of [0.55, 0.85]) { B.add(put(rbox(0.12, 0.16, 9.6, 0xffb52e, { m: 0.2 }), 0.15, y, -3.85)); for (let i = 0; i < 90; i++) { const g = new THREE.Group(), z = 0.9 - i * 0.05 - (y > 0.6 ? 0.025 : 0); put(g, 0.1, y, z); const q = mesh(new THREE.CylinderGeometry(0.014, 0.02, 0.5, 5), bm[i % 2]); q.rotation.z = Math.PI / 2; q.position.x = -0.25; g.add(q); B.add(g); BL.push([g, z, i]); } }
    return { update(s) { SG.position.y = s.dy ?? 0; SG.position.x = 0.2 * (s.cl ?? 0); gl.material.opacity = 0.9 * (s.gap ?? 0); gl.visible = (s.gap ?? 0) > 0.02; gl.position.y = 0.05 + (s.dy ?? 0); const b = s.br ?? 0; B.visible = b > 0.01; B.position.x = 0.75 * (1 - b); for (const [g, z, i] of BL) { const k = Math.exp(-(((z - 0.25) / 0.62) ** 2)); g.rotation.z = (s.bend ?? 0) * k * (-0.75 + 0.14 * Math.sin(i * 2.3)) + 0.03 * Math.sin(i * 1.7); } } };
  },
  signal(scene) {
    // Street corner with a traffic light (pole front-right). state: lit "r"|"y"|"g"|"" , flip 0..1 (housing turns upside down = green on top),
    // cb 0..1 (colour-blind view: red and green lamps both turn olive), smash 0..1 (red lens broken), irish (green bunting + flags), many (more lights down the street).
    scene.background = new THREE.Color(0xa8cdee);
    lights(scene, { sun: [-4, 8, 6], target: [0, 1, -1], sunI: 2.5, hemi: 1.0, env: 0.6, box: 10 });
    backdrop(scene, TEX.sky(), -40, 160, 70, 14);
    const asph = mat(0xffffff, { map: TEX.concrete("#5a5e65", [10, 2]), r: 0.85 });
    const road = plane(60, 5, asph); put(road, 0, 0, -2.2, 0, -Math.PI / 2); scene.add(road);
    for (let i = -12; i <= 12; i++) add(scene, put(plane(1.0, 0.1, mat(0xf2e9c0)), i * 2.2, 0.004, -2.2, 0, -Math.PI / 2));
    const walk = plane(60, 4, mat(0xffffff, { map: TEX.concrete("#b9b4aa", [14, 2]), r: 0.9 })); put(walk, 0, 0.12, 1.85, 0, -Math.PI / 2); scene.add(walk);
    add(scene, put(rbox(60, 0.14, 0.18, 0xa29d93, { rad: 0.02 }), 0, 0.07, -0.13));
    const walk2 = plane(60, 4, mat(0xffffff, { map: TEX.concrete("#b9b4aa", [14, 2]), r: 0.9 })); put(walk2, 0, 0.12, -6.6, 0, -Math.PI / 2); scene.add(walk2);
    // brick houses behind the far sidewalk
    const brick = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#b9b0a2"; g.fillRect(0, 0, w, h); const r = rng(9);
      for (let y = 0; y < 16; y++) for (let x = 0; x < 8; x++) { g.fillStyle = hexShade("#a4553f", 0.85 + r() * 0.3); g.fillRect(x * 32 + (y % 2) * 16 + 1, y * 16 + 1, 30, 14); } }, [3, 3]);
    const houseCols = [0xffffff, 0xf0e2d0, 0xffffff, 0xe6efe0, 0xffffff];
    const flags = [];
    for (let i = 0; i < 5; i++) {
      const x = -9 + i * 4.5, hgt = 4.2 + (i % 2) * 0.8;
      const m = i % 2 ? mat(houseCols[i], { r: 0.9 }) : mat(0xffffff, { map: brick, r: 0.9 });
      add(scene, put(rbox(4.3, hgt, 2.2, 0, { material: m, rad: 0.04 }), x, hgt / 2, -9.6));
      for (const wx of [-1.1, 0, 1.1]) for (const wy of [1.4, 2.9]) if (wy < hgt - 0.6) add(scene, put(rbox(0.7, 0.9, 0.06, 0xa9d1ee, { r: 0.12, m: 0.1 }), x + wx, wy, -8.48));
      add(scene, put(rbox(4.5, 0.2, 2.4, 0x6e5a4a, { rad: 0.03 }), x, hgt + 0.1, -9.6));
      // irish flag on every second house
      const fg = new THREE.Group(); put(fg, x + 1.6, hgt - 0.9, -8.4); scene.add(fg); flags.push(fg);
      add(fg, put(cyl(0.02, 0.02, 1.2, 0x888888), 0.3, 0.2, 0.25, 0, 0, -0.8));
      const fl = new THREE.Group(); put(fl, 0.72, 0.62, 0.25, 0, 0, -0.8); fg.add(fl);
      [0x169b62, 0xffffff, 0xff883e].forEach((col, k) => add(fl, put(plane(0.2, 0.42, mat(col, { side: THREE.DoubleSide })), 0.1 + k * 0.2 + 0.0, -0.21, 0)));
    }
    // bunting across the street
    const bunting = new THREE.Group(); scene.add(bunting);
    for (let i = 0; i < 26; i++) { const x = -10 + i * 0.8, y = 3.6 - 0.35 * Math.sin((i % 13) / 13 * Math.PI);
      const tri = mesh(new THREE.ConeGeometry(0.16, 0.3, 3), mat(i % 2 ? 0x169b62 : 0xf2f2ea), false); put(tri, x, y, -5.2, 0, 0, Math.PI); bunting.add(tri); }
    // ---- traffic light
    const R = 0.11;
    const lampDef = { r: [0xe23b2e, 0x3a1310], y: [0xf5b82e, 0x3a2c0c], g: [0x2fbf5b, 0x0f2a17] };
    const olive = [0xb9a43a, 0x2f2a10];
    function trafficLight(x, z, scale = 1) {
      const g = new THREE.Group(); put(g, x, 0, z); g.scale.setScalar(scale); scene.add(g);
      add(g, put(cyl(0.06, 0.07, 2.5, 0x4a5a4e, { m: 0.4, r: 0.5 }), 0, 1.25, 0));
      const hs = new THREE.Group(); put(hs, 0, 2.95, 0.02); g.add(hs);
      add(hs, put(rbox(0.38, 1.0, 0.26, 0x2f3d33, { rad: 0.05, m: 0.3, r: 0.5 }), 0, 0, 0));
      add(hs, put(rbox(0.5, 1.12, 0.03, 0x1d241f, { rad: 0.02 }), 0, 0, -0.14));
      const lamps = {};
      [["r", 0.31], ["y", 0], ["g", -0.31]].forEach(([k, yy]) => {
        const m = mat(lampDef[k][1], { r: 0.25, e: lampDef[k][0], ei: 0 });
        const disc = mesh(new THREE.CircleGeometry(R, 32), m, false); put(disc, 0, yy, 0.135); hs.add(disc);
        const visor = mesh(new THREE.CylinderGeometry(R + 0.025, R + 0.025, 0.12, 24, 1, true, -Math.PI / 2, Math.PI), mat(0x1f2822, { side: THREE.DoubleSide }));
        put(visor, 0, yy + 0.005, 0.19, 0, Math.PI / 2, 0); visor.rotation.set(Math.PI / 2, 0, 0); hs.add(visor);
        const crack = mesh(new THREE.CircleGeometry(R * 0.98, 7), mat(0x151515, { r: 1 }), false); put(crack, 0, yy, 0.137); crack.visible = false; hs.add(crack);
        lamps[k] = { m, crack };
      });
      const glow = new THREE.PointLight(0xff3020, 0, 2.5); put(glow, 0, 0, 0.45); hs.add(glow);
      return { g, hs, lamps, glow };
    }
    const main = trafficLight(1.1, 0.35);
    const extra = [trafficLight(-4.5, -5.2, 0.9), trafficLight(6.5, -5.4, 0.9), trafficLight(-11, -5.4, 0.9)];
    return {
      update(s) {
        const lit = s.lit ?? "r", cb = s.cb ?? 0, flip = s.flip ?? 0, sm = s.smash ?? 0, t = s.t ?? 0;
        const many = !!s.many; extra.forEach((e) => (e.g.visible = many));
        flags.forEach((f, i) => (f.visible = !!s.irish && i % 2 === 0)); bunting.visible = !!s.irish;
        for (const L of [main, ...extra]) {
          L.hs.rotation.z = Math.PI * flip;
          for (const k of ["r", "y", "g"]) {
            const on = k === lit;
            let col = lampDef[k][0], dark = lampDef[k][1];
            if (k !== "y" && cb > 0) { col = new THREE.Color(col).lerp(new THREE.Color(olive[0]), cb).getHex(); dark = new THREE.Color(dark).lerp(new THREE.Color(olive[1]), cb).getHex(); }
            const broken = k === "r" && L === main && sm > 0.5;
            L.lamps[k].m.emissive.setHex(col); L.lamps[k].m.color.setHex(dark);
            L.lamps[k].m.emissiveIntensity = on && !broken ? 2.2 : 0;
            L.lamps[k].crack.visible = broken;
          }
          L.glow.intensity = lit && !(lit === "r" && sm > 0.5) ? 1.6 : 0;
          L.glow.color.setHex(cb > 0.5 && lit !== "y" ? olive[0] : (lampDef[lit] || lampDef.r)[0]);
          L.glow.position.y = ({ r: 0.31, y: 0, g: -0.31 }[lit] ?? 0);
        }
      },
    };
  },

  gasstation(scene) {
    scene.background = new THREE.Color(0x9aa7b4);
    const L = lights(scene, { sun: [4, 9, 6], target: [0, 0, 0], sunI: 2.2, hemi: 1.0, env: 0.6, box: 10 });
    const sky = backdrop(scene, TEX.sky("#7d8a99", "#c5cdd6"), -30, 140, 60, 10);
    const wet = mat(0xffffff, { map: TEX.concrete("#9a9ea5", [8, 8]), r: 0.35, m: 0.1 });
    const fl = plane(60, 40, wet); put(fl, 0, 0, -2, 0, -Math.PI / 2); scene.add(fl);
    const road = plane(60, 4, mat(0xffffff, { map: TEX.concrete("#55595f", [20, 2]), r: 0.4 })); put(road, 0, 0.004, 6.5, 0, -Math.PI / 2); scene.add(road);
    for (const [x, z, r] of [[-2.2, 3.1, 0.7], [1.6, 3.4, 0.9], [3.5, 2.6, 0.5], [-4.2, 1.2, 0.8]]) { const pd = mesh(new THREE.CircleGeometry(r, 24), mat(0x6f7c8c, { r: 0.05, m: 0.4, t: true, o: 0.85 }), false); put(pd, x, 0.006, z, 0, -Math.PI / 2); pd.scale.set(1.4, 1, 1); scene.add(pd); }
    // canopy
    add(scene, put(rbox(11, 0.45, 5.4, 0xf2f2f0, { rad: 0.04 }), 0, 4.3, 0.3));
    add(scene, put(rbox(11.05, 0.18, 5.45, 0xd9473e, { rad: 0.03 }), 0, 4.5, 0.3));
    for (let i = 0; i < 6; i++) add(scene, put(plane(0.9, 0.5, mat(0xffffff, { e: 0xfff6e0, ei: 1.0 })), -4 + i * 1.6, 4.07, 0.3, 0, Math.PI / 2));
    for (const x of [-3.8, 3.8]) add(scene, put(rbox(0.3, 4.1, 0.3, 0xd8dde3, { m: 0.3 }), x, 2.05, 0));
    // pump island + pumps
    add(scene, put(rbox(5.2, 0.16, 1.0, 0xc9ccd1, { rad: 0.04 }), 0, 0.08, 0));
    const pump = (x) => { const g = new THREE.Group(); put(g, x, 0.16, 0); scene.add(g);
      add(g, put(rbox(0.7, 1.9, 0.5, 0xd9473e, { rad: 0.06 }), 0, 0.95, 0));
      add(g, put(rbox(0.72, 0.3, 0.52, 0xf2f2f0, { rad: 0.04 }), 0, 1.95, 0));
      for (const sd of [-1, 1]) { add(g, put(plane(0.42, 0.3, mat(0x10301a, { e: 0x6aff8a, ei: 0.5 })), 0, 1.45, sd * 0.255, sd > 0 ? 0 : Math.PI));
        add(g, put(rbox(0.12, 0.3, 0.1, 0x2b2b30, { rad: 0.03 }), 0.2, 0.9, sd * 0.3));
        const hose = mesh(new THREE.TorusGeometry(0.28, 0.025, 8, 24, Math.PI), mat(0x1d1e22)); put(hose, 0.2, 0.75, sd * 0.33, 0, 0, Math.PI); g.add(hose); }
      return g; };
    pump(-1.2); pump(1.4);
    // sign
    add(scene, put(cyl(0.12, 0.12, 5, 0x9aa0a8, { m: 0.6 }), 6.2, 2.5, -2.5));
    add(scene, put(rbox(1.6, 1.1, 0.25, 0xd9473e, { rad: 0.06 }), 6.2, 5.2, -2.5));
    add(scene, put(plane(1.4, 0.8, mat(0xffffff, { map: TEX.label("GAS", "#d9473e", "#ffffff", 512, 300, "bold 200px Poppins, Arial") })), 6.2, 5.2, -2.37));
    add(scene, put(plant(1.4), -6.2, 0, -2.6)); add(scene, put(plant(1.2), 7.5, 0, 1.5));
    // cars
    const A = sedan(0xc9b98f, 1), B = sedan(0xc94a3a, 1), Cc = sedan(0x3a73c9, -1);
    for (const c of [A, B, Cc]) { c.visible = false; scene.add(c); }
    // rain
    const RN = 900, rain = new THREE.InstancedMesh(new THREE.BoxGeometry(0.008, 0.32, 0.008), basic(0xdfe8f2, { t: true, o: 0.55 }), RN); rain.frustumCulled = false; scene.add(rain);
    const dmy = new THREE.Object3D(), R = rng(17), RV = [];
    for (let i = 0; i < RN; i++) RV.push([-7 + R() * 14, R() * 7, -3 + R() * 10]);
    const placeCar = (car, v) => { if (!v) { car.visible = false; return; } car.visible = true; put(car, v[0], 0, v[2] ?? 1.7, v[1] ? Math.PI : 0); car.userData.open(v[3] ?? 0); };
    return {
      update(s) {
        const t = s.t ?? 0, wetk = s.rain ?? 0;
        scene.background.setRGB(...(wetk ? [0.56, 0.6, 0.66] : [0.62, 0.79, 0.94]));
        sky.material.map = wetk ? (sky.userData.wet ||= TEX.sky("#6f7b8a", "#b9c2cc")) : (sky.userData.dry ||= TEX.sky());
        L.sun.intensity = wetk ? 1.4 : 2.6;
        placeCar(A, s.a); placeCar(B, s.b); placeCar(Cc, s.c);
        rain.visible = !!wetk;
        if (wetk) { for (let i = 0; i < RN; i++) { const [x, y0, z] = RV[i]; const y = ((y0 - t * 9) % 7 + 7) % 7;
          const under = Math.abs(x) < 5.4 && z > -2.3 && z < 2.9 && y > 4.0; dmy.position.set(x, under ? -5 : y, z); dmy.rotation.set(0, 0, 0.08); dmy.scale.setScalar(1); dmy.updateMatrix(); rain.setMatrixAt(i, dmy.matrix); }
          rain.instanceMatrix.needsUpdate = true; }
      },
    };
  },

  dash(scene) {
    scene.background = new THREE.Color(0x15181e);
    lights(scene, { sun: [1, 4, 4], target: [0, 1, 0], sunI: 1.4, hemi: 0.8, env: 0.4 });
    add(scene, put(rbox(4, 0.9, 1.2, 0x23262d, { r: 0.8, rad: 0.1 }), 0, 0.85, -0.76));
    add(scene, put(rbox(4, 0.42, 0.5, 0x23262d, { r: 0.8, rad: 0.1 }), 0, 0.62, -0.05));
    add(scene, put(rbox(1.6, 0.3, 0.6, 0x1b1d22, { r: 0.8, rad: 0.12 }), 0, 1.78, -0.1));
    add(scene, put(rbox(1.5, 0.7, 0.1, 0x0d0e11, { r: 0.6, rad: 0.05 }), 0, 1.2, -0.12));
    const gauge = (side, glow) => canvasTex(512, 512, (g, w, h) => {
      g.fillStyle = "#0b0d12"; g.fillRect(0, 0, w, h);
      g.strokeStyle = "#e9edf3"; g.lineWidth = 10; g.beginPath(); g.arc(256, 300, 190, Math.PI * 1.15, Math.PI * 1.85); g.stroke();
      for (let k = 0; k <= 8; k++) { const a = Math.PI * (1.15 + 0.7 * k / 8), r0 = k % 4 ? 168 : 150; g.lineWidth = k % 4 ? 6 : 10; g.beginPath(); g.moveTo(256 + Math.cos(a) * r0, 300 + Math.sin(a) * r0); g.lineTo(256 + Math.cos(a) * 190, 300 + Math.sin(a) * 190); g.stroke(); }
      g.fillStyle = "#e9edf3"; g.font = "bold 64px Arial"; g.textAlign = "center"; g.fillText("E", 112, 250); g.fillText("F", 400, 250);
      g.fillStyle = "#f08a3a"; g.fillRect(80, 160, 60, 10);
      // pump icon
      g.fillStyle = "#e9edf3"; g.fillRect(222, 330, 56, 78); g.fillStyle = "#0b0d12"; g.fillRect(232, 342, 36, 22); g.fillStyle = "#e9edf3"; g.fillRect(212, 404, 76, 10);
      g.strokeStyle = "#e9edf3"; g.lineWidth = 8; g.beginPath(); g.moveTo(278, 345); g.lineTo(300, 360); g.lineTo(300, 395); g.lineTo(312, 395); g.stroke();
      if (side) { const dx = side > 0 ? 1 : -1, cx = 256 + dx * 92, cy = 370;
        g.fillStyle = glow ? "#ffb347" : "#e9edf3"; g.shadowColor = glow ? "#ffb347" : "transparent"; g.shadowBlur = glow ? 30 : 0;
        g.beginPath(); g.moveTo(cx + dx * 30, cy); g.lineTo(cx - dx * 14, cy - 26); g.lineTo(cx - dx * 14, cy + 26); g.closePath(); g.fill(); g.shadowBlur = 0; }
    });
    const T = { "0": gauge(0, false), "1": gauge(1, false), "1g": gauge(1, true), "-1": gauge(-1, false), "-1g": gauge(-1, true) };
    const face = plane(0.62, 0.62, mat(0xffffff, { map: T["1"], e: 0xffffff, emap: T["1"], ei: 0.9, r: 0.4 })); put(face, 0.0, 1.2, -0.065); scene.add(face);
    const spd = canvasTex(512, 512, (g, w, h) => { g.fillStyle = "#0b0d12"; g.fillRect(0, 0, w, h); g.strokeStyle = "#e9edf3"; g.lineWidth = 8; g.beginPath(); g.arc(256, 256, 200, Math.PI * 0.75, Math.PI * 2.25); g.stroke();
      g.fillStyle = "#e9edf3"; g.font = "bold 48px Arial"; g.textAlign = "center"; for (let k = 0; k <= 6; k++) { const a = Math.PI * (0.75 + 1.5 * k / 6); g.fillText(String(k * 20), 256 + Math.cos(a) * 150, 272 + Math.sin(a) * 150); } });
    for (const x of [-0.5, 0.5]) add(scene, put(plane(0.42, 0.42, mat(0xffffff, { map: spd, e: 0xffffff, emap: spd, ei: 0.7 })), x, 1.22, -0.066));
    const piv = new THREE.Group(); put(piv, 0.0, 1.2 - 0.0275, -0.055); scene.add(piv);
    const needle = rbox(0.012, 0.2, 0.006, 0, { material: mat(0xff5a3a, { e: 0xff5a3a, ei: 0.8 }) }); put(needle, 0, 0.1, 0); piv.add(needle);
    add(scene, put(cyl(0.025, 0.025, 0.02, 0x2b2b30), 0, 1.2 - 0.0275, -0.05, 0, Math.PI / 2));
    const wheel = mesh(new THREE.TorusGeometry(0.62, 0.05, 16, 48), mat(0x1c1d21, { r: 0.6 })); put(wheel, 0, 0.42, 0.5, 0, -0.35); scene.add(wheel);
    let cur = "1";
    return {
      update(s) {
        const side = s.side ?? 1, key = side === 0 ? "0" : String(side) + ((s.glow ?? 0) > 0.5 ? "g" : "");
        if (key !== cur) { cur = key; face.material.map = T[key]; face.material.emissiveMap = T[key]; face.material.needsUpdate = true; }
        piv.rotation.z = (0.55 - (s.fuel ?? 0.2)) * 2.2;
      },
    };
  },

};

// ------------------------------------------------------------------ stage
export class Stage {
  constructor(W, H) {
    const r = (this.renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }));
    r.setPixelRatio(1); r.setSize(W, H);
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
    r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 0.92; r.outputColorSpace = THREE.SRGBColorSpace;
    document.body.appendChild(r.domElement);
    this.W = W; this.H = H;
    this.camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 300);
    const pm = new THREE.PMREMGenerator(r);
    this.env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    this.sets = {};
  }
  build(name) {
    if (!this.sets[name]) {
      const scene = new THREE.Scene(); scene.environment = this.env;
      const api = SETS[name](scene, this);
      const comp = new EffectComposer(this.renderer);
      comp.addPass(new RenderPass(scene, this.camera));
      const ao = new GTAOPass(scene, this.camera, this.W, this.H);
      ao.updateGtaoMaterial({ radius: 0.35, distanceExponent: 1.5, thickness: 1.0, scale: 1.0, samples: 12 });
      ao.blendIntensity = 0.8;
      comp.addPass(ao); comp.addPass(new OutputPass());
      this.sets[name] = { scene, api, comp };
    }
    return this.sets[name];
  }
  frame(f) {
    const s = this.build(f.set);
    s.api.update(f.state || {});
    const c = this.camera; c.fov = f.cam.fov ?? 40; c.position.set(...f.cam.pos); c.lookAt(new THREE.Vector3(...f.cam.target)); c.updateProjectionMatrix();
    if (f.ao === true) s.comp.render(); else this.renderer.render(s.scene, c);
    return this.renderer.domElement.toDataURL("image/jpeg", 0.93);
  }
}

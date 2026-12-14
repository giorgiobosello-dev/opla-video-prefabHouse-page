// Oplà 37 m² — interactive opening model (Three.js). Same geometry & hinge logic as the brochure renders.
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

const L = 5.90, WC = 2.25, HW = WC / 2, WW = 2.085, H = 2.48, RT = 0.15, FT = 0.15, FHZ = 0.10, WT = 0.08, ET = 0.08;
const RDROP = 0.05, SLOPE = 5 * Math.PI / 180;            // falde laterali inclinate verso l'esterno, parallele (misurate sulla casa reale)
const WH_IN = H - RDROP - RT - (FHZ + FT), WH_OUT = WH_IN - WW * Math.tan(SLOPE), WH = WH_OUT, EW = WW - WT;
const CFG = {
  luxury: { frame: 0x17181a, glass: { color: 0x2f3c44, opacity: 0.62 }, wall: [[1.15, 0.12, 0.55, 1.6, 'glass'], [4.15, 0.12, 0.55, 1.6, 'glass']], a: [[0.12, 0.06, EW - 0.24, WH_OUT - 0.14, 'grid']], b: [[0.55, 0.95, 0.93, 0.93, 'win']] },
  standard: { frame: 0xe9e7e2, glass: { color: 0x9fb6bd, opacity: 0.4 }, wall: [[1.6, 1.05, 0.5, 0.75, 'glass'], [3.9, 1.05, 0.5, 0.75, 'glass']], a: [[0.55, 0.85, 0.93, 0.93, 'win']], b: [[0.55, 0.85, 0.93, 0.93, 'win']] },
};

export function createOpening(container, opts = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  container.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 200);
  camera.position.set(-9.5, 7.2, 10.5);   // three: y up. world (x, z=-y_blender, y=z_blender)
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(2.95, 0.9, 0); controls.enableDamping = true; controls.dampingFactor = 0.08;
  controls.minDistance = 8; controls.maxDistance = 26; controls.maxPolarAngle = Math.PI * 0.47; controls.enablePan = false;

  scene.add(new THREE.HemisphereLight(0xfdf6ec, 0x9a8f80, 1.15));
  const sun = new THREE.DirectionalLight(0xfff1dc, 2.3);
  sun.position.set(-8, 14, 10); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -10, right: 10, top: 10, bottom: -10, near: 1, far: 40 });
  sun.shadow.bias = -0.0004; sun.shadow.radius = 4;
  sun.target.position.set(3, 0, 0); scene.add(sun, sun.target);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.ShadowMaterial({ opacity: 0.18 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

  // ---- materials
  const tl = new THREE.TextureLoader();
  const TEX = {};
  function texFor(key, url) {
    if (TEX[key]) return TEX[key];
    const rec = { clones: [] };
    rec.base = tl.load(url || '', tex => { rec.clones.forEach(c => { c.image = tex.image; c.needsUpdate = true; }); });
    rec.base.colorSpace = THREE.SRGBColorSpace; rec.base.wrapS = rec.base.wrapT = THREE.RepeatWrapping;
    return (TEX[key] = rec);
  }
  const texURL = opts.textures || { luxury: opts.claddingTexture, standard: opts.claddingTexture };
  let cur = 'luxury';
  const M = {
    frame: new THREE.MeshStandardMaterial({ color: 0x18191b, roughness: 0.45, metalness: 0.5 }),
    roof: new THREE.MeshStandardMaterial({ color: 0x5c6168, roughness: 0.8, metalness: 0.2 }),
    white: new THREE.MeshStandardMaterial({ color: 0xe8e5df, roughness: 0.85 }),
    floor: new THREE.MeshStandardMaterial({ color: 0xc9a77f, roughness: 0.55 }),
    under: new THREE.MeshStandardMaterial({ color: 0x2a2b2d, roughness: 0.9 }),
    lattice: new THREE.MeshStandardMaterial({ color: 0xbfc1c3, roughness: 0.5, metalness: 0.4 }),
    glass: new THREE.MeshPhysicalMaterial({ color: 0x9fb6bd, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.38 }),
  };
  const cladMats = {};
  function cladMat(u, v) {   // texture repeat proportional to panel size (2.4 m tile)
    const key = cur + u.toFixed(2) + 'x' + v.toFixed(2);
    if (!cladMats[key]) {
      const rec = texFor(cur, texURL[cur]);
      const t = rec.base.clone(); if (rec.base.image) t.needsUpdate = true; else rec.clones.push(t); t.repeat.set(u / 2.4, v / 2.4);
      cladMats[key] = new THREE.MeshStandardMaterial({ map: t, roughness: 0.7 });
    }
    return cladMats[key];
  }
  function wedge(parent, axis, U, vlo, vhi, T) {   // triangular top of the trapezoid end wall (outer low, inner high)
    const P = (u, v, t) => { const r = mapB(axis, u, u, v, v, t, t); return [r[0], r[4], -r[2]]; };
    const pts = [[0, vlo], [U, vlo], [U, vhi]];
    const A = pts.map(([u, v]) => P(u, v, 0)), B = pts.map(([u, v]) => P(u, v, T));
    const tri = [A[0], A[1], A[2], B[2], B[1], B[0], A[0], B[0], B[1], A[0], B[1], A[1], A[1], B[1], B[2], A[1], B[2], A[2], A[2], B[2], B[0], A[2], B[0], A[0]];
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(tri.flat(), 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(tri.flatMap(p => [p[0] * 0.4, p[1] * 0.4]), 2));
    g.computeVertexNormals();
    const m = new THREE.Mesh(g, cladMat(U, vhi - vlo)); m.material.side = THREE.DoubleSide; m.castShadow = true; parent.add(m); return m;
  }
  // helper: box in Blender coordinates (x, y, z-up) -> three (x, z, -y)
  function bbox(parent, x0, x1, y0, y1, z0, z1, mat) {
    const g = new THREE.BoxGeometry(x1 - x0, z1 - z0, y1 - y0);
    const m = new THREE.Mesh(g, mat);
    m.position.set((x0 + x1) / 2, (z0 + z1) / 2, -(y0 + y1) / 2);
    m.castShadow = true; m.receiveShadow = true; parent.add(m); return m;
  }
  function pivot(parent, x, y, z) { const o = new THREE.Group(); o.position.set(x, z, -y); parent.add(o); return o; }

  // wall with openings: axis 'xz' (u->x, v->z, t->y) | 'ya' end wall A | 'yb' end wall B | 'yc' central ends
  function mapB(axis, u0, u1, v0, v1, t0, t1, T) {
    if (axis === 'xz') return [u0, u1, t0, t1, v0, v1];
    if (axis === 'ya') return [t0 - ET, t1 - ET, -u1, -u0, v0, v1];
    if (axis === 'yb') return [t0, t1, -u1, -u0, v0, v1];
    if (axis === 'yc') return [t0, t1, u0 - HW, u1 - HW, v0, v1];
  }
  function wall(parent, U, V, T, openings, axis) {
    const us = [...new Set([0, U, ...openings.flatMap(o => [o[0], o[0] + o[2]])])].sort((a, b) => a - b);
    for (let i = 0; i < us.length - 1; i++) {
      const a = us[i], b = us[i + 1]; if (b - a < 1e-4) continue;
      const mid = (a + b) / 2;
      const cov = openings.filter(o => o[0] <= mid && mid <= o[0] + o[2]).sort((p, q) => p[1] - q[1]);
      const vs = [0]; cov.forEach(o => vs.push(o[1], o[1] + o[3])); vs.push(V);
      for (let j = 0; j < vs.length; j += 2) {
        const c = vs[j], d = vs[j + 1]; if (d - c < 1e-4) continue;
        const r = mapB(axis, a, b, c, d, 0, T);
        bbox(parent, ...r, cladMat(b - a, d - c));
      }
    }
    openings.forEach(([u0, v0, w, h, kind]) => {
      const fw = 0.055;
      [[u0, u0 + fw, v0, v0 + h], [u0 + w - fw, u0 + w, v0, v0 + h], [u0, u0 + w, v0, v0 + fw], [u0, u0 + w, v0 + h - fw, v0 + h]]
        .forEach(([a, b, c, d]) => bbox(parent, ...mapB(axis, a, b, c, d, T * 0.15, T * 0.85), M.frame));
      const n = kind === 'glass' ? Math.max(1, Math.round(w / 0.9)) : 2;
      if (kind === 'grid') { const tv = v0 + h * 0.45; bbox(parent, ...mapB(axis, u0, u0 + w, tv - 0.03, tv + 0.03, T * 0.2, T * 0.8), M.frame); }
      for (let k = 1; k < n; k++) { const m = u0 + w * k / n; bbox(parent, ...mapB(axis, m - 0.03, m + 0.03, v0, v0 + h, T * 0.2, T * 0.8), M.frame); }
      bbox(parent, ...mapB(axis, u0 + fw, u0 + w - fw, v0 + fw, v0 + h - fw, T * 0.47, T * 0.53), M.glass);
    });
  }

  let root = null; const hinges = [];
  function build(cfg) {
  cur = cfg; const C = CFG[cfg];
  M.frame.color.setHex(C.frame); M.glass.color.setHex(C.glass.color); M.glass.opacity = C.glass.opacity;
  if (root) { scene.remove(root); root.traverse(o => { if (o.geometry) o.geometry.dispose(); }); }
  root = new THREE.Group(); scene.add(root); hinges.length = 0;
  // central module
  const P = 0.12;
  bbox(root, 0, L, -HW, -HW + P, 0, 0.25, M.frame); bbox(root, 0, L, HW - P, HW, 0, 0.25, M.frame);
  bbox(root, 0, P, -HW, HW, 0, 0.25, M.frame); bbox(root, L - P, L, -HW, HW, 0, 0.25, M.frame);
  bbox(root, 0, L, -HW, -HW + P, H - 0.2, H, M.frame); bbox(root, 0, L, HW - P, HW, H - 0.2, H, M.frame);
  bbox(root, 0, P, -HW, HW, H - 0.2, H, M.frame); bbox(root, L - P, L, -HW, HW, H - 0.2, H, M.frame);
  [[0, -HW], [L - P, -HW], [0, HW - P], [L - P, HW - P]].forEach(([x, y]) => bbox(root, x, x + P, y, y + P, 0, H, M.frame));
  bbox(root, P, L - P, -HW + P, HW - P, H - 0.06, H - 0.02, M.roof);
  bbox(root, P, L - P, -HW + P, HW - P, 0.10, 0.25, M.floor);
  // front glazing
  const gw = WC - 2 * P, dw = 1.2, side = (gw - dw) / 2, fv0 = 0.25, fv1 = H - 0.2;
  const front = pivot(root, 0, 0, 0);
  wall(front, WC, fv1, 0.06, [], 'yc'); front.clear();
  const glazing = [[P + side, fv0, dw, 2.05, 'door'], [P, fv0, side, 2.05, 'glass'], [WC - P - side, fv0, side, 2.05, 'glass'], [P, fv0 + 2.05, gw, fv1 - fv0 - 2.05, 'glass']];
  glazing.forEach(([u0, v0, w, h]) => {
    const fw = 0.055, T = 0.06;
    [[u0, u0 + fw, v0, v0 + h], [u0 + w - fw, u0 + w, v0, v0 + h], [u0, u0 + w, v0, v0 + fw], [u0, u0 + w, v0 + h - fw, v0 + h]]
      .forEach(([a, b, c, d]) => bbox(root, ...mapB('yc', a, b, c, d, T * 0.15, T * 0.85), M.frame));
    bbox(root, ...mapB('yc', u0 + fw, u0 + w - fw, v0 + fw, v0 + h - fw, T * 0.47, T * 0.53), M.glass);
  });
  const back = pivot(root, L - P, P, fv0);
  wall(back, WC - 2 * P, fv1 - fv0, 0.06, [[0.85, 1.2, 0.55, 0.55, 'win']], 'yc');
  // interior hint (white partition) for depth



  [1, -1].forEach(sgn => {
    const wing = pivot(root, 0, sgn * HW, 0); wing.scale.z = sgn;   // mirror across y
    const sp = C;
    const rp = pivot(wing, 0, 0, H - RDROP - RT);
    bbox(rp, 0, L, 0, WW + 0.06, 0, RT, M.roof);
    bbox(rp, -0.02, L + 0.02, WW - 0.02, WW + 0.08, -0.06, RT + 0.01, M.frame);
    const fp = pivot(wing, 0, 0, FHZ);
    bbox(fp, 0, L, 0, WW, 0, FT, M.floor);
    bbox(fp, 0, L, 0, WW, -0.002, 0.0, M.under);
    bbox(fp, 0, L, WW - 0.06, WW, 0, FT, M.frame);
    for (let i = 0; i < 6; i++) { const x = 0.25 + i * (L - 0.5) / 5; bbox(fp, x, x + 0.06, 0.05, WW - 0.05, -0.06, 0, M.lattice); }
    const wp = pivot(fp, 0, WW - WT, FT);
    wall(wp, L, WH, WT, sp.wall, 'xz');
    bbox(wp, 0, 0.09, -0.005, WT + 0.012, 0, WH, M.frame); bbox(wp, L - 0.09, L, -0.005, WT + 0.012, 0, WH, M.frame);
    const ea = pivot(wp, ET, 0, 0); wall(ea, EW, WH, ET, sp.a, 'ya'); wedge(ea, 'ya', EW, WH_OUT, WH_IN, ET);
    bbox(ea, -ET - 0.012, 0.004, -EW, -EW + 0.07, 0, WH_IN, M.frame); bbox(ea, -ET - 0.012, 0.004, -0.07, 0, 0, WH_OUT, M.frame);
    const eb = pivot(wp, L - ET, 0, 0); wall(eb, EW, WH, ET, sp.b, 'yb'); wedge(eb, 'yb', EW, WH_OUT, WH_IN, ET);
    bbox(eb, -0.004, ET + 0.012, -EW, -EW + 0.07, 0, WH_IN, M.frame); bbox(eb, -0.004, ET + 0.012, -0.07, 0, 0, WH_OUT, M.frame);
    hinges.push({ rp, fp, wp, ea, eb, sgn });
  });
  apply();
  }

  // ---- state: t in [0,4]
  const ease = x => x < 0 ? 0 : x > 1 ? 1 : (1 - Math.cos(Math.PI * x)) / 2;
  let t = 0;
  function apply() {
    const roof = 1 - ease(t), floor = 1 - ease(t - 1), wallF = 1 - ease(t - 2), ends = 1 - ease(t - 3);
    hinges.forEach(h => {
      // Blender rot about x(+) == three rot about x with z mirrored: -angle
      h.rp.rotation.x = -(SLOPE + (Math.PI / 2 - SLOPE) * roof);
      h.fp.rotation.x = THREE.MathUtils.degToRad(90 * floor);
      h.wp.rotation.x = THREE.MathUtils.degToRad(90 * wallF);
      h.ea.rotation.y = THREE.MathUtils.degToRad(90 * ends);
      h.eb.rotation.y = THREE.MathUtils.degToRad(-90 * ends);
    });
  }
  build(opts.config || 'luxury');
  let target = null, speed = 0.9, onChange = () => {};
  function resize() {
    const w = container.clientWidth, h = container.clientHeight;
    renderer.setSize(w, h, false); renderer.domElement.style.width = '100%'; renderer.domElement.style.height = '100%';
    camera.aspect = w / h; camera.fov = 32;
    const k = w / h < 1 ? 1.65 : w / h < 1.4 ? 1.35 : 1.0;
    const dir = new THREE.Vector3(-12.45, 6.3, 10.5).normalize().multiplyScalar(17.6 * k);
    camera.position.copy(controls.target).add(dir); controls.maxDistance = 26 * k; camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(container); resize();
  let last = performance.now(), visible = true;
  new IntersectionObserver(e => { visible = e[0].isIntersecting; }).observe(container);
  function loop(now) {
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (target !== null) {
      const dir = Math.sign(target - t); const step = dir * speed * dt;
      if (Math.abs(target - t) <= Math.abs(step)) { t = target; target = null; } else t += step;
      apply(); onChange(t);
    }
    if (visible) { controls.update(); renderer.render(scene, camera); }
    requestAnimationFrame(loop);
  }
  requestAnimationFrame(loop);
  return {
    setConfig(c) { if (CFG[c] && c !== cur) build(c); },
    get config() { return cur; },
    goTo(v, instant) { if (instant || opts.reducedMotion?.()) { t = v; target = null; apply(); onChange(t); } else target = v; },
    get t() { return t; },
    set onChange(f) { onChange = f; },
    setSpeed(s) { speed = s; },
    stop() { target = null; },
  };
}

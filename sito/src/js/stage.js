// Oplà 3D stage — one WebGL renderer shared by every 3D section of a page.
// The canvas moves between "slots" (containers with data-stage-slot) so the page never
// runs more than one heavy WebGL scene at a time.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { HDRLoader } from 'three/examples/jsm/loaders/HDRLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const ROOT = window.SITE_ROOT || './';
const SLOPE = 5 * Math.PI / 180;
const CENTER_X = 2.87;                       // centre of the open house along x (metres)

export const FRAME_COLORS = { bianco: 0xdcdcd7, nero: 0x141516, antracite: 0x2c2f33 };
export const CLADDINGS = { bianco: 'clad_white', legno_chiaro: 'clad_v3_legno_chiaro', legno_scuro: 'clad_v3_legno_scuro', antracite: 'clad_anthracite',
  // esempi di "altre finiture su richiesta"
  noce: 'clad_noce', ebano: 'clad_ebano', acero: 'clad_acero', pietra_chiara: 'clad_pietra_chiara', pietra_antracite: 'clad_pietra_antracite' };
export const WALLS = { bianco: 0xECE9E2, perla: 0xD9D9D4, tortora: 0xCBBFAF, salvia: 0xBFC8B4, sabbia: 0xE3D6BE };
export const ANTE = { bianco: { c: 0xE9E6DF }, rovere: { t: 'spc_natural' }, salvia: { c: 0x8E9C86 }, cemento: { c: 0x9A9894 } };
export const TOPS = { marmo: { t: 'top_marmo' }, quarzo: { c: 0x8F8F8C } };
export const BATHS = { marmo_bianco: 'top_marmo', marmo_grigio: 'bath_marmo_grigio', marmo_scuro: 'bath_marmo_scuro', pietra: 'bath_pietra', resina_grigia: 'bath_resina_g', resina_beige: 'bath_resina_b' };
export const FLOORS = { chiaro: 'spc_light', medio: 'spc_natural', scuro: 'spc_dark' };
export const VERSION_DEFAULTS = {
  luxury: { frame: 'nero', clad: 'legno_chiaro' },
  standard: { frame: 'bianco', clad: 'legno_scuro' },
};

// zone calpestabili (x, z) per la camminata in prima persona
const WALK = [[-2.55, .42, -2.85, .42], [.4, 2.25, -2.85, -1.1], [-1.15, -.55, .3, 1.15], [-2.55, -.5, .95, 2.9], [-.05, .55, .3, 1.15], [-.05, 2.65, .95, 2.9], [.35, 1.0, -.05, .45], [.95, 2.6, -.6, .45]];
const ease = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const clamp01 = v => Math.min(1, Math.max(0, v));
const lerp = (a, b, t) => a + (b - a) * t;

export function webglAvailable() {
  try {
    const c = document.createElement('canvas');
    return !!(window.WebGL2RenderingContext && c.getContext('webgl2')) || !!c.getContext('webgl');
  } catch (e) { return false; }
}

export function lowPower() {
  const m = navigator.deviceMemory || 4, c = navigator.hardwareConcurrency || 4;
  const mobile = matchMedia('(max-width: 760px)').matches || /Android|iPhone|iPad/i.test(navigator.userAgent);
  return (m <= 2 || c <= 2) && mobile;
}
export const isMobile = () => matchMedia('(max-width: 760px)').matches || /Android|iPhone|iPad/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);

export class Stage {
  constructor(opts = {}) {
    this.opts = opts;
    this.reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
    this.low = lowPower(); this.mobile = isMobile();
    this.canvas = document.createElement('canvas');
    // on scrolling pages the wheel / trackpad must scroll the page: zoom only with pinch or Ctrl/⌘ + wheel
    if (opts.pageScroll) this.canvas.addEventListener('wheel', e => { if (!e.ctrlKey && !e.metaKey) e.stopImmediatePropagation(); }, { capture: true });
    this.canvas.className = 'stage-canvas';
    this.canvas.setAttribute('aria-label', 'Modello 3D interattivo della casa Oplà');
    this.canvas.setAttribute('role', 'img');
    const r = this.renderer = new THREE.WebGLRenderer({ canvas: this.canvas, antialias: true, alpha: true, powerPreference: 'high-performance', preserveDrawingBuffer: false });
    this.maxDpr = this.low ? 1.5 : 2;
    r.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.maxDpr));
    r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.ACESFilmicToneMapping;
    r.toneMappingExposure = 1.05;
    r.shadowMap.enabled = true;
    r.shadowMap.type = THREE.PCFShadowMap;
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(32, 1, 0.1, 200);
    this.camera.position.set(-9, 3, -8);
    this.controls = new OrbitControls(this.camera, this.canvas);
    // touch: horizontal drag rotates, vertical swipe keeps scrolling the page
    if (opts.pageScroll) this.canvas.style.touchAction = 'pan-y';
    Object.assign(this.controls, { enableDamping: true, dampingFactor: 0.08, enablePan: false, minDistance: 6, maxDistance: 24, maxPolarAngle: Math.PI * 0.49, minPolarAngle: 0.15, rotateSpeed: 0.7, zoomSpeed: 0.8 });
    this.controls.target.set(0, 1.1, 0);
    this.controls.enabled = false;
    this.controls.addEventListener('start', () => { this.userActive = true; this.autoSpeedT = 0; this.emit('interact'); });
    this.controls.addEventListener('end', () => { this.userActive = false; this.resumeAt = performance.now() + 1400; });
    this.controls.addEventListener('change', () => this.dirty = true);

    this.house = new THREE.Group(); this.scene.add(this.house);   // rotates (auto-rotation)
    this.extras = new THREE.Group(); this.house.add(this.extras);  // optionals (PV, deck, lights)
    this.models = {}; this.version = null; this.state = { t: 4, exploded: 0, roofOff: false, furniture: true };
    this.look = { frame: 'nero', clad: 'legno_chiaro', floor: 'medio', wall: 'bianco', ante: 'bianco', top: 'marmo', bath: 'marmo_bianco' };
    this.mode = 'exterior'; this.mood = 'giorno';
    this.autoRotate = !this.reduced; this.autoSpeed = 0.12; this.autoSpeedT = 1;
    this.listeners = {}; this.dirty = true; this.visible = false; this.slot = null;
    this.tex = {}; this.anim = null; this.split = null;
    this._lights();
    this.clock = new THREE.Timer();
    this._loop = this._loop.bind(this);
    window.addEventListener('resize', () => this.resize());
  }
  on(e, f) { (this.listeners[e] = this.listeners[e] || []).push(f); }
  emit(e, d) { (this.listeners[e] || []).forEach(f => f(d)); }

  _lights() {
    const hemi = this.hemi = new THREE.HemisphereLight(0xf4f1ea, 0x6b5e50, 0.5); this.scene.add(hemi);
    const sun = this.sun = new THREE.DirectionalLight(0xffeed6, 3.0);
    sun.position.set(-7, 10, -6);
    sun.castShadow = true;
    sun.shadow.mapSize.set(this.low || this.mobile ? 1024 : 2048, this.low || this.mobile ? 1024 : 2048);
    Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 30 });
    sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 4;
    this.scene.add(sun);
    // shadow catcher + soft contact shadow
    const g = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShadowMaterial({ opacity: 0.26 }));
    g.rotation.x = -Math.PI / 2; g.receiveShadow = true; this.scene.add(g); this.ground = g;
    const c = document.createElement('canvas'); c.width = c.height = 256;
    const x = c.getContext('2d'); const gr = x.createRadialGradient(128, 128, 10, 128, 128, 128);
    gr.addColorStop(0, 'rgba(0,0,0,0.55)'); gr.addColorStop(0.55, 'rgba(0,0,0,0.18)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = gr; x.fillRect(0, 0, 256, 256);
    const blob = new THREE.Mesh(new THREE.PlaneGeometry(10.5, 9.5), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
    blob.rotation.x = -Math.PI / 2; blob.position.y = 0.002; this.scene.add(blob); this.blob = blob;
  }

  async init() {
    const pm = new THREE.PMREMGenerator(this.renderer);
    try {
      const hdr = await new HDRLoader().loadAsync(ROOT + 'models/env.hdr');
      this.scene.environment = this.baseEnv = pm.fromEquirectangular(hdr).texture; hdr.dispose();
    } catch (e) { /* fall back to plain lights */ }
    this.scene.environmentIntensity = 0.45;
    this.loader = new GLTFLoader(); this.loader.setMeshoptDecoder(MeshoptDecoder);
    await this.setVersion(this.opts.version || 'luxury');
    return this;
  }

  _texture(name, repeat = 1) {
    const key = name;
    if (!this.tex[key]) {
      const t = new THREE.TextureLoader().load(ROOT + 'models/tex/' + name + '.webp', () => { this.dirty = true; });
      t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.anisotropy = this.renderer.capabilities.getMaxAnisotropy ? Math.min(8, this.renderer.capabilities.getMaxAnisotropy()) : 4;
      this.tex[key] = t;
    }
    return this.tex[key];
  }

  async _load(version) {
    if (this.models[version]) return this.models[version];
    const gltf = await this.loader.loadAsync(ROOT + `models/opla_${version}.glb`);
    const root = gltf.scene;
    const mats = this._materials(version);
    // merge static boxes per (parent, material, category) to keep draw calls low
    const groups = new Map();
    root.updateMatrixWorld(true);
    root.traverse(o => {
      if (!o.isMesh) return;
      const cat = (o.userData && o.userData.cat) || (o.parent && o.parent.userData && o.parent.userData.cat) || 'altro';
      let mname = (o.material && o.material.name || '').replace(/^x_/, '');
      if (/^sh_glass/.test(o.name)) mname = 'int_glass';          // shower screen: clear glass, not the tinted window glass
      else if (/^mirror/.test(o.name)) mname = 'mirror';
      const k = o.parent.uuid + '|' + mname + '|' + cat;
      if (!groups.has(k)) groups.set(k, { parent: o.parent, mname, cat, items: [] });
      groups.get(k).items.push(o);
    });
    if (this.opts.noMerge) groups.clear();
    for (const g of groups.values()) {
      const geos = g.items.map(m => {
        // quantized (normalized int) attributes must become float before transforming
        const src = m.geometry, geo = new THREE.BufferGeometry();
        for (const a of ['position', 'normal', 'uv']) {
          const at = src.attributes[a]; if (!at) continue;
          const arr = new Float32Array(at.count * at.itemSize);
          for (let i = 0; i < at.count; i++) for (let k = 0; k < at.itemSize; k++) arr[i * at.itemSize + k] = at.getComponent(i, k);
          geo.setAttribute(a, new THREE.BufferAttribute(arr, at.itemSize));
        }
        if (src.index) geo.setIndex(Array.from(src.index.array));
        m.updateMatrix(); geo.applyMatrix4(m.matrix);
        if (!geo.attributes.uv) geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(geo.attributes.position.count * 2), 2));
        return geo.index ? geo.toNonIndexed() : geo;
      });
      let merged = null;
      try { merged = mergeGeometries(geos, false); } catch (e) { merged = null; }
      g.items.forEach(m => m.parent.remove(m));
      const mat = mats[g.mname] || g.items[0].material;
      if (merged) {
        const mesh = new THREE.Mesh(merged, mat);
        mesh.userData.cat = g.cat; mesh.userData.mname = g.mname;
        mesh.castShadow = !/glass/.test(g.mname); mesh.receiveShadow = true;
        g.parent.add(mesh);
      }
    }
    // pivots
    const P = {};
    root.traverse(o => { if (/_pivot_[LR]$/.test(o.name)) P[o.name] = o; });
    const wrap = new THREE.Group(); wrap.add(root); root.position.x = -CENTER_X;
    const meshes = []; root.traverse(o => { if (o.isMesh) {
      if (!o.userData.cat) o.userData.cat = (o.parent && o.parent.userData && o.parent.userData.cat) || 'altro';
      const mn = (o.material && o.material.name || '').replace(/^x_/, ''); if (mats[mn]) o.material = mats[mn];
      o.castShadow = !/glass/.test(mn); o.receiveShadow = true;
      o.userData.home = o.position.clone(); meshes.push(o); } });
    const model = { wrap, root, pivots: P, meshes, mats };
    this.models[version] = model;
    return model;
  }

  _materials(version) {
    const M = {};
    const clad = this._texture(CLADDINGS[this.look.clad] || 'clad_hero');
    M.cladding = new THREE.MeshStandardMaterial({ name: 'cladding', map: clad, bumpMap: clad, bumpScale: 0.22, roughness: 0.62, metalness: 0.02 });
    M.frame_black = new THREE.MeshStandardMaterial({ name: 'frame', color: FRAME_COLORS[this.look.frame], roughness: 0.5, metalness: 0.2 });
    M.alu_black = new THREE.MeshStandardMaterial({ name: 'alu', color: 0x0c0d0e, roughness: 0.38, metalness: 0.3 });
    M.roof = new THREE.MeshStandardMaterial({ name: 'roof', color: 0x1f2124, roughness: 0.7, metalness: 0.15 });
    M.under = new THREE.MeshStandardMaterial({ color: 0x1a1a1a, roughness: 0.9 });
    M.lattice = new THREE.MeshStandardMaterial({ color: 0xb9b9b6, roughness: 0.5, metalness: 0.4 });
    M.interior_white = new THREE.MeshStandardMaterial({ color: 0xe9e6df, roughness: 0.82 });
    M.ceiling = new THREE.MeshStandardMaterial({ color: 0xf1efe9, roughness: 0.85 });
    M.int_wall = new THREE.MeshStandardMaterial({ color: 0xece9e2, roughness: 0.92 });
    const fl = this._texture(FLOORS[this.look.floor] || 'spc_natural');
    M.spc_floor = new THREE.MeshStandardMaterial({ name: 'floor', map: fl, roughness: 0.42, metalness: 0 });
    M.glass = new THREE.MeshPhysicalMaterial({ name: 'glass', color: version === 'luxury' ? 0x0b1114 : 0x5b6c70, roughness: 0.04, metalness: 0.0, transparent: true, opacity: version === 'luxury' ? 0.42 : 0.38, envMapIntensity: version === 'luxury' ? 1.1 : 1.4, clearcoat: 1, clearcoatRoughness: 0.03, depthWrite: false });
    M.mirror = new THREE.MeshStandardMaterial({ color: 0xdfe3e4, roughness: 0.04, metalness: 1.0, envMapIntensity: 0.9 });
    M.int_glass = new THREE.MeshPhysicalMaterial({ color: 0xeef3f3, roughness: 0.05, transparent: true, opacity: 0.1, envMapIntensity: 0.12, depthWrite: false });
    M.lacquer = new THREE.MeshStandardMaterial({ color: 0xE9E6DF, roughness: 0.32, metalness: 0 });
    M.marble = new THREE.MeshStandardMaterial({ map: this._texture('top_marmo'), roughness: 0.18, metalness: 0 });
    M.bathwall = new THREE.MeshStandardMaterial({ map: this._texture('top_marmo'), roughness: 0.22, metalness: 0 });
    M.oak = new THREE.MeshStandardMaterial({ map: this._texture('spc_natural'), roughness: 0.5 });
    M.ceramic = new THREE.MeshStandardMaterial({ color: 0xf4f4f2, roughness: 0.12 });
    M.steel = new THREE.MeshStandardMaterial({ color: 0xc9c9c9, roughness: 0.25, metalness: 1 });
    M.door_white = new THREE.MeshStandardMaterial({ color: 0xE3E1DC, roughness: 0.45 });
    M.led = new THREE.MeshStandardMaterial({ color: 0xffe9c8, emissive: 0xffd9a8, emissiveIntensity: 1.6 });
    M.lampshade = new THREE.MeshStandardMaterial({ color: 0xffe2bd, emissive: 0xffcc8a, emissiveIntensity: 1.2 });
    return M;
  }

  async setVersion(v) {
    if (this.version === v && this.model) return;
    const model = await this._load(v);
    if (this.model) this.house.remove(this.model.wrap);
    this.model = model; this.version = v;
    this.house.add(model.wrap);
    this.applyLook();
    this.applyState();
    this.dirty = true;
    this.emit('version', v);
  }

  setLook(partial) { Object.assign(this.look, partial); this.applyLook(); }
  applyLook() {
    for (const k of Object.keys(this.models)) {
      const M = this.models[k].mats;
      M.frame_black.color.setHex(FRAME_COLORS[this.look.frame] || FRAME_COLORS.nero);
      const ct = this._texture(CLADDINGS[this.look.clad] || 'clad_hero');
      M.cladding.map = ct; M.cladding.bumpMap = ct; M.cladding.needsUpdate = true;
      const ft = this._texture(FLOORS[this.look.floor] || 'spc_natural');
      M.spc_floor.map = ft; M.spc_floor.needsUpdate = true;
      const wc = WALLS[this.look.wall] || WALLS.bianco;
      M.int_wall.color.setHex(wc); M.interior_white.color.setHex(wc);
      const a = ANTE[this.look.ante] || ANTE.bianco;
      M.lacquer.map = a.t ? this._texture(a.t) : null; M.lacquer.color.setHex(a.t ? 0xffffff : a.c); M.lacquer.needsUpdate = true;
      const tp = TOPS[this.look.top] || TOPS.marmo;
      M.marble.map = tp.t ? this._texture(tp.t) : null; M.marble.color.setHex(tp.t ? 0xffffff : tp.c); M.marble.needsUpdate = true;
      const bt = this._texture(BATHS[this.look.bath] || 'top_marmo'); M.bathwall.map = bt; M.bathwall.needsUpdate = true;
    }
    this.dirty = true;
  }

  // t: 0 = closed for transport ... 4 = fully open. Phases: roof, floor, wall, end walls.
  setOpen(t) { this.state.t = Math.min(4, Math.max(0, t)); this.applyState(); }
  applyState() {
    if (!this.model) return;
    const t = this.state.t, P = this.model.pivots;
    const roofC = 1 - ease(clamp01(t)), floorC = 1 - ease(clamp01(t - 1)), wallC = 1 - ease(clamp01(t - 2)), endC = 1 - ease(clamp01(t - 3));
    for (const s of ['L', 'R']) {
      if (P['roof_pivot_' + s]) P['roof_pivot_' + s].rotation.x = -(SLOPE + (Math.PI / 2 - SLOPE) * roofC);
      if (P['floor_pivot_' + s]) P['floor_pivot_' + s].rotation.x = (Math.PI / 2) * floorC;
      if (P['wall_pivot_' + s]) P['wall_pivot_' + s].rotation.x = (Math.PI / 2) * wallC;
      if (P['endA_pivot_' + s]) P['endA_pivot_' + s].rotation.y = (Math.PI / 2) * endC;
      if (P['endB_pivot_' + s]) P['endB_pivot_' + s].rotation.y = -(Math.PI / 2) * endC;
    }
    const interiorShown = t >= 3.98;
    const ex = this.state.exploded;
    this.model.wrap.updateMatrixWorld(true);
    for (const m of this.model.meshes) {
      const c = m.userData.cat;
      let vis = true;
      if (c === 'interni' || c === 'arredo') vis = interiorShown;
      if (c === 'arredo' && !this.state.furniture) vis = false;
      if (this.state.roofOff && c === 'copertura') vis = false;
      m.visible = vis;
      // exploded offset (world) -> local
      m.position.copy(m.userData.home);
      if (ex > 0.001 && m.parent) {
        const off = this._explodeVector(m).multiplyScalar(ease(ex));
        const inv = new THREE.Matrix4().copy(m.parent.matrixWorld).invert();
        const wp = m.parent.localToWorld(m.userData.home.clone()).add(off);
        m.position.copy(wp.applyMatrix4(inv));
      }
    }
    this.extras.visible = t >= 3.98 && ex < 0.05;
    this.dirty = true;
  }

  _explodeVector(m) {
    if (!m.userData.center) {
      const b = new THREE.Box3().setFromObject(m); const c = b.getCenter(new THREE.Vector3());
      this.house.worldToLocal(c); m.userData.center = c;
    }
    const c = m.userData.center, cat = m.userData.cat;
    const h = new THREE.Vector3(c.x * 0.35, 0, c.z); if (h.lengthSq() > 1e-6) h.normalize();
    const v = new THREE.Vector3();
    switch (cat) {
      case 'copertura': v.set(0, 2.6, 0); break;
      case 'pareti': v.copy(h).multiplyScalar(1.35).add(new THREE.Vector3(0, 0.25, 0)); break;
      case 'infissi': v.copy(h).multiplyScalar(2.1).add(new THREE.Vector3(0, 0.45, 0)); break;
      case 'vetri': v.copy(h).multiplyScalar(2.7).add(new THREE.Vector3(0, 0.55, 0)); break;
      case 'pavimento': v.set(0, -0.9, 0); break;
      case 'interni': v.set(0, 1.0, 0); break;
      case 'arredo': v.set(0, 1.55, 0); break;
      default: v.set(0, 0, 0);
    }
    // world direction (house may be rotated)
    return v.applyQuaternion(this.house.getWorldQuaternion(new THREE.Quaternion()));
  }
  setExploded(e) { this.state.exploded = clamp01(e); this.applyState(); }
  setRoofOff(b) { this.state.roofOff = !!b; this.applyState(); }
  setFurniture(b) { this.state.furniture = !!b; this.applyState(); }

  // anchor (world) of a category, for callouts / camera focus
  categoryAnchor(cat) {
    const b = new THREE.Box3(); let any = false;
    for (const m of this.model.meshes) if (m.userData.cat === cat && m.visible) { b.expandByObject(m); any = true; }
    if (!any) return null;
    const c = b.getCenter(new THREE.Vector3());
    if (cat === 'copertura') c.y = b.max.y;
    return c;
  }
  project(v) {
    const p = v.clone().project(this.camera);
    const w = this.canvas.clientWidth, h = this.canvas.clientHeight;
    return { x: (p.x + 1) / 2 * w, y: (1 - p.y) / 2 * h, behind: p.z > 1 };
  }

  // ---- optionals shown on the model
  setOptionals(list = []) {
    const want = new Set(list);
    const make = (k) => {
      if (this.extras.getObjectByName(k)) return this.extras.getObjectByName(k);
      const g = new THREE.Group(); g.name = k; this.extras.add(g);
      if (k === 'fotovoltaico') {
        const pm = new THREE.MeshStandardMaterial({ color: 0x0d1a2e, roughness: 0.25, metalness: 0.5, envMapIntensity: 1.6 });
        const fm = new THREE.MeshStandardMaterial({ color: 0xb7bcc2, roughness: 0.4, metalness: 0.8 });
        for (let i = 0; i < 6; i++) for (let j = 0; j < 2; j++) {
          const p = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.035, 0.98), pm); p.position.set(-2.55 + i * 1.02, 2.53, -0.55 + j * 1.04); p.castShadow = true;
          const f = new THREE.Mesh(new THREE.BoxGeometry(0.98, 0.03, 1.01), fm); f.position.copy(p.position); f.position.y -= 0.012;
          g.add(f, p);
        }
      }
      if (k === 'terrazza') {
        const wood = new THREE.MeshStandardMaterial({ map: this._texture('clad_rovere'), roughness: 0.7 });
        const blk = new THREE.MeshStandardMaterial({ color: FRAME_COLORS[this.look.frame], roughness: 0.4, metalness: 0.5 });
        const deck = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.12, 6.4), wood); deck.position.set(-4.3, 0.06, 0); deck.receiveShadow = true; deck.castShadow = true; g.add(deck);
        for (const z of [-3.05, 3.05]) for (const x of [-5.45]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.1, 2.45, 0.1), blk); p.position.set(x, 1.3, z); p.castShadow = true; g.add(p); }
        const beam = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.16, 6.3), blk); beam.position.set(-5.45, 2.5, 0); g.add(beam);
        for (let i = 0; i < 9; i++) { const s = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.06, 0.05), blk); s.position.set(-4.2, 2.52, -2.9 + i * 0.725); s.castShadow = true; g.add(s); }
      }
      if (k === 'climatizzazione') {
        const wm = new THREE.MeshStandardMaterial({ color: 0xf2f2f0, roughness: 0.35 });
        const ind = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.28, 0.2), wm); ind.position.set(-0.6, 2.05, -3.0); ind.castShadow = true; g.add(ind);
        const ind2 = ind.clone(); ind2.position.set(1.2, 2.05, 3.0); g.add(ind2);
        const out = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.55, 0.8), new THREE.MeshStandardMaterial({ color: 0xdedcd7, roughness: 0.5 })); out.position.set(3.15, 0.45, -1.6); out.castShadow = true; g.add(out);
        const grill = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.02, 32), new THREE.MeshStandardMaterial({ color: 0x333333 })); grill.rotation.z = Math.PI / 2; grill.position.set(3.31, 0.45, -1.6); g.add(grill);
      }
      if (k === 'luce_interna') {
        const em = new THREE.MeshStandardMaterial({ color: 0xffe6c4, emissive: 0xffc98a, emissiveIntensity: 2.2 });
        for (const z of [-3.05, 3.05]) { const s = new THREE.Mesh(new THREE.BoxGeometry(5.6, 0.02, 0.04), em); s.position.set(0, 2.12, z); g.add(s); }
        const s2 = new THREE.Mesh(new THREE.BoxGeometry(5.4, 0.02, 0.04), em); s2.position.set(0, 2.36, -1.0); g.add(s2);
      }
      if (k === 'illuminazione_esterna') {
        const em = new THREE.MeshStandardMaterial({ color: 0xffd9a0, emissive: 0xffc070, emissiveIntensity: 3 });
        for (const z of [-3.24, 3.24]) { const s = new THREE.Mesh(new THREE.BoxGeometry(5.7, 0.025, 0.03), em); s.position.set(0, 2.03, z); g.add(s); }
        const s2 = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.025, 2.0), em); s2.position.set(-3.0, 2.27, 0); g.add(s2);
        const pl = new THREE.PointLight(0xffc27a, 6, 6, 2); pl.position.set(-3.6, 2.0, 0); g.add(pl);
      }
      return g;
    };
    for (const k of ['fotovoltaico', 'terrazza', 'illuminazione_esterna', 'climatizzazione', 'luce_interna']) {
      const has = want.has(k);
      if (has) make(k).visible = true; else { const o = this.extras.getObjectByName(k); if (o) o.visible = false; }
    }
    this.dirty = true;
  }


  // ---- light moods for the exterior configurator: day / sunset / evening
  setMood(m) {
    this.mood = m;
    const night = m === 'sera';
    this.sun.intensity = m === 'giorno' ? 3.0 : m === 'tramonto' ? 2.2 : 0.0;
    this.sun.color.setHex(m === 'tramonto' ? 0xffb874 : 0xffeed6);
    this.sun.position.set(m === 'tramonto' ? -9 : -7, m === 'tramonto' ? 4.5 : 10, m === 'tramonto' ? -3 : -6);
    if (this.mode !== 'interior') {
      this.scene.environmentIntensity = m === 'giorno' ? 0.45 : m === 'tramonto' ? 0.3 : 0.06;
      this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
      this.renderer.toneMappingExposure = m === 'sera' ? 1.25 : 1.05;
      this.hemi.intensity = 0.5;
    }
    this.ground.material.opacity = night ? 0.1 : 0.26;
    this._interiorLights(night || this.mode === 'interior');
    this.dirty = true; this.emit('mood', m);
  }
  _interiorLights(on) {
    if (!this.intLights) {
      const g = this.intLights = new THREE.Group(); this.house.add(g);
      const pts = [[-1.6, 2.1, -2.1], [0.9, 2.1, -2.1], [-1.6, 2.1, 2.0], [1.4, 2.1, 2.0], [1.6, 2.3, -0.1], [-1.0, 2.3, 0.0]];
      for (const p of pts) { const l = new THREE.PointLight(0xffd6a8, 0, 6.5, 1.6); l.position.set(...p); g.add(l); }
      const em = new THREE.MeshStandardMaterial({ color: 0xfff3e0, emissive: 0xffe2b8, emissiveIntensity: 0 });
      for (const p of pts) { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.02, 32), em); d.position.set(p[0], 2.27 - (Math.abs(p[2]) > 1 ? 0.12 : 0), p[2]); g.add(d); }
      this.intEm = em;
    }
    const k = on ? (this.lightLevel ?? 1) : 0;
    const inside = this.mode === 'interior';
    this.intLights.children.forEach(o => { if (o.isPointLight) { o.intensity = (inside ? 0.9 : 3.2) * k; o.decay = inside ? 2 : 1.6; o.distance = inside ? 4.5 : 6.5; o.color.setHex(this.lightTone || 0xffd6a8); } });
    this.intEm.emissiveIntensity = (inside ? 0.9 : 1.8) * k;
    this.dirty = true;
  }
  setLighting(level, tone) { this.lightLevel = level; if (tone) this.lightTone = tone; this._interiorLights(this.mode === 'interior' || this.mood === 'sera'); }

  // ---- Experience: riflessi reali del cielo per ogni momento, pavimentazione, sezione, camminata
  async setEnv(k) {
    const f = { giorno: 'giorno', tramonto: 'tramonto', sera: 'notte' }[k]; if (!f) return; this.envs = this.envs || {};
    if (!this.envs[f]) { try { const t = await new HDRLoader().loadAsync(ROOT + `models/env/${f}.hdr`); const pm = new THREE.PMREMGenerator(this.renderer); this.envs[f] = pm.fromEquirectangular(t).texture; t.dispose(); } catch (e) { return; } }
    if ({ giorno: 'giorno', tramonto: 'tramonto', sera: 'notte' }[this.mood] !== f) return; if (this.mode === 'interior') return; this.scene.environment = this.envs[f];
    if (this.mode !== 'interior') this.scene.environmentIntensity = { giorno: .36, tramonto: .55, notte: .45 }[f]; this.dirty = true;
  }
  async setScenery(on) {
    if (on && !this.pav) {
      const t = await new THREE.TextureLoader().loadAsync(ROOT + 'models/env/lastre.webp').catch(() => null); if (!t) return; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(5.2, 5.2); t.anisotropy = 8;
      const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), g = x.createRadialGradient(128, 128, 40, 128, 128, 128); g.addColorStop(0, '#fff'); g.addColorStop(1, '#000'); x.fillStyle = g; x.fillRect(0, 0, 256, 256);
      const m = new THREE.Mesh(new THREE.CircleGeometry(16, 72), new THREE.MeshStandardMaterial({ map: t, alphaMap: new THREE.CanvasTexture(c), transparent: true, roughness: .72 })); m.rotation.x = -Math.PI / 2; m.position.y = -.004; m.receiveShadow = true; this.scene.add(m); this.pav = m; this.ground.visible = false;
    }
    if (this.pav) this.pav.visible = on; this.dirty = true;
  }
  setSection(on) { this.house.rotation.y = on ? 0 : this.house.rotation.y; this.blob.rotation.z = this.house.rotation.y; this.renderer.clippingPlanes = on ? [new THREE.Plane(new THREE.Vector3(0, 0, -1), -.9)] : []; if (this.pav) this.pav.material.clippingPlanes = null; this.dirty = true; }
  walk(f, side, turn, dt) {
    if (this.mode !== 'interior') return; const c = this.camera, d = this.controls.target.clone().sub(c.position); if (turn) d.applyAxisAngle(new THREE.Vector3(0, 1, 0), -turn * 1.5 * dt);
    const h = new THREE.Vector3(d.x, 0, d.z).normalize(), r = new THREE.Vector3(-h.z, 0, h.x), mv = h.multiplyScalar(f).add(r.multiplyScalar(side)); if (mv.lengthSq() > 1) mv.normalize(); mv.multiplyScalar(1.35 * dt);
    const ok = (x, z) => WALK.some(([a, b, e, g]) => x > a && x < b && z > e && z < g); let { x, z } = c.position; if (ok(x + mv.x, z)) x += mv.x; if (ok(x, z + mv.z)) z += mv.z; if (!ok(c.position.x, c.position.z)) { x = c.position.x + mv.x; z = c.position.z + mv.z; }
    this.anim = null; c.position.set(x, 1.62, z); this.controls.target.copy(c.position).add(d); this.dirty = true;
  }

  // ---- interior walk: eye-level camera, look around by dragging, move between rooms
  async setInteriorMode(on) {
    const was = this.mode === 'interior';
    if (on === was) { if (on) this._interiorLights(true); return; }
    this.mode = on ? 'interior' : 'exterior';
    this.setOpen(4); this.setExploded(0); this.setRoofOff(false);
    this.house.rotation.y = 0; this.blob.rotation.z = 0;
    const c = this.controls;
    if (on) {
      this._ext = { min: c.minDistance, max: c.maxDistance, minP: c.minPolarAngle, maxP: c.maxPolarAngle, rs: c.rotateSpeed, fov: this.camera.fov };
      this.autoRotate = false; c.enabled = true; c.enableZoom = false; c.enablePan = false;
      c.minDistance = c.maxDistance = 0.06; c.minPolarAngle = Math.PI * 0.28; c.maxPolarAngle = Math.PI * 0.72; c.rotateSpeed = -0.42;
      this.camera.fov = 72; this.camera.near = 0.03; this.camera.updateProjectionMatrix();
      // interior profile: neutral tone mapping keeps colours true (no bleached whites), softer fill light,
      // sunlight entering from the windows gives contrast and depth
      this.renderer.toneMapping = THREE.NeutralToneMapping; this.renderer.toneMappingExposure = 0.8;
      if (this.baseEnv) this.scene.environment = this.baseEnv;
      this.scene.environmentIntensity = 0.25; this.hemi.intensity = 0.11;
      this.sun.intensity = this.mood === 'sera' ? 0 : 2.4;
      this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.maxDpr)); this.resize();
      this._interiorLights(true);
    } else if (this._ext) {
      c.minDistance = this._ext.min; c.maxDistance = this._ext.max; c.minPolarAngle = this._ext.minP; c.maxPolarAngle = this._ext.maxP; c.rotateSpeed = this._ext.rs; c.enableZoom = true;
      this.camera.near = 0.1; this.resize();
      this.setMood(this.mood); if (this.envs) this.setEnv(this.mood);
    }
    this.dirty = true;
  }
  goRoom(cam, dur = 1.2) {
    const pos = new THREE.Vector3(...cam.pos), look = new THREE.Vector3(...cam.look);
    const dir = look.clone().sub(pos).normalize();
    const tgt = pos.clone().add(dir.multiplyScalar(0.06));
    this.flyTo(pos.toArray(), tgt.toArray(), dur);
  }
  // ---- slots & camera
  attach(slotEl, preset = {}) {
    if (this.slot === slotEl) { this.applyPreset(preset, true); return; }
    this.slot = slotEl;
    slotEl.appendChild(this.canvas);
    slotEl.classList.add('has-stage');
    this.resize();
    this.applyPreset(preset, !this._attachedOnce);
    this._attachedOnce = true;
    this.start();
  }
  applyPreset(p, instant) {
    this.preset = p;
    this.controls.enabled = !!p.controls;
    this.controls.enableZoom = p.zoom !== false;
    if (p.minDistance) this.controls.minDistance = p.minDistance;
    if (p.maxDistance) this.controls.maxDistance = p.maxDistance;
    if (p.autoRotate !== undefined) this.autoRotate = p.autoRotate && !this.reduced;
    if (p.camera) this.flyTo(p.camera, p.target || [0, 1.1, 0], instant ? 0 : (p.duration ?? 1.1));
  }
  flyTo(pos, target, dur = 1.1) {
    const fromP = this.camera.position.clone(), fromT = this.controls.target.clone();
    const toP = new THREE.Vector3(...pos), toT = new THREE.Vector3(...target);
    if (!dur || this.reduced) { this.camera.position.copy(toP); this.controls.target.copy(toT); this.controls.update(); this.dirty = true; return; }
    this.anim = { t0: performance.now(), dur: dur * 1000, fromP, fromT, toP, toT };
  }
  resize() {
    if (!this.slot) return;
    const w = this.slot.clientWidth, h = this.slot.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    this.canvas.style.width = '100%'; this.canvas.style.height = '100%';
    this.camera.aspect = w / h;
    // keep the whole house in frame on narrow (portrait) screens
    this.camera.fov = w / h < 0.8 ? 44 : w / h < 1.2 ? 38 : 32;
    if (this.mode === 'interior') this.camera.fov = w / h < 0.8 ? 82 : 72;
    this.camera.updateProjectionMatrix();
    this.dirty = true;
  }
  setVisible(v) { this.visible = v; if (v) this.start(); }
  start() { if (!this.running) { this.running = true; this.clock.update(); requestAnimationFrame(this._loop); } }
  _loop() {
    if (!this.visible || document.hidden) { this.running = false; return; }
    this.clock.update(); const dt = Math.min(0.05, this.clock.getDelta());
    let moving = false;
    if (this.anim) {
      const k = Math.min(1, (performance.now() - this.anim.t0) / this.anim.dur), e = ease(k);
      this.camera.position.lerpVectors(this.anim.fromP, this.anim.toP, e);
      this.controls.target.lerpVectors(this.anim.fromT, this.anim.toT, e);
      if (k >= 1) this.anim = null;
      if (!this.controls.enabled) this.camera.lookAt(this.controls.target);
      moving = true;
    }
    // continuous auto-rotation of the house (never jumps back): pauses while the user drags,
    // resumes smoothly afterwards
    if (this.autoRotate && !this.userActive && performance.now() > (this.resumeAt || 0)) {
      this.autoSpeedT = Math.min(1, this.autoSpeedT + dt / 1.6);
      this.house.rotation.y = (this.house.rotation.y + this.autoSpeed * ease(this.autoSpeedT) * dt) % (Math.PI * 2);
      this.blob.rotation.z = this.house.rotation.y;
      moving = true;
    }
    if (this.controls.enabled) this.controls.update();
    if (moving || this.dirty) {
      this.dirty = false;
      if (this.split !== null && this.split !== undefined) this._renderSplit();
      else this.renderer.render(this.scene, this.camera);
      this.emit('frame');
    }
    requestAnimationFrame(this._loop);
  }
  // side-by-side comparison: left = configuration as supplied, right = furnished example
  setSplit(x) { this.split = x; this.dirty = true; }
  _renderSplit() {
    const r = this.renderer, w = this.canvas.width / r.getPixelRatio(), h = this.canvas.height / r.getPixelRatio();
    const sx = Math.round(w * this.split);
    r.setScissorTest(true);
    this.state.furniture = false; this.applyState();
    r.setScissor(0, 0, sx, h); r.setViewport(0, 0, w, h); r.render(this.scene, this.camera);
    this.state.furniture = true; this.applyState();
    r.setScissor(sx, 0, w - sx, h); r.render(this.scene, this.camera);
    r.setScissorTest(false);
    this.dirty = false;
  }
  snapshot(w = 1200, h = 800) {
    const ow = this.canvas.width, oh = this.canvas.height, pr = this.renderer.getPixelRatio();
    const oa = this.camera.aspect;
    this.renderer.setPixelRatio(1); this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h; this.camera.updateProjectionMatrix();
    this.renderer.render(this.scene, this.camera);
    // composite on a background matching the viewer (the canvas is transparent)
    const c2 = document.createElement('canvas'); c2.width = w; c2.height = h; const x = c2.getContext('2d');
    const g = x.createRadialGradient(w / 2, h * 1.1, 0, w / 2, h * 1.1, h * 1.3);
    if (this.mood === 'sera') { g.addColorStop(0, '#1b2233'); g.addColorStop(1, '#0b0e15'); } else { g.addColorStop(0, '#d8d0c2'); g.addColorStop(.6, '#efeae2'); g.addColorStop(1, '#f6f3ee'); }
    x.fillStyle = g; x.fillRect(0, 0, w, h); x.drawImage(this.canvas, 0, 0, w, h);
    const url = c2.toDataURL('image/jpeg', 0.9);
    this.renderer.setPixelRatio(pr); this.renderer.setSize(ow / pr, oh / pr, false);
    this.camera.aspect = oa; this.camera.updateProjectionMatrix(); this.dirty = true;
    return url;
  }
}

// Watches all slots on the page and moves the single stage to the most visible one.
export function bindSlots(stage, slots) {
  const ratios = new Map();
  const io = new IntersectionObserver(entries => {
    for (const e of entries) ratios.set(e.target, e.isIntersecting ? e.intersectionRatio : 0);
    let best = null, br = 0;
    for (const [el, r] of ratios) if (r > br) { br = r; best = el; }
    if (best && br > 0.12) {
      const s = slots.find(s => s.el === best);
      if (stage.slot !== best) { stage.attach(best, s.preset()); s.onEnter && s.onEnter(); }
      stage.setVisible(true);
    } else stage.setVisible(false);
  }, { threshold: [0, 0.12, 0.25, 0.5, 0.75, 1] });
  slots.forEach(s => io.observe(s.el));
  return io;
}

// Responsive AVIF + WebP derivatives for every image used on the site.
import sharp from 'sharp';
import fs from 'fs';
const W = '/home/claude/work/';
const out = 'public/img/';
const jobs = [
  // name, source, widths, crop [l,t,r,b] fractions, quality
  ['hero-lux', 'photo/luxury_land.jpg', [960, 1600, 2400], null],
  ['hero-lux-m', 'photo/cover_luxury.jpg', [720, 1100], [0, 0.18, 1, 1]],
  ['ver-luxury', 'photo/luxury_land.jpg', [800, 1400], [0, 0.08, 1, 0.97]],
  ['ver-standard', 'photo/standard_land.jpg', [800, 1400], [0, 0.12, 1, 1]],
  ['real-front', 'photo/real_front_g.jpg', [800, 1400], null],
  ['real-34', 'photo/real_34_g.jpg', [800, 1400], null],
  ['real-side', 'photo/real_side_g.jpg', [800, 1400], null],
  ['real-living', 'photo/real_living1_g.jpg', [800, 1400], [0, 0, 1, 0.88]],
  ['real-kitchen', 'photo/real_kitchen1_g.jpg', [800, 1400], [0, 0.1, 1, 0.95]],
  ['real-kitchen2', 'photo/real_kitchen2_g.jpg', [800, 1400], [0, 0.02, 1, 0.84]],
  ['real-room1', 'photo/real_room1_g.jpg', [800, 1400], [0, 0.1, 1, 0.95]],
  ['real-room2', 'photo/real_room2_g.jpg', [800, 1400], [0, 0.1, 1, 0.95]],
  ['real-bath1', 'photo/real_bath1_g.jpg', [800, 1400], [0, 0.05, 1, 0.9]],
  ['real-bath2', 'photo/real_bath2_g.jpg', [800, 1400], [0, 0.1, 1, 0.92]],
  ['real-entry', 'photo/real_entry_g.jpg', [800, 1400], [0, 0, 1, 0.86]],
  ['real-doors', 'photo/real_doors_g.jpg', [800, 1400], null],
  ['render-open', 'renders/hero_wide.png', [960, 1600], [0.04, 0.08, 0.96, 0.95]],
  ['render-closed', 'renders/closed_wide.png', [960, 1600], [0.04, 0.08, 0.96, 0.95]],
  ['render-top', 'renders/top_furnished.png', [900, 1400], null, 90],
  ['big-55', 'renders/big_55.png', [800, 1300], [0.04, 0.1, 0.96, 0.95]],
  ['big-70', 'renders/big_70.png', [800, 1300], [0.04, 0.1, 0.96, 0.95]],
  ['acc-pv', 'renders/acc_pv.png', [700, 1100], [0.08, 0.1, 0.92, 0.9]],
  ['two-1', 'crops/p04_1.jpg', [700], null], ['two-2', 'crops/p04_3.jpg', [700], null], ['two-0', 'crops/p04_0.jpg', [700], null], ['two-3', 'crops/p04_2.jpg', [700], null],
  ['acc-heat', 'crops/p25_0.jpg', [700], [0, 0.15, 1, 0.85]], ['acc-terrace', 'crops/p67_5.jpg', [700], null], ['acc-glass', 'crops/p72_4.jpg', [700], null],
  ['acc-light', 'crops/p65_2.jpg', [700], [0.02, 0.05, 0.58, 0.52]], ['acc-roof', 'crops/p73_1.jpg', [700], null], ['acc-smart', 'crops/p76_3.jpg', [700], null],
  ['layout-b', 'plan2.png', [900], null], ['layout-c', 'plan4.png', [900], null], ['layout-d', 'plan6.png', [900], null],
  ['sw-bagno-marmo-bianco', 'tex/sw_bagno_marmo_bianco.png', [240], null], ['sw-bagno-marmo-scuro', 'tex/sw_bagno_marmo_scuro.png', [240], null],
  ['sw-bagno-marmo-grigio', 'tex/sw_bagno_marmo_grigio.png', [240], null],
  ['sw-bagno-pietra', 'crops/b_pietra.jpg', [240], null], ['sw-bagno-resina-b', 'crops/b_resb.jpg', [240], null], ['sw-bagno-resina-g', 'crops/b_resg.jpg', [240], null],
  ['sw-ante-bianco', 'crops/k63_10.jpg', [240], null], ['sw-ante-rovere', 'crops/k62_12.jpg', [240], null], ['sw-ante-salvia', 'crops/k63_17.jpg', [240], null], ['sw-ante-cemento', 'crops/k63_12.jpg', [240], null],
  ['sw-top-marmo', 'crops/k58_7.jpg', [240], [0.1, 0.25, 0.9, 0.95]], ['sw-top-quarzo', 'crops/k59_12.jpg', [240], [0.1, 0.25, 0.9, 0.95]],
  ['sw-clad-bianco', 'tex/clad_white.png', [320], [0, 0, 0.5, 0.5]], ['sw-clad-legno-chiaro', 'tex/clad_teak.png', [320], [0, 0, 0.5, 0.5]],
  ['sw-clad-legno-scuro', 'tex/clad_hero.png', [320], [0, 0, 0.5, 0.5]], ['sw-clad-antracite', 'tex/clad_anthracite.png', [320], [0, 0, 0.5, 0.5]],
  ['sw-spc-chiaro', 'tex/spc_light.png', [320], [0, 0, 0.4, 0.4]], ['sw-spc-medio', 'tex/spc_natural.png', [320], [0, 0, 0.4, 0.4]], ['sw-spc-scuro', 'tex/spc_dark.png', [320], [0, 0, 0.4, 0.4]],
];
const manifest = {};
for (const [name, src, widths, crop, rot] of jobs) {
  const p = W + src; if (!fs.existsSync(p)) { console.log('MISSING', src); continue; }
  let base = sharp(p).rotate(rot || 0);
  const meta = await sharp(await base.toBuffer()).metadata();
  let img = sharp(await base.toBuffer());
  if (crop) {
    const [l, t, r, b] = crop;
    img = img.extract({ left: Math.round(l * meta.width), top: Math.round(t * meta.height), width: Math.round((r - l) * meta.width), height: Math.round((b - t) * meta.height) });
  }
  const buf = await img.toBuffer(); const m2 = await sharp(buf).metadata();
  manifest[name] = { w: m2.width, h: m2.height, widths: [] };
  for (const w of widths) {
    const ww = Math.min(w, m2.width);
    await sharp(buf).resize({ width: ww }).webp({ quality: 78 }).toFile(`${out}${name}-${ww}.webp`);
    await sharp(buf).resize({ width: ww }).avif({ quality: 52, effort: 4 }).toFile(`${out}${name}-${ww}.avif`);
    manifest[name].widths.push(ww);
  }
}
fs.writeFileSync('src/js/img-manifest.json', JSON.stringify(manifest));
console.log(Object.keys(manifest).length, 'images');

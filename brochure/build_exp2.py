import os, sys, json, base64, io, subprocess
from PIL import Image, ImageOps
sys.path.insert(0, '/home/claude/work')
from plan_svg2 import plan_svg2 as plan_svg
P = '/home/claude/work/photo/'
W = '/home/claude/work'; R = W + '/renders/'; C = W + '/crops/'; T = W + '/tex/'
VIDEO_URL = sys.argv[1] if len(sys.argv) > 1 else '#'
ENDPOINT = sys.argv[2] if len(sys.argv) > 2 else ''

def d_img(src, w, h=None, q=78, crop=None, rot=0, png=False, alpha_fix=False, bg=(247, 244, 238)):
    if not os.path.exists(src):
        im = Image.new('RGB', (w, h or int(w * 2 / 3)), (205, 200, 192))
    else:
        im = Image.open(src)
    if rot: im = im.rotate(rot, expand=True)
    if crop:
        Wp, Hp = im.size; l, t, r, b = crop; im = im.crop((int(l * Wp), int(t * Hp), int(r * Wp), int(b * Hp)))
    if png:
        im = im.convert('RGBA')
        if im.width > w: im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True); return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        if alpha_fix:
            import numpy as np
            a = np.asarray(im).copy(); al = a[..., 3].astype('float32'); a[..., 3] = np.clip((al - 26) * 255 / 229, 0, 255).astype('uint8'); im = Image.fromarray(a, 'RGBA')
        b = Image.new('RGBA', im.size, (*bg, 255)); b.alpha_composite(im); im = b
    im = im.convert('RGB')
    if h: im = ImageOps.fit(im, (w, h), Image.LANCZOS)
    elif im.width > w: im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=q, optimize=True, progressive=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()

I = {}
I['favicon'] = d_img(W + '/site/assets/favicon.png', 64, png=True)
I['logo_w'] = d_img(W + '/brand/opla_white_payoff.png', 420, png=True)
I['logo_c'] = d_img(W + '/brand/opla_color.png', 300, png=True)
I['bos_w'] = d_img(W + '/brand/bosello_white.png', 420, png=True)
I['hero'] = d_img(P + 'luxury_land.jpg', 2200, q=82)
I['hero_m'] = d_img(P + 'cover_luxury.jpg', 1100, q=80)
I['lux'] = d_img(P + 'luxury_land.jpg', 1500, crop=(0, 0.06, 1, 0.98), q=82)
I['std'] = d_img(P + 'standard_land.jpg', 1500, crop=(0, 0.1, 1, 1), q=82)
I['clad_std'] = d_img(T + 'wpc_palissandro.png', 1024, q=82)
I['open'] = d_img(R + 'hero_wide.png', 1400, crop=(0.08, 0.16, 0.92, 0.95))
I['closed'] = d_img(R + 'closed_wide.png', 1400, crop=(0.08, 0.16, 0.92, 0.95))
for s in ['closed', 'roof', 'floor', 'walls', 'open']:
    I['step_' + s] = d_img(R + f'step_{s}.png', 1300, alpha_fix=True, bg=(242, 238, 230))
I['infographic'] = d_img(R + 'infographic.png', 1800, alpha_fix=True)
I['clad'] = d_img(T + 'clad_hero.png', 1024, q=82)
I['top'] = d_img(R + 'top_furnished.png', 1200, rot=90, alpha_fix=True, bg=(255, 255, 255))
I['alt1'] = d_img(W + '/plan2.png', 900, bg=(255, 255, 255))
I['alt2'] = d_img(W + '/plan4.png', 900, bg=(255, 255, 255))
I['alt3'] = d_img(W + '/plan6.png', 900, bg=(255, 255, 255))
for k, f, cr in [('r_bath', 'real_bath1_g', (0, .12, 1, .78)), ('r_kit', 'real_kitchen1_g', (0, .18, .7, .95)), ('r_doors', 'real_doors_g', (.25, 0, 1, .8)), ('r_living', 'real_living1_g', (0, 0, 1, .86)), ('r_room', 'real_room1_g', (0, .12, 1, .92)), ('r_kit2', 'real_kitchen2_g', (0, .02, 1, .84)), ('r_bath2', 'real_bath2_g', (0, .15, 1, .9)), ('r_room2', 'real_room2_g', (0, .15, 1, .85)), ('r_entry', 'real_entry_g', (0, 0, 1, .84))]:
    I[k] = d_img(P + f + '.jpg', 1400, crop=cr, q=80)
I['big55'] = d_img(R + 'big_55.png', 900, crop=(0.05, 0.12, 0.95, 0.95))
I['big70'] = d_img(R + 'big_70.png', 900, crop=(0.05, 0.12, 0.95, 0.95))
I['two1'] = d_img(C + 'p04_3.jpg', 900)
hs = {'h01': C + 'p11_1.jpg', 'h02': C + 'p24_0.jpg', 'h04': C + 'p37_2.jpg', 'h05': C + 'p72_4.jpg', 'h06': C + 'p37_3.jpg', 'h08': C + 'p12_6.jpg', 'h07': T + 'spc_natural.png'}
for k, f in hs.items(): I[k] = d_img(f, 640, 300)
I['h03'] = d_img(R + 'step_roof.png', 640, 300, crop=(0.1, 0.05, 0.9, 0.6), alpha_fix=True)
I['h10'] = d_img(R + 'step_open.png', 640, 300, crop=(0.25, 0.1, 0.85, 0.5), alpha_fix=True)
acc = {'acc_pv': (R + 'acc_pv.png', None), 'acc_heat': (C + 'p25_0.jpg', (0, .15, 1, .85)), 'acc_terr': (C + 'p67_5.jpg', None), 'acc_glass': (C + 'p72_4.jpg', None),
       'acc_light': (C + 'p65_2.jpg', (.02, .05, .58, .52)), 'acc_roof': (C + 'p73_1.jpg', None), 'acc_smart': (C + 'p76_3.jpg', None)}
for k, (f, cr) in acc.items(): I[k] = d_img(f, 600, 600, crop=cr, alpha_fix=True)
clima_svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E9EEF7"/><stop offset="1" stop-color="#F7F4EE"/></linearGradient></defs><rect width="200" height="200" fill="url(#g)"/><g transform="translate(48 70)"><rect x="0" y="0" width="104" height="34" rx="7" fill="#fff" stroke="#21428F" stroke-width="2"/><line x1="14" y1="24" x2="90" y2="24" stroke="#21428F" stroke-width="1.6"/><path d="M28 44q6 6 0 12M52 44q6 6 0 12M76 44q6 6 0 12" fill="none" stroke="#8CCB3A" stroke-width="3" stroke-linecap="round"/></g></svg>'
I['acc_clima'] = 'data:image/svg+xml;base64,' + base64.b64encode(clima_svg.encode()).decode()

def sw(path, crop=None): return d_img(path, 120, 120, crop=crop, q=80)
def solid(c): return 'data:image/svg+xml;base64,' + base64.b64encode(f'<svg xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="{c}"/></svg>'.encode()).decode()
def vimg(f): return d_img(R + f, 1200, crop=(0.08, 0.14, 0.92, 0.92), alpha_fix=True)
cfg = {
    'ver': [{'n': 'Versione Luxury', 's': 'struttura nera, vetrate', 'img': I['lux'], 'def': {'frame': 1, 'clad': 1}},
            {'n': 'Versione Standard', 's': 'struttura bianca', 'img': I['std'], 'def': {'frame': 0, 'clad': 1}}],
    'model': [{'n': 'Oplà 37 m²', 'img': None}, {'n': '50–55 m²', 's': 'su richiesta', 'img': I['big55']}, {'n': '70 m²', 's': 'su richiesta', 'img': I['big70']}, {'n': 'Due livelli / su misura', 's': 'da valutare', 'img': I['two1']}],
    'layout': [{'n': 'A · 2 camere, bagno, cucina living'}, {'n': 'Layout B'}, {'n': 'Layout C'}, {'n': 'Layout D'}, {'n': 'Da definire insieme'}],
    'frame': [{'n': 'Bianco', 'sw': solid('#e6e6e3'), 'img': vimg('v2_frame_bianco.png')},
              {'n': 'Nero', 'sw': solid('#18191b'), 'img': vimg('v2_frame_nero.png')},
              {'n': 'Antracite', 'sw': solid('#3a3c3f'), 'img': vimg('v2_frame_antracite.png')}],
    'clad': [{'n': 'Bianco', 'sw': sw(T + 'lam_grigio_chiaro_7042.png'), 'img': vimg('v2_clad_white.png')},
             {'n': 'Finitura legno scuro', 'sw': sw(T + 'wpc_palissandro.png'), 'img': vimg('v2_clad_hero.png')},
             {'n': 'Finitura legno chiaro', 'sw': sw(T + 'wpc_rovere.png'), 'img': vimg('v2_clad_rovere.png')},
             {'n': 'Antracite', 'sw': sw(T + 'clad_anthracite.png'), 'img': vimg('v2_clad_anthracite.png')}],
    'floor': [{'n': 'Light Oak', 's': 'legno chiaro', 'sw': sw(T + 'spc_light.png', (0, 0, .3, .3))}, {'n': 'Natural Oak', 's': 'legno medio', 'sw': sw(T + 'spc_natural.png', (0, 0, .3, .3))}, {'n': 'Dark Wood', 's': 'legno scuro', 'sw': sw(T + 'spc_dark.png', (0, 0, .3, .3))}],
    'bath': [{'n': 'Effetto marmo bianco', 's': 'come in foto', 'sw': sw(T + 'sw_bagno_marmo_bianco.png')}, {'n': 'Effetto marmo scuro', 's': 'opzione', 'sw': sw(T + 'sw_bagno_marmo_scuro.png')},
             {'n': 'Effetto pietra', 's': 'opzione', 'sw': sw(C + 'b_pietra.jpg')}],
    'kdoor': [{'n': 'Bianco', 's': 'di serie', 'sw': sw(C + 'k63_10.jpg')}, {'n': 'Rovere', 's': 'opzione', 'sw': sw(C + 'k62_12.jpg')}, {'n': 'Verde salvia', 's': 'opzione', 'sw': sw(C + 'k63_17.jpg')}, {'n': 'Grigio cemento', 's': 'opzione', 'sw': sw(C + 'k63_12.jpg')}],
    'ktop': [{'n': 'Marmo bianco', 's': 'di serie', 'sw': sw(C + 'k58_7.jpg', (.1, .25, .9, .95))}, {'n': 'Quarzo grigio', 's': 'opzione', 'sw': sw(C + 'k59_12.jpg', (.1, .25, .9, .95))}],
    'opt': ['Impianto fotovoltaico', 'Riscaldamento a pavimento', 'Climatizzazione', 'Terrazza e tettoia', 'Vetrate panoramiche', 'Illuminazione personalizzata interna ed esterna', 'Coperture alternative', 'Soluzioni smart'],
}
cfg['model'][0]['img'] = I['lux']
I['var_hero'] = I['lux']
proj = json.load(open(W + '/proj.json'))
psvg = plan_svg(100, ids=True).replace('width="100mm"', '').replace('height=', 'data-h=', 1)
data = {'img': I, 'proj': proj, 'cfg': cfg, 'planSvg': plan_svg(100), 'endpoint': ENDPOINT}
exec(open('/tmp/icons.py').read().split('def icon')[0])
def icon(k): return f'<span class="ico"><svg viewBox="0 0 24 24">{ICONS[k]}</svg></span>'
INC = [('water', 'Predisposizione impianto idraulico', ''), ('sewer', 'Predisposizione impianto fognario', ''), ('bolt', 'Predisposizione impianto elettrico', ''),
       ('panel', 'Quadro elettrico', ''), ('socket', 'Prese', ''), ('bulb', 'Luci', ''), ('ceiling', 'Plafoniere', ''), ('door', 'Porte e maniglie', ''), ('mesh', 'Zanzariere', ''),
       ('bath', 'Bagno completo già arredato', ''), ('kitchen', 'Mobile cucina con top', ''), ('noapp', 'Elettrodomestici esclusi', 'non compresi nella fornitura')]
EXC = [('truck', 'Trasporto'), ('tool', 'Montaggio'), ('plug', 'Allacci'), ('doc', 'Pratiche burocratiche')]
incl = ''.join(f'<div class="inc">{icon(k)}<span>{t}{f"<small>{d}</small>" if d else ""}</span></div>' for k, t, d in INC)
excl = ''.join(f'<div class="inc">{icon(k)}<span>{t}</span></div>' for k, t in EXC)
exn = (f'<div class="inc">{icon("cert")}<span>Gli <b>allacci</b> vanno eseguiti da un <b>installatore abilitato</b>, con dichiarazione di conformità ai sensi del <b>D.M. 37/2008</b>.</span></div>'
       f'<div class="inc">{icon("slab")}<span>È necessaria una <b>platea in cemento</b>, da predisporre prima della consegna.</span></div>')
# bundle
subprocess.run(['npx', 'esbuild', 'main.js', '--bundle', '--minify', '--format=iife', '--target=es2019', '--outfile=bundle.js', '--log-level=warning'], cwd=W + '/exp', check=True)
bundle = open(W + '/exp/bundle.js').read()
fonts = ''
for wgt in [400, 500, 600, 700, 800]:
    b = base64.b64encode(open(f'{W}/site/assets/manrope-latin-{wgt}-normal.woff2', 'rb').read()).decode()
    fonts += f"@font-face{{font-family:Manrope;src:url(data:font/woff2;base64,{b}) format('woff2');font-weight:{wgt};font-display:swap}}\n"
b = base64.b64encode(open(f'{W}/site/assets/ibm-plex-mono-latin-400-normal.woff2', 'rb').read()).decode()
fonts += f"@font-face{{font-family:Plex;src:url(data:font/woff2;base64,{b}) format('woff2');font-weight:400;font-display:swap}}\n"
html = open(W + '/exp/template.html').read()
import re
html = html.replace('{{INCL}}', incl).replace('{{EXCL}}', excl).replace('{{EXNOTES}}', exn).replace('{{FONTS}}', fonts).replace('{{PLAN_SVG}}', psvg).replace('{{VIDEO_URL}}', VIDEO_URL)
html = re.sub(r'\{\{IMG:(\w+)\}\}', lambda m: I[m.group(1)], html)
html = html.replace('{{DATA}}', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
html = html.replace('{{BUNDLE}}', bundle.replace('</script', '<\\/script'))
os.makedirs(W + '/v2', exist_ok=True)
open(W + '/v2/OPLA_Interactive_Experience.html', 'w').write(html)
print('HTML', round(len(html) / 1e6, 2), 'MB')

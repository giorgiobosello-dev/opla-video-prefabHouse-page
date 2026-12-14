"""Builds OPLA brochure (12 pages, A4) as HTML and exports print / digital PDFs with Chromium."""
import os, sys, json, asyncio, base64, io
from PIL import Image, ImageOps, ImageFilter
sys.path.insert(0, '/home/claude/work')
from plan_svg2 import plan_svg2

MODE = sys.argv[1] if len(sys.argv) > 1 else 'digital'      # print | digital
VIDEO_URL = sys.argv[2] if len(sys.argv) > 2 else ''
W = '/home/claude/work'
OUT = f'{W}/brochure2_{MODE}'
os.makedirs(f'{OUT}/img', exist_ok=True)
DPI = 300 if MODE == 'print' else 150
Q = 90 if MODE == 'print' else 74
BLEED = 3 if MODE == 'print' else 0
R = f'{W}/renders/'
C = f'{W}/crops/'
T = f'{W}/tex/'

def img(name, src, w_mm, h_mm=None, crop=None, rot=0, fit=True, bg=(247, 244, 238), sharpen=False, upscale=True):
    """Prepare image: optional crop box (fractions l,t,r,b), resized to cover w_mm x h_mm at DPI."""
    if not os.path.exists(src):
        im = Image.new('RGB', (1200, 800), (200, 196, 188))
    else:
        im = Image.open(src)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        import numpy as _np
        arr = _np.asarray(im).copy(); al = arr[..., 3].astype(_np.float32)
        al = _np.clip((al - 26) * 255 / (255 - 26), 0, 255); arr[..., 3] = al.astype(_np.uint8)
        im = Image.fromarray(arr, 'RGBA'); b = Image.new('RGBA', im.size, (*bg, 255)); b.alpha_composite(im); im = b
    im = im.convert('RGB')
    if rot: im = im.rotate(rot, expand=True)
    if crop:
        l, t, r, bb = crop; Wp, Hp = im.size
        im = im.crop((int(l * Wp), int(t * Hp), int(r * Wp), int(bb * Hp)))
    tw = int(w_mm / 25.4 * DPI)
    if h_mm:
        th = int(h_mm / 25.4 * DPI)
        im = ImageOps.fit(im, (tw, th), Image.LANCZOS, centering=(0.5, 0.5)) if (upscale or im.width >= tw) else ImageOps.fit(im, (min(tw, im.width), int(min(tw, im.width) * th / tw)), Image.LANCZOS)
    else:
        if im.width > tw or upscale:
            im = im.resize((tw, int(im.height * tw / im.width)), Image.LANCZOS)
    if sharpen: im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    p = f'img/{name}.jpg'
    im.save(f'{OUT}/{p}', quality=Q, optimize=True, progressive=True, subsampling=0 if MODE == 'print' else 2)
    return p

def png(name, src, w_mm):
    im = Image.open(src).convert('RGBA') if os.path.exists(src) else Image.new('RGBA', (1600, 800), (200, 196, 188, 255))
    tw = int(w_mm / 25.4 * DPI)
    if im.width > tw: im = im.resize((tw, int(im.height * tw / im.width)), Image.LANCZOS)
    p = f'img/{name}.png'; im.save(f'{OUT}/{p}', optimize=True); return p

def qr_svg(data, dark='#1E2F5C'):
    import segno
    q = segno.make(data, error='h' if len(data) < 60 else 'q', micro=False)
    buf = io.BytesIO(); q.save(buf, kind='svg', scale=10, border=0, dark=dark, light=None, xmldecl=False, svgns=True, nl=False)
    svg = buf.getvalue().decode()
    import re as _re
    m = _re.search(r'width="([\d.]+)" height="([\d.]+)"', svg)
    w_, h_ = m.group(1), m.group(2)
    svg = svg.replace(m.group(0), f'viewBox="0 0 {w_} {h_}" preserveAspectRatio="xMidYMid meet" shape-rendering="crispEdges"', 1)
    return svg


# ===================================================================== v2 (revisione)
P = f'{W}/photo/'
FONT = f'file://{W}/site/assets/'
CSS = f"""
@font-face{{font-family:Manrope;src:url({FONT}manrope-latin-400-normal.woff2);font-weight:400}}
@font-face{{font-family:Manrope;src:url({FONT}manrope-latin-500-normal.woff2);font-weight:500}}
@font-face{{font-family:Manrope;src:url({FONT}manrope-latin-600-normal.woff2);font-weight:600}}
@font-face{{font-family:Manrope;src:url({FONT}manrope-latin-700-normal.woff2);font-weight:700}}
@font-face{{font-family:Manrope;src:url({FONT}manrope-latin-800-normal.woff2);font-weight:800}}
@font-face{{font-family:Plex;src:url({FONT}ibm-plex-mono-latin-400-normal.woff2);font-weight:400}}
:root{{--b:{BLEED}mm;--blue:#21428F;--navy:#1E2F5C;--green:#8CCB3A;--ink:#23262A;--muted:#5F646B;--paper:#F7F4EE;--sand:#ECE5D8;--line:#D9D0C0;--wood:#8A6B3F}}
@page{{size:{210+2*BLEED}mm {297+2*BLEED}mm;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:#888}}
body{{font-family:Manrope,sans-serif;color:var(--ink);-webkit-print-color-adjust:exact;print-color-adjust:exact;font-size:10pt;line-height:1.45}}
.page{{position:relative;width:calc(210mm + 2*var(--b));height:calc(297mm + 2*var(--b));overflow:hidden;background:var(--paper);break-after:page}}
img{{display:block}}
.kicker{{font-family:Plex,monospace;font-size:8pt;letter-spacing:.16em;text-transform:uppercase;color:#5E9A1E;display:flex;gap:3mm;align-items:center}}
.kicker:before{{content:"";width:8mm;height:.6mm;background:var(--green)}}
.hdr{{position:absolute;top:calc(var(--b) + 8mm);left:calc(var(--b) + 14mm);right:calc(var(--b) + 14mm);display:flex;justify-content:space-between;font-family:Plex,monospace;font-size:7pt;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);z-index:5}}
.ftr{{position:absolute;bottom:calc(var(--b) + 7mm);left:calc(var(--b) + 14mm);right:calc(var(--b) + 14mm);display:flex;justify-content:space-between;align-items:center;font-size:7.4pt;color:var(--muted);z-index:5}}
.ftr b{{color:var(--blue);font-weight:700}}
.ftr .pn{{font-family:Plex,monospace;color:var(--ink)}}
h1{{font-weight:800;font-size:44pt;line-height:1.0;letter-spacing:-.03em;color:var(--navy)}}
h2{{font-weight:800;font-size:27pt;line-height:1.04;letter-spacing:-.025em;color:var(--blue)}}
h2 .g,h1 .g{{color:var(--green)}}
h3{{font-weight:700;font-size:12pt;letter-spacing:-.005em;color:var(--ink);line-height:1.2}}
.lead{{font-size:11.5pt;color:#3A3E44;line-height:1.5}}
.txt{{font-size:9.6pt;color:#3E4248;line-height:1.5}}
.small{{font-size:8.6pt;color:var(--muted);line-height:1.45}}
.note{{font-size:7.6pt;color:var(--muted);line-height:1.45}}
.cap{{font-family:Plex,monospace;font-size:6.8pt;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}}
.tag{{position:absolute;font-family:Plex,monospace;font-size:6.4pt;letter-spacing:.1em;text-transform:uppercase;color:#fff;background:rgba(20,26,40,.5);padding:1mm 2mm;border-radius:1mm;z-index:3}}
.tag.l{{color:#4A4F55;background:rgba(255,255,255,.82)}}
.tag.g{{background:rgba(94,154,30,.9)}}
.pill{{display:inline-block;font-weight:700;font-size:9pt;color:#fff;background:var(--blue);padding:1.4mm 3.6mm;border-radius:10mm}}
.pill.g{{background:var(--green);color:#10230a}}
.pill.k{{background:#111;color:#fff}}
.pill.w{{background:#fff;color:var(--navy)}}
.ph{{position:absolute;overflow:hidden;background:#ddd}}
.ph img{{width:100%;height:100%;object-fit:cover}}
.r{{border-radius:2.4mm}}
.num{{font-family:Plex,monospace;color:#5E9A1E;font-size:8pt;letter-spacing:.08em}}
table.spec{{border-collapse:collapse;width:100%;font-size:9.4pt}}
table.spec td{{padding:1.7mm 0;border-bottom:.25mm solid var(--line);vertical-align:top}}
table.spec td:first-child{{color:var(--muted)}}
table.spec td:last-child{{font-weight:700;text-align:right}}
.ind{{display:grid;grid-template-columns:1fr 1fr;gap:5mm 6mm}}
.ind div{{border-top:.6mm solid var(--blue);padding-top:2.2mm}}
.ind strong{{display:block;font-size:19pt;font-weight:800;letter-spacing:-.02em;color:var(--blue);line-height:1.05}}
.ind span{{font-size:8.8pt;color:var(--muted)}}
ul.dots{{list-style:none;font-size:9.4pt}}
ul.dots li{{padding:1.3mm 0 1.3mm 4mm;position:relative;border-bottom:.2mm solid var(--line)}}
ul.dots li:before{{content:"";position:absolute;left:0;top:3mm;width:1.6mm;height:1.6mm;border-radius:50%;background:var(--green)}}
.dot{{position:absolute;width:3.8mm;height:3.8mm;margin:-1.9mm 0 0 -1.9mm;border-radius:50%;background:var(--green);box-shadow:0 0 0 1.3mm rgba(140,203,58,.3);z-index:4}}
.ico{{width:9mm;height:9mm;border-radius:2.4mm;background:#EEF4E4;display:grid;place-items:center;flex:0 0 9mm}}
.ico svg{{width:5.4mm;height:5.4mm;stroke:var(--blue);fill:none;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}}
.ico.x{{background:rgba(255,255,255,.12)}} .ico.x svg{{stroke:#fff}}
.item{{display:flex;gap:2.6mm;align-items:center;font-size:9.4pt;font-weight:600;line-height:1.2}}
.item small{{display:block;font-weight:500;color:var(--muted);font-size:7.8pt}}
"""
def header(sec, title):
    return f'<div class="hdr"><span>{sec} — {title}</span><span>Oplà · La casa che si apre</span></div>'
def footer(n):
    return f'<div class="ftr"><span>Oplà – La casa che si apre · Distribuito da <b>Bosello Centro Expò Casa</b></span><span class="pn">{n:02d}</span></div>'
def bx(x, y, w, h): return f'left:calc(var(--b) + {x}mm);top:calc(var(--b) + {y}mm);width:{w}mm;height:{h}mm'
def bxl(x, y, w, h):
    L = f'calc(var(--b) + {x}mm)' if x > 0 else '0'; T_ = f'calc(var(--b) + {y}mm)' if y > 0 else '0'
    ww = w + (BLEED if x <= 0 else 0) + (BLEED if x + w >= 210 else 0); hh = h + (BLEED if y <= 0 else 0) + (BLEED if y + h >= 297 else 0)
    return f'left:{L};top:{T_};width:{ww}mm;height:{hh}mm'
def title(x, y, w, kick, h2, extra=''):
    return f'<div style="position:absolute;{bx(x, y, w, 50)}"><div class="kicker">{kick}</div><h2 style="margin-top:3mm">{h2}</h2>{extra}</div>'

ICONS = {
 'water': '<path d="M12 3s-6 7-6 11a6 6 0 0 0 12 0c0-4-6-11-6-11z"/>',
 'sewer': '<path d="M4 6h10v5H9v9H4z"/><path d="M14 8h6M17 11v9"/>',
 'bolt': '<path d="M13 2 5 14h6l-1 8 8-12h-6z"/>',
 'door': '<rect x="6" y="3" width="12" height="18" rx="1"/><circle cx="15" cy="12" r=".8"/>',
 'mesh': '<rect x="4" y="4" width="16" height="16" rx="1"/><path d="M4 9h16M4 14h16M9 4v16M14 4v16"/>',
 'ceiling': '<path d="M5 9h14"/><path d="M7 9a5 5 0 0 0 10 0"/><path d="M12 3v6M9 18l-1 2M12 18v3M15 18l1 2"/>',
 'bulb': '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.8.6 1.2 1.4 1.2 2.1h4.6c0-.7.4-1.5 1.2-2.1A6 6 0 0 0 12 3z"/>',
 'socket': '<rect x="4" y="4" width="16" height="16" rx="3"/><circle cx="12" cy="12" r="4"/><path d="M10.5 12h.01M13.5 12h.01"/>',
 'panel': '<rect x="4" y="3" width="16" height="18" rx="1.5"/><path d="M7 8h10M8 12v4M11 12v4M14 12v4M17 12v4"/>',
 'bath': '<path d="M4 12h16v3a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4z"/><path d="M6 12V6a2 2 0 0 1 4 0"/><path d="M7 19l-1 2M17 19l1 2"/>',
 'kitchen': '<rect x="3" y="9" width="18" height="11" rx="1"/><path d="M3 13h18M12 13v7"/><path d="M15 9V5h3"/>',
 'noapp': '<rect x="6" y="3" width="12" height="18" rx="1.5"/><path d="M6 9h12"/><path d="M3 3l18 18"/>',
 'truck': '<path d="M3 6h11v9H3z"/><path d="M14 9h4l3 3v3h-7"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>',
 'tool': '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/>',
 'plug': '<path d="M9 2v6M15 2v6"/><path d="M6 8h12v3a6 6 0 0 1-12 0z"/><path d="M12 17v5"/>',
 'doc': '<path d="M6 2h9l4 4v16H6z"/><path d="M14 2v5h5M9 12h7M9 16h7"/>',
 'slab': '<path d="M2 15l10-5 10 5-10 5z"/><path d="M2 15v3l10 5 10-5v-3"/>',
 'cert': '<circle cx="12" cy="9" r="5"/><path d="M9 13l-2 8 5-3 5 3-2-8"/>',
}
def icon(k, cls=''): return f'<span class="ico {cls}"><svg viewBox="0 0 24 24">{ICONS[k]}</svg></span>'

pages = []
logo_c = png('logo_opla', f'{W}/brand/opla_color.png', 60)
logo_w = png('logo_opla_w', f'{W}/brand/opla_white_payoff.png', 60)
bos_w = png('logo_bosello_w', f'{W}/brand/bosello_white.png', 70)

# ------------------------------------------------------------- P1 COVER (foto reale Versione Luxury, ritoccata)
cov = img('cover', P + 'cover_luxury.jpg', 210 + 2 * BLEED, 297 + 2 * BLEED, upscale=False)
logo_big = png('logo_opla_big', f'{W}/brand/opla_color_hi.png', 120)
pages.append(f'''<section class="page">
<img src="{cov}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">
<img src="{logo_big}" style="position:absolute;left:calc(var(--b) + 14mm);top:calc(var(--b) + 16mm);width:118mm">
<div style="position:absolute;{bx(16, 74, 178, 40)}">
 <h1 style="font-size:34pt;line-height:1.02">La casa che si apre.</h1>
 <p style="margin-top:3.5mm;font-size:13.5pt;font-weight:500;color:#33405E;line-height:1.35">Case modulari prefabbricate, espandibili e personalizzabili.</p>
</div>
<div style="position:absolute;left:calc(var(--b) + 16mm);right:calc(var(--b) + 16mm);bottom:calc(var(--b) + 14mm)">
 <div style="display:inline-block;background:rgba(255,255,255,.78);border-radius:2mm;padding:3mm 5mm;font-size:13pt;color:var(--navy);font-weight:500">Distribuito da: <b style="font-weight:800">Bosello Centro Expò Casa</b></div>
</div>
</section>''')

# ------------------------------------------------------------- P2 OPLÀ 37 m²
hero2 = img('p2_hero', R + 'hero_wide.png', 210 + 2 * BLEED, 100 + BLEED, crop=(0.02, 0.14, 1.0, 0.97))
closed2 = img('p2_closed', R + 'closed_wide.png', 70, 46, crop=(0.1, 0.22, 0.9, 0.88))
lux_t = img('p2_lux', P + 'luxury_land.jpg', 40, 26, crop=(0.04, 0.12, 0.96, 0.95))
std_t = img('p2_std', P + 'standard_land.jpg', 40, 26, crop=(0.04, 0.16, 0.96, 0.97))
el_open = png('elev_open', R + 'elev_open.png', 84)
pages.append(f'''<section class="page">
<div class="ph" style="{bxl(0, 0, 210, 100)}"><img src="{hero2}"></div>
<span class="pill" style="position:absolute;left:calc(var(--b) + 14mm);top:calc(var(--b) + 88mm)">Aperta</span>
<span class="tag" style="right:calc(var(--b) + 10mm);top:calc(var(--b) + 92mm)">Render illustrativo · Versione Luxury</span>
{title(14, 107, 110, 'Oplà 37 m² · Il modello protagonista', '37 m². Un nuovo modo<br>di immaginare lo spazio.')}
<div class="ph r" style="{bx(126, 108, 70, 46)}"><img src="{closed2}"></div>
<span class="pill g" style="position:absolute;left:calc(var(--b) + 129mm);top:calc(var(--b) + 147mm);font-size:8pt">Chiusa per il trasporto</span>
<div class="ind" style="position:absolute;{bx(14, 140, 106, 40)}">
 <div><strong>37 m²</strong><span>Superficie calpestabile</span></div>
 <div><strong>2 camere</strong><span>Zona notte separata</span></div>
 <div><strong>1 bagno</strong><span>Completo e già arredato</span></div>
 <div><strong>Cucina living</strong><span>Un unico ambiente, luminoso</span></div>
</div>
<div style="position:absolute;{bx(126, 158, 70, 26)};display:flex;gap:2.4mm;align-items:center">
 <div style="width:34mm"><img src="{lux_t}" style="width:34mm;height:21mm;object-fit:cover;border-radius:1.6mm"><p style="font-size:7.4pt;font-weight:800;margin-top:1mm;letter-spacing:.06em">VERSIONE LUXURY</p></div>
 <div style="width:34mm"><img src="{std_t}" style="width:34mm;height:21mm;object-fit:cover;border-radius:1.6mm"><p style="font-size:7.4pt;font-weight:800;margin-top:1mm;letter-spacing:.06em">VERSIONE STANDARD</p></div>
</div>
<div style="position:absolute;{bx(14, 192, 182, 92)};background:#fff;border-radius:2.6mm"></div>
<div style="position:absolute;{bx(20, 198, 84, 80)}">
 <div class="cap">Fronte · Versione Luxury aperta</div>
 <img src="{el_open}" style="width:84mm;height:42mm;object-fit:cover;margin-top:2mm">
 <svg width="84mm" height="7mm" viewBox="0 0 84 7"><g stroke="#8A6B3F" stroke-width=".25"><line x1="{42-6.42*5.25}" y1="2" x2="{42+6.42*5.25}" y2="2"/><line x1="{42-6.42*5.25}" y1=".6" x2="{42-6.42*5.25}" y2="3.4"/><line x1="{42+6.42*5.25}" y1=".6" x2="{42+6.42*5.25}" y2="3.4"/></g><text x="42" y="6.4" text-anchor="middle" font-size="2.9" font-family="Manrope" font-weight="700" fill="#8A6B3F">Larghezza aperta 6,42 m</text></svg>
 <p class="small" style="margin-top:1.5mm">Il modulo centrale, più alto, ospita l'ingresso; le due ali laterali hanno la copertura inclinata verso l'esterno, con falde parallele.</p>
</div>
<div style="position:absolute;{bx(110, 198, 80, 82)}">
 <div class="cap" style="margin-bottom:1.5mm">Scheda tecnica</div>
 <table class="spec">
  <tr><td>Superficie calpestabile</td><td>37 m²</td></tr>
  <tr><td>Ingombro aperta</td><td>5,90 × 6,42 m</td></tr>
  <tr><td>Ingombro chiusa</td><td>5,90 × 2,25 m</td></tr>
  <tr><td>Altezze</td><td>secondo versione*</td></tr>
  <tr><td>Peso indicativo</td><td>3.000 kg</td></tr>
  <tr><td>Consegna prevista</td><td>4–5 mesi dall'ordine</td></tr>
 </table>
 <p class="note" style="margin-top:2mm">*Disponibile anche con altezza interna di 2,40 m. Altezze definite in preventivo.</p>
</div>
{footer(2)}
</section>''')

# ------------------------------------------------------------- P3 LE DUE CONFIGURAZIONI
luxL = img('p3_lux', P + 'luxury_land.jpg', 182, 74, crop=(0.0, 0.1, 1.0, 0.96))
stdL = img('p3_std', P + 'standard_land.jpg', 182, 74, crop=(0.0, 0.14, 1.0, 1.0))
def cfgcard(y, im, name, kick, desc, feats, dark):
    bg = '#15171B' if dark else '#FFFFFF'; fg = '#fff' if dark else 'var(--ink)'; mu = 'rgba(255,255,255,.75)' if dark else 'var(--muted)'
    lis = ''.join(f'<li style="border-color:{"rgba(255,255,255,.16)" if dark else "var(--line)"};color:{fg}">{f}</li>' for f in feats)
    return f'''<div style="position:absolute;{bx(14, y, 182, 108)};background:{bg};border-radius:3mm;overflow:hidden">
 <img src="{im}" style="position:absolute;left:0;top:0;width:182mm;height:74mm;object-fit:cover">
 <div style="position:absolute;left:7mm;top:79mm;width:50mm;color:{fg}">
  <div class="cap" style="color:{'#9BD653' if dark else '#5E9A1E'}">{kick}</div>
  <p style="font-weight:800;font-size:16pt;letter-spacing:.05em;margin-top:1.5mm;line-height:1.05">{name}</p></div>
 <p style="position:absolute;left:62mm;top:80mm;width:58mm;font-size:9.4pt;line-height:1.5;color:{mu}">{desc}</p>
 <ul class="dots" style="position:absolute;left:126mm;top:78mm;width:50mm;font-size:8.8pt">{lis}</ul>
</div>'''
pages.append(f'''<section class="page">
{header('03', 'Le configurazioni')}
{title(14, 20, 182, 'Due versioni, un’unica idea di casa', 'Luxury o Standard.<br><span class="g">Scegli il tuo stile.</span>')}
{cfgcard(56, luxL, 'VERSIONE<br>LUXURY', 'Configurazione premium', 'Struttura nera e grandi vetrate con profili neri: un’immagine contemporanea, luminosa e di forte impatto.', ['Struttura e infissi neri', 'Ampie facciate vetrate', 'Rivestimento effetto legno'], True)}
{cfgcard(168, stdL, 'VERSIONE<br>STANDARD', 'Configurazione classica', 'Struttura bianca, pannelli di rivestimento in tinta legno scuro e finestre con profili neri: essenziale e funzionale.', ['Struttura bianca', 'Finestre scorrevoli e vasistas', 'Portafinestra centrale vetrata'], False)}
<p class="note" style="position:absolute;{bx(14, 279, 182, 6)}">Entrambe le versioni condividono superficie, distribuzione interna e sistema di apertura. Immagini di prodotto fornite dal produttore, ritoccate.</p>
{footer(3)}
</section>''')

# ------------------------------------------------------------- P4 APERTURA
steps = [('closed', '01', 'Posizionamento', 'Il modulo chiuso viene posizionato sulla platea predisposta.'),
         ('roof', '02', 'Apertura del tetto', 'Le falde laterali della copertura vengono sollevate.'),
         ('floor', '03', 'Apertura dei pavimenti', 'Le piattaforme laterali vengono abbassate.'),
         ('walls', '04', 'Apertura delle pareti', 'Le pareti perimetrali vengono dispiegate e fissate.'),
         ('open', '05', 'Struttura aperta', 'La casa assume la configurazione finale: le falde restano inclinate verso l’esterno, parallele tra loro.')]
pos = [(14, 58, 88, 64), (108, 58, 88, 64), (14, 132, 88, 64), (108, 132, 88, 64), (14, 206, 182, 72)]
cells = ''
for (st, n, t, d), (x, y, w, h) in zip(steps, pos):
    big = n == '05'
    if big:
        src = img(f'step_{st}', R + f'step_{st}.png', 126, 70, crop=(0.03, 0.1, 0.97, 0.95))
        cells += f'''<div style="position:absolute;{bx(x, y, w, h)}"><img src="{src}" style="position:absolute;right:0;top:0;width:126mm;height:70mm;object-fit:cover">
        <div style="position:absolute;left:0;top:12mm;width:54mm"><div style="font-size:24pt;font-weight:800;color:var(--green);letter-spacing:-.02em">05</div><h3 style="margin-top:1mm;font-size:13pt">{t}</h3><p class="txt" style="margin-top:2mm">{d}</p></div></div>'''
    else:
        src = img(f'step_{st}', R + f'step_{st}.png', w, h - 17, crop=(0.05, 0.08, 0.95, 0.95))
        cells += f'''<div style="position:absolute;{bx(x, y, w, h)}"><img src="{src}" style="width:{w}mm;height:{h-17}mm;object-fit:cover">
        <div style="display:flex;gap:3mm;margin-top:1.5mm;align-items:baseline"><span style="font-weight:800;font-size:15pt;color:var(--green)">{n}</span><div><h3 style="font-size:10.5pt">{t}</h3><p class="small" style="font-size:8.4pt">{d}</p></div></div></div>'''
arrows = ''.join(f'<svg style="position:absolute;left:calc(var(--b) + {x}mm);top:calc(var(--b) + {y}mm)" width="8mm" height="4mm" viewBox="0 0 8 4"><path d="M0 2H7M5.2 .6 7 2 5.2 3.4" fill="none" stroke="#8CCB3A" stroke-width=".45"/></svg>' for (x, y) in [(101, 86), (101, 160)])
pages.append(f'''<section class="page">
{header('04', 'Il sistema di apertura')}
{title(14, 20, 120, 'Come si apre Oplà', 'Compatta nel trasporto.<br><span class="g">Espandibile all’arrivo.</span>')}
<p class="txt" style="position:absolute;{bx(128, 28, 68, 28)}">Dopo lo scarico dal container di trasporto, il modulo si apre in cinque passaggi: le ali laterali ruotano sulle cerniere, il modulo centrale resta fisso.</p>
{cells}{arrows}
<p class="note" style="position:absolute;{bx(14, 280, 182, 6)}">Sequenza illustrativa (render, Versione Luxury). Non sostituisce le istruzioni tecniche di installazione del produttore.</p>
{footer(4)}
</section>''')

# ------------------------------------------------------------- P5 QUALITÀ COSTRUTTIVA
proj = json.load(open(f'{W}/proj.json'))
IW, IH = 150, 100; IX, IY = 30, 74
info = img('infographic', R + 'infographic.png', IW, IH)
CO = {'01': ('Struttura portante', 'Ferro zincato verniciato a polveri.'),
      '02': ('Pareti coibentate', 'Doppia parete con EPS da 70 mm.'),
      '03': ('Copertura', 'Doppia impermeabilizzazione.'),
      '10': ('Tetto coibentato', 'Pannello coibentato EPS da 55 mm.'),
      '04': ('Infissi', 'Alluminio a taglio termico.'),
      '05': ('Vetri', 'Vetrocamera Stop Sol.'),
      '06': ('Zanzariere', 'Su infissi previsti.'),
      '07': ('Pavimentazione', 'SPC effetto legno.'),
      '08': ('Impianti', 'Predisposizioni elettrica, idraulica e fognaria.'),
      '09': ('Climatizzazione', 'Predisposizione per climatizzatori.')}
left = sorted([k for k in CO if proj[k][0] < 0.5], key=lambda k: proj[k][1])
right = sorted([k for k in CO if proj[k][0] >= 0.5], key=lambda k: proj[k][1])
CW, CH = 38, 20.5
lines = []; boxes = ''
for side, keys in (('L', left), ('R', right)):
    n = len(keys); y0 = IY + IH / 2 - n * CH / 2 + 2
    for i, k in enumerate(keys):
        x = 12 if side == 'L' else 198 - CW; y = y0 + i * CH
        ax, ay = IX + proj[k][0] * IW, IY + proj[k][1] * IH
        ex = x + CW + 1 if side == 'L' else x - 1; ey = y + 3.4; mid = ex + (5 if side == 'L' else -5)
        lines.append(f'<path d="M{ex} {ey} H{mid} L{ax} {ay}" fill="none" stroke="#21428F" stroke-width=".22" opacity=".6"/>')
        al = 'left' if side == 'L' else 'right'
        hl = 'color:#21428F' if k == '10' else ''
        boxes += f'<div style="position:absolute;{bx(x, y, CW, CH - 1.5)};text-align:{al}"><span class="num">{k}</span><h3 style="font-size:9.6pt;margin-top:.3mm;{hl}">{CO[k][0]}</h3><p class="small" style="font-size:8pt;line-height:1.3">{CO[k][1]}</p></div>'
dots = ''.join(f'<div class="dot" style="left:calc(var(--b) + {IX + proj[k][0]*IW}mm);top:calc(var(--b) + {IY + proj[k][1]*IH}mm)"></div>' for k in CO)
def layer(x, lab, sub, core, coreh, col):
    return (f'<rect x="{x}" y="4" width="2" height="30" fill="#7d8490"/><rect x="{x+2}" y="4" width="{coreh}" height="30" fill="{col}"/><rect x="{x+2+coreh}" y="4" width="2" height="30" fill="#7d8490"/>'
            + ''.join(f'<circle cx="{x+3.6+(i%3)*((coreh-2)/2.6)}" cy="{6.5+(i//3)*3.1}" r=".75" fill="#E0D2AC"/>' for i in range(27))
            + f'<text x="{x}" y="40" font-weight="700" fill="#23262A" font-size="3">{lab}</text><text x="{x}" y="44.5" font-size="2.7">{sub}</text>')
details = f'''<div style="position:absolute;{bx(14, 196, 182, 84)};background:#fff;border-radius:2.6mm;padding:5mm 6mm">
 <div class="cap">Dettagli costruttivi · schemi</div>
 <svg width="170mm" height="52mm" viewBox="0 0 170 52" style="margin-top:3mm" font-family="Manrope" fill="#5F646B">
  {layer(2, 'Parete coibentata', 'lamiera · EPS 70 mm · lamiera', '', 14, '#F1E6C8')}
  {layer(46, 'Tetto coibentato', 'pannello EPS 55 mm', '', 11, '#EAD9AE')}
  <rect x="88" y="4" width="22" height="30" rx="1" fill="none" stroke="#23262A" stroke-width="1.6"/><line x1="99" y1="4" x2="99" y2="34" stroke="#8CCB3A" stroke-width=".9" stroke-dasharray="1.6 1.2"/>
  <rect x="92" y="8" width="1.8" height="22" fill="#BFD7E6"/><rect x="95.4" y="8" width="1.8" height="22" fill="#BFD7E6"/>
  <text x="88" y="40" font-weight="700" fill="#23262A" font-size="3">Infisso</text><text x="88" y="44.5" font-size="2.7">taglio termico · vetrocamera</text>
  <rect x="130" y="4" width="28" height="6" fill="#23262A"/><rect x="130" y="12" width="6" height="22" fill="#23262A"/><rect x="136" y="12" width="22" height="2.4" fill="#23262A"/>
  <text x="130" y="40" font-weight="700" fill="#23262A" font-size="3">Telaio</text><text x="130" y="44.5" font-size="2.7">ferro zincato verniciato a polveri</text>
 </svg></div>'''
pages.append(f'''<section class="page">
{header('05', 'Qualità costruttiva')}
{title(14, 20, 182, 'La qualità è nei dettagli', 'Progettata per durare,<br><span class="g">pensata per vivere bene.</span>')}
<img src="{info}" style="position:absolute;{bx(IX, IY, IW, IH)};object-fit:cover">
<span class="tag l" style="left:calc(var(--b) + 84mm);top:calc(var(--b) + 168mm)">Render illustrativo</span>
<svg style="position:absolute;left:var(--b);top:var(--b)" width="210mm" height="297mm" viewBox="0 0 210 297">{''.join(lines)}</svg>
{dots}{boxes}{details}
{footer(5)}
</section>''')

# ------------------------------------------------------------- P6 PLANIMETRIA
topv = img('top_furnished', R + 'top_furnished.png', 66, 66, rot=90, bg=(247, 244, 238))
alts = [img('alt1', f'{W}/plan2.png', 56, 56, bg=(255, 255, 255)), img('alt2', f'{W}/plan4.png', 56, 56, bg=(255, 255, 255)), img('alt3', f'{W}/plan6.png', 56, 56, bg=(255, 255, 255))]
pages.append(f'''<section class="page">
{header('06', 'Planimetria')}
{title(14, 20, 182, 'Una distribuzione intelligente degli ambienti', 'Ogni metro quadrato,<br><span class="g">utilizzato al meglio.</span>')}
<div style="position:absolute;{bx(6, 60, 124, 132)}">{plan_svg2(124)}</div>
<div style="position:absolute;{bx(132, 66, 64, 64)}"><img src="{topv}" style="width:64mm;height:64mm;object-fit:contain"></div>
<p class="cap" style="position:absolute;{bx(132, 132, 64, 5)}">Vista dall’alto · esempio di arredo</p>
<div style="position:absolute;{bx(132, 140, 64, 52)}"><ul class="dots">
 <li>2 camere da letto</li><li>Bagno con zona doccia</li><li>Cucina living</li><li>Ingresso nel modulo centrale</li></ul></div>
<div style="position:absolute;{bx(14, 198, 182, 6)}" class="cap">Pianta tecnica · quote in millimetri · scala indicativa</div>
<div style="position:absolute;{bx(14, 207, 182, 78)};border-top:.35mm solid var(--line);padding-top:3.5mm">
 <h3>Layout alternativi sulla stessa superficie</h3>
 <div style="display:flex;gap:7mm;margin-top:3mm">
  {''.join(f'<div style="width:56mm"><img src="{a}" style="width:56mm;height:56mm;object-fit:contain;background:#fff;border-radius:2mm;padding:1.5mm"><p style="font-size:9pt;font-weight:800;margin-top:1.4mm;color:var(--blue)">Layout {chr(66+i)}</p></div>' for i, a in enumerate(alts))}
 </div>
</div>
{footer(6)}
</section>''')

# ------------------------------------------------------------- P7 INTERNI (solo foto reali)
h7 = img('r7_hero', P + 'real_kitchen2_g.jpg', 210 + 2 * BLEED, 112 + BLEED, crop=(0, 0.02, 1, 0.84))
q1 = img('r7_liv', P + 'real_living1_g.jpg', 116, 70, crop=(0, 0.04, 1, 0.86))
q2 = img('r7_bath', P + 'real_bath2_g.jpg', 62, 70, crop=(0, 0.2, 1, 0.86))
q3 = img('r7_entry', P + 'real_entry_g.jpg', 89, 46, crop=(0, 0, 1, 0.84))
q4 = img('r7_room', P + 'real_room1_g.jpg', 89, 46, crop=(0, 0.22, 1, 0.82))
def ftag(x, y, t): return f'<span class="tag g" style="left:calc(var(--b) + {x}mm);top:calc(var(--b) + {y}mm)">{t}</span>'
pages.append(f'''<section class="page">
<div class="ph" style="{bxl(0, 0, 210, 112)}"><img src="{h7}"></div>
{ftag(14, 103, 'Foto reale · cucina living')}
{title(14, 119, 112, 'Gli interni, così come vengono consegnati', 'Uno spazio che prende<br><span class="g">il tuo stile.</span>')}
<p class="txt" style="position:absolute;{bx(130, 126, 66, 30)}">Foto reali della casa in stabilimento, prima dell’arredo: finiture di pareti e pavimenti, infissi, porte, mobile cucina e bagno completo.</p>
<div class="ph r" style="{bx(14, 156, 116, 70)}"><img src="{q1}"></div>{ftag(17, 219, 'Foto reale · cucina living e porte')}
<div class="ph r" style="{bx(134, 156, 62, 70)}"><img src="{q2}"></div>{ftag(137, 219, 'Foto reale · bagno')}
<div class="ph r" style="{bx(14, 230, 89, 46)}"><img src="{q3}" style="object-position:center 40%"></div>{ftag(17, 269, 'Foto reale · ingresso vetrato')}
<div class="ph r" style="{bx(107, 230, 89, 46)}"><img src="{q4}"></div>{ftag(110, 269, 'Foto reale · camera')}
<p class="note" style="position:absolute;{bx(14, 278.5, 182, 5)}">Foto scattate in stabilimento prima della spedizione. Il bagno è fornito arredato; mobili e complementi d’arredo non sono inclusi.</p>
{footer(7)}
</section>''')

# ------------------------------------------------------------- P8 MATERIALI
def vimg(name, src, x, y, w, h, t, sub='', sw=None):
    p = img('v_' + name, src, w, h, crop=(0.13, 0.22, 0.87, 0.86))
    swh = ''
    if sw:
        ps = img('sw_' + name, sw, 8, 8)
        swh = f'<img src="{ps}" style="width:6.5mm;height:6.5mm;border-radius:50%;object-fit:cover;box-shadow:inset 0 0 0 .25mm rgba(0,0,0,.15)">'
    return f'<div style="position:absolute;{bx(x, y, w, h + 13)}"><img src="{p}" style="width:{w}mm;height:{h}mm;object-fit:cover;border-radius:2mm"><div style="display:flex;gap:2mm;align-items:center;margin-top:2mm">{swh}<p style="font-size:10pt;font-weight:800;line-height:1.15">{t}<br><span style="font-weight:500;color:var(--muted);font-size:8pt">{sub}</span></p></div></div>'
def sect(y, x, l, t, sub=''):
    return f'<div style="position:absolute;{bx(x, y, 120, 7)};display:flex;gap:3mm;align-items:baseline"><span class="num" style="font-size:9pt">{l}</span><h3>{t}</h3><span class="cap">{sub}</span></div>'
fr = ''.join(vimg('fr_' + n, R + f'v2_frame_{n}.png', 14 + i * 61.5, 62, 59, 40, t) for i, (n, t) in enumerate([('bianco', 'Bianco'), ('nero', 'Nero'), ('antracite', 'Antracite')]))
cl = [('clad_white', 'Bianco', T + 'lam_grigio_chiaro_7042.png'), ('clad_hero', 'Finitura legno scuro', T + 'wpc_palissandro.png'),
      ('clad_rovere', 'Finitura legno chiaro', T + 'wpc_rovere.png'), ('clad_anthracite', 'Antracite', T + 'clad_anthracite.png')]
clh = ''.join(vimg('cl_' + n, R + f'v2_{n}.png', 14 + i * 46, 132, 43, 34, t, '', sw) for i, (n, t, sw) in enumerate(cl))
spc = [('light', 'Light Oak', 'legno chiaro'), ('natural', 'Natural Oak', 'legno medio'), ('dark', 'Dark Wood', 'legno scuro')]
spch = ''.join(f'<div style="position:absolute;{bx(14 + i * 38, 202, 34, 52)}"><img src="{img("spc_" + n, T + f"spc_{n}.png", 34, 36, crop=(0.05, 0.05, 0.45, 0.45))}" style="width:34mm;height:36mm;object-fit:cover;border-radius:2mm"><p style="font-size:10pt;font-weight:800;margin-top:2mm">{t}<br><span style="font-weight:500;color:var(--muted);font-size:8pt">{s}</span></p></div>' for i, (n, t, s) in enumerate(spc))
pages.append(f'''<section class="page">
{header('08', 'Materiali, colori e finiture')}
{title(14, 20, 120, 'Materiali, colori e finiture', 'Personalizza<br><span class="g">la tua Oplà.</span>')}
{sect(54, 14, 'A', 'Colori della struttura')}{fr}
{sect(124, 14, 'B', 'Rivestimenti murali')}{clh}
{sect(194, 14, 'C', 'Pavimenti SPC', 'effetto parquet')}{spch}
<div style="position:absolute;{bx(132, 202, 64, 50)};background:var(--blue);color:#fff;border-radius:2.6mm;padding:6mm">
 <p style="font-size:14pt;font-weight:800;line-height:1.15">Altre finiture<br>su richiesta</p>
 <p style="font-size:8.6pt;opacity:.85;margin-top:2.5mm;line-height:1.45">Rivestimenti, colori, bagni e cucine: tutte le campionature sono disponibili in showroom.</p>
</div>
<p class="note" style="position:absolute;{bx(14, 266, 182, 14)}">Le tinte stampate possono differire da quelle reali. Il pavimento SPC è un rivestimento in materiale composito effetto legno. Le immagini delle varianti sono render illustrativi su base Versione Standard.</p>
{footer(8)}
</section>''')

# ------------------------------------------------------------- P9 GAMMA
b55 = img('big55', R + 'big_55.png', 120, 70, crop=(0.04, 0.12, 0.96, 0.95))
b70 = img('big70', R + 'big_70.png', 120, 70, crop=(0.04, 0.12, 0.96, 0.95))
two = [img(f'two{i}', C + f, 58, 46) for i, f in enumerate(['p04_3.jpg', 'p04_1.jpg', 'p04_0.jpg'])]
sizes = [('37 m²', 'Il modello protagonista.'), ('50–55 m²', 'Più spazio, stessa semplicità.'), ('70 m²', 'Configurazioni ampie e su misura.'), ('Due livelli', 'Soluzioni da valutare su richiesta.')]
pages.append(f'''<section class="page">
{header('09', 'La gamma')}
{title(14, 20, 182, 'Più spazio, più possibilità', 'Oplà cresce<br><span class="g">con le tue esigenze.</span>')}
<div style="position:absolute;{bx(14, 62, 182, 30)};display:grid;grid-template-columns:repeat(4,1fr);gap:5mm">
 {''.join(f'<div style="border-top:.7mm solid {"var(--green)" if i==3 else "var(--blue)"};padding-top:2.4mm"><strong style="font-size:21pt;color:var(--blue);font-weight:800;letter-spacing:-.02em">{a}</strong><p class="small" style="margin-top:1mm">{b}</p></div>' for i, (a, b) in enumerate(sizes))}
</div>
<div class="ph r" style="{bx(14, 100, 120, 70)};background:#fff"><img src="{b55}"></div><span class="tag l" style="left:calc(var(--b) + 17mm);top:calc(var(--b) + 103mm)">50–55 m² · render illustrativo</span>
<div class="ph r" style="{bx(14, 175, 120, 70)};background:#fff"><img src="{b70}"></div><span class="tag l" style="left:calc(var(--b) + 17mm);top:calc(var(--b) + 178mm)">70 m² · render illustrativo</span>
{''.join(f'<div class="ph r" style="{bx(138, 100 + i*49, 58, 46)};background:#fff"><img src="{t}" style="object-fit:contain"></div>' for i, t in enumerate(two))}
<span class="tag l" style="left:calc(var(--b) + 140mm);top:calc(var(--b) + 239mm)">Due livelli · foto catalogo</span>
<div style="position:absolute;{bx(14, 252, 182, 30)};background:var(--blue);color:#fff;border-radius:2.6mm;padding:5mm 6mm;display:flex;gap:6mm;align-items:center">
 <p style="font-size:12pt;font-weight:800;line-height:1.3;flex:1">Oplà è disponibile anche in dimensioni maggiori, con distribuzioni interne e configurazioni su misura.</p>
 <p style="font-size:7.8pt;opacity:.85;width:64mm;line-height:1.45">Le soluzioni su più livelli sono subordinate alla fattibilità tecnica e alle autorizzazioni applicabili.</p>
</div>
{footer(9)}
</section>''')

# ------------------------------------------------------------- P10 INCLUSO / ESCLUSO
bathR = img('p10_bath', P + 'real_bath1_g.jpg', 58, 56, crop=(0, 0.12, 1, 0.78))
kitR = img('p10_kit', P + 'real_kitchen1_g.jpg', 58, 56, crop=(0.0, 0.18, 0.7, 0.95))
roomR = img('p10_room', P + 'real_doors_g.jpg', 58, 56, crop=(0.25, 0.0, 1.0, 0.8))
inc = [('water', 'Predisposizione impianto idraulico', ''), ('sewer', 'Predisposizione impianto fognario', ''), ('bolt', 'Predisposizione impianto elettrico', ''),
       ('panel', 'Quadro elettrico', ''), ('socket', 'Prese', ''), ('bulb', 'Luci', ''),
       ('ceiling', 'Plafoniere', ''), ('door', 'Porte e maniglie', ''), ('mesh', 'Zanzariere', ''),
       ('bath', 'Bagno completo già arredato', ''), ('kitchen', 'Mobile cucina con top', ''), ('noapp', 'Elettrodomestici esclusi', 'non compresi nella fornitura')]
inch = ''.join(f'<div class="item">{icon(k)}<span>{t}{f"<small>{s}</small>" if s else ""}</span></div>' for k, t, s in inc)
exc = [('truck', 'Trasporto'), ('tool', 'Montaggio'), ('plug', 'Allacci'), ('doc', 'Pratiche burocratiche')]
exch = ''.join(f'<div class="item" style="color:#fff">{icon(k, "x")}<span>{t}</span></div>' for k, t in exc)
pages.append(f'''<section class="page">
{header('10', 'Cosa è incluso')}
{title(14, 20, 182, 'Configurazione di serie', 'Cosa è incluso,<br><span class="g">cosa è escluso.</span>')}
<div class="ph r" style="{bx(14, 60, 58, 56)}"><img src="{bathR}"></div><span class="tag g" style="left:calc(var(--b) + 16mm);top:calc(var(--b) + 110mm)">Foto reale · bagno</span>
<div class="ph r" style="{bx(76, 60, 58, 56)}"><img src="{kitR}"></div><span class="tag g" style="left:calc(var(--b) + 78mm);top:calc(var(--b) + 110mm)">Foto reale · mobile cucina</span>
<div class="ph r" style="{bx(138, 60, 58, 56)}"><img src="{roomR}"></div><span class="tag g" style="left:calc(var(--b) + 140mm);top:calc(var(--b) + 110mm)">Foto reale · porte</span>
<div style="position:absolute;{bx(14, 122, 182, 84)};background:#fff;border-radius:2.6mm;padding:5mm 6mm">
 <div style="display:flex;justify-content:space-between;align-items:baseline"><p style="font-size:12.5pt;font-weight:800;color:var(--blue)"><span class="num" style="font-size:9pt;margin-right:2mm">A</span>Già incluso</p><span class="cap">di serie in ogni Oplà 37 m²</span></div>
 <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:3.6mm 5mm;margin-top:4mm">{inch}</div>
</div>
<div style="position:absolute;{bx(14, 214, 182, 66)};background:var(--navy);color:#fff;border-radius:2.6mm;padding:5mm 6mm">
 <div style="display:flex;justify-content:space-between;align-items:baseline"><p style="font-size:12.5pt;font-weight:800"><span class="num" style="font-size:9pt;margin-right:2mm;color:#9BD653">B</span>Escluso · a carico del cliente</p></div>
 <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:4mm;margin-top:4mm">{exch}</div>
 <div style="display:grid;grid-template-columns:1fr 1fr;gap:5mm;margin-top:5mm">
  <div class="item" style="color:#fff;align-items:flex-start">{icon('cert', 'x')}<span style="font-weight:500;font-size:8.8pt;line-height:1.45">Gli <b>allacci</b> vanno eseguiti da un <b>installatore abilitato</b>, con dichiarazione di conformità ai sensi del <b>D.M. 37/2008</b>.</span></div>
  <div class="item" style="color:#fff;align-items:flex-start">{icon('slab', 'x')}<span style="font-weight:500;font-size:8.8pt;line-height:1.45">È necessaria una <b>platea in cemento</b>, da predisporre prima della consegna.</span></div>
 </div>
</div>
{footer(10)}
</section>''')

# ------------------------------------------------------------- P11 OPTIONAL + PREZZO
acc = [('pv', R + 'acc_pv.png', 'Impianto fotovoltaico', (0.08, 0.1, 0.92, 0.9)), ('heat', C + 'p25_0.jpg', 'Riscaldamento a pavimento', (0, .15, 1, .85)),
       ('clima', None, 'Climatizzazione', None), ('terr', C + 'p67_5.jpg', 'Terrazza e tettoia', None),
       ('glass', C + 'p72_4.jpg', 'Vetrate panoramiche', None), ('light', C + 'p65_2.jpg', 'Illuminazione interna ed esterna', (0.02, 0.05, 0.58, 0.52)),
       ('roof', C + 'p73_1.jpg', 'Coperture alternative', None), ('smart', C + 'p76_3.jpg', 'Soluzioni smart', None)]
tiles = ''
for i, (n, src, t, crop) in enumerate(acc):
    x, y = 14 + (i % 4) * 46, 58 + (i // 4) * 54
    if src:
        p = img('acc_' + n, src, 43, 38, crop=crop)
        pic = f'<img src="{p}" style="width:43mm;height:38mm;object-fit:cover;border-radius:2mm">'
    else:
        pic = '''<div style="width:43mm;height:38mm;border-radius:2mm;background:linear-gradient(160deg,#E7EDF6,#F7F4EE);display:grid;place-items:center"><svg width="26mm" height="14mm" viewBox="0 0 52 28"><rect x="1" y="2" width="50" height="16" rx="3" fill="#fff" stroke="#21428F"/><line x1="8" y1="13" x2="44" y2="13" stroke="#21428F" stroke-width=".8"/><path d="M14 21q3 3 0 6M26 21q3 3 0 6M38 21q3 3 0 6" fill="none" stroke="#8CCB3A" stroke-width="1.4" stroke-linecap="round"/></svg></div>'''
    tiles += f'<div style="position:absolute;{bx(x, y, 43, 52)}">{pic}<p style="font-size:9.4pt;font-weight:700;margin-top:2mm;line-height:1.2">{t}</p></div>'
WA = 'https://wa.me/393356529853'
wa_svg = qr_svg(WA)
pages.append(f'''<section class="page">
{header('11', 'Optional e prezzo')}
{title(14, 20, 120, 'Optional su richiesta', 'Rendi unica<br><span class="g">la tua Oplà.</span>')}
<p class="txt" style="position:absolute;{bx(128, 28, 68, 26)}">La struttura può essere fornita già configurata con fotovoltaico o riscaldamento a pavimento, secondo le specifiche tecniche ordinate.</p>
{tiles}
<div style="position:absolute;{bx(14, 172, 182, 66)};background:var(--green);border-radius:3mm;padding:7mm 8mm;display:flex;align-items:center;justify-content:space-between;gap:8mm">
 <div>
  <p style="font-family:Plex,monospace;font-size:8pt;letter-spacing:.16em;text-transform:uppercase;color:#1E3A0A">Oplà 37 m² · prezzo</p>
  <p style="font-size:15pt;font-weight:700;color:#10230a;margin-top:2mm">A partire da</p>
  <p style="font-size:46pt;font-weight:800;letter-spacing:-.03em;color:#10230a;line-height:.95">16.000 €<span style="font-size:16pt;font-weight:700;letter-spacing:0"> + IVA*</span></p>
 </div>
 <div style="width:62mm;color:#173307">
  <p style="font-size:11pt;font-weight:800;line-height:1.3">*Prezzo variabile in base alle personalizzazioni richieste.</p>
  <p style="font-size:8.6pt;line-height:1.45;margin-top:2mm">Trasporto, montaggio, allacci e pratiche burocratiche esclusi. Gli optional comportano un costo aggiuntivo.</p>
 </div>
</div>
<div style="position:absolute;{bx(14, 244, 182, 40)};background:var(--blue);color:#fff;border-radius:3mm;padding:5mm 6mm;display:flex;gap:6mm;align-items:center">
 <div style="background:#fff;border-radius:1.6mm;padding:2.4mm;width:30mm;height:30mm;flex:0 0 30mm">{wa_svg.replace('<svg ', '<svg style="width:100%;height:100%" ')}</div>
 <div style="flex:1"><p style="font-weight:800;font-size:14pt;line-height:1.15">Parla con noi direttamente.</p><p style="font-size:9pt;opacity:.88;margin-top:2mm">Inquadra il codice per scriverci su WhatsApp, oppure configura la tua Oplà online dalla pagina video e vieni a trovarci in showroom.</p></div>
</div>
{footer(11)}
</section>''')

# ------------------------------------------------------------- P12 BACK COVER: VIDEO QR + CONTATTI
q = qr_svg(VIDEO_URL) if VIDEO_URL else ''
QQ = q.replace('<svg ', '<svg style="width:100%;height:100%" ')
back = img('back', P + 'luxury_land.jpg', 210 + 2 * BLEED, 297 + 2 * BLEED)
pages.append(f'''<section class="page" style="background:var(--navy)">
<img src="{back}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.22">
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(30,47,92,.93) 0%,rgba(30,47,92,.82) 50%,rgba(30,47,92,.97) 100%)"></div>
<img src="{logo_w}" style="position:absolute;left:calc(var(--b) + 16mm);top:calc(var(--b) + 17mm);width:40mm">
<div style="position:absolute;{bx(16, 56, 178, 40)};color:#fff"><div class="kicker" style="color:#9BD653">Oplà in video</div><h1 style="color:#fff;font-size:36pt;margin-top:4mm">SCOPRI OPLÀ<br><span style="color:var(--green)">IN VIDEO</span></h1></div>
<div style="position:absolute;left:calc(var(--b) + 57mm);top:calc(var(--b) + 108mm);background:#fff;border-radius:4mm;padding:9mm;width:96mm;height:96mm;box-shadow:0 2mm 8mm rgba(0,0,0,.2)">{QQ}</div>
<p style="position:absolute;{bx(25, 209, 160, 16)};color:#fff;font-size:12.5pt;font-weight:600;text-align:center;line-height:1.4">Inquadra il QR code e scopri gli interni,<br>le configurazioni e il sistema di apertura.</p>
<p style="position:absolute;{bx(25, 225, 160, 8)};color:#9BD653;font-size:12pt;font-weight:800;letter-spacing:.02em;text-align:center">{VIDEO_URL.replace("https://", "").rstrip("/")}</p>
<div style="position:absolute;{bx(16, 240, 178, 44)};border-top:.3mm solid rgba(255,255,255,.25);padding-top:5mm;display:grid;grid-template-columns:44mm 1fr 1fr 0.9fr;gap:6mm;color:#D7DDEA;font-size:8.6pt;line-height:1.5">
 <img src="{bos_w}" style="width:42mm">
 <div><div class="cap" style="color:#9BD653">Showroom</div><b style="color:#fff">Bosello Centro Expò Casa</b><br>Bosello Srl · Via Croce<br>96010 Melilli (SR)</div>
 <div><div class="cap" style="color:#9BD653">Contatti</div>Tel. +39 0931 744090<br>Cell. +39 335 652 9853<br>alessandro.bosello@oasibosello.it<br>www.bosellocasa.it</div>
 <div><div class="cap" style="color:#9BD653">Orari</div>Lun–Sab<br>9:00–13:00<br>16:00–20:00</div>
</div>
<p style="position:absolute;{bx(16, 280, 178, 10)};font-size:6.2pt;line-height:1.4;color:rgba(255,255,255,.55)">Immagini, render, colori e configurazioni sono indicativi; le dotazioni possono variare in funzione del modello e delle personalizzazioni. L’installazione e la destinazione d’uso sono subordinate alle normative applicabili e alle eventuali autorizzazioni necessarie.</p>
</section>''')

html = f'<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><style>{CSS}</style></head><body>' + ''.join(pages) + '</body></html>'
open(f'{OUT}/brochure.html', 'w').write(html)
async def pdf():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto(f'file://{OUT}/brochure.html'); await pg.wait_for_timeout(1500)
        name = 'OPLA_Brochure_Commerciale_Print.pdf' if MODE == 'print' else 'OPLA_Brochure_Commerciale_Digital.pdf'
        await pg.pdf(path=f'{W}/v2/{name}', prefer_css_page_size=True, print_background=True)
        await b.close(); print('PDF', name)
os.makedirs(f'{W}/v2', exist_ok=True)
asyncio.run(pdf())

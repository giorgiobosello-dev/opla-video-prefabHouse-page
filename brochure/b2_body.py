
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

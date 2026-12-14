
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

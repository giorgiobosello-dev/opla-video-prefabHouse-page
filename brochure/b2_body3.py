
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

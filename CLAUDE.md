# Oplà – La casa che si apre · sito www.oplacasa.it

Documento di passaggio per Claude Code. Riassume il lavoro fatto con Giorgio (Bosello Centro Expò Casa)
in una lunga chat su claude.ai, dicembre 2026. Rispondi a Giorgio **in italiano**, in modo semplice:
non è uno sviluppatore.

## Cos'è
Oplà è una casa modulare espandibile (37 m², 2 camere, bagno, cucina living): arriva chiusa su camion
e si apre sul posto (falde del tetto inclinate di 5°, pavimenti e pareti delle ali che si ribaltano, testate
che ruotano). Versioni **Luxury** (struttura nera, grandi vetrate, legno chiaro) e **Standard**
(struttura bianca, finestre tradizionali, legno scuro). Distribuita da **Bosello Centro Expò Casa**,
Via Croce, 96010 Melilli (SR) · Tel. +39 0931 744090 · WhatsApp +39 335 652 9853.

Il sito è la "Oplà Digital Experience 2.0": home cinematografica con 3D, configuratore 3D in 9 passaggi
(esterno e interno percorribile), videoteca "Oplà Cinema", richiesta preventivo.

## Repo e branch
Repo pubblica `giorgiobosello-dev/opla-video-prefabHouse-page`.
- **`sorgente`** (questo branch): codice sorgente, script, questo file. Si lavora qui.
- **`main`** e **`gh-pages`**: il sito **già compilato** e pubblicato. GitHub Pages pubblica da `gh-pages`;
  `main` ne è la copia identica. Contengono anche cose che NON sono nel sorgente e vanno conservate:
  `CNAME`, `video/*.mp4` (16 video + `opla_trailer.mp4`), `poster/`, `presentazione/OPLA_Brochure_Commerciale_Digital.pdf`,
  vecchi file in `assets/` della prima versione.
- Branch di backup: `backup-v2-2026-12-12`, `backup-sito-prima-del-2.0` (sito prima del 2.0). Non cancellarli.

## Regole da rispettare (concordate con Giorgio)
- **Non** rinominare/cancellare la repo, **non** disattivare GitHub Pages, **non** toccare `CNAME` (`www.oplacasa.it`).
- Dominio (dal 16/12/2026): **www.oplacasa.it** (Aruba, intestato Bosello S.R.L.). DNS di oplacasa.it su Aruba:
  4 record A `@` → 185.199.108/109/110/111.153 (GitHub Pages) e CNAME `www` → giorgiobosello-dev.github.io.
  Il vecchio indirizzo **opla.bosellocasa.net** (stampato nei QR delle brochure) deve restare un **redirect**
  verso https://www.oplacasa.it (pannello Aruba di bosellocasa.net → "Redirect e sottodomini"): non eliminarlo.
- Non modificare inutilmente i DNS.
- Mai inserire password/credenziali al posto di Giorgio: gli accessi (GitHub, Google, Aruba) li fa lui.
- La repo è **pubblica**: niente dati dei clienti, niente ID del Foglio Google, niente segreti.
  Le richieste dei clienti finiscono solo nel Foglio Google di Giorgio.
- Non inventare certificazioni, valori tecnici, prezzi degli optional o differenze tra versioni non documentate.
- Prezzo: "A partire da 16.000 € + IVA*" con "*Prezzo variabile in base alle personalizzazioni richieste",
  riferito a Oplà 37 m² (non attribuirlo in automatico alla Luxury). **Da confermare con Bosello.**
- Le pareti interne colorate sono una **simulazione** (di serie sono bianche); arredi = esempio non incluso.
  Mai dire che si può installare senza permessi o che è abitabile senza le verifiche di legge.
- Pubblica nella radice solo quando Giorgio lo chiede; per far vedere prima usa l'anteprima.

## Struttura del sorgente
```
sito/                 progetto Vite multi-pagina
  index.html          home (15 sezioni: top, esplora, opla, apertura, versioni, tecnologia, interni,
                      planimetrie, materiali, gamma, configura, optional, cinema, dotazioni, contatti)
  configuratore/      configuratore 3D (9 passaggi)
  video/              pagina "Oplà Cinema" (gli mp4 stanno in /video/ sul branch main, NON qui)
  src/js/stage.js     motore 3D (classe Stage, Three.js 0.187) condiviso da tutte le pagine
  src/js/data.js      TUTTI i contenuti: contatti, prezzo, versioni, specifiche, stanze (camere 3D),
                      layout, optional, incluso/escluso, FAQ, elenco video e categorie
  src/js/common.js    nav, transizioni, barra fissa, modulo richiesta (invio al Foglio Google), WhatsApp
  src/js/home.js      logica home   ·  src/js/config.js configuratore  ·  src/js/video.js  ·  src/js/player.js
  src/css/            base.css (token, bottoni, nav, form), home.css, config.css, video.css, player.css
  src/plan.svg        pianta (ingresso in basso)
  public/models/      opla_luxury.glb / opla_standard.glb (ottimizzati meshopt+WebP), *_ar.glb (Scene Viewer
                      Android), *.usdz (Quick Look iPhone), env.hdr, tex/*.webp (texture finiture)
  public/img/         immagini responsive (AVIF/WebP) + manifest in src/js/img-manifest.json
  public/opla-config.json   endpoint Apps Script del modulo (pubblico per forza: lo usa il browser)
  public/presentazione/     redirect dei vecchi link (#configuratore → /configuratore/) + copia config
  vite.config.js      plugin: ${PIC:nome:alt} → <picture>; %ROBOTS% → noindex se OPLA_STAGING=1
  tools/images.mjs    genera le immagini responsive (usa percorsi assoluti della vecchia macchina: adattali)
modello-3d/           Blender (pip install bpy, Blender 5.3): opla_scene.py (casa parametrica, SLOPE 5°,
                      cerniere), opla_interior.py (arredo/finiture), export_glb.py (→ GLB + USDZ con
                      categorie "cat" negli extras), bake_env.py (cielo HDR), plan_svg2.py, mk_tex.py
texture/gen_bagno.py  texture bagno 1024px seamless generate dai campioni del catalogo
trailer/make_trailer.py   trailer 41 s da riprese reali (ffmpeg + cartelli PIL, font Manrope)
brochure/             script della brochure PDF v2 (build_brochure2.py = b2_head+b2_body*) e della vecchia
                      presentazione HTML. Foto/render sorgente sono sul Mac di Giorgio:
                      /Users/giorgio/Desktop/LAVORO/BROCHURE PREFABHOUSE/OPLA_CONSEGNA/
apps-script/          codice del Google Apps Script (ID del foglio sostituito da segnaposto)
scripts/pubblica.sh   build + pubblicazione (vedi sotto)
```

## Comandi
```bash
cd sito && npm ci
npm run dev                 # sviluppo locale
npm run build               # build definitiva in sito/dist
npm run build:anteprima     # build con noindex
cd .. && scripts/pubblica.sh anteprima   # → https://www.oplacasa.it/anteprima/
scripts/pubblica.sh sito "messaggio"     # → radice del sito (solo su richiesta di Giorgio)
```
`pubblica.sh` lavora in un worktree temporaneo di `origin/main`, conserva CNAME/video/poster/PDF,
toglie i vecchi bundle in `assets/`, fa commit e push su `main` **e** `gh-pages`. Pages aggiorna in ~1 minuto.
Nota: in passato il push dei tag tramite proxy falliva; per i backup usa branch, non tag.

Pipeline modello 3D (se si cambia la geometria):
```bash
python export_glb.py luxury   # e standard → GLB grezzo + USDZ   (gira con il modulo bpy)
npx gltf-transform optimize in.glb out.glb --compress meshopt --texture-compress webp \
    --join false --flatten false --instance false --simplify false --palette false
```
Le `_ar.glb` restano grezze (Scene Viewer non legge meshopt). Gerarchia e nomi dei pivot
(`roof_pivot_L/R`, `floor_pivot_*`, `wall_pivot_*`, `endA_pivot_*`, `endB_pivot_*`) servono a stage.js.

## Motore 3D (src/js/stage.js) – cose da sapere
- Un solo renderer WebGL condiviso, spostato tra gli "slot" della pagina (`bindSlots`, IntersectionObserver).
- Al caricamento le mesh vengono unite per genitore/materiale/categoria (prima si de-quantizzano a Float32,
  altrimenti si deformano). Docce: `sh_glass*` → vetro interno chiaro; `mirror*` → specchio.
- `setOpen(t 0..4)` ordine: tetto → pavimenti → pareti → testate. Interni/arredi visibili solo a t ≥ 3.98.
- API: `setVersion`, `setLook({frame, clad, floor, wall, ante, top, bath})`, `setOptionals([...])`
  (fotovoltaico, terrazza, illuminazione_esterna, climatizzazione, luce_interna mostrati sul modello),
  `setMood('giorno'|'tramonto'|'sera')`, `setInteriorMode(bool)` + `goRoom(cam)`, `setLighting`,
  `setExploded`, `setRoofOff`, `setFurniture`, `setSplit` (confronto di serie/arredato), `snapshot`.
- Interno: tone mapping Neutral (colori fedeli), esposizione 0.86, luci morbide, niente GTAO (faceva grana).
  Esterno: ACES. Pixel ratio max 2 (1.5 su dispositivi deboli), antialias sempre attivo.
- Opzione `pageScroll` (home): rotella/trackpad scorrono la pagina, zoom solo con pizzico o Ctrl+rotella;
  su touch `touch-action: pan-y` (scorrimento verticale = pagina, trascinamento laterale = rotazione).
- Con i controlli disabilitati la camera viene orientata con `lookAt` durante i voli (bug risolto: lo slot
  del confronto restava vuoto).

## Configuratore (src/js/config.js)
9 passaggi: Dimensione (solo 37 m² in 3D; le altre diventano "richiesta di progetto personalizzato"),
Versione, Struttura (bianco/nero/antracite), Rivestimento (+ "altre finiture su richiesta" d'esempio),
Pavimenti SPC, Distribuzione (Layout A in 3D; B–D immagini), Bagno e cucina + pareti (simulazione),
Optional, Riepilogo (immagine, salva in localStorage `opla-config-v2`, stampa, PDF con jsPDF, link
di condivisione `?c=`). Parametri URL accettati: `versione`, `struttura`, `rivestimento`, `pavimento`,
`optional`, `c`; hash `#interni`, `#optional`, `#riepilogo`.
**Azione principale = "Invia la mia configurazione"** (modulo → Foglio Google, poi messaggio
"Configurazione ricevuta! Ti ricontatteremo…"). WhatsApp è solo un bottone secondario (richiesto da Giorgio).

## Modulo richieste → Google
`common.js` fa `fetch` (no-cors, JSON in text/plain) all'URL in `opla-config.json` (Apps Script
"Oplà – Configuratore richieste" sull'account Google di Giorgio, foglio "Oplà – Richieste configuratore").
Campi: nome, telefono, email, comune, contatto, versione, modello, layout, struttura, rivestimento,
pavimento, bagno, ante, piano, optional, note (include appuntamento showroom e colore pareti), website
(honeypot), consenso, pagina. Data in fuso Europe/Rome, telefono come testo. Non simulare mai un invio
riuscito: se manca l'endpoint mostra errore. **Nei test intercetta `script.google.com`** (es. Playwright
`page.route`) per non scrivere righe finte nel foglio di Giorgio.

## Test usati
Playwright + Chromium con `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader` per il 3D;
desktop 1440×900 e emulazione `iPhone SE` (320 px) / `iPhone 13`. Controllare: nessun errore JS, nessun
404, nessun elemento più largo dello schermo (`scrollWidth`), scorrimento della pagina sopra il 3D,
interni leggibili, confronto di serie/arredato visibile. WebKit non era scaricabile nell'ambiente cloud:
la prova su un iPhone vero resta consigliata (il papà di Giorgio usa un iPhone).

## Storia in breve
1. Brochure commerciale (PDF stampa/digitale), presentazione HTML, pagina video pubblica con QR.
2. Revisione v2 (12/12): copertina con logo grande, "Distribuito da: Bosello Centro Expò Casa", foto reali
   negli interni, ali inclinate 5° in tutte le illustrazioni, prezzi e incluso/escluso, tetto EPS 55.
3. Configuratore collegato a Google Sheets via Apps Script; dominio opla.bosellocasa.net su GitHub Pages
   (dal 16/12/2026 spostato su www.oplacasa.it; il vecchio indirizzo reindirizza al nuovo).
4. MASTER PROMPT "Oplà Digital Experience 2.0" (27 sezioni): nuovo sito completo, pubblicato in radice il 12/12.
5. Correzioni 12/12 sera: interni più nitidi e colori riconoscibili, scorrimento libero sopra il 3D,
   confronto di serie/arredato riparato, ottimizzazione iPhone, invio configurazione come azione principale.

## Aperti / limiti
- Prezzo da confermare con Bosello. Una richiesta di prova reale dal sito andrebbe fatta da Giorgio
  (e poi cancellata dal foglio).
- Interni = 3D in tempo reale (non fotografico); altre misure e layout B–D non modellati in 3D.
- Realtà aumentata solo su dispositivi compatibili (iOS Quick Look, Android ARCore).
- Prestazioni (LCP/INP/CLS) non ancora misurate con Lighthouse.
- Il file ZIP di consegna della brochure v2 è vecchio rispetto all'ultima versione.


## Aggiornamento 23/12/2026
Giorgio ha scartato la homepage "Oplà 2.0" (branch `sviluppo-opla-2.0`, conservato). Vale il sito classico, branch `sito-con-apertura`, con due sole aggiunte:
video del vigneto come sfondo iniziale (`public/film`) e sequenza fotorealistica "La casa che si apre" al posto del vecchio scorrimento 3D (`opening.js`, `audio.js`, `public/scene/apertura`).
In produzione solo con il suo ok: `scripts/pubblica.sh sito`.

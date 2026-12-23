# Oplà 2.0 – stato dei lavori (23/12/2026)
Branch di sviluppo: `sviluppo-opla-2.0`. **Produzione (main / gh-pages) mai toccata**: si pubblica solo in /anteprima/ e in produzione dopo l'ok di Giorgio.
Backup del sito online: branch `backup-prima-di-opla-2.0-2026-12-23`.

Fatto: spot iniziale a ciclo continuo (public/film, sorgenti in film-sorgente), homepage nuova, pianta unica quotata,
audio originale (audio.js), sezione apertura (opening.js), ambientazioni (ambienti.js), pagina /esperienza/, configuratore
(barra fasi, pianta unica, PDF 4 pagine, modalità senza 3D), modello 3D web con facciata Luxury fedele alla foto.

Render (modello-3d/v3, Blender bpy + Cycles; asset: npm @pmndrs/assets e @dgreenheck/ez-tree in /home/claude/assets):
1. `anim.py -- w=1440 h=810 spp=16 thr=.15` → 72 fotogrammi c000–c071 (salta quelli già presenti; copie in v3/fotogrammi)
2. `queue.sh` → tramonto/notte, ingresso (enter.py), interni (interni.py), altre ambientazioni (amb.py)
3. `texs.py`, `pv.py` → texture legno e fotovoltaico
Poi: comprimere in sito/public/scene/{apertura/{d,m},ambienti,interni} con i relativi meta.json, build, test desktop/tablet/telefono,
Lighthouse, pubblicare in /anteprima/, chiedere l'approvazione.

meta.json apertura: {frames:72, enter:26, crop:[.02,.22→y dall'alto = 1-.74,.82,.52], cx, cy, tramonto:true, notte:true}
In sospeso: redirect opla.bosellocasa.net (supporto Aruba oppure piccolo repo GitHub, serve l'ok); prezzo "da 16.000 € + IVA" da confermare;
seconda versione dello spot (regia pronta: mano tra le viti, coppia di spalle) quando si azzera il limite AI di Canva (1 gennaio).

// Contenuti commerciali approvati (fonte: prompt Bosello 12/12/2026 e catalogo Oplà).
export const CONTACT = {
  phone: '+39 0931 744090', phoneHref: 'tel:+390931744090',
  mobile: '+39 335 652 9853', wa: '393356529853',
  email: 'alessandro.bosello@oasibosello.it',
  site: 'https://www.bosellocasa.it',
  address: 'Bosello Srl · Via Croce, 96010 Melilli (SR)',
  hours: 'Dal lunedì al sabato 9:00–13:00 | 16:00–20:00',
};
export const PRICE = { from: 'A partire da 16.000 € + IVA', note: 'Prezzo variabile in base alle personalizzazioni richieste. Trasporto, montaggio, allacci e pratiche sono definiti separatamente nel preventivo.' };
export const BROCHURE = 'presentazione/OPLA_Brochure_Commerciale_Digital.pdf';

export const VERSIONS = {
  luxury: {
    name: 'Oplà Luxury', tag: 'Contemporanea',
    text: 'Struttura nera, grandi superfici vetrate con profili neri e rivestimento effetto legno. Un’immagine contemporanea e di forte impatto.',
    facts: [['Struttura', 'Nera'], ['Facciata', 'Grandi vetrate'], ['Infissi', 'Profili neri'], ['Rivestimento', 'Effetto legno']],
  },
  standard: {
    name: 'Oplà Standard', tag: 'Essenziale',
    text: 'Struttura bianca, rivestimento effetto legno e finestre tradizionali. Una configurazione essenziale e funzionale.',
    facts: [['Struttura', 'Bianca'], ['Facciata', 'Finestre tradizionali'], ['Infissi', 'Profili neri'], ['Rivestimento', 'Effetto legno']],
  },
};

export const SPECS = [
  { cat: 'struttura', n: '01', t: 'Struttura portante', d: 'Ferro zincato verniciato a polveri.', img: 'real-front' },
  { cat: 'pareti', n: '02', t: 'Pareti coibentate', d: 'Pareti esterne coibentate con EPS da 70 mm.', img: 'sw-clad-legno-chiaro' },
  { cat: 'copertura', n: '03', t: 'Tetto coibentato', d: 'Tetto coibentato in EPS da 55 mm, con doppia impermeabilizzazione della copertura.', img: 'render-open' },
  { cat: 'infissi', n: '04', t: 'Infissi', d: 'Alluminio a taglio termico, con zanzariere.', img: 'real-entry' },
  { cat: 'vetri', n: '05', t: 'Vetri', d: 'Vetrocamera Stop Sol.', img: 'ver-luxury' },
  { cat: 'pavimento', n: '06', t: 'Pavimento', d: 'Pavimentazione SPC effetto legno.', img: 'sw-spc-medio' },
  { cat: 'interni', n: '07', t: 'Impianti e interni', d: 'Predisposizioni impiantistiche (elettrico, idraulico, fognario) e predisposizione climatizzazione. Bagno completo arredato e mobile cucina con top.', img: 'real-bath1' },
];

export const PHASES = [
  ['01', 'Configurazione di trasporto', 'Il modulo chiuso viaggia compatto e viene posizionato sulla platea in cemento predisposta.'],
  ['02', 'Si apre la copertura', 'Le falde laterali del tetto ruotano sulle cerniere e si sollevano.'],
  ['03', 'Scendono i pavimenti', 'Le piattaforme laterali si abbassano e diventano il pavimento delle ali.'],
  ['04', 'Si dispiegano le pareti', 'Le pareti perimetrali ruotano in verticale; le testate si chiudono sui lati.'],
  ['05', 'Oplà è aperta', '37 m² di superficie calpestabile: le falde restano inclinate verso l’esterno, parallele tra loro.'],
];

export const ROOMS = [
  { id: 'ingresso', t: 'Ingresso', d: 'Portafinestra vetrata nel modulo centrale.', img: 'real-entry', at: [0.24, 0.56], cam: { pos: [-1.9, 1.62, 0.6], look: [1.2, 1.4, -0.4] } },
  { id: 'living', t: 'Cucina living', d: 'Un unico ambiente luminoso con mobile cucina e top.', img: 'real-kitchen2', at: [0.5, 0.2], cam: { pos: [-1.6, 1.62, -1.9], look: [1.8, 1.25, -2.2] } },
  { id: 'master', t: 'Camera matrimoniale', d: 'Zona notte separata, sul lato opposto al living.', img: 'real-room1', at: [0.78, 0.82], cam: { pos: [0.6, 1.62, 1.3], look: [2.6, 1.0, 2.4] } },
  { id: 'second', t: 'Seconda camera', d: 'Seconda camera da letto con finestra.', img: 'real-room2', at: [0.24, 0.84], cam: { pos: [-0.3, 1.62, 1.2], look: [-2.4, 1.0, 2.2] } },
  { id: 'bagno', t: 'Bagno', d: 'Bagno completo e già arredato, con doccia.', img: 'real-bath1', at: [0.8, 0.5], cam: { pos: [0.8, 1.6, -0.55], look: [2.45, 1.2, 0.2] } },
];

export const LAYOUTS = [
  { id: 'A', t: 'Layout A', d: '2 camere, bagno, cucina living (di serie).', img: null },
  { id: 'B', t: 'Layout B', d: 'Distribuzione alternativa dal catalogo Oplà.', img: 'layout-b' },
  { id: 'C', t: 'Layout C', d: 'Distribuzione alternativa dal catalogo Oplà.', img: 'layout-c' },
  { id: 'D', t: 'Layout D', d: 'Distribuzione alternativa dal catalogo Oplà.', img: 'layout-d' },
];

export const OPTIONALS = [
  { id: 'fotovoltaico', t: 'Fotovoltaico', d: 'Struttura fornibile già configurata con impianto fotovoltaico.', img: 'acc-pv', model: true },
  { id: 'riscaldamento', t: 'Riscaldamento a pavimento', d: 'Struttura fornibile già configurata con riscaldamento a pavimento.', img: 'acc-heat' },
  { id: 'climatizzazione', t: 'Climatizzazione', d: 'Climatizzatori sulla predisposizione di serie.', img: null, model: true },
  { id: 'terrazza', t: 'Terrazza e tettoia', d: 'Pedana esterna e tettoia per vivere anche fuori.', img: 'acc-terrace', model: true },
  { id: 'vetrate', t: 'Vetrate panoramiche', d: 'Ampie superfici vetrate, come nella versione Luxury.', img: 'acc-glass' },
  { id: 'luce_interna', t: 'Illuminazione interna personalizzata', d: 'Luci e atmosfere su misura per gli ambienti.', img: 'acc-light', model: true },
  { id: 'illuminazione_esterna', t: 'Illuminazione esterna personalizzata', d: 'Luci perimetrali e d’accento sulla facciata.', img: null, model: true },
  { id: 'coperture', t: 'Coperture alternative', d: 'Soluzioni di copertura differenti, da valutare.', img: 'acc-roof' },
  { id: 'smart', t: 'Soluzioni smart', d: 'Domotica, serrature e controlli intelligenti.', img: 'acc-smart' },
];

export const INCLUDED = [
  ['struttura', 'Struttura e copertura'], ['pareti', 'Pareti coibentate'], ['floor', 'Pavimenti SPC'], ['window', 'Infissi previsti dalla configurazione'],
  ['mesh', 'Zanzariere'], ['door', 'Porte e maniglie'], ['bolt', 'Predisposizione impianto elettrico'], ['water', 'Predisposizione impianto idraulico'],
  ['sewer', 'Predisposizione impianto fognario'], ['panel', 'Quadro elettrico'], ['socket', 'Prese'], ['bulb', 'Luci'], ['ceiling', 'Plafoniere'],
  ['bath', 'Bagno completo arredato'], ['kitchen', 'Mobile cucina con top'], ['ac', 'Predisposizione per climatizzatori'],
];
export const EXCLUDED = [['truck', 'Trasporto'], ['tool', 'Montaggio'], ['plug', 'Allacciamenti'], ['noapp', 'Elettrodomestici'], ['doc', 'Pratiche burocratiche e autorizzative']];

export const FAQ = [
  ['Come funziona il sistema di apertura?', 'Il modulo arriva chiuso. Le falde laterali del tetto si sollevano, i pavimenti laterali si abbassano e le pareti si dispiegano ruotando sulle cerniere: il modulo centrale resta fisso. Le operazioni vanno eseguite secondo le istruzioni del produttore.'],
  ['Quali sono le dimensioni disponibili?', 'Il modello di riferimento è Oplà 37 m² di superficie calpestabile (ingombro da aperta 5,90 × 6,42 m). Sono disponibili anche soluzioni da 50–55 m², 70 m², su due livelli o personalizzate, da valutare su progetto.'],
  ['Quali dotazioni sono comprese?', 'Struttura e copertura, pareti coibentate, pavimenti SPC, infissi previsti, zanzariere, porte e maniglie, predisposizioni elettrica, idraulica e fognaria, quadro elettrico, prese, luci, plafoniere, bagno completo arredato, mobile cucina con top e predisposizione per climatizzatori.'],
  ['È possibile personalizzare gli interni?', 'Sì: distribuzione interna (layout disponibili), pavimenti, finiture del bagno, ante e piani della cucina. Le opzioni si definiscono in showroom e nel preventivo.'],
  ['Qual è la differenza tra Standard e Luxury?', 'Cambiano l’immagine e la facciata: la Standard ha struttura bianca e finestre tradizionali, la Luxury struttura nera e grandi superfici vetrate. Superficie, distribuzione e sistema di apertura sono gli stessi.'],
  ['Posso aggiungere il fotovoltaico?', 'Sì, la struttura può essere fornita già configurata con impianto fotovoltaico, secondo le specifiche tecniche ordinate.'],
  ['Quali sono i tempi di consegna?', 'Per il modello di riferimento la consegna prevista è di 4–5 mesi dalla data dell’ordine.'],
  ['Come avviene il trasporto?', 'Oplà viaggia chiusa, nella configurazione compatta di trasporto. Il trasporto non è compreso nel prezzo e viene definito nel preventivo in base al luogo di installazione.'],
  ['Cosa devo predisporre prima della consegna?', 'Una platea in cemento, secondo le specifiche richieste dal prodotto e dal sito di installazione, oltre alla possibilità di accesso per il mezzo di trasporto.'],
  ['Il montaggio è compreso?', 'No: montaggio e allacciamenti sono esclusi. Gli allacci vanno eseguiti da installatori abilitati, con dichiarazione di conformità ai sensi del D.M. 37/2008 ove applicabile.'],
  ['Bosello si occupa delle autorizzazioni?', 'No, le pratiche burocratiche e autorizzative sono escluse. L’installazione e la destinazione d’uso dipendono dalle normative applicabili e dalle eventuali autorizzazioni necessarie: verifica sempre con un tecnico e con il tuo Comune.'],
  ['Come posso ricevere un preventivo?', 'Configura la tua Oplà online e invia la richiesta, oppure scrivici su WhatsApp o vieni in showroom: ti ricontattiamo con un preventivo personalizzato.'],
];

// Videoteca: classificazione basata sul contenuto reale di ogni file (duplicati già esclusi).
export const VIDEOS = [
  { id: 'spot', url: 'film/opla-spot.mp4', t: 'Tramonto nel vigneto', d: 'Lo spot di Oplà. Ambientazione illustrativa creata digitalmente dalla foto del prodotto.', cats: ['presentazione'], dur: '0:15', v: false, hero: true },
  { id: 'apertura', url: 'film/opla-apertura.mp4', t: 'La casa che si apre', d: 'Da chiusa ad aperta, fino a entrare in casa. Render illustrativo dal modello in scala.', cats: ['presentazione', 'apertura'], dur: '0:25', v: false },
  { id: 'trailer', file: 'opla_trailer', t: 'Oplà dal vero', d: 'Montaggio di riprese reali della casa: esterni, apertura, cucina e bagno.', cats: ['presentazione'], dur: '0:42', v: false },
  { id: '389', file: 'opla_389', t: 'Facciate vetrate e rivestimento effetto legno', d: 'Giro esterno in stabilimento: struttura nera, grandi vetrate e pannelli effetto legno.', cats: ['presentazione', 'esterni'], dur: '1:01' },
  { id: '404', file: 'opla_404', t: 'Rivestimento effetto legno e portafinestre', d: 'Una Oplà con rivestimento effetto legno e porte vetrate aperte.', cats: ['presentazione', 'esterni'], dur: '0:19' },
  { id: '409', file: 'opla_409', t: 'Configurazione di trasporto', d: 'Il modulo chiuso, così come viaggia prima dell’apertura.', cats: ['apertura'], dur: '1:03', v: true },
  { id: '397', file: 'opla_397', t: 'Modulo chiuso e pareti ripiegate', d: 'Dettagli del modulo compatto e delle sezioni laterali.', cats: ['apertura'], dur: '1:13', v: true },
  { id: '395', file: 'opla_395', t: 'Collaudo: versione con struttura nera e pannelli chiari', d: 'Casa aperta in stabilimento, con protezioni sugli infissi.', cats: ['produzione', 'esterni'], dur: '0:37' },
  { id: '405', file: 'opla_405', t: 'Finitura chiara e luci interne', d: 'Esterno chiaro e interni con illuminazione d’atmosfera.', cats: ['configurazioni', 'esterni', 'interni'], dur: '0:18' },
  { id: '403', file: 'opla_403', t: 'Versione con tettoia e veranda', d: 'Una configurazione con copertura a falde e veranda esterna.', cats: ['configurazioni'], dur: '0:42', v: true },
  { id: '390', file: 'opla_390', t: 'Camere e bagno', d: 'Visita degli interni: camere, pavimento e bagno con doccia.', cats: ['interni', 'camere', 'bagno'], dur: '0:41' },
  { id: '391', file: 'opla_391', t: 'Porte interne e bagno', d: 'Corridoio, porte e bagno con specchio e doccia.', cats: ['interni', 'bagno'], dur: '1:17' },
  { id: '394', file: 'opla_394', t: 'Cucina angolare e zona giorno', d: 'Il mobile cucina con top e la zona giorno.', cats: ['cucina', 'interni'], dur: '1:12' },
  { id: '396', file: 'opla_396', t: 'Ingresso, cucina e camere', d: 'Dall’ingresso con serratura alla cucina e alle camere.', cats: ['interni', 'cucina', 'camere'], dur: '1:22', v: true },
  { id: '406', file: 'opla_406', t: 'Interni con pavimento scuro', d: 'Una configurazione con pavimento effetto legno scuro.', cats: ['interni'], dur: '1:04', v: true },
  { id: '407', file: 'opla_407', t: 'Camere e finiture interne', d: 'Camere, finestre e finiture.', cats: ['interni', 'camere'], dur: '1:49', v: true },
  { id: '408', file: 'opla_408', t: 'Bagno effetto marmo', d: 'Bagno con rivestimento effetto marmo e porte interne.', cats: ['bagno', 'interni'], dur: '1:25' },
  { id: '393', file: 'opla_393', t: 'Prima visita: cucina e bagno', d: 'Breve visita della cucina e del bagno (qualità video ridotta).', cats: ['interni', 'cucina'], dur: '0:38' },
  { id: '392', file: 'opla_392', t: 'Produzione: finiture in corso', d: 'Una casa in fase di completamento in stabilimento.', cats: ['produzione'], dur: '0:21', v: true },
];
export const VIDEO_CATS = [
  ['presentazione', 'Presentazione della casa'], ['apertura', 'Sistema di apertura'], ['esterni', 'Esterni'], ['interni', 'Interni'],
  ['cucina', 'Cucina'], ['bagno', 'Bagno'], ['camere', 'Camere'], ['produzione', 'Produzione e collaudo'], ['configurazioni', 'Configurazioni e personalizzazioni'],
];

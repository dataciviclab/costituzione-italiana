# Note tecniche — citazioni_costituzionali

## Fonte

- Citazioni della Costituzione nelle collezioni normative di `italia-corpus`:
  compose sul mart IC `mart_citazioni_costituzionali` (support external
  `repo: italia-corpus`, `slug: riferimenti`, `layer: mart`), che espone
  `fonte_collezione` e `contesto` oltre a filename, anno, tipo, articolo e
  `peso`. Nessun clean completo scaricato.
- Una riga per atto × articolo della Costituzione, con numero di occorrenze
  (`peso`). Copre le 19 collezioni del corpus (4.815 atti), non tutte le leggi
  ordinarie.

## Struttura

- Clean: 10.087 righe, 7 colonne (`fonte_filename`, `fonte_collezione`,
  `fonte_anno`, `fonte_tipo`, `articolo`, `contesto`, `peso`; partizione 2026).
- Mart: `mart_citazioni_per_articolo` (108 righe), `mart_citazioni` (10.087
  righe, lookup/dettaglio; la pagina Citazioni aggrega da qui).

## Grano e chiave

- Clean: una riga per atto × articolo, chiave `[fonte_filename, articolo]`
  (0 duplicati, 0 null).
- Mart: `mart_citazioni_per_articolo` chiave `[articolo]`; `mart_citazioni`
  stessa chiave `[fonte_filename, articolo]`.

## Qualità

- Nessun valore null nel clean; `peso` è il numero di occorrenze della stessa
  citazione nello stesso atto (già deduplicata in `riferimenti`).
- `articolo` è l'articolo della Costituzione citato; `fonte_anno` è l'anno
  dell'atto fonte; `contesto` è il testo attorno al riferimento.

## Cautele

- Il perimetro è solo il corpus `italia-corpus`: il dato non rappresenta tutte
  le citazioni della Costituzione nelle leggi italiane.
- `mart_citazioni_per_articolo` aggrega per articolo con `n_fonti_diverse`,
  `prima_citazione`/`ultima_citazione` e `n_tipi_fonte`.

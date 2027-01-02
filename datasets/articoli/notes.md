# Note tecniche — articoli_costituzione

## Fonte

- Testo vigente della Costituzione italiana da Wikisource (`Costituzione.md`),
  estratto dallo script `scripts/estrai-articoli.py` in `articoli.parquet`
  (`local_file`/script, nessuna rete nel run toolkit).
- Copre 139 articoli e 18 disposizioni transitorie, con heading, parte, titolo,
  sezione, commi e testo.

## Struttura

- Clean: 157 righe, 8 colonne (`articolo`, `disposizione`, `parte`, `titolo`,
  `sezione`, `heading`, `testo`, `commi`).
- Mart: `mart_riepilogo_per_parte` (4 righe), `mart_articoli` (157 righe,
  lookup/dimensione per le pagine Panoramica e Articolo).

## Grano e chiave

- Clean: una riga per articolo/disposizione, chiave
  `[parte, disposizione, articolo]` (0 duplicati). `disposizione` distingue
  le transitorie; `parte` è la parte della Costituzione.
- Mart: `mart_riepilogo_per_parte` chiave `[parte]`; `mart_articoli` stessa
  chiave composita `[parte, disposizione, articolo]` (18 transitorie con
  `articolo` NULL).

## Qualità

- Null: `articolo` 18 (disposizioni transitorie/parti senza numero),
  `disposizione` 139, `titolo` 30, `sezione` 101; `heading`, `testo`, `commi`
  e `parte` sempre valorizzati.
- `commi` è il conteggio dei commi; `testo` è il testo dell'articolo.

## Cautele

- `articolo` è INTEGER ma NULL nelle 18 disposizioni transitorie: per join
  con altri dataset usare `TRY_CAST` o la chiave composita; la pagina Articolo
  filtra `articolo IS NOT NULL` (139 opzioni).
- Il dataset fotografa il testo vigente della Costituzione (fonte Wikisource):
  non è una serie storica delle revisioni; per quelle usare
  `revisioni_costituzionali_per_articolo` (derivato da
  `italia-corpus.revisioni_costituzionali`).

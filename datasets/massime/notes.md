# Note tecniche — massime_corte_costituzionale

## Fonte

- Massime delle pronunce della Corte costituzionale dal 1956, dal portale open
  data, estratte da `scripts/importa-massime.py` in `massime.parquet`.
- Una riga per massima: esito (derivato dal testo via regex), titolo, testo,
  parametri costituzionali evocati e norme impugnate. `parametri` e `norme`
  sono due liste JSON indipendenti, non accoppiate.

## Struttura

- Clean: 46.759 righe, 14 colonne (partizione 2026; copertura 1956-2026).
- Mart: `mart_sentenze_per_annuale` (71), `mart_parametri_per_annuale`
  (4.927), `mart_esiti_per_giudizio` (12), `mart_massime_parametri`
  (112.322 dopo dedup), `mart_massime_norme` (86.746 dopo dedup),
  `mart_massime_preview` (46.759), `mart_esiti` (6),
  `mart_massime_esiti_per_articolo` (681).

## Grano e chiave

- Clean: una riga per massima, chiave `[id_massima]` (0 duplicati, 0 null).
- Mart: `mart_sentenze_per_annuale` `[anno_pronuncia]`;
  `mart_parametri_per_annuale` `[anno_pronuncia, parametro_articolo]`;
  `mart_esiti_per_giudizio` `[tipologia_giudizio]`;
  `mart_massime_preview` `[id_massima]`; `mart_esiti` `[esito]`;
  `mart_massime_esiti_per_articolo` `[parametro_articolo, esito]` (solo
  parametri `Costituzione`, `COUNT(DISTINCT id_massima)`).
- `mart_massime_parametri` e `mart_massime_norme` sono tabelle esplose: la
  chiave è la massima + gli attributi dell'elemento (codice, descrizione,
  numero, data, articolo, specificazione, comma); il `SELECT DISTINCT` elimina
  le ripetizioni identiche presenti nelle liste JSON (64 righe parametri, 341
  norme nello snapshot).

## Qualità

- Null nel clean: `tipologia_giudizio` 20, `data_decisione` 3, `testo` 40;
  le altre colonne 0.
- L'esito è derivato dal testo della massima (regex), non è un campo della
  fonte: circa un terzo resta `altro`.
- `mart_massime_preview` (16 colonne) è il contratto leggero: `testo_preview`
  ≤600 char e il primo elemento di `parametri`/`norme` già estratto (non un
  prodotto cartesiano tra le due liste).

## Cautele

- Non fare il prodotto cartesiano `parametri × norme`: era il bug storico
  (267.546 righe da 46.665 massime, 6.276 massime perse); usare i due mart
  separati o `mart_massime_preview`.
- `parametro_articolo` è NULL in 2.960 righe di `mart_massime_parametri`.
- `mart_esiti_per_giudizio` esclude 20 massime con `tipologia_giudizio`
  nulla (46.739 vs 46.759); `mart_esiti` copre tutto il clean.
- Per analisi sull'articolo evocato usare `mart_massime_parametri` o
  `mart_parametri_per_annuale`; per le norme impugnate `mart_massime_norme`.

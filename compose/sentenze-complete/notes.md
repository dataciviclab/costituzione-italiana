# Note tecniche — sentenze_complete

## Fonte

- Compose `sentenze_complete` (categoria giustizia): pronunce della Corte
  costituzionale unite con massime (esiti, parametri, norme) e anagrafica
  giudici (`eletto_da`).
- Support dataset: `pronunce_corte_costituzionale`, `massime` e `giudici`,
  letti dai clean locali; nessun raw proprio.

## Struttura

- Clean: 46.776 righe, 22 colonne (partizione 2026; copertura 1956-2026):
  una riga per pronuncia × massima (`anno_pronuncia`, `numero_pronuncia`,
  `id_massima`).
- Mart: `mart_relatore_esiti` (121 righe), `mart_sentenze_per_articolo`
  (123 righe), `mart_sentenze_complete_sintesi` (1 riga).

## Grano e chiave

- Clean: una riga per pronuncia × massima, chiave
  `[anno_pronuncia, numero_pronuncia, id_massima]` (0 duplicati); `id_massima`
  è NULL in 53 righe (pronunce senza massima).
- Mart: `mart_relatore_esiti` `[relatore_pronuncia]` (relatori con almeno 10
  pronunce); `mart_sentenze_per_articolo` `[parametro_articolo]` (articoli
  della Costituzione con almeno 5 casi).

## Qualità

- Null nel clean: `redattore_pronuncia` 25.711, `relatore_pronuncia` 59,
  `id_massima` 27, `data_decisione` 3, `dispositivo` 1, e vari campi
  giudice/relatore (1.962 su `presidente_*`).
- `esito` e `tipologia_giudizio` arrivano dalle massime; `parametri` e `norme`
  restano JSON (due liste indipendenti).
- `n_articoli_diversi` in `mart_relatore_esiti` esplode i soli parametri
  `Costituzione`; `mart_sentenze_per_articolo` esplode i parametri Costituzione
  per articolo (senza prodotto cartesiano con le norme).
- `mart_relatore_esiti` include `relatore_eletto_da` (8 relatori nulli);
  `mart_sentenze_complete_sintesi`: 46.776 righe, 22.428 sentenze, 130 relatori,
  2.192 pronunce illegittime distinte, 4.615 massime illegittime.

## Cautele

- Non fare il prodotto cartesiano `parametri × norme`: il clean compose resta
  a grano pronuncia × massima con JSON; per i singoli parametri usare i mart
  della massima o questo compose.
- `mart_relatore_esiti` esclude i relatori con <10 pronunce;
  `mart_sentenze_per_articolo` esclude gli articoli con <5 casi.

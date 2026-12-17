# Note tecniche — iter_costituzionale

## Fonte

- Compose `iter_costituzionale` (categoria normativa): mette in relazione le
  proposte di DDL costituzionale di Camera e Senato con le leggi di revisione
  promulgate.
- Raw: clean locale di `revisioni_costituzionali_per_articolo` (derivato da
  `italia-corpus.revisioni_costituzionali`, nessun download).
- Support external `open-politica`: `mart_atti` (DDL Camera/Senato con natura,
  stato e legge) e `mart_leggi_costituzionali` (leggi Camera → Normattiva),
  letti via `{support.*.path}`; nessun clean multi-anno open-politica.

## Struttura

- Clean: 2.763 righe, 27 colonne (partizione 2026; copertura 1947-2026).
- Mart: `mart_ddl_per_stato` (101 righe), `mart_funnel_conversione` (14),
  `mart_revisioni_con_iter` (29), `mart_iter_ddl` (2.763 righe, stesso grano
  del clean, 27 colonne).

## Grano e chiave

- Clean: una riga per DDL × revisione, chiave
  `[camera_o_senato, atto_num, rev_urn]` (0 duplicati). `rev_urn` è NULL
  (2.471 righe) quando il DDL non ha una revisione matchata: le proposte non
  matchate restano nel clean.
- Mart: `mart_ddl_per_stato` `[camera_o_senato, legislatura, stato]`;
  `mart_funnel_conversione` `[camera_o_senato, legislatura]`;
  `mart_revisioni_con_iter` `[rev_urn]`; `mart_iter_ddl`
  `[camera_o_senato, atto_num, rev_urn]`.

## Qualità

- Null nel clean: `stato` 840, `proponente` 71, `numero_legge`/`data_legge`/
  `urn_normattiva` 2.724-2.716, `rev_*` 2.471, `ddl_numero` 1.751,
  `urn_camera` 2.506, `gu_pubblicazione` 2.506.
- Join tri-tier: `high` = chiavi strutturate (URN Camera o data+numero reale),
  `medium` = titolo; `ha_legge` = 1 solo su `join_tier = 'high'`. I sibling di
  un testo unificato restano nel clean ma non contano come "diventati legge"
  nei mart di sintesi.
- `n_leggi_distinte` evita il doppio conteggio degli stessi sibling.

## Cautele

- I mart di sintesi trattano `ha_legge` come verità (join high): usare
  `mart_iter_ddl` per l'elenco riga per riga e `join_tier` per distinguere
  high/medium.
- `stato` può essere NULL (840 righe): `mart_ddl_per_stato` include anche il
  gruppo NULL; non assumere stato sempre valorizzato.
- La copertura dipende dalle legislature presenti in `open-politica`
  (XIII-XIX); `rev_urn` NULL non significa atto mancante, solo nessun match.

# Note tecniche — atti_promovimento_corte_costituzionale

## Fonte

- Atti di promovimento **pendenti** davanti alla Corte costituzionale, dal
  portale open data della Corte: ordinanze, ricorsi e conflitti tra enti/poteri
  ancora in attesa di decisione.
- È uno snapshot (non una serie storica): la fonte pubblica solo i registri dei
  giudizi pendenti (2024-2026). Estratto da
  `scripts/importa-corte-costituzionale.py` in `atti-promovimento.parquet`.

## Struttura

- Clean: 904 righe, 11 colonne (`tipo`, `anno`, `numero_atto`, `numero_parte`,
  `parametro_articolo`, `parametro_comma`, `norma_descrizione`, `norma_numero`,
  `norma_articolo`, `norme_str`, `n_norme`; partizione 2026).
- Mart: `mart_parametri_per_annuale` (86 righe),
  `mart_tipi_giudizio_per_annuale` (10 righe), `mart_atti_promovimento`
  (904 righe, lookup/dettaglio per la pagina Articolo).

## Grano e chiave

- Clean: una riga per atto × parte × parametro × comma, chiave
  `[tipo, anno, numero_atto, numero_parte, parametro_articolo,
  parametro_comma]` (0 duplicati).
- Mart: `mart_parametri_per_annuale` chiave `[anno, parametro_articolo]`;
  `mart_tipi_giudizio_per_annuale` chiave `[anno, tipo]`;
  `mart_atti_promovimento` chiave composita clean
  `[tipo, anno, numero_atto, numero_parte, parametro_articolo, parametro_comma]`.

## Qualità

- Null nel clean: `parametro_comma` 534, `norma_descrizione` 0,
  `norma_numero` 186, `norma_articolo` 40; le altre colonne 0.
- `parametro_comma` è parte della chiave naturale anche quando NULL (il
  parametro è stato evocato senza comma specificato).

## Cautele

- Il dataset è uno snapshot dei giudizi pendenti 2024-2026: non usarlo per
  serie storiche. Per il parametro storico usare le massime
  (`mart_massime_parametri`, 1956-2026).
- Un atto può avere più parti e più parametri: `n_atti_unici` nel mart evita
  di contare due volte lo stesso atto.

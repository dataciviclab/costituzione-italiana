# Note tecniche — pronunce_corte_costituzionale

## Fonte

- Pronunce della Corte costituzionale dal 1956, dal portale open data
  (`dati.cortecostituzionale.it`), estratte da `scripts/importa-pronunce.py`
  in `pronunce.parquet`.
- Contiene presidente, relatore, redattore, collegio, epigrafe, testo integrale
  (quando disponibile) e dispositivo.

## Struttura

- Clean: 22.453 righe, 13 colonne (partizione 2026; copertura 1956-2026).
- Mart: `mart_relatore_per_annuale` (955), `mart_collegio_composizione` (84),
  `mart_pronunce` (22.453), `mart_pronunce_testi` (22.453).

## Grano e chiave

- Clean: una riga per pronuncia, chiave `[anno_pronuncia, numero_pronuncia]`
  (0 duplicati, 0 null).
- Mart: `mart_relatore_per_annuale` `[anno_pronuncia, relatore_pronuncia]`;
  `mart_collegio_composizione` `[presidente]`; `mart_pronunce` e
  `mart_pronunce_testi` `[anno_pronuncia, numero_pronuncia]`.

## Qualità

- Null nel clean: `relatore_pronuncia` 48, `redattore_pronuncia` 14.080,
  `data_decisione` 3, `testo` 10.236, `dispositivo` 1; le altre 0.
- `collegio` è valorizzato su tutte le 22.453 pronunce; `testo` è presente per
  12.217 pronunce (54,4%, tutto il disponibile upstream); il dispositivo è
  presente salvo 1 riga nello snapshot locale.

## Mart leggeri

- `mart_pronunce` (10 colonne) è il contratto metadati per nodi/archi e
  ricerca: esclude `epigrafe`, `testo` e `dispositivo`.
- `mart_pronunce_testi` (5 colonne) è il payload testi: `ecli`, `testo`,
  `dispositivo`, senza `epigrafe` e senza metadati già in `mart_pronunce`.
- Il testo completo resta nel clean; i due mart sono additivi.

## Cautele

- `redattore_pronuncia` è quasi sempre NULL (14.080/22.453): non usarlo come
  chiave di join.
- `relatore_pronuncia` è NULL in 48 pronunce (35 nel 2026): `mart_relatore_per_annuale`
  le esclude (il relatore non è noto), mentre clean e `mart_pronunce` le
  conservano.
- `mart_collegio_composizione` raggruppa per `presidente` (solo righe con
  presidente non vuoto), non per collegio completo.

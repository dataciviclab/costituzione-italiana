# Note tecniche — revisioni_costituzionali

## Fonte

- Leggi costituzionali dal 1947 dalla collezione `italia-corpus` (Normattiva):
  compose sul mart IC `mart_revisioni_costituzionali` (support external
  `repo: italia-corpus`, `slug: revisioni_costituzionali`, `layer: mart`).
- L'estrazione degli articoli modificati vive in `italia-corpus`
  (`lab_tools.revisioni_costituzionali`): titolo con pattern espliciti
  (`Modifica all'articolo N`, `Modificazioni agli articoli …`, `Revisione
  dell'articolo N`, `titolo V`) e fallback sul corpo (`## Art. N.` con keyword
  di modifica e link `#art_N`).
- Include revisioni, statuti speciali e altre leggi costituzionali, con URN,
  data, titolo, articoli modificati e tipo.

## Struttura

- Clean: 50 righe, 7 colonne (`urn`, `codice_redazionale`, `data`, `titolo`,
  `articoli_modificati`, `n_articoli`, `tipo`; partizione 2026; copertura
  1948-2023, con 3 leggi pre-costituzionali del 1947 classificate dalla fonte
  come leggi costituzionali).
- Mart: `mart_revisioni_per_articolo` (40 righe).

## Grano e chiave

- Clean: una riga per legge, chiave `[urn]` (0 duplicati, 0 null).
- Mart: `mart_revisioni_per_articolo` chiave `[articolo]`: una riga per
  articolo della Costituzione modificato, con `n_modifiche`.

## Qualità

- Nessun valore null nel clean.
- `articoli_modificati` è la lista degli articoli toccati dalla revisione;
  `n_articoli` il loro conteggio; `tipo` distingue revisione, statuto
  speciale e altra legge costituzionale.

## Cautele

- `time_coverage` dichiara 1948-2023 ma lo snapshot contiene anche 3 leggi del
  1947 (pre-costituzionali classificate come leggi costituzionali).
- `mart_revisioni_per_articolo` conta le revisioni per articolo modificato, non
  le proposte DDL: per l'iter parlamentare usare `iter_costituzionale`.
- Il contratto dati dipende dal publish del mart IC: fino al nuovo registry di
  `italia-corpus`, il support external di questo compose non è risolvibile.

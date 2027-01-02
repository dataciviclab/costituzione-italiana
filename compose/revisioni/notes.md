# Note tecniche — revisioni_costituzionali_per_articolo

## Fonte

- Derivazione di `italia-corpus.revisioni_costituzionali` (Normattiva, pubblico
  dominio con menzione della fonte): compose sul mart IC
  `mart_revisioni_costituzionali` (support external `repo: italia-corpus`,
  `slug: revisioni_costituzionali`, `layer: mart`).
- Lo slug canonico `revisioni_costituzionali` è di `italia-corpus`; qui lo slug
  è distinto e il prodotto proprio è il mart `mart_revisioni_per_articolo`.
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
  1947-02-21 … 2026-05-18, con 3 leggi pre-costituzionali del 1947 e 2 leggi
  del 2026 classificate dalla fonte come leggi costituzionali).
- Mart: `mart_revisioni_per_articolo` (40 righe), `mart_revisioni_elenco`
  (50 righe, lookup/dimensione per le pagine Revisioni e Articolo).

## Grano e chiave

- Clean: una riga per legge, chiave `[urn]` (0 duplicati, 0 null).
- Mart: `mart_revisioni_per_articolo` chiave `[articolo]`: una riga per
  articolo della Costituzione modificato, con `n_modifiche`;
  `mart_revisioni_elenco` chiave `[urn]` (proiezione 1:1 del clean).

## Qualità

- Nessun valore null nel clean.
- `articoli_modificati` è la lista degli articoli toccati dalla revisione;
  `n_articoli` il loro conteggio; `tipo` distingue revisione, statuto
  speciale e altra legge costituzionale.

## Cautele

- Lo snapshot copre 1947-2026 e include 3 leggi del 1947 (pre-costituzionali
  classificate come leggi costituzionali) e 2 leggi del 2026 (statuti
  speciali, `26G00030` e `26G00115`): filtrare `tipo`/`data` per le revisioni
  del dopoguerra.
- `mart_revisioni_per_articolo` conta le revisioni per articolo modificato, non
  le proposte DDL: per l'iter parlamentare usare `iter_costituzionale`.
- Il support external dipende dal mart pubblicato e dal registry di
  `italia-corpus` (`revisioni_costituzionali`): aggiornare il registry prima di
  un run del compose su un ambiente che non lo ha ancora.

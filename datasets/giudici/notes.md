# Note tecniche — giudici_corte_costituzionale

## Fonte

- Anagrafica ufficiale dei giudici costituzionali dal portale open data della
  Corte, estratta da `scripts/importa-giudici.py` in `giudici.parquet`.
- Include 136 voci come nell'anagrafica ufficiale, comprese 11 voci collettive.

## Struttura

- Clean: 136 righe, 9 colonne (`nome_cognome`, `cognome`, `nome`, `titolo`,
  `eletto_da`, `data_nomina`, `data_giuramento`, `data_cessazione`,
  `nota_biografica`).
- Mart: `mart_giudici_per_origine` (6 righe).

## Grano e chiave

- Clean: una riga per voce anagrafica, chiave `[nome_cognome]` (0 duplicati,
  0 null).
- Mart: `mart_giudici_per_origine` chiave `[eletto_da]` (solo righe con
  `eletto_da` non vuoto).

## Qualità

- Null nel clean: `nome` 15, `titolo` 84, `eletto_da` 11, `data_nomina` 4,
  `data_giuramento` 4, `data_cessazione` 44, `nota_biografica` 15.
- `data_cessazione` è valorizzata solo per i giudici cessati; le voci
  collettive spiegano parte dei null su nome/titolo.

## Cautele

- `mart_giudici_per_origine` esclude le 11 righe con `eletto_da` nullo: i
  totali del mart non coprono l'intera anagrafica.
- Per join con pronunce usare il nome normalizzato/`relatore_pronuncia`;
  tenere conto delle voci collettive.

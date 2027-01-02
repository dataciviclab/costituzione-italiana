# Modello dati

Grain, chiavi e limiti dei dataset. Per l'accesso: README.

## Dataset

| Slug | Grain | Chiave | Copertura |
|---|---|---|---|
| `articoli_costituzione` | 1 riga per articolo/disposizione | `parte, disposizione, articolo` | 139 articoli + 18 transitorie |
| `pronunce_corte_costituzionale` | 1 riga per pronuncia | `anno_pronuncia, numero_pronuncia` | 1956-2026, 22.428 |
| `massime_corte_costituzionale` | 1 riga per massima | `id_massima` | 1956-2026, 46.759 |
| `giudici_corte_costituzionale` | 1 riga per voce anagrafica | `nome_cognome` | 137 voci (incluse 11 collettive) |
| `citazioni_costituzionali` (compose) | 1 riga per atto × articolo | `fonte_filename, articolo` | 4.815 atti, 10.087 coppie (mart IC) |
| `revisioni_costituzionali_per_articolo` (compose, derivazione di `italia-corpus.revisioni_costituzionali`) | 1 riga per legge | `urn` | 50 leggi costituzionali, 1947-2026 (mart IC) |
| `atti_promovimento_corte_costituzionale` | 1 riga per atto × parte × parametro × comma | `tipo, anno, numero_atto, numero_parte, parametro_articolo, parametro_comma` | snapshot pendenti 2024-2026, 904 |
| `sentenze_complete` (compose) | 1 riga per pronuncia × massima | `anno_pronuncia, numero_pronuncia, id_massima` | 46.776 |
| `iter_costituzionale` (compose) | 1 riga per DDL × revisione | `camera_o_senato, atto_num, rev_urn` | legislature XIII-XIX |

## Massime: due liste indipendenti

La fonte espone per ogni massima due liste **non accoppiate**:
`parametri` (articoli della Costituzione evocati) e `norme` (disposizioni
impugnate). Nel clean restano JSON:

```
massime_corte_costituzionale.clean
  id_massima, anno_pronuncia, numero_pronuncia, esito, titolo, testo,
  parametri (JSON), norme (JSON), n_parametri, n_norme
```

Le tabelle piatte sono nei mart, una riga per elemento:

- `mart_massime_parametri` — 112.322 righe (massima × parametro, dopo dedup esatti)
- `mart_massime_norme` — 86.746 righe (massima × norma, dopo dedup esatti)

Non fare il prodotto cartesiano delle due liste: era il bug storico
(267.546 righe da 46.665 massime, 6.276 massime perse).

## Pronunce

`collegio` ed `epigrafe` sono valorizzati per tutte le 22.428 pronunce;
`testo` (motivazione) per 12.196 (54,4%, tutto il disponibile upstream).
Il dispositivo è sempre presente.

## Atti pendenti

La fonte open data pubblica solo i **registri dei giudizi pendenti**
(ordinanze, ricorsi, conflitti tra enti, conflitti tra poteri), non la
serie storica degli atti di promovimento. Il dataset è uno snapshot
2024-2026: non usarlo per serie storiche. Per il parametro storico usare
le massime (`mart_massime_parametri`, 1956-2026).

## Limiti dichiarati

- **Citazioni**: solo le 19 collezioni di italia-corpus (4.815 atti), non
  tutte le leggi ordinarie. `peso` = occorrenze della stessa citazione.
- **Esito**: derivato dal testo della massima (regex), non un campo della
  fonte; circa un quarto resta `altro`.
- **Giudici**: 137 voci come nell'anagrafica ufficiale, incluse 11 voci
  collettive presenti a monte; 11 voci hanno `eletto_da` nullo e `Corte dei
  Conti`/`Corte dei conti` è normalizzato nel clean.
- **Iter**: legislature XIII-XIX, limite delle fonti open-politica.

## Contratto per i consumer

Per analisi sull'articolo evocato usare `mart_massime_parametri`,
`mart_parametri_per_annuale` o `mart_massime_esiti_per_articolo`; per le
norme impugnate `mart_massime_norme`. Il clean `massime` è la tabella
canonica della massima (testo, esito, liste JSON), non una tabella piatta
parametro/norma.

### Dashboard MART-first

Le pagine della dashboard leggono solo MART. I mart di lookup/dimensione
sono proiezioni 1:1 del clean, condivise come contratto stabile:

- `mart_articoli` — 157 righe, chiave `(parte, disposizione, articolo)`;
  18 disposizioni transitorie hanno `articolo` NULL.
- `mart_atti_promovimento` — 904 righe, chiave `(tipo, anno, numero_atto,
  numero_parte, parametro_articolo, parametro_comma)`.
- `mart_revisioni_elenco` — 50 righe, chiave `urn`.
- `mart_citazioni` — 10.087 righe, chiave `(fonte_filename, articolo)`;
  la pagina Citazioni aggrega per anno/tipo/KPI da qui.
- `mart_giudici` — 137 righe, chiave `nome_cognome`, senza `nota_biografica`.

MART analitici della dashboard:

- `mart_esiti` — 6 righe (`esito × n_massime`) sull'intero clean massime
  (46.759), incluse le 20 massime senza `tipologia_giudizio`.
- `mart_massime_esiti_per_articolo` — 681 righe (`parametro_articolo × esito`);
  `n_massime = COUNT(DISTINCT id_massima)`, solo parametri con
  `descrizione = 'Costituzione'` (evita collisioni con leggi/statuti).
- `mart_sentenze_complete_sintesi` — 1 riga (`n_righe`, `n_sentenze`,
  `n_relatori`, `n_sentenze_illegittime`, `n_massime_illegittime`);
  KPI “Pronunce illegittime” = 2.192 pronunce distinte.
- `mart_relatore_esiti` — top relatori (`n_pronunce >= 10`), 121 righe,
  con `relatore_eletto_da` (8 relatori nulli); non usare per i totali.

### Mart snelli per consumer di grafo/testi

- `mart_pronunce` — una riga per pronuncia (`anno_pronuncia, numero_pronuncia`),
  metadati (ECLI, tipo, date, relatore, presidente, redattore, collegio) senza
  `epigrafe`/`testo`/`dispositivo`.
- `mart_pronunce_testi` — una riga per pronuncia con `ecli`, `testo` e
  `dispositivo` (payload testi, senza `epigrafe`).
- `mart_massime_preview` — una riga per massima (`id_massima`) con
  `testo_preview` ≤600 char, `esito`, `titolo` e il primo elemento di
  `parametri`/`norme` già estratto (non un prodotto cartesiano tra le liste).

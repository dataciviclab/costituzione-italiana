-- MART: scheda leggera della massima (anteprima testo ≤600 char + primo
-- parametro/norma della lista)
--
-- Contratto per i consumer che espongono massime in ricerca/query senza
-- leggere il clean JSON (~20 MB): una riga per massima (PK `id_massima`),
-- `testo_preview` troncato a 600 char, il primo elemento di `parametri` e
-- `norme` già estratto (non è un prodotto cartesiano tra le due liste — la
-- tabella completa per singolo parametro/norma resta
-- `mart_massime_parametri`/`mart_massime_norme`).

SELECT
    id_massima,
    anno_pronuncia,
    numero_pronuncia,
    tipologia_pronuncia,
    esito,
    titolo,
    LEFT(COALESCE(testo, ''), 600) AS testo_preview,
    json_extract_string(parametri, '$[0].codice') AS parametro_codice,
    json_extract_string(parametri, '$[0].descrizione') AS parametro_descrizione,
    TRY_CAST(json_extract_string(parametri, '$[0].articolo') AS INTEGER) AS parametro_articolo,
    json_extract_string(parametri, '$[0].comma') AS parametro_comma,
    json_extract_string(norme, '$[0].descrizione') AS norma_descrizione,
    json_extract_string(norme, '$[0].numero') AS norma_numero,
    json_extract_string(norme, '$[0].data') AS norma_data,
    json_extract_string(norme, '$[0].articolo') AS norma_articolo,
    json_extract_string(norme, '$[0].comma') AS norma_comma
FROM clean_input
WHERE anno_pronuncia IS NOT NULL
  AND numero_pronuncia IS NOT NULL
ORDER BY anno_pronuncia, numero_pronuncia, id_massima

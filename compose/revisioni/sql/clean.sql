-- CLEAN: leggi di revisione costituzionale
--
-- Compose sul mart IC `mart_revisioni_costituzionali` (italia-corpus):
-- quali articoli della Costituzione sono stati modificati.

SELECT
    normalize_string(urn) AS urn,
    normalize_string(codice_redazionale) AS codice_redazionale,
    TRY_CAST(data AS DATE) AS data,
    normalize_string(titolo) AS titolo,
    COALESCE(TRY_CAST(articoli_modificati AS BIGINT[]), []) AS articoli_modificati,
    CAST(n_articoli AS INTEGER) AS n_articoli,
    normalize_string(tipo) AS tipo
FROM read_parquet('{support.revisioni.mart.mart_revisioni_costituzionali}')

-- CLEAN: citazioni della Costituzione nella legislazione ordinaria
--
-- Compose sul mart IC `mart_citazioni_costituzionali` (italia-corpus):
-- archi con origine='costituzione' e bersaglio `costituzione:art:N`.
-- Il mart espone già `fonte_collezione` e `contesto`; `peso` è il numero di
-- occorrenze della stessa citazione nell'atto.

SELECT
    normalize_string(fonte_filename) AS fonte_filename,
    normalize_string(fonte_collezione) AS fonte_collezione,
    CAST(fonte_anno AS INTEGER) AS fonte_anno,
    normalize_string(fonte_tipo) AS fonte_tipo,
    CAST(articolo AS INTEGER) AS articolo,
    normalize_string(contesto) AS contesto,
    CAST(peso AS BIGINT) AS peso
FROM read_parquet('{support.citazioni.mart.mart_citazioni_costituzionali}')
WHERE articolo IS NOT NULL

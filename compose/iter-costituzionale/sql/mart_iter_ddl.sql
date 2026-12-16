-- MART: proposta DDL costituzionale × revisione promulgata
--
-- Contratto consumer per legal-graph (nodi `itercost:*` ed edge
-- `proposta_cost`/`diventa_revisione`): stessa riga del clean, esposta come
-- mart slim invece di far leggere il clean del compose.
SELECT
    camera_o_senato,
    atto_num,
    atto_uri,
    titolo,
    data_presentazione,
    legislatura,
    stato,
    proponente,
    numero_legge,
    data_legge,
    urn_normattiva,
    natura,
    ddl_numero,
    rev_urn,
    rev_data,
    rev_codice,
    rev_titolo,
    rev_articoli,
    rev_n_articoli,
    rev_tipo,
    urn_camera,
    gu_pubblicazione,
    join_method,
    join_quality,
    join_tier,
    ha_legge,
    stato_avanzato
FROM clean_input
ORDER BY camera_o_senato, atto_num, rev_urn

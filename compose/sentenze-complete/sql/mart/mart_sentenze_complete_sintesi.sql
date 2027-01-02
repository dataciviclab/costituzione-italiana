-- MART: sintesi di sentenze_complete (una riga)
-- n_righe = pronuncia × massima; n_sentenze = pronunce distinte;
-- illegittime: distinte per pronuncia (KPI) e per massima (dettaglio).
SELECT
    COUNT(*) AS n_righe,
    COUNT(DISTINCT (anno_pronuncia, numero_pronuncia)) AS n_sentenze,
    COUNT(DISTINCT relatore_pronuncia) AS n_relatori,
    COUNT(DISTINCT CASE
        WHEN esito = 'illegittimo' THEN (anno_pronuncia, numero_pronuncia)
    END) AS n_sentenze_illegittime,
    COUNT(CASE WHEN esito = 'illegittimo' THEN 1 END) AS n_massime_illegittime
FROM clean_input

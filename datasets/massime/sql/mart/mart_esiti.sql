-- MART: distribuzione delle massime per esito (tutte le 46.665 massime)
SELECT
    esito,
    COUNT(*) AS n_massime
FROM clean_input
GROUP BY esito
ORDER BY n_massime DESC, esito

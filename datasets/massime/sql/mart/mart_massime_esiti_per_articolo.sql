-- MART: massime distinte per articolo costituzionale × esito
-- Una massima può evocare più parametri/commi: si conta DISTINCT id_massima.
-- Solo parametri della Costituzione (esclude statuti, CEDU, leggi, ecc.).
WITH parametri AS (
    SELECT
        m.id_massima,
        m.esito,
        TRY_CAST(json_extract_string(p.value, '$.articolo') AS INTEGER) AS parametro_articolo,
        json_extract_string(p.value, '$.descrizione') AS parametro_descrizione
    FROM clean_input m,
         json_each(m.parametri) AS p
)
SELECT
    parametro_articolo,
    esito,
    COUNT(DISTINCT id_massima) AS n_massime
FROM parametri
WHERE parametro_articolo IS NOT NULL
  AND parametro_descrizione = 'Costituzione'
GROUP BY parametro_articolo, esito
ORDER BY parametro_articolo, n_massime DESC, esito

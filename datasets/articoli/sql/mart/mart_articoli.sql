-- MART: articoli e disposizioni della Costituzione (lookup/dimensione)
-- 157 righe: 139 articoli + 18 disposizioni transitorie (articolo NULL).
SELECT
    articolo,
    disposizione,
    parte,
    titolo,
    sezione,
    heading,
    testo,
    commi
FROM clean_input
ORDER BY parte, COALESCE(articolo, 9999), disposizione

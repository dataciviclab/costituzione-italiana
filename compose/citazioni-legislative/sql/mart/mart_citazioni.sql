-- MART: citazioni della Costituzione nella legislazione (lookup/dettaglio)
-- Una riga per atto × articolo, con il peso delle occorrenze.
SELECT
    fonte_filename,
    fonte_collezione,
    fonte_anno,
    fonte_tipo,
    articolo,
    contesto,
    peso
FROM clean_input
ORDER BY fonte_anno, fonte_filename, articolo

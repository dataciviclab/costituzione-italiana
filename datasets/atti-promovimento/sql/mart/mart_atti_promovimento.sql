-- MART: atti di promovimento pendenti (lookup/dettaglio per articolo)
-- Una riga per atto × parte × parametro × comma (snapshot 2024-2026).
SELECT
    tipo,
    anno,
    numero_atto,
    numero_parte,
    parametro_articolo,
    parametro_comma,
    norma_descrizione,
    norma_numero,
    norma_articolo,
    norme_str,
    n_norme
FROM clean_input
ORDER BY anno, numero_atto, tipo, numero_parte, parametro_articolo, parametro_comma

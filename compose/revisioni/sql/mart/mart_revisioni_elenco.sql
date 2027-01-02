-- MART: elenco delle 50 leggi costituzionali (lookup per pagina Revisioni e Articolo)
SELECT
    urn,
    codice_redazionale,
    data,
    titolo,
    articoli_modificati,
    n_articoli,
    tipo
FROM clean_input
ORDER BY data, urn

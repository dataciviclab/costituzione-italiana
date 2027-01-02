-- MART: anagrafica giudici costituzionali senza nota biografica (lookup)
-- 136 righe, incluse le 11 voci con eletto_da non valorizzato.
SELECT
    nome_cognome,
    cognome,
    nome,
    titolo,
    eletto_da,
    data_nomina,
    data_giuramento,
    data_cessazione
FROM clean_input
ORDER BY nome_cognome

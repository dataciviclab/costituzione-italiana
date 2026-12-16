-- MART: metadati delle pronunce (una riga per pronuncia, senza payload testo)
--
-- Contratto leggero per i consumer che costruiscono nodi, archi e ricerca
-- sulle pronunce (legal-graph): tiene chiave, ECLI, tipo, date, relatore,
-- presidente, redattore e collegio; esclude `epigrafe`, `testo` e
-- `dispositivo` (~94 MB su 98 MB del clean). Il testo completo vive in
-- `mart_pronunce_testi` e nel clean.

SELECT
    anno_pronuncia,
    numero_pronuncia,
    ecli,
    tipologia_pronuncia,
    data_decisione,
    data_deposito,
    presidente,
    relatore_pronuncia,
    redattore_pronuncia,
    collegio
FROM clean_input
WHERE anno_pronuncia IS NOT NULL
  AND numero_pronuncia IS NOT NULL
ORDER BY anno_pronuncia, numero_pronuncia

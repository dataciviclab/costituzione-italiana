-- MART: testo e dispositivo delle pronunce (una riga per pronuncia)
--
-- Payload per i consumer dei testi (legal-texts): chiave + ECLI + `testo` +
-- `dispositivo`, senza `epigrafe` (~17 MB) e metadati già esposti da
-- `mart_pronunce`. Stesso grano del clean.

SELECT
    anno_pronuncia,
    numero_pronuncia,
    ecli,
    testo,
    dispositivo
FROM clean_input
WHERE anno_pronuncia IS NOT NULL
  AND numero_pronuncia IS NOT NULL
ORDER BY anno_pronuncia, numero_pronuncia

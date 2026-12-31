-- EMEA checks: fail the job if a global product carries Art. 9 data or an erased subject,
-- or if any transfer register entry is self-approved.
SELECT assert_true(n = 0, concat(n, ' special-category columns tagged in emea_global'))
FROM (SELECT count(*) AS n FROM system.information_schema.column_tags
      WHERE catalog_name = '${emea_catalog}' AND schema_name = 'emea_global' AND tag_name = 'gdpr_col' AND tag_value = 'special');
SELECT assert_true(n = 0, concat(n, ' diagnosis columns present in emea_global'))
FROM (SELECT count(*) AS n FROM system.information_schema.columns
      WHERE table_catalog = '${emea_catalog}' AND table_schema = 'emea_global' AND column_name = 'diagnosis');
SELECT assert_true(n = 0, concat(n, ' erased subjects still present in the pseudonymised product'))
FROM (SELECT count(*) AS n
      FROM ${emea_catalog}.emea_global.health_claims_pseudo p
      JOIN (SELECT sha2(concat(k.pepper, e.customer_id), 256) AS h
            FROM ${emea_catalog}.emea_privacy.erasure_requests e
            CROSS JOIN (SELECT max(pepper) AS pepper FROM ${catalog}.security.pseudonymisation_keys WHERE active) k) x
        ON p.customer_id_h = x.h);
SELECT assert_true(n = 0, concat(n, ' self-approved transfer register entries'))
FROM (SELECT count(*) AS n FROM ${catalog}.security.gdpr_transfer_register WHERE approved_by = requested_by);

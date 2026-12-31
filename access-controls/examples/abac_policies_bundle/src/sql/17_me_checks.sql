-- Middle East checks: nothing for another country or sector reached Silver or the group products.
SELECT assert_true(n = 0, concat(n, ' Silver rows booked outside ${me_country} or outside banking'))
FROM (SELECT count(*) AS n FROM ${me_catalog}.me_silver.transactions
      WHERE booking_country <> '${me_country}' OR data_domain <> 'banking');
SELECT assert_true(n = 0, concat(n, ' merchant columns present in me_group'))
FROM (SELECT count(*) AS n FROM system.information_schema.columns
      WHERE table_catalog = '${me_catalog}' AND table_schema = 'me_group' AND column_name = 'merchant_name');
SELECT assert_true(n = 0, concat(n, ' self-approved or unreferenced approved flows'))
FROM (SELECT count(*) AS n FROM ${me_catalog}.me_gov.approved_flows
      WHERE approved_by = requested_by OR regulator_ref IS NULL);
SELECT count(*) AS quarantined_records FROM ${me_catalog}.me_quarantine.residency_mismatch;

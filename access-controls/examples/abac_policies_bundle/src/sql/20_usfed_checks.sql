-- US federal checks.
SELECT assert_true(n = 0, concat(n, ' identifier columns present in usfed_vendor'))
FROM (SELECT count(*) AS n FROM system.information_schema.columns
      WHERE table_catalog = '${usfed_catalog}' AND table_schema = 'usfed_vendor'
        AND column_name IN ('member_id', 'claim_id', 'birth_date', 'zip', 'service_date'));
SELECT assert_true(n = 0, concat(n, ' vendors tied to a country of concern are marked allowed'))
FROM (SELECT count(*) AS n FROM ${usfed_catalog}.usfed_gov.vendor_access_status v
      JOIN ${usfed_catalog}.usfed_gov.countries_of_concern c ON c.country_code IN (v.country, v.parent_country)
      WHERE v.allowed);
SELECT data_category, us_persons, threshold, over_threshold FROM ${usfed_catalog}.usfed_gov.bulk_inventory;
SELECT vendor, country, parent_country, bulk_restricted, cisa_attested, allowed FROM ${usfed_catalog}.usfed_gov.vendor_access_status;

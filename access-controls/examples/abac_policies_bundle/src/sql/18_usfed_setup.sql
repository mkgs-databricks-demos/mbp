-- US federal DOJ gate prerequisites: schemas, reference tables (countries of concern, bulk thresholds),
-- vendor registry and a policy_partition entry for the new reg_doj regime.
CREATE SCHEMA IF NOT EXISTS ${usfed_catalog}.usfed_landing COMMENT 'US landing files';
CREATE VOLUME IF NOT EXISTS ${usfed_catalog}.usfed_landing.files;
CREATE SCHEMA IF NOT EXISTS ${usfed_catalog}.usfed_bronze;
CREATE SCHEMA IF NOT EXISTS ${usfed_catalog}.usfed_silver;
CREATE SCHEMA IF NOT EXISTS ${usfed_catalog}.usfed_vendor COMMENT 'De-identified products for approved vendors';
CREATE SCHEMA IF NOT EXISTS ${usfed_catalog}.usfed_gov COMMENT 'DOJ reference data, vendor registry, inventory and vendor status';
ALTER SCHEMA ${usfed_catalog}.usfed_silver SET TAGS ('reg_hipaa' = 'phi');
ALTER SCHEMA ${usfed_catalog}.usfed_vendor SET TAGS ('reg_doj' = 'vendor_product');
CREATE OR REPLACE TABLE ${usfed_catalog}.usfed_gov.countries_of_concern (country_code STRING NOT NULL, name STRING NOT NULL, source STRING NOT NULL);
INSERT INTO ${usfed_catalog}.usfed_gov.countries_of_concern VALUES
  ('CN', 'China', '28 CFR 202.211'), ('HK', 'Hong Kong', '28 CFR 202.211'), ('MO', 'Macau', '28 CFR 202.211'),
  ('CU', 'Cuba', '28 CFR 202.211'), ('IR', 'Iran', '28 CFR 202.211'), ('KP', 'North Korea', '28 CFR 202.211'),
  ('RU', 'Russia', '28 CFR 202.211'), ('VE', 'Venezuela', '28 CFR 202.211');
CREATE OR REPLACE TABLE ${usfed_catalog}.usfed_gov.bulk_thresholds (data_category STRING NOT NULL, threshold BIGINT NOT NULL, unit STRING NOT NULL, source STRING NOT NULL)
COMMENT 'Bulk thresholds over the preceding 12 months; verify against the current rule text before relying on them';
INSERT INTO ${usfed_catalog}.usfed_gov.bulk_thresholds VALUES
  ('human_genomic', 100, 'US persons', '28 CFR 202.205'), ('human_omic_other', 1000, 'US persons', '28 CFR 202.205'),
  ('biometric', 1000, 'US persons', '28 CFR 202.205'), ('precise_geolocation', 1000, 'US devices', '28 CFR 202.205'),
  ('personal_health', 10000, 'US persons', '28 CFR 202.205'), ('personal_financial', 10000, 'US persons', '28 CFR 202.205'),
  ('covered_identifiers', 100000, 'US persons', '28 CFR 202.205');
CREATE TABLE IF NOT EXISTS ${usfed_catalog}.usfed_gov.vendor_registry (
  vendor STRING NOT NULL, principal STRING NOT NULL, country STRING NOT NULL, parent_country STRING NOT NULL,
  contract_ref STRING, baa_ref STRING, cisa_attested BOOLEAN, requested_by STRING NOT NULL, approved_by STRING)
COMMENT 'Vendor principals with country, ultimate parent country, contract, BAA and CISA attestation';
DELETE FROM ${usfed_catalog}.usfed_gov.vendor_registry WHERE vendor LIKE 'demo-%';
INSERT INTO ${usfed_catalog}.usfed_gov.vendor_registry VALUES
  ('demo-claims-vendor', 'demo-claims-vendor-sp', 'IN', 'IN', 'MSA-DEMO-01', 'BAA-DEMO-01', false, 'vendor-mgmt', 'privacy-counsel'),
  ('demo-analytics-vendor', 'demo-analytics-vendor-sp', 'SG', 'CN', 'MSA-DEMO-02', 'BAA-DEMO-02', false, 'vendor-mgmt', 'privacy-counsel');
MERGE INTO ${catalog}.security.policy_partition t
USING (SELECT array('reg_doj') AS regimes, 'doj_vendor_gate_rows' AS row_filter_policy, 'single regime (US federal bundle)' AS notes) s
ON t.regimes = s.regimes
WHEN NOT MATCHED THEN INSERT (regimes, row_filter_policy, notes) VALUES (s.regimes, s.row_filter_policy, s.notes);
GRANT USE SCHEMA, SELECT ON SCHEMA ${usfed_catalog}.usfed_gov TO `${pipeline_principal}`;
GRANT MODIFY ON TABLE ${usfed_catalog}.usfed_gov.vendor_registry TO `${governance_group}`;
GRANT READ VOLUME, WRITE VOLUME ON VOLUME ${usfed_catalog}.usfed_landing.files TO `${pipeline_principal}`;

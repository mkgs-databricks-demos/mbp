-- Runs after the pipeline (the gate reads usfed_gov.vendor_access_status).
-- 1. DOJ vendor gate on de-identified vendor products; WHEN excludes every other row-filter regime.
CREATE OR REPLACE FUNCTION ${usfed_catalog}.usfed_gov.doj_vendor_gate()
RETURNS BOOLEAN
RETURN EXISTS (SELECT 1 FROM ${usfed_catalog}.usfed_gov.vendor_access_status v
               WHERE v.principal = session_user() AND v.allowed);
CREATE OR REPLACE POLICY doj_vendor_gate_rows
ON CATALOG ${usfed_catalog}
COMMENT 'DOJ Data Security Program (28 CFR 202): vendor products only for vendors not tied to countries of concern'
ROW FILTER ${usfed_catalog}.usfed_gov.doj_vendor_gate
TO `account users`
EXCEPT `${governance_group}`, `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_doj', 'vendor_product')
 AND NOT has_tag('reg_hipaa') AND NOT has_tag('reg_itar') AND NOT has_tag('reg_gdpr')
 AND NOT has_tag('reg_dora') AND NOT has_tag('reg_tx_sb1188') AND NOT has_tag('reg_tx_genomic');
-- 2. Column tags on Silver so the existing HIPAA policies bind to it.
ALTER MATERIALIZED VIEW ${usfed_catalog}.usfed_silver.claims ALTER COLUMN member_id SET TAGS ('entity_key' = 'patient_id', 'hipaa_phi' = 'identifier');
ALTER MATERIALIZED VIEW ${usfed_catalog}.usfed_silver.claims ALTER COLUMN birth_date SET TAGS ('hipaa_phi' = 'age');
ALTER MATERIALIZED VIEW ${usfed_catalog}.usfed_silver.claims ALTER COLUMN zip SET TAGS ('hipaa_phi' = 'demographic');
ALTER MATERIALIZED VIEW ${usfed_catalog}.usfed_silver.claims ALTER COLUMN record SET TAGS ('hipaa_phi' = 'clinical');
ALTER MATERIALIZED VIEW ${usfed_catalog}.usfed_silver.claims ALTER COLUMN paid_amount SET TAGS ('hipaa_phi' = 'billing');

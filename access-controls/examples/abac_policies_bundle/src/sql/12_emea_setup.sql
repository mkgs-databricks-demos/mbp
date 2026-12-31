-- EMEA transfer gate prerequisites. Silver and global schemas carry reg_gdpr=eu, so the existing
-- GDPR transfer gate (now also reading security.gdpr_transfer_register) and masks apply to them.
CREATE SCHEMA IF NOT EXISTS ${emea_catalog}.emea_landing COMMENT 'EU landing files';
CREATE VOLUME IF NOT EXISTS ${emea_catalog}.emea_landing.files;
CREATE SCHEMA IF NOT EXISTS ${emea_catalog}.emea_bronze COMMENT 'Raw EU claims (VARIANT) and archive';
CREATE SCHEMA IF NOT EXISTS ${emea_catalog}.emea_silver COMMENT 'Typed EU claims; EU workspaces only';
CREATE SCHEMA IF NOT EXISTS ${emea_catalog}.emea_global COMMENT 'Pseudonymised and aggregate products for gated third-country access';
CREATE SCHEMA IF NOT EXISTS ${emea_catalog}.emea_reporting COMMENT 'Anonymised aggregates (no reg_gdpr tag); Legal confirms anonymisation before sharing';
CREATE SCHEMA IF NOT EXISTS ${emea_catalog}.emea_privacy COMMENT 'Erasure register (Privacy team)';
ALTER SCHEMA ${emea_catalog}.emea_silver SET TAGS ('reg_gdpr' = 'eu');
ALTER SCHEMA ${emea_catalog}.emea_global SET TAGS ('reg_gdpr' = 'eu');
CREATE TABLE IF NOT EXISTS ${emea_catalog}.emea_privacy.erasure_requests (
  customer_id STRING NOT NULL, requested_on DATE NOT NULL, dsr_ref STRING NOT NULL)
COMMENT 'Subjects to erase from Silver and both products on the next refresh';
DELETE FROM ${catalog}.security.gdpr_transfer_register WHERE entity IN ('demo-us-analytics', 'demo-in-support', 'demo-uk-actuarial');
INSERT INTO ${catalog}.security.gdpr_transfer_register VALUES
  ('demo-us-analytics', 'US', 'dpf',      'TIA-DEMO-01', DATE'2027-12-31', 'emea-data-owner', 'privacy-counsel'),
  ('demo-in-support',   'IN', 'sccs',     'TIA-DEMO-02', DATE'2027-06-30', 'emea-data-owner', 'privacy-counsel'),
  ('demo-uk-actuarial', 'GB', 'adequacy', NULL,          DATE'2027-12-31', 'emea-data-owner', 'privacy-counsel');
GRANT USE SCHEMA, SELECT ON SCHEMA ${emea_catalog}.emea_privacy TO `${pipeline_principal}`;
GRANT MODIFY ON TABLE ${emea_catalog}.emea_privacy.erasure_requests TO `${governance_group}`;
GRANT READ VOLUME, WRITE VOLUME ON VOLUME ${emea_catalog}.emea_landing.files TO `${pipeline_principal}`;

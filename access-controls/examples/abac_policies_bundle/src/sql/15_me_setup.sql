-- Middle East in-country residency prerequisites for one country (me_catalog / me_residency).
CREATE SCHEMA IF NOT EXISTS ${me_catalog}.me_landing COMMENT 'In-country landing files';
CREATE VOLUME IF NOT EXISTS ${me_catalog}.me_landing.files;
CREATE SCHEMA IF NOT EXISTS ${me_catalog}.me_bronze;
CREATE SCHEMA IF NOT EXISTS ${me_catalog}.me_silver;
CREATE SCHEMA IF NOT EXISTS ${me_catalog}.me_quarantine COMMENT 'Records for another country or sector; never published';
CREATE SCHEMA IF NOT EXISTS ${me_catalog}.me_group COMMENT 'Pseudonymised and aggregate products for approved group flows';
CREATE SCHEMA IF NOT EXISTS ${me_catalog}.me_gov COMMENT 'Approved-flows register (Legal and regulator approvals)';
ALTER SCHEMA ${me_catalog}.me_bronze SET TAGS ('residency' = '${me_residency}', 'privacy' = 'pdpl_personal');
ALTER SCHEMA ${me_catalog}.me_silver SET TAGS ('residency' = '${me_residency}', 'privacy' = 'pdpl_personal');
ALTER SCHEMA ${me_catalog}.me_quarantine SET TAGS ('residency' = '${me_residency}', 'privacy' = 'pdpl_personal');
ALTER SCHEMA ${me_catalog}.me_group SET TAGS ('residency' = '${me_residency}', 'privacy' = 'pseudonymised');
CREATE TABLE IF NOT EXISTS ${me_catalog}.me_gov.approved_flows (
  flow_id STRING NOT NULL, entity STRING NOT NULL, country STRING NOT NULL, legal_basis STRING NOT NULL,
  regulator_ref STRING, valid_until DATE NOT NULL, requested_by STRING NOT NULL, approved_by STRING)
COMMENT 'One row per cross-border flow; approver must differ from requester';
CREATE TABLE IF NOT EXISTS ${me_catalog}.me_gov.principal_entity (principal STRING NOT NULL, entity STRING NOT NULL);
DELETE FROM ${me_catalog}.me_gov.approved_flows WHERE flow_id LIKE 'DEMO-%';
INSERT INTO ${me_catalog}.me_gov.approved_flows VALUES
  ('DEMO-01', 'demo-group-risk', 'AE', 'PDPL transfer condition', 'REG-DEMO-2291', DATE'2027-03-31', 'bank-data-owner', 'privacy-counsel');
GRANT USE SCHEMA, SELECT ON SCHEMA ${me_catalog}.me_gov TO `${pipeline_principal}`;
GRANT MODIFY ON TABLE ${me_catalog}.me_gov.approved_flows TO `${governance_group}`;
GRANT READ VOLUME, WRITE VOLUME ON VOLUME ${me_catalog}.me_landing.files TO `${pipeline_principal}`;

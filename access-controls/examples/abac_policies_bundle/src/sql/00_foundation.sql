-- Foundation: demo schemas, regime scope tags, security reference tables, partition matrix.
-- Prerequisite: governed tags in governed_tags.yml exist (account level) and you hold ASSIGN on them.
CREATE SCHEMA IF NOT EXISTS ${catalog}.security COMMENT 'Policy functions and entitlement tables (lock down)';
CREATE SCHEMA IF NOT EXISTS ${catalog}.genomics;
CREATE SCHEMA IF NOT EXISTS ${catalog}.engineering;
CREATE SCHEMA IF NOT EXISTS ${catalog}.tx_records;
CREATE SCHEMA IF NOT EXISTS ${catalog}.payments;
CREATE SCHEMA IF NOT EXISTS ${catalog}.crm_eu;
CREATE SCHEMA IF NOT EXISTS ${catalog}.clinical;
CREATE SCHEMA IF NOT EXISTS ${catalog}.clinical_tx;
CREATE SCHEMA IF NOT EXISTS ${catalog}.clinical_tx_genomic;
CREATE SCHEMA IF NOT EXISTS ${catalog}.clinical_lds;
CREATE SCHEMA IF NOT EXISTS ${catalog}.payments_eu;
CREATE SCHEMA IF NOT EXISTS ${catalog}.engineering_eu;
CREATE SCHEMA IF NOT EXISTS ${catalog}.clinical_eu;

-- Regime scope keys (one key per regime, inherited by tables)
ALTER SCHEMA ${catalog}.genomics SET TAGS ('reg_tx_genomic' = 'in_scope');
ALTER SCHEMA ${catalog}.engineering SET TAGS ('reg_itar' = 'controlled');
ALTER SCHEMA ${catalog}.tx_records SET TAGS ('reg_tx_sb1188' = 'in_scope');
ALTER SCHEMA ${catalog}.payments SET TAGS ('reg_dora' = 'critical_or_important');
ALTER SCHEMA ${catalog}.crm_eu SET TAGS ('reg_gdpr' = 'eu');
ALTER SCHEMA ${catalog}.clinical SET TAGS ('reg_hipaa' = 'phi');
ALTER SCHEMA ${catalog}.clinical_tx SET TAGS ('reg_hipaa' = 'phi', 'reg_tx_sb1188' = 'in_scope');
ALTER SCHEMA ${catalog}.clinical_tx_genomic SET TAGS ('reg_hipaa' = 'phi', 'reg_tx_sb1188' = 'in_scope', 'reg_tx_genomic' = 'in_scope');
ALTER SCHEMA ${catalog}.clinical_lds SET TAGS ('reg_hipaa' = 'limited_data_set');
ALTER SCHEMA ${catalog}.payments_eu SET TAGS ('reg_gdpr' = 'eu', 'reg_dora' = 'critical_or_important');
ALTER SCHEMA ${catalog}.engineering_eu SET TAGS ('reg_itar' = 'controlled', 'reg_gdpr' = 'eu');
ALTER SCHEMA ${catalog}.clinical_eu SET TAGS ('reg_hipaa' = 'phi', 'reg_gdpr' = 'eu');

-- Entitlement and reference tables (definer's rights: end users need no SELECT on these)
CREATE TABLE IF NOT EXISTS ${catalog}.security.us_person_registry (principal STRING NOT NULL, us_person BOOLEAN NOT NULL, basis STRING, verified_by STRING NOT NULL, verified_on DATE NOT NULL, expires_on DATE NOT NULL);
CREATE TABLE IF NOT EXISTS ${catalog}.security.tpo_entitlements (principal STRING NOT NULL, purpose STRING NOT NULL, approved_by STRING NOT NULL, approved_on DATE NOT NULL, expires_on DATE NOT NULL);
CREATE TABLE IF NOT EXISTS ${catalog}.security.dora_need_to_use (principal STRING NOT NULL, business_unit STRING NOT NULL, purpose STRING NOT NULL, ticket_ref STRING NOT NULL, approved_by STRING NOT NULL, approved_on DATE NOT NULL, expires_on DATE NOT NULL);
CREATE TABLE IF NOT EXISTS ${catalog}.security.gdpr_permitted_countries (country_code STRING NOT NULL, basis STRING NOT NULL, reviewed_on DATE NOT NULL);
CREATE TABLE IF NOT EXISTS ${catalog}.security.gdpr_controller_entities (organization STRING NOT NULL, is_eu_controller BOOLEAN NOT NULL);
CREATE TABLE IF NOT EXISTS ${catalog}.security.gdpr_transfer_approvals (principal STRING NOT NULL, basis STRING NOT NULL, tia_ref STRING, approved_by STRING NOT NULL, expires_on DATE NOT NULL);
CREATE TABLE IF NOT EXISTS ${catalog}.security.gdpr_transfer_register (entity STRING NOT NULL, country STRING NOT NULL, mechanism STRING NOT NULL, tia_ref STRING, valid_until DATE NOT NULL, requested_by STRING NOT NULL, approved_by STRING);
CREATE TABLE IF NOT EXISTS ${catalog}.security.gdpr_principal_entity (principal STRING NOT NULL, entity STRING NOT NULL);
CREATE TABLE IF NOT EXISTS ${catalog}.security.gdpr_special_category_entitlements (principal STRING NOT NULL, purpose STRING NOT NULL, art9_basis STRING NOT NULL, approved_by STRING NOT NULL, expires_on DATE NOT NULL);
CREATE TABLE IF NOT EXISTS ${catalog}.security.pseudonymisation_keys (key_id STRING NOT NULL, pepper STRING NOT NULL, active BOOLEAN NOT NULL);
CREATE TABLE IF NOT EXISTS ${catalog}.security.hipaa_role_phi_matrix (role_group STRING NOT NULL, phi_category STRING NOT NULL, access_level STRING NOT NULL, justification STRING NOT NULL, approved_by STRING NOT NULL, reviewed_on DATE NOT NULL);
CREATE TABLE IF NOT EXISTS ${catalog}.security.care_relationships (principal STRING NOT NULL, patient_id STRING NOT NULL, relationship STRING NOT NULL, start_on DATE NOT NULL, end_on DATE) CLUSTER BY (principal);
CREATE TABLE IF NOT EXISTS ${catalog}.security.break_glass_access (principal STRING NOT NULL, patient_id STRING, reason STRING NOT NULL, opened_at TIMESTAMP NOT NULL, expires_at TIMESTAMP NOT NULL, reviewed_by STRING);
CREATE TABLE IF NOT EXISTS ${catalog}.security.hipaa_dua_registry (principal STRING NOT NULL, dua_ref STRING NOT NULL, purpose STRING NOT NULL, expires_on DATE NOT NULL);

-- Seed values (illustrative; Legal / privacy own the real content)
INSERT OVERWRITE ${catalog}.security.gdpr_permitted_countries
SELECT c, 'EEA', current_date() FROM VALUES ('AT'),('BE'),('BG'),('HR'),('CY'),('CZ'),('DK'),('EE'),('FI'),('FR'),('DE'),('GR'),('HU'),('IE'),('IT'),('LV'),('LT'),('LU'),('MT'),('NL'),('PL'),('PT'),('RO'),('SK'),('SI'),('ES'),('SE'),('IS'),('LI'),('NO') AS t(c);
INSERT OVERWRITE ${catalog}.security.pseudonymisation_keys VALUES ('k1', uuid(), true);
INSERT OVERWRITE ${catalog}.security.hipaa_role_phi_matrix VALUES
 ('hc-clinicians','clinical','full','Treatment exception 164.502(b)(2)(i)','privacy-officer',current_date()),
 ('hc-clinicians','identifier','full','Positive patient identification','privacy-officer',current_date()),
 ('hc-billing','billing','full','Payment','privacy-officer',current_date()),
 ('hc-billing','identifier','partial','Claim matching needs last 4','privacy-officer',current_date()),
 ('hc-billing','all_patients','full','Billing works across all patients','privacy-officer',current_date()),
 ('hc-quality-analysts','clinical','full','Health care operations (QI)','privacy-officer',current_date()),
 ('hc-quality-analysts','age','partial','QI needs age bands','privacy-officer',current_date()),
 ('hc-scheduling','demographic','full','Appointments and contact','privacy-officer',current_date());

-- Policy partition matrix: which row-filter policy owns each protected regime combination
CREATE OR REPLACE TABLE ${catalog}.security.policy_partition (regimes ARRAY<STRING> NOT NULL, row_filter_policy STRING NOT NULL, notes STRING);
INSERT INTO ${catalog}.security.policy_partition VALUES
 (array('reg_tx_genomic'), 'tx_genomic_act_fa_block', 'single regime'),
 (array('reg_itar'), 'itar_us_person_rows', 'single regime'),
 (array('reg_tx_sb1188'), 'tx_sb1188_tpo_rows', 'single regime'),
 (array('reg_dora'), 'dora_need_to_know_bu', 'single regime'),
 (array('reg_gdpr'), 'gdpr_transfer_gate_rows', 'single regime'),
 (array('reg_hipaa'), 'hipaa_care_relationship_rows', 'reg_hipaa=phi only; limited_data_set uses hipaa_lds_requires_dua'),
 (array('reg_hipaa','reg_tx_sb1188'), 'rows__hipaa_sb1188', 'composite'),
 (array('reg_hipaa','reg_tx_genomic','reg_tx_sb1188'), 'rows__hipaa_sb1188_genomic', 'composite'),
 (array('reg_dora','reg_gdpr'), 'rows__gdpr_dora', 'composite'),
 (array('reg_gdpr','reg_itar'), 'rows__itar_gdpr', 'composite'),
 (array('reg_gdpr','reg_hipaa'), 'rows__hipaa_gdpr', 'composite')

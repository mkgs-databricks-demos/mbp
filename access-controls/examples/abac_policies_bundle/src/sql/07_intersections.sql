-- Composite policies: one row filter / one mask per object when regimes overlap (see policy_partition)
CREATE TABLE IF NOT EXISTS ${catalog}.clinical_tx.encounters (patient_id STRING, patient_state STRING, dx STRING);
ALTER TABLE ${catalog}.clinical_tx.encounters ALTER COLUMN patient_id SET TAGS ('entity_key' = 'patient_id');
ALTER TABLE ${catalog}.clinical_tx.encounters ALTER COLUMN patient_state SET TAGS ('entity_key' = 'patient_state');
ALTER TABLE ${catalog}.clinical_tx.encounters ALTER COLUMN dx SET TAGS ('hipaa_phi' = 'clinical');
CREATE TABLE IF NOT EXISTS ${catalog}.clinical_tx_genomic.pgx_results (patient_id STRING, patient_state STRING, gene STRING, result STRING);
ALTER TABLE ${catalog}.clinical_tx_genomic.pgx_results ALTER COLUMN patient_id SET TAGS ('entity_key' = 'patient_id');
ALTER TABLE ${catalog}.clinical_tx_genomic.pgx_results ALTER COLUMN patient_state SET TAGS ('entity_key' = 'patient_state');
CREATE TABLE IF NOT EXISTS ${catalog}.payments_eu.ledger (txn_id STRING, business_unit STRING, customer_email STRING);
ALTER TABLE ${catalog}.payments_eu.ledger ALTER COLUMN business_unit SET TAGS ('entity_key' = 'business_unit');
ALTER TABLE ${catalog}.payments_eu.ledger ALTER COLUMN customer_email SET TAGS ('gdpr_col' = 'direct_identifier');
CREATE TABLE IF NOT EXISTS ${catalog}.engineering_eu.test_pilots (pilot_id STRING, name STRING, sortie_data STRING);
CREATE TABLE IF NOT EXISTS ${catalog}.clinical_eu.trial_visits (patient_id STRING, subject_email STRING, dx STRING);
ALTER TABLE ${catalog}.clinical_eu.trial_visits ALTER COLUMN patient_id SET TAGS ('entity_key' = 'patient_id');
ALTER TABLE ${catalog}.clinical_eu.trial_visits ALTER COLUMN subject_email SET TAGS ('hipaa_phi' = 'identifier', 'gdpr_col' = 'direct_identifier');
ALTER TABLE ${catalog}.clinical_eu.trial_visits ALTER COLUMN dx SET TAGS ('hipaa_phi' = 'clinical', 'gdpr_col' = 'special');

CREATE OR REPLACE FUNCTION ${catalog}.security.rows__hipaa_sb1188(pid STRING, st STRING)
RETURNS BOOLEAN
RETURN ${catalog}.security.hipaa_care_relationship_filter(pid) AND ${catalog}.security.tx_sb1188_tpo_filter(st, true);
CREATE OR REPLACE FUNCTION ${catalog}.security.rows__hipaa_sb1188_genomic(pid STRING, st STRING)
RETURNS BOOLEAN
RETURN ${catalog}.security.rows__hipaa_sb1188(pid, st) AND ${catalog}.security.tx_genomic_location_filter();
CREATE OR REPLACE FUNCTION ${catalog}.security.rows__gdpr_dora(bu STRING)
RETURNS BOOLEAN
RETURN ${catalog}.security.gdpr_transfer_gate() AND ${catalog}.security.dora_bu_filter(bu);
CREATE OR REPLACE FUNCTION ${catalog}.security.rows__itar_gdpr()
RETURNS BOOLEAN
RETURN ${catalog}.security.is_verified_us_person() AND ${catalog}.security.gdpr_transfer_gate();
CREATE OR REPLACE FUNCTION ${catalog}.security.rows__hipaa_gdpr(pid STRING)
RETURNS BOOLEAN
RETURN ${catalog}.security.hipaa_care_relationship_filter(pid) AND ${catalog}.security.gdpr_transfer_gate();
CREATE OR REPLACE FUNCTION ${catalog}.security.mask__hipaa_gdpr_art9_v(val VARIANT, cat STRING)
RETURNS VARIANT
RETURN CASE WHEN ${catalog}.security.gdpr_art9_mask_v(val) IS NULL THEN NULL::VARIANT
            ELSE ${catalog}.security.hipaa_min_necessary_mask_v(val, cat) END;
CREATE OR REPLACE FUNCTION ${catalog}.security.mask__hipaa_gdpr_identifier_v(val VARIANT)
RETURNS VARIANT
RETURN CASE WHEN ${catalog}.security.hipaa_min_necessary_mask_v(val, 'identifier') IS NULL THEN NULL::VARIANT
            WHEN is_account_group_member('gdpr-reidentification-approved') THEN ${catalog}.security.hipaa_min_necessary_mask_v(val, 'identifier')
            ELSE ${catalog}.security.gdpr_pseudonymise_v(${catalog}.security.hipaa_min_necessary_mask_v(val, 'identifier')) END;

CREATE OR REPLACE POLICY rows__hipaa_sb1188
ON CATALOG ${catalog}
ROW FILTER ${catalog}.security.rows__hipaa_sb1188
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi') AND has_tag('reg_tx_sb1188')
 AND NOT has_tag('reg_tx_genomic')
 AND NOT has_tag('reg_itar')
 AND NOT has_tag('reg_dora')
 AND NOT has_tag('reg_gdpr')
 AND NOT has_tag('reg_doj')
MATCH COLUMNS has_tag_value('entity_key', 'patient_id') AS pid, has_tag_value('entity_key', 'patient_state') AS st
USING COLUMNS (pid, st);
CREATE OR REPLACE POLICY rows__hipaa_sb1188_genomic
ON CATALOG ${catalog}
ROW FILTER ${catalog}.security.rows__hipaa_sb1188_genomic
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi') AND has_tag('reg_tx_sb1188') AND has_tag('reg_tx_genomic')
 AND NOT has_tag('reg_itar')
 AND NOT has_tag('reg_dora')
 AND NOT has_tag('reg_gdpr')
 AND NOT has_tag('reg_doj')
MATCH COLUMNS has_tag_value('entity_key', 'patient_id') AS pid, has_tag_value('entity_key', 'patient_state') AS st
USING COLUMNS (pid, st);
CREATE OR REPLACE POLICY rows__gdpr_dora
ON CATALOG ${catalog}
ROW FILTER ${catalog}.security.rows__gdpr_dora
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag('reg_gdpr') AND has_tag('reg_dora')
 AND NOT has_tag('reg_tx_genomic')
 AND NOT has_tag('reg_itar')
 AND NOT has_tag('reg_tx_sb1188')
 AND NOT has_tag('reg_hipaa')
 AND NOT has_tag('reg_doj')
MATCH COLUMNS has_tag_value('entity_key', 'business_unit') AS bu
USING COLUMNS (bu);
CREATE OR REPLACE POLICY rows__itar_gdpr
ON CATALOG ${catalog}
ROW FILTER ${catalog}.security.rows__itar_gdpr
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag('reg_itar') AND has_tag('reg_gdpr')
 AND NOT has_tag('reg_tx_genomic')
 AND NOT has_tag('reg_tx_sb1188')
 AND NOT has_tag('reg_dora')
 AND NOT has_tag('reg_hipaa')
 AND NOT has_tag('reg_doj');
CREATE OR REPLACE POLICY rows__hipaa_gdpr
ON CATALOG ${catalog}
ROW FILTER ${catalog}.security.rows__hipaa_gdpr
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi') AND has_tag('reg_gdpr')
 AND NOT has_tag('reg_tx_genomic')
 AND NOT has_tag('reg_itar')
 AND NOT has_tag('reg_tx_sb1188')
 AND NOT has_tag('reg_dora')
 AND NOT has_tag('reg_doj')
MATCH COLUMNS has_tag_value('entity_key', 'patient_id') AS pid
USING COLUMNS (pid);
CREATE OR REPLACE POLICY mask__hipaa_gdpr_art9_clinical
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.mask__hipaa_gdpr_art9_v
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi') AND has_tag('reg_gdpr')
MATCH COLUMNS has_tag_value('hipaa_phi', 'clinical') AND has_tag_value('gdpr_col', 'special') AS c
ON COLUMN c
USING COLUMNS ('clinical');
CREATE OR REPLACE POLICY mask__hipaa_gdpr_identifier
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.mask__hipaa_gdpr_identifier_v
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi') AND has_tag('reg_gdpr')
MATCH COLUMNS has_tag_value('hipaa_phi', 'identifier') AND has_tag_value('gdpr_col', 'direct_identifier') AS c
ON COLUMN c

-- HIPAA minimum necessary (45 CFR 164.502(b), 164.514(d)(2)/(e), 164.312(a)(2)(ii))
CREATE TABLE IF NOT EXISTS ${catalog}.clinical.encounters (patient_id STRING, mrn STRING, dob DATE, age INT, dx STRING, charge DECIMAL(10,2));
ALTER TABLE ${catalog}.clinical.encounters ALTER COLUMN patient_id SET TAGS ('entity_key' = 'patient_id');
ALTER TABLE ${catalog}.clinical.encounters ALTER COLUMN mrn SET TAGS ('hipaa_phi' = 'identifier');
ALTER TABLE ${catalog}.clinical.encounters ALTER COLUMN dob SET TAGS ('hipaa_phi' = 'demographic');
ALTER TABLE ${catalog}.clinical.encounters ALTER COLUMN age SET TAGS ('hipaa_phi' = 'age');
ALTER TABLE ${catalog}.clinical.encounters ALTER COLUMN dx SET TAGS ('hipaa_phi' = 'clinical');
ALTER TABLE ${catalog}.clinical.encounters ALTER COLUMN charge SET TAGS ('hipaa_phi' = 'billing');
CREATE TABLE IF NOT EXISTS ${catalog}.clinical_lds.cohort (zip3 STRING, admit_date DATE, dx STRING);
CREATE OR REPLACE FUNCTION ${catalog}.security.hipaa_min_necessary_mask_v(val VARIANT, cat STRING)
RETURNS VARIANT
RETURN CASE
  WHEN val IS NULL THEN NULL::VARIANT
  WHEN EXISTS (SELECT 1 FROM ${catalog}.security.hipaa_role_phi_matrix m WHERE m.phi_category = cat AND m.access_level = 'full' AND is_account_group_member(m.role_group))
    OR (cat NOT IN ('psychotherapy_note','sud_counseling_note') AND EXISTS (SELECT 1 FROM ${catalog}.security.break_glass_access b WHERE b.principal = session_user() AND current_timestamp() < b.expires_at))
  THEN val
  WHEN EXISTS (SELECT 1 FROM ${catalog}.security.hipaa_role_phi_matrix m WHERE m.phi_category = cat AND m.access_level = 'partial' AND is_account_group_member(m.role_group))
  THEN CASE
    WHEN schema_of_variant(val) = 'STRING' THEN concat('***', right(val::STRING, 4))::VARIANT
    WHEN schema_of_variant(val) = 'DATE' THEN make_date(year(val::DATE), 1, 1)::VARIANT
    WHEN schema_of_variant(val) LIKE 'TIMESTAMP%' THEN date_trunc('YEAR', val::TIMESTAMP)::VARIANT
    WHEN cat = 'age' AND schema_of_variant(val) = 'BIGINT' THEN least(val::BIGINT, 90)::VARIANT
    WHEN schema_of_variant(val) = 'BIGINT' THEN round(val::BIGINT, -1)::VARIANT
    WHEN schema_of_variant(val) LIKE 'DECIMAL%' OR schema_of_variant(val) IN ('DOUBLE','FLOAT') THEN round(val::DOUBLE, -1)::VARIANT
    ELSE NULL::VARIANT END
  ELSE NULL::VARIANT END;
CREATE OR REPLACE FUNCTION ${catalog}.security.hipaa_care_relationship_filter(pid STRING)
RETURNS BOOLEAN
RETURN EXISTS (SELECT 1 FROM ${catalog}.security.hipaa_role_phi_matrix m WHERE m.phi_category = 'all_patients' AND m.access_level = 'full' AND is_account_group_member(m.role_group))
    OR EXISTS (SELECT 1 FROM ${catalog}.security.care_relationships r WHERE r.principal = session_user() AND r.patient_id = pid AND current_date() BETWEEN r.start_on AND coalesce(r.end_on, current_date()))
    OR EXISTS (SELECT 1 FROM ${catalog}.security.break_glass_access b WHERE b.principal = session_user() AND current_timestamp() < b.expires_at AND (b.patient_id IS NULL OR b.patient_id = pid));
CREATE OR REPLACE FUNCTION ${catalog}.security.hipaa_lds_dua_filter()
RETURNS BOOLEAN
RETURN EXISTS (SELECT 1 FROM ${catalog}.security.hipaa_dua_registry d WHERE d.principal = session_user() AND d.purpose IN ('research','public_health','health_care_operations') AND d.expires_on >= current_date());
CREATE OR REPLACE POLICY hipaa_care_relationship_rows
ON CATALOG ${catalog}
COMMENT 'HIPAA minimum necessary, patient level'
ROW FILTER ${catalog}.security.hipaa_care_relationship_filter
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi')
 AND NOT has_tag('reg_tx_genomic')
 AND NOT has_tag('reg_itar')
 AND NOT has_tag('reg_tx_sb1188')
 AND NOT has_tag('reg_dora')
 AND NOT has_tag('reg_gdpr')
 AND NOT has_tag('reg_doj')
MATCH COLUMNS has_tag_value('entity_key', 'patient_id') AS pid
USING COLUMNS (pid);
CREATE OR REPLACE POLICY hipaa_lds_requires_dua
ON CATALOG ${catalog}
COMMENT '45 CFR 164.514(e)'
ROW FILTER ${catalog}.security.hipaa_lds_dua_filter
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'limited_data_set')
 AND NOT has_tag('reg_tx_genomic')
 AND NOT has_tag('reg_itar')
 AND NOT has_tag('reg_tx_sb1188')
 AND NOT has_tag('reg_dora')
 AND NOT has_tag('reg_gdpr')
 AND NOT has_tag('reg_doj');
CREATE OR REPLACE POLICY hipaa_mn_identifier
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.hipaa_min_necessary_mask_v
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi')
MATCH COLUMNS has_tag_value('hipaa_phi', 'identifier') AND NOT has_tag('gdpr_col') AS c
ON COLUMN c
USING COLUMNS ('identifier');
CREATE OR REPLACE POLICY hipaa_mn_demographic
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.hipaa_min_necessary_mask_v
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi')
MATCH COLUMNS has_tag_value('hipaa_phi', 'demographic') AND NOT has_tag('gdpr_col') AS c
ON COLUMN c
USING COLUMNS ('demographic');
CREATE OR REPLACE POLICY hipaa_mn_clinical
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.hipaa_min_necessary_mask_v
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi')
MATCH COLUMNS has_tag_value('hipaa_phi', 'clinical') AND NOT has_tag('gdpr_col') AS c
ON COLUMN c
USING COLUMNS ('clinical');
CREATE OR REPLACE POLICY hipaa_mn_billing
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.hipaa_min_necessary_mask_v
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi')
MATCH COLUMNS has_tag_value('hipaa_phi', 'billing') AND NOT has_tag('gdpr_col') AS c
ON COLUMN c
USING COLUMNS ('billing');
CREATE OR REPLACE POLICY hipaa_mn_age
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.hipaa_min_necessary_mask_v
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi')
MATCH COLUMNS has_tag_value('hipaa_phi', 'age') AND NOT has_tag('gdpr_col') AS c
ON COLUMN c
USING COLUMNS ('age');
CREATE OR REPLACE POLICY hipaa_mn_free_text
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.hipaa_min_necessary_mask_v
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi')
MATCH COLUMNS has_tag_value('hipaa_phi', 'free_text') AND NOT has_tag('gdpr_col') AS c
ON COLUMN c
USING COLUMNS ('free_text');
CREATE OR REPLACE POLICY hipaa_mn_psychotherapy_note
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.hipaa_min_necessary_mask_v
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi')
MATCH COLUMNS has_tag_value('hipaa_phi', 'psychotherapy_note') AND NOT has_tag('gdpr_col') AS c
ON COLUMN c
USING COLUMNS ('psychotherapy_note');
CREATE OR REPLACE POLICY hipaa_mn_sud_counseling_note
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.hipaa_min_necessary_mask_v
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_hipaa', 'phi')
MATCH COLUMNS has_tag_value('hipaa_phi', 'sud_counseling_note') AND NOT has_tag('gdpr_col') AS c
ON COLUMN c
USING COLUMNS ('sud_counseling_note');

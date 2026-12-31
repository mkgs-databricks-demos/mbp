-- ITAR (22 CFR 120.54-120.55, 120.62): verified US persons only
CREATE TABLE IF NOT EXISTS ${catalog}.engineering.test_results (test_id STRING, article STRING, thrust_profile STRING);
ALTER TABLE ${catalog}.engineering.test_results ALTER COLUMN thrust_profile SET TAGS ('itar_col' = 'controlled');
CREATE OR REPLACE FUNCTION ${catalog}.security.is_verified_us_person()
RETURNS BOOLEAN
RETURN EXISTS (SELECT 1 FROM ${catalog}.security.us_person_registry r
               WHERE r.principal = session_user() AND r.us_person AND r.expires_on >= current_date());
CREATE OR REPLACE FUNCTION ${catalog}.security.mask_itar_v(val VARIANT)
RETURNS VARIANT
RETURN CASE WHEN ${catalog}.security.is_verified_us_person() THEN val ELSE NULL::VARIANT END;
CREATE OR REPLACE POLICY itar_us_person_rows
ON CATALOG ${catalog}
COMMENT '22 CFR 120.54-120.55'
ROW FILTER ${catalog}.security.is_verified_us_person
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_itar', 'controlled')
 AND NOT has_tag('reg_tx_genomic')
 AND NOT has_tag('reg_tx_sb1188')
 AND NOT has_tag('reg_dora')
 AND NOT has_tag('reg_gdpr')
 AND NOT has_tag('reg_hipaa')
 AND NOT has_tag('reg_doj');
CREATE OR REPLACE POLICY itar_us_person_columns
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.mask_itar_v
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
MATCH COLUMNS has_tag_value('itar_col', 'controlled') AS c
ON COLUMN c

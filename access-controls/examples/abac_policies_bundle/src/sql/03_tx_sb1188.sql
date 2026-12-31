-- Texas SB 1188 (Tex. H&S Code 183.002(b)): TPO need-to-know for Texas-resident records
CREATE TABLE IF NOT EXISTS ${catalog}.tx_records.encounters (patient_id STRING, patient_state STRING, encounter_note STRING);
ALTER TABLE ${catalog}.tx_records.encounters ALTER COLUMN patient_state SET TAGS ('entity_key' = 'patient_state');
CREATE OR REPLACE FUNCTION ${catalog}.security.tx_sb1188_tpo_filter(patient_state STRING, require_us BOOLEAN)
RETURNS BOOLEAN
RETURN coalesce(nullif(upper(trim(patient_state)), ''), 'TX') <> 'TX'
    OR (EXISTS (SELECT 1 FROM ${catalog}.security.tpo_entitlements e
                WHERE e.principal = session_user() AND e.purpose IN ('treatment','payment','operations') AND e.expires_on >= current_date())
        AND (NOT require_us OR array_contains(user_identity_attribute_values(session_user(), 'country'), 'US')));
CREATE OR REPLACE POLICY tx_sb1188_tpo_rows
ON CATALOG ${catalog}
COMMENT 'Tex. H&S Code 183.002(b)'
ROW FILTER ${catalog}.security.tx_sb1188_tpo_filter
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_tx_sb1188', 'in_scope')
 AND NOT has_tag('reg_tx_genomic')
 AND NOT has_tag('reg_itar')
 AND NOT has_tag('reg_dora')
 AND NOT has_tag('reg_gdpr')
 AND NOT has_tag('reg_hipaa')
 AND NOT has_tag('reg_doj')
MATCH COLUMNS has_tag_value('entity_key', 'patient_state') AS st
USING COLUMNS (st, true);
-- @beta DENY lock
CREATE OR REPLACE POLICY tx_sb1188_lock_acl
ON CATALOG ${catalog}
TO `account users`
EXCEPT `${governance_group}`
DENY MANAGE ACCESS CONTROL
FOR TABLES
WHEN has_tag_value('reg_tx_sb1188', 'in_scope')

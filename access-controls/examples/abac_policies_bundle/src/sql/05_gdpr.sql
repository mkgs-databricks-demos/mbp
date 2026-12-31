-- GDPR (Arts. 4(5), 9, 44-49; EDPB 05/2021): transfer gate, pseudonymisation, Art. 9 mask
CREATE TABLE IF NOT EXISTS ${catalog}.crm_eu.customers (customer_id BIGINT, email STRING, dob DATE, health_note STRING);
ALTER TABLE ${catalog}.crm_eu.customers ALTER COLUMN email SET TAGS ('gdpr_col' = 'direct_identifier');
ALTER TABLE ${catalog}.crm_eu.customers ALTER COLUMN customer_id SET TAGS ('gdpr_col' = 'direct_identifier');
ALTER TABLE ${catalog}.crm_eu.customers ALTER COLUMN health_note SET TAGS ('gdpr_col' = 'special');
CREATE OR REPLACE FUNCTION ${catalog}.security.gdpr_transfer_gate()
RETURNS BOOLEAN
RETURN EXISTS (SELECT 1 FROM ${catalog}.security.gdpr_controller_entities o
               WHERE o.is_eu_controller AND array_contains(user_identity_attribute_values(session_user(), 'organization'), o.organization))
    OR EXISTS (SELECT 1 FROM ${catalog}.security.gdpr_permitted_countries p
               WHERE array_contains(user_identity_attribute_values(session_user(), 'country'), p.country_code))
    OR EXISTS (SELECT 1 FROM ${catalog}.security.gdpr_transfer_approvals t
               WHERE t.principal = session_user() AND t.expires_on >= current_date())
    OR EXISTS (SELECT 1 FROM ${catalog}.security.gdpr_principal_entity pe
               JOIN ${catalog}.security.gdpr_transfer_register r ON r.entity = pe.entity
               WHERE pe.principal = session_user()
                 AND r.approved_by IS NOT NULL AND r.approved_by <> r.requested_by
                 AND r.valid_until >= current_date()
                 AND r.mechanism IN ('adequacy', 'dpf', 'sccs', 'bcrs'));
CREATE OR REPLACE FUNCTION ${catalog}.security.gdpr_pseudonymise_v(val VARIANT)
RETURNS VARIANT
RETURN CASE
  WHEN val IS NULL THEN NULL::VARIANT
  WHEN schema_of_variant(val) = 'STRING' THEN sha2(concat((SELECT max(pepper) FROM ${catalog}.security.pseudonymisation_keys WHERE active), val::STRING), 256)::VARIANT
  WHEN schema_of_variant(val) = 'BIGINT' THEN xxhash64((SELECT max(pepper) FROM ${catalog}.security.pseudonymisation_keys WHERE active), val::BIGINT)::VARIANT
  WHEN schema_of_variant(val) = 'DATE' THEN date_trunc('MONTH', val::DATE)::DATE::VARIANT
  WHEN schema_of_variant(val) LIKE 'TIMESTAMP%' THEN date_trunc('MONTH', val::TIMESTAMP)::VARIANT
  ELSE NULL::VARIANT END;
CREATE OR REPLACE FUNCTION ${catalog}.security.gdpr_art9_mask_v(val VARIANT)
RETURNS VARIANT
RETURN CASE WHEN EXISTS (SELECT 1 FROM ${catalog}.security.gdpr_special_category_entitlements s
                         WHERE s.principal = session_user() AND s.expires_on >= current_date())
            THEN val ELSE NULL::VARIANT END;
CREATE OR REPLACE FUNCTION ${catalog}.security.null_variant(val VARIANT) RETURNS VARIANT RETURN NULL::VARIANT;
CREATE OR REPLACE POLICY gdpr_transfer_gate_rows
ON CATALOG ${catalog}
COMMENT 'GDPR Arts. 44-49'
ROW FILTER ${catalog}.security.gdpr_transfer_gate
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag('reg_gdpr')
 AND NOT has_tag('reg_tx_genomic')
 AND NOT has_tag('reg_itar')
 AND NOT has_tag('reg_tx_sb1188')
 AND NOT has_tag('reg_dora')
 AND NOT has_tag('reg_hipaa')
 AND NOT has_tag('reg_doj');
CREATE OR REPLACE POLICY gdpr_pseudonymise_identifiers
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.gdpr_pseudonymise_v
TO `account users`
EXCEPT `${governance_group}`, `${pipeline_principal}`
FOR TABLES
WHEN has_tag('reg_gdpr')
MATCH COLUMNS has_tag_value('gdpr_col', 'direct_identifier') AND NOT has_tag('hipaa_phi') AS c
ON COLUMN c;
CREATE OR REPLACE POLICY gdpr_art9_columns
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.gdpr_art9_mask_v
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag('reg_gdpr')
 AND NOT has_context_attribute_value('request.is_on_behalf_of', 'true')
MATCH COLUMNS has_tag_value('gdpr_col', 'special') AND NOT has_tag('hipaa_phi') AS c
ON COLUMN c;
-- @beta context attributes: external agents never see special-category values
CREATE OR REPLACE POLICY gdpr_art9_no_external_agents
ON CATALOG ${catalog}
COLUMN MASK ${catalog}.security.null_variant
TO `account users`
FOR TABLES
WHEN has_tag('reg_gdpr')
 AND has_context_attribute_value('request.is_on_behalf_of', 'true')
MATCH COLUMNS has_tag_value('gdpr_col', 'special') AS c
ON COLUMN c;
-- @beta DENY lock
CREATE OR REPLACE POLICY gdpr_lock_acl
ON CATALOG ${catalog}
TO `account users`
EXCEPT `${governance_group}`
DENY MANAGE ACCESS CONTROL
FOR TABLES
WHEN has_tag('reg_gdpr')

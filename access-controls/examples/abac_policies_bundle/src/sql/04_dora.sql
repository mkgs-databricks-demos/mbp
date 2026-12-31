-- DORA (RTS 2024/1774 Arts. 20-21): need-to-know by business unit, time-bound need-to-use
CREATE TABLE IF NOT EXISTS ${catalog}.payments.ledger (txn_id STRING, business_unit STRING, amount DECIMAL(18,2));
ALTER TABLE ${catalog}.payments.ledger ALTER COLUMN business_unit SET TAGS ('entity_key' = 'business_unit');
CREATE OR REPLACE FUNCTION ${catalog}.security.dora_bu_filter(bu STRING)
RETURNS BOOLEAN
RETURN array_contains(user_identity_attribute_values(session_user(), 'division'), bu)
    OR EXISTS (SELECT 1 FROM ${catalog}.security.dora_need_to_use n
               WHERE n.principal = session_user() AND n.business_unit = bu
                 AND n.approved_by <> n.principal AND n.expires_on >= current_date());
CREATE OR REPLACE POLICY dora_need_to_know_bu
ON CATALOG ${catalog}
COMMENT 'DORA RTS 2024/1774 Art. 21'
ROW FILTER ${catalog}.security.dora_bu_filter
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_dora', 'critical_or_important')
 AND NOT has_tag('reg_tx_genomic')
 AND NOT has_tag('reg_itar')
 AND NOT has_tag('reg_tx_sb1188')
 AND NOT has_tag('reg_gdpr')
 AND NOT has_tag('reg_hipaa')
 AND NOT has_tag('reg_doj')
MATCH COLUMNS has_tag_value('entity_key', 'business_unit') AS bu
USING COLUMNS (bu);
-- @beta DENY lock
CREATE OR REPLACE POLICY dora_lock_acl
ON CATALOG ${catalog}
TO `account users`
EXCEPT `${governance_group}`
DENY MANAGE ACCESS CONTROL
FOR TABLES
WHEN has_tag_value('reg_dora', 'critical_or_important');
-- Access-review source (direct and inherited grants across the metastore)
CREATE OR REPLACE VIEW ${catalog}.security.dora_access_review AS
SELECT 'CATALOG' AS level, catalog_name AS securable, grantee, privilege_type, inherited_from FROM system.information_schema.catalog_privileges
UNION ALL SELECT 'SCHEMA', concat_ws('.', catalog_name, schema_name), grantee, privilege_type, inherited_from FROM system.information_schema.schema_privileges
UNION ALL SELECT 'TABLE', concat_ws('.', table_catalog, table_schema, table_name), grantee, privilege_type, inherited_from FROM system.information_schema.table_privileges

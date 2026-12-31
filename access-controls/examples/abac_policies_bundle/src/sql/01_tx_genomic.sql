-- Texas Genomic Act (Tex. H&S Code 174.007): non-open genomic data inaccessible from foreign-adversary countries
CREATE TABLE IF NOT EXISTS ${catalog}.genomics.variants (sample_id STRING, gene STRING, variant STRING);
CREATE OR REPLACE FUNCTION ${catalog}.security.tx_genomic_location_filter()
RETURNS BOOLEAN
COMMENT 'Tex. H&S Code 174.007 / 15 CFR 791.4 denylist; empty country = no access'
RETURN size(user_identity_attribute_values(session_user(), 'country')) > 0
   AND NOT arrays_overlap(user_identity_attribute_values(session_user(), 'country'), array('CN','HK','MO','CU','IR','KP','RU','VE'));
CREATE OR REPLACE POLICY tx_genomic_act_fa_block
ON CATALOG ${catalog}
COMMENT 'Tex. H&S Code 174.007'
ROW FILTER ${catalog}.security.tx_genomic_location_filter
TO `account users`
EXCEPT `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('reg_tx_genomic', 'in_scope')
 AND NOT has_tag('reg_itar')
 AND NOT has_tag('reg_tx_sb1188')
 AND NOT has_tag('reg_dora')
 AND NOT has_tag('reg_gdpr')
 AND NOT has_tag('reg_hipaa')
 AND NOT has_tag('reg_doj');
-- @beta DENY lock
CREATE OR REPLACE POLICY tx_genomic_lock_acl
ON CATALOG ${catalog}
TO `account users`
EXCEPT `${governance_group}`
DENY MANAGE ACCESS CONTROL
FOR TABLES
WHEN has_tag_value('reg_tx_genomic', 'in_scope')

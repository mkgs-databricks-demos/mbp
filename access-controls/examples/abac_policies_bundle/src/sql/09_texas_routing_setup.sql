-- Texas routing (posture 3) prerequisites. Run before the pipeline.
-- Ingest schemas hold every state's raw data, so they are treated as Texas data:
-- no grants to anyone but the governance group and the pipeline principal.
CREATE SCHEMA IF NOT EXISTS ${ingest_catalog}.tx_ingest_landing COMMENT 'Landing files, all states (Texas-grade)';
CREATE SCHEMA IF NOT EXISTS ${ingest_catalog}.tx_ingest_bronze COMMENT 'Raw VARIANT Bronze, all states (Texas-grade)';
CREATE SCHEMA IF NOT EXISTS ${ingest_catalog}.tx_ingest_silver COMMENT 'Residency SCD2 and routing status';
CREATE SCHEMA IF NOT EXISTS ${ingest_catalog}.tx_ingest_archive COMMENT 'Never-cleaned replay archive (Texas-grade)';
CREATE SCHEMA IF NOT EXISTS ${ingest_catalog}.tx_governance COMMENT 'Legal release register for the sticky Texas rule';
CREATE VOLUME IF NOT EXISTS ${ingest_catalog}.tx_ingest_landing.files COMMENT 'Auto Loader landing zone';

-- Routed outputs reuse the policy-tagged schemas from 00_foundation when the catalogs are the same
CREATE SCHEMA IF NOT EXISTS ${tx_catalog}.clinical_tx;
ALTER SCHEMA ${tx_catalog}.clinical_tx SET TAGS ('reg_hipaa' = 'phi', 'reg_tx_sb1188' = 'in_scope');
CREATE SCHEMA IF NOT EXISTS ${nontx_catalog}.clinical;
ALTER SCHEMA ${nontx_catalog}.clinical SET TAGS ('reg_hipaa' = 'phi');

-- Legal release register: the only way a sticky-Texas member leaves the Texas catalog
CREATE TABLE IF NOT EXISTS ${ingest_catalog}.tx_governance.residency_releases (
  member_id    STRING NOT NULL COMMENT 'Member released from the sticky Texas rule',
  basis        STRING COMMENT 'Why the release is permitted',
  requested_by STRING COMMENT 'Who asked for the release',
  approved_by  STRING COMMENT 'Legal approver; must differ from requested_by',
  ticket_ref   STRING COMMENT 'Legal ticket or matter reference',
  released_on  DATE   COMMENT 'Approval date'
) COMMENT 'Release applies only while the member''s current state is not Texas';

GRANT USE SCHEMA, SELECT ON SCHEMA ${ingest_catalog}.tx_governance TO `${pipeline_principal}`;
GRANT MODIFY ON TABLE ${ingest_catalog}.tx_governance.residency_releases TO `${governance_group}`;
GRANT READ VOLUME, WRITE VOLUME ON VOLUME ${ingest_catalog}.tx_ingest_landing.files TO `${pipeline_principal}`;

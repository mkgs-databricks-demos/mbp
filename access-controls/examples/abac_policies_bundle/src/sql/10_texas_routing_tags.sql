-- Column tags on the routed outputs, so the composite ABAC policies bind to them.
-- Run after the pipeline creates the materialized views.
ALTER MATERIALIZED VIEW ${tx_catalog}.clinical_tx.pharmacy_claims ALTER COLUMN member_id SET TAGS ('entity_key' = 'patient_id', 'hipaa_phi' = 'identifier');
ALTER MATERIALIZED VIEW ${tx_catalog}.clinical_tx.pharmacy_claims ALTER COLUMN patient_state SET TAGS ('entity_key' = 'patient_state');
ALTER MATERIALIZED VIEW ${tx_catalog}.clinical_tx.pharmacy_claims ALTER COLUMN drug SET TAGS ('hipaa_phi' = 'clinical');
ALTER MATERIALIZED VIEW ${tx_catalog}.clinical_tx.pharmacy_claims ALTER COLUMN paid_amount SET TAGS ('hipaa_phi' = 'billing');
ALTER MATERIALIZED VIEW ${nontx_catalog}.clinical.pharmacy_claims ALTER COLUMN member_id SET TAGS ('entity_key' = 'patient_id', 'hipaa_phi' = 'identifier');
ALTER MATERIALIZED VIEW ${nontx_catalog}.clinical.pharmacy_claims ALTER COLUMN patient_state SET TAGS ('entity_key' = 'patient_state');
ALTER MATERIALIZED VIEW ${nontx_catalog}.clinical.pharmacy_claims ALTER COLUMN drug SET TAGS ('hipaa_phi' = 'clinical');
ALTER MATERIALIZED VIEW ${nontx_catalog}.clinical.pharmacy_claims ALTER COLUMN paid_amount SET TAGS ('hipaa_phi' = 'billing');

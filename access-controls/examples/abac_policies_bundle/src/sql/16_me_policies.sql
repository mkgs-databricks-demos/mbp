-- Two disjoint row filters: national data for in-country staff, group products for approved flows.
-- The country identity attribute is backed by network controls (IP access lists, private connectivity).
CREATE OR REPLACE FUNCTION ${me_catalog}.me_gov.in_country()
RETURNS BOOLEAN
RETURN array_contains(user_identity_attribute_values(session_user(), 'country'), '${me_country}');
CREATE OR REPLACE FUNCTION ${me_catalog}.me_gov.approved_flow()
RETURNS BOOLEAN
RETURN EXISTS (
  SELECT 1 FROM ${me_catalog}.me_gov.principal_entity pe
  JOIN ${me_catalog}.me_gov.approved_flows f ON f.entity = pe.entity
  WHERE pe.principal = session_user()
    AND f.regulator_ref IS NOT NULL
    AND f.approved_by IS NOT NULL AND f.approved_by <> f.requested_by
    AND f.valid_until >= current_date());
CREATE OR REPLACE POLICY me_in_country_rows
ON CATALOG ${me_catalog}
COMMENT 'In-country residency: national data for in-country staff only'
ROW FILTER ${me_catalog}.me_gov.in_country
TO `account users`
EXCEPT `${governance_group}`, `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('residency', '${me_residency}') AND has_tag_value('privacy', 'pdpl_personal');
CREATE OR REPLACE POLICY me_group_flow_gate
ON CATALOG ${me_catalog}
COMMENT 'Group products only for approved, unexpired cross-border flows'
ROW FILTER ${me_catalog}.me_gov.approved_flow
TO `account users`
EXCEPT `${governance_group}`, `${pipeline_principal}`
FOR TABLES
WHEN has_tag_value('residency', '${me_residency}') AND has_tag_value('privacy', 'pseudonymised');

-- Column tags on EU Silver so the existing pseudonymisation and Art. 9 masks bind to them.
ALTER MATERIALIZED VIEW ${emea_catalog}.emea_silver.health_claims ALTER COLUMN customer_id SET TAGS ('gdpr_col' = 'direct_identifier');
ALTER MATERIALIZED VIEW ${emea_catalog}.emea_silver.health_claims ALTER COLUMN policy_id SET TAGS ('gdpr_col' = 'direct_identifier');
ALTER MATERIALIZED VIEW ${emea_catalog}.emea_silver.health_claims ALTER COLUMN diagnosis SET TAGS ('gdpr_col' = 'special');

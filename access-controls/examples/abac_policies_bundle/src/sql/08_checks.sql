-- Checks with tag inheritance resolved (table > schema > catalog). Query these views after every tag change.
CREATE OR REPLACE VIEW ${catalog}.security.v_effective_regimes AS
WITH t AS (SELECT table_catalog AS c, table_schema AS s, table_name AS n FROM system.information_schema.tables
           WHERE table_catalog = '${catalog}' AND table_schema NOT IN ('information_schema', 'security')),
cat AS (SELECT catalog_name AS c, tag_name AS k, tag_value AS v FROM system.information_schema.catalog_tags WHERE tag_name LIKE 'reg\\_%'),
sch AS (SELECT catalog_name AS c, schema_name AS s, tag_name AS k, tag_value AS v FROM system.information_schema.schema_tags WHERE tag_name LIKE 'reg\\_%'),
tbl AS (SELECT catalog_name AS c, schema_name AS s, table_name AS n, tag_name AS k, tag_value AS v FROM system.information_schema.table_tags WHERE tag_name LIKE 'reg\\_%'),
eff AS (SELECT t.c, t.s, t.n, tbl.k, tbl.v, 3 AS lvl FROM t JOIN tbl ON tbl.c = t.c AND tbl.s = t.s AND tbl.n = t.n
        UNION ALL SELECT t.c, t.s, t.n, sch.k, sch.v, 2 FROM t JOIN sch ON sch.c = t.c AND sch.s = t.s
        UNION ALL SELECT t.c, t.s, t.n, cat.k, cat.v, 1 FROM t JOIN cat ON cat.c = t.c)
SELECT c AS catalog_name, s AS schema_name, n AS table_name, k AS regime_key, max_by(v, lvl) AS regime_value, max(lvl) AS set_at_level
FROM eff GROUP BY c, s, n, k;

-- Protected regime set per table (open / deidentified forms excluded; limited_data_set handled by its own policy)
CREATE OR REPLACE VIEW ${catalog}.security.v_table_regime_sets AS
SELECT catalog_name, schema_name, table_name,
       array_sort(collect_set(regime_key)) AS regimes,
       collect_set(concat(regime_key, '=', regime_value)) AS detail
FROM ${catalog}.security.v_effective_regimes
WHERE regime_value NOT IN ('open', 'deidentified', 'limited_data_set')
GROUP BY ALL;

-- 9.7b: tables whose regime combination has no owning row-filter policy in the partition matrix
CREATE OR REPLACE VIEW ${catalog}.security.v_uncovered_combinations AS
SELECT r.* FROM ${catalog}.security.v_table_regime_sets r
LEFT JOIN ${catalog}.security.policy_partition p ON array_sort(p.regimes) = r.regimes
WHERE p.row_filter_policy IS NULL;

-- Columns with more than one regime column key and no composite mask in this bundle
CREATE OR REPLACE VIEW ${catalog}.security.v_multi_regime_columns AS
SELECT catalog_name, schema_name, table_name, column_name, collect_set(concat(tag_name, '=', tag_value)) AS column_tags
FROM system.information_schema.column_tags
WHERE catalog_name = '${catalog}' AND tag_name IN ('hipaa_phi', 'gdpr_col', 'itar_col')
GROUP BY ALL
HAVING count(DISTINCT tag_name) > 1

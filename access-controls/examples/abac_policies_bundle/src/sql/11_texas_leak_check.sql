-- Leak check: fails the task (and the job) if any Texas-routed member is in the non-Texas output.
-- Run from the Texas workspace: the only place that can see both sides.
SELECT assert_true(n = 0, concat(n, ' Texas-routed members found in the non-Texas catalog'))
FROM (SELECT count(*) AS n
      FROM ${nontx_catalog}.clinical.pharmacy_claims c
      JOIN ${ingest_catalog}.tx_ingest_silver.member_tx_status s USING (member_id)
      WHERE s.route_tx);
SELECT assert_true(n = 0, concat(n, ' rows with route_tx = true in the non-Texas catalog'))
FROM (SELECT count(*) AS n FROM ${nontx_catalog}.clinical.pharmacy_claims WHERE route_tx);

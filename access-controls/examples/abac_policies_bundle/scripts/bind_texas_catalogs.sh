#!/usr/bin/env bash
# Posture 3 bindings: Texas catalogs only on the US Texas workspace; non-Texas catalog
# read-write there and read-only on the general workspace. Run from a terminal with the CLI.
# Only meaningful when ingest, Texas and non-Texas catalogs are different catalogs.
set -euo pipefail
: "${INGEST_CATALOG:?}" "${TX_CATALOG:?}" "${NONTX_CATALOG:?}" "${US_TX_WS_ID:?}" "${GENERAL_WS_ID:?}"
if [[ "$INGEST_CATALOG" == "$NONTX_CATALOG" || "$TX_CATALOG" == "$NONTX_CATALOG" ]]; then
  echo "Texas and non-Texas outputs share a catalog: bindings cannot separate them. Use separate catalogs." >&2
  exit 1
fi
for c in "$INGEST_CATALOG" "$TX_CATALOG"; do
  databricks catalogs update "$c" --isolation-mode ISOLATED
  databricks workspace-bindings update-bindings catalog "$c" \
    --json "{\"add\": [{\"workspace_id\": $US_TX_WS_ID, \"binding_type\": \"BINDING_TYPE_READ_WRITE\"}]}"
done
databricks catalogs update "$NONTX_CATALOG" --isolation-mode ISOLATED
databricks workspace-bindings update-bindings catalog "$NONTX_CATALOG" \
  --json "{\"add\": [{\"workspace_id\": $US_TX_WS_ID, \"binding_type\": \"BINDING_TYPE_READ_WRITE\"}, {\"workspace_id\": $GENERAL_WS_ID, \"binding_type\": \"BINDING_TYPE_READ_ONLY\"}]}"
echo "Bindings applied. Also confirm offshore principals are not assigned to workspace $US_TX_WS_ID."

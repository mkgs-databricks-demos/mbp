# Companion dashboards (B20)

Placeholder. Run kit session 08b writes exactly one `<domain>.lvdash.json` here per domain (D2) with
`gos-render-dashboards build` (skill `ontology-dashboard`). Never hand-edit dataset SQL; regenerate.

* Datasets read SDK metric views only, as `${target_catalog}.${target_schema}.<view>` tokens; every
  measure is wrapped in `MEASURE()`. `gos-render-dashboards render dashboards --params <json>` writes
  per-target copies into `../.rendered/` (gitignored).
* The file carries no publish, run-as, data access, warehouse or companion Genie settings (D5, D6);
  those are per-target bundle variables wired by the `dashboards` resource (B21).
* A `.lvdash.json` committed in a Git folder becomes a dashboard object.

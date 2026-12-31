# access-controls

Fine-grained access control best practices for Unity Catalog: RBAC and ABAC, mapped to regional laws
(Texas, other US states, US federal, EMEA and global). Author: Matthew Giglia | Field Engineering. Status: draft.

> **Illustrative examples only: not deployed.** The bundles, pipelines, policies, jobs and tests in `examples/` show
> patterns for discussion. They have **not been deployed or run** in any Databricks workspace (no `databricks bundle
> validate`, `deploy` or `run` yet), and the pipeline and policy code is untested on Databricks. Static checks and rule
> tests run locally only. Treat everything as a starting point: review, adapt and test it in a non-production workspace
> with your own Legal, Enterprise Architecture and Cloud Engineering teams before any use. Sample data is fictional.

## Documents
| Document | Status |
|---|---|
| [Fine-Grained Access Control Best Practices](fine-grained-access-control-best-practices.html) | Interactive HTML page (open in a browser, works offline): control layers, regulation explorer, Texas, US federal, EMEA and Middle East tabs with reference architectures, persona simulators and pipeline cards, tag and policy builder, policy patterns, shared responsibility, rollout |
| [Regulatory landscape research (v0.3)](docs/regulatory-landscape-research.md) | Research draft: register of EMEA, Texas, other US state, US federal and global regimes, with citations and sources (not legal advice) |
| ABAC policy examples (Genomic Act, ITAR, SB 1188, DORA, GDPR, HIPAA, VARIANT masks, intersections, partition matrix) | In a Genie canvas; to be exported to `docs/` |

## Examples
| Example | Description |
|---|---|
| [abac_policies_bundle](examples/abac_policies_bundle/README.md) | **Illustrative, not deployed.** Example bundle: ABAC policies, composites, the policy partition matrix and inheritance-aware checks, plus the Texas routing, EMEA transfer-gate, Middle East residency and US federal DOJ-gate pipelines, persona tests and pytest checks, written for a sandbox catalog |

## Related sections
[developer-user-isolation-in-uc](../developer-user-isolation-in-uc/docs/uc-naming-convention-reference.md) · [workspace-architecture](../workspace-architecture/docs/document.md) · [sdlc-best-practices](../sdlc-best-practices/README.md)

Examples only. Not legal advice. Legal, Enterprise Architecture and Cloud Engineering own compliance decisions.

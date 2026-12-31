# Genie Factory — Practitioner Narrative (draft)

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: Phase 1 research (pre-review gate)

Audience: field engineers, data engineers and platform owners who run the GOMK SDK.

## What changes for you
| Today (SDK only) | With Factory |
|---|---|
| You pick the domain and write `sdk_config.json` by hand | You review a domain proposal with evidence and approve a launch manifest; Factory renders `sdk_config.json` and the genie-build-waves vars file |
| One project, one instance, one build at a time | Many projects prepared in parallel; builds launched in bounded batches with one report |
| Tuning ends when the SDK benchmark converges | Production findings feed tuning proposals in feature branches, with the SDK benchmark as the regression gate |
| Re-run by hand when the estate changes | Upkeep runs detect changes and propose updates |

## Dependency chain
Genie Build Waves (orchestration) -> GOMK SDK (one domain) -> Genie Factory (many domains, estate and feedback). Factory never edits SDK code or genie-build-waves code; it calls their public contracts: `sdk_config.json`, the scaffold, the run kit manifest, `validate_config`, `check_access`, `validate_manifest`, the build job and the run report.

## Safety rules you can rely on
* Proposals are recommendations. Builds start only from an approved manifest.
* Production is read-only for Factory. Changes arrive as feature branches and go through your normal SDLC.
* The collector reads curated views with row filters, never the base trace table.
* Learned ontology snippets are not edited; Factory changes the modeled knowledge that outranks them.
* Silver first: domain runs read silver tables; gold and lineage validate joins.

## What you do in a Factory cycle
1. Run the inventory and open the domain proposal.
2. Review with the domain owner; edit and approve the launch manifest.
3. Review the rendered configs (diff and hash), then launch the batch.
4. Watch the Factory run report; handle SDK owner stops as today.
5. Review weekly findings and tuning proposals; merge what passes.

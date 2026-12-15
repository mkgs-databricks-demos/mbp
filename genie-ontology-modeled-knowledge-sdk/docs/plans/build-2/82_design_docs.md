# Session 82: Design Docs for the Modeled Knowledge Feature Set (B29)

## Scope
L100 v0.2, new L200-I..L, L200-M kept in sync, updates to L200-C..H, and the mermaid diagrams, all describing what build 2 actually shipped (read the code and session summaries, not only REQUESTS).

## Context
* [REQUESTS B29](REQUESTS.md#b29-design-docs-for-the-modeled-knowledge-feature-set) (full list of docs and sections).
* Where shipped behavior differs from a decision (for example a B17 no-go forced `suggest`), document the shipped behavior and the reason.

## Tasks
1. L100 v0.2: feature tiers, `features` inputs, dashboards in bundles, waves 5.2, 5.6, 7.5, 8.5, decisions #8-#13, L200-M in the decomposition table.
2. New L200-I (dashboard), L200-J (relationships and query-time joins), L200-K (wikis), L200-L (preview gating and recommendations).
3. L200-C..H updates; L200-M sync (D14, D16, B17 verdict).
4. Diagrams 01-03 updated; new 06 and 07.

## Acceptance Criteria
- [ ] Gate check `design_links`: every relative link in `docs/design/**` and `docs/diagrams/**` resolves.

## Owned Paths
- `docs/design/**`, `docs/diagrams/**`

## Dependencies
- Session 80.

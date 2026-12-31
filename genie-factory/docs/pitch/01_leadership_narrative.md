# Genie Factory — Leadership Narrative (draft)

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: Phase 1 research (pre-review gate)

Audience: business and data leaders who sponsor Genie and Unity Catalog semantics.

## 1. The problem
Standing up trusted modeled knowledge for one domain already works: the GOMK SDK turns Unity Catalog assets and business context into metric views, Pages, a curated Genie Agent and a tuning plan. The next ask is never one domain. After a first run, one health plan asked for about 19 more use cases. Doing that one project at a time, by hand, does not scale, and nobody can see across the estate which domains matter most.

## 2. The insight
The estate already tells us where the domains are: lineage, usage, tags and existing dashboards show how the business actually uses its data. Production Genie usage then tells us where answers fall short. Both signals can be read safely, with governed, least-privilege access.

## 3. The solution: Genie Factory
A set of Genie skills and workflows on top of the SDK:
* **Find** — inventory the estate and propose domains and subdomains with evidence, for owners to approve.
* **Launch** — turn an approved list into SDK runs deterministically, with a human gate before any build.
* **Improve** — read production feedback and traces, and propose fixes in feature branches with benchmark tests; nothing changes in production without review and normal promotion.
* **Keep current** — scheduled checks for new and changed data, with proposed updates.

Genie building for Genie: Factory is built with Genie Code and its output is consumed by Genie One and Genie Agents.

## 4. Why it matters
* Scale from one domain to an estate with the same controls as the first.
* Spend modeling effort where demand and readiness are highest.
* Quality improves from real usage, with tests and owner approval on every change.
* Every decision traces back to a snapshot, a manifest and a review.

## 5. How we will roll it out
1. Prove certified domain agents in production first (existing SDK path).
2. Automate the launch of approved domains (track 2).
3. Add estate-level domain proposals (track 1).
4. Add production feedback and tuning proposals (track 3), then continuous upkeep (track 4).

## 6. The ask
Name domain owners for the first two to three domains, approve read-only access to audit and trace data in one non-production workspace for the spikes, and agree the review cadence.

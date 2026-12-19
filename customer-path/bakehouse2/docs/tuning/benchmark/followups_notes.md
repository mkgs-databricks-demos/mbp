# followups.yml notes (session 10c, wave 6)

Date checked: 2026-12-19. Rendered target `hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology`, warehouse `24087b85239cacac`, read-only.

## Themes
There is no `docs/evaluation/personas.md`, so the themes come from the stakeholders in `docs/research/01_domain_overview.md`. Each theme has two chains:

| theme | persona | chains |
|---|---|---|
| network_sales | franchisor leadership | x-c01, x-c02 |
| store_performance | franchise owners | x-c03, x-c04 |
| supplier_coverage | procurement | x-c05, x-c06 |
| customer_reach | marketing | x-c07, x-c08 |

Each chain has 2 to 4 turns. Later turns depend on earlier ones ("the top one", "those stores", "that group"), and the expected SQL re-derives the reference with a subquery so it runs on its own. Some chains test context handling: x-c01.t4 drops the country filter, x-c06.t3 swaps the ingredient grouping for continent, and x-c04 / x-c05 carry an entity from one metric view into another.

## Turn states (state, rows)

| turn | state | rows | turn | state | rows |
|---|---|---|---|---|---|
| x-c01.t1 | SUCCEEDED | 9 | x-c05.t1 | SUCCEEDED | 9 |
| x-c01.t2 | SUCCEEDED | 6 | x-c05.t2 | SUCCEEDED | 10 |
| x-c01.t3 | SUCCEEDED | 6 | x-c05.t3 | SUCCEEDED | 1 |
| x-c01.t4 | SUCCEEDED | 6 | x-c06.t1 | SUCCEEDED | 27 |
| x-c02.t1 | SUCCEEDED | 3 | x-c06.t2 | SUCCEEDED | 1 |
| x-c02.t2 | SUCCEEDED | 3 | x-c06.t3 | SUCCEEDED | 6 |
| x-c03.t1 | SUCCEEDED | 5 | x-c07.t1 | SUCCEEDED | 3 |
| x-c03.t2 | SUCCEEDED | 1 | x-c07.t2 | SUCCEEDED | 5 |
| x-c03.t3 | SUCCEEDED | 1 | x-c07.t3 | SUCCEEDED | 5 |
| x-c04.t1 | SUCCEEDED | 1 | x-c08.t1 | SUCCEEDED | 2 |
| x-c04.t2 | SUCCEEDED | 1 | x-c08.t2 | SUCCEEDED | 2 |
| x-c04.t3 | SUCCEEDED | 1 | x-c08.t3 | SUCCEEDED | 17 |

Note: in x-c07.t2 several US states tie on buyer count; the expected SQL breaks ties by state name, and a grader should accept any valid top-5 ordering.

## Coverage
`benchmark.coverage` on the folder counts 8 chains and 24 turns, outside the question totals and gates, and every turn has `expected_sql`. Chains are skipped by `to_space_benchmarks` / `run_eval` and are scored with `run_chains` / `score_chains`.

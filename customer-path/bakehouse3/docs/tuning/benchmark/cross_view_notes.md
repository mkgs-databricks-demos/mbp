# Cross-view benchmark notes (session 10c, wave 6)

Latest: run 126033531509731, executed 2026-12-21T21:55Z (see "Run 126033531509731" below). First recorded: run 392865100863850, executed 2026-12-21T13:07Z on warehouse `24087b85239cacac` (from `docs/registration/resolved_target.json`), read-only (every statement checked to start with SELECT/WITH and to contain no DML/DDL keyword). Questions were loaded with `genie_ontology_modeled_knowledge_sdk.benchmark.load_questions` (SDK wheel 0.2.3).

`cross_view.yml` was already present at benchmark_version 6 (owner decision 2026-12-20, frozen per B39). Question text, expected SQL, splits and versions are unchanged.

## Run 126033531509731: tag retag (tags are not frozen edits)

Per plan 10 and the owner decision in `docs/tuning/benchmark_review.md`, tags that named bakehouse2 fields were retagged to this child's metric view field names, using the same mapping as sessions 10a and 10b. `benchmark.frozen_changes(before, after)` returns `[]`.

| old tag (bakehouse2) | new tag (bakehouse3) | questions |
| --- | --- | --- |
| sales.Gross Sales Revenue | sales.Revenue | 28 |
| sales.Gross Sales Revenue All Payment Methods | sales.Revenue All Payment Methods | x-052 |
| sales.Gross Sales Revenue All Products | sales.Revenue All Products | x-053 |
| sales.Transaction Count All Payment Methods | sales.Transactions All Payment Methods | x-052 |
| sales.Units Sold All Products | sales.Units All Products | x-053 |
| sales.Payment Method Mix (Transactions) | sales.Payment Mix Share (Transactions) | x-021 |
| sales.Payment Method Mix (Value) | sales.Payment Mix Share (Revenue) | x-043 |
| sales.Product Sales Mix (Revenue) | sales.Product Mix Share (Revenue) | x-031 |
| sales.Product Sales Mix (Units) | sales.Product Mix Share (Units) | x-044 |
| sales.Sales per Store | sales.Franchise Sales per Location | x-017, x-026 |
| sales.Store Count | sales.Selling Franchise Count | x-014, x-015, x-026 |
| sales.Unique Customers | `note:unique_customers_not_in_sales_view` (no customer-count measure in the sales view; customer_activity has Active Customers) | x-034 |
| customer_activity.Customer Transaction Count | customer_activity.Customer Transactions | x-023, x-035, x-049 |
| supplier_coverage.Approved Supplier Count | supplier_coverage.Supplier Count + dimension Supplier Approved | x-042, x-053 |
| supplier_coverage.Approved Supplier Share | supplier_coverage.Supplier Count + dimension Supplier Approved | x-018 |
| supplier_coverage.Supplier Coverage | supplier_coverage.Supplied Franchise Count + Supplier Count | x-025 |
| supplier_coverage.Supplier Record Match Rate | supplier_coverage.Supplier Record Coverage Rate | x-016, x-045 |
| customer_activity.Transaction Week (dimension) | `unmodeled:transaction_week` | x-010, x-011 |
| customer_activity.Customer Gender (dimension) | `unmodeled:customer_gender` | x-023, x-032, x-051 |

### Statement states, run 126033531509731 (54 questions, 54 SUCCEEDED, 0 with zero rows)

Read-only on warehouse `24087b85239cacac` (each statement checked to start with SELECT/WITH and to contain no DML/DDL keyword).

| id | state | rows | statement_id |
| --- | --- | --- | --- |
| x-001 | SUCCEEDED | 2 | 01f1fd89-3f46-1406-95a2-786fce38a749 |
| x-002 | SUCCEEDED | 27 | 01f1fd89-3f4b-119b-a666-85f2eca9fb07 |
| x-003 | SUCCEEDED | 5 | 01f1fd89-3f4a-1d23-8fa9-7b3931834567 |
| x-004 | SUCCEEDED | 7 | 01f1fd89-3f44-1888-a66d-b1dc0a74d528 |
| x-005 | SUCCEEDED | 6 | 01f1fd89-3f4b-1e6d-b395-61370ec05c94 |
| x-006 | SUCCEEDED | 10 | 01f1fd89-3f4a-1565-ab8e-8733cabf3220 |
| x-007 | SUCCEEDED | 5 | 01f1fd89-3f47-1e96-a815-611cffd3f31e |
| x-008 | SUCCEEDED | 1 | 01f1fd89-3f48-1fd7-8030-8074f63dd316 |
| x-009 | SUCCEEDED | 17 | 01f1fd89-3fee-1bb3-8cfe-369542501e48 |
| x-010 | SUCCEEDED | 3 | 01f1fd89-3ff0-1f25-a5d1-176a9fa84785 |
| x-011 | SUCCEEDED | 3 | 01f1fd89-3ff0-1eed-97b6-7252896926c6 |
| x-012 | SUCCEEDED | 1 | 01f1fd89-3ff2-1a9e-b5cf-c8914fe0c98a |
| x-013 | SUCCEEDED | 1 | 01f1fd89-4005-1b6f-9f38-17a61eb3f0d9 |
| x-014 | SUCCEEDED | 1 | 01f1fd89-4006-1ac8-bf59-a25916805c32 |
| x-015 | SUCCEEDED | 9 | 01f1fd89-4008-1a28-80b7-66280b5dbbf7 |
| x-016 | SUCCEEDED | 9 | 01f1fd89-4013-1396-ba52-67f5d56e8d75 |
| x-017 | SUCCEEDED | 9 | 01f1fd89-4079-1076-9719-e96783eb74e4 |
| x-018 | SUCCEEDED | 1 | 01f1fd89-407f-1d44-bd8c-8af834326b5a |
| x-019 | SUCCEEDED | 21 | 01f1fd89-4080-1d2a-905d-b0cbb3df2580 |
| x-020 | SUCCEEDED | 162 | 01f1fd89-4081-132b-9955-9c5c20373e9e |
| x-021 | SUCCEEDED | 6 | 01f1fd89-4087-11fe-938e-3940073b2903 |
| x-022 | SUCCEEDED | 27 | 01f1fd89-409d-194c-b172-01c0240d66be |
| x-023 | SUCCEEDED | 10 | 01f1fd89-40b9-1130-9501-e4a0fe95a51c |
| x-024 | SUCCEEDED | 131 | 01f1fd89-40bb-19b2-98c7-55552f58946d |
| x-025 | SUCCEEDED | 9 | 01f1fd89-4124-14e6-ae86-26ac4ac4677b |
| x-026 | SUCCEEDED | 6 | 01f1fd89-4136-1220-b273-3deb4f581bd4 |
| x-027 | SUCCEEDED | 1 | 01f1fd89-4137-1aff-a6d0-8b65931da7fd |
| x-028 | SUCCEEDED | 3 | 01f1fd89-413a-1253-823c-94cc3cf11809 |
| x-029 | SUCCEEDED | 17 | 01f1fd89-4149-1b32-9682-1b8e7aaa62aa |
| x-030 | SUCCEEDED | 3 | 01f1fd89-4152-121a-9e05-0c085b83db2c |
| x-031 | SUCCEEDED | 12 | 01f1fd89-416f-1d91-90bd-723a6e2021c0 |
| x-032 | SUCCEEDED | 2 | 01f1fd89-4170-120d-bfc7-ac13f2efc468 |
| x-033 | SUCCEEDED | 5 | 01f1fd89-41d1-11f5-b398-c70c29b043f8 |
| x-034 | SUCCEEDED | 1 | 01f1fd89-41d0-18a5-a61d-e2cdf067304d |
| x-035 | SUCCEEDED | 1 | 01f1fd89-41e3-1f9b-b54f-88eb50d8053f |
| x-036 | SUCCEEDED | 1 | 01f1fd89-41eb-1229-ab1c-96b3c1d4d7fa |
| x-037 | SUCCEEDED | 1 | 01f1fd89-41f0-1950-b367-4dec8c7ab2b6 |
| x-038 | SUCCEEDED | 5 | 01f1fd89-41f0-18f8-a873-bc6707ae768a |
| x-039 | SUCCEEDED | 10 | 01f1fd89-420a-1d59-b844-8a24afe50ce0 |
| x-040 | SUCCEEDED | 21 | 01f1fd89-420b-1ba2-9844-bc5f8a3f8634 |
| x-041 | SUCCEEDED | 1 | 01f1fd89-4232-1208-8eb6-900c0687e768 |
| x-042 | SUCCEEDED | 9 | 01f1fd89-4256-1675-83f2-9bf18c79d2a8 |
| x-043 | SUCCEEDED | 21 | 01f1fd89-4255-1793-b74e-0b4da2a21924 |
| x-044 | SUCCEEDED | 12 | 01f1fd89-4257-10d9-a8cb-bbbe75f90da1 |
| x-045 | SUCCEEDED | 1 | 01f1fd89-4287-1a63-bd5d-decaefe7f919 |
| x-046 | SUCCEEDED | 27 | 01f1fd89-4289-173a-bf7f-96550f85f99a |
| x-047 | SUCCEEDED | 6 | 01f1fd89-429c-1329-b01e-9539b2145c59 |
| x-048 | SUCCEEDED | 5 | 01f1fd89-42a1-1010-901b-b13efee31863 |
| x-049 | SUCCEEDED | 1 | 01f1fd89-42c0-1632-8c9b-41fc939999d9 |
| x-050 | SUCCEEDED | 9 | 01f1fd89-42db-164e-a025-c3954d54999a |
| x-051 | SUCCEEDED | 3 | 01f1fd89-42e7-12dc-b546-f06d4ee8fa3a |
| x-052 | SUCCEEDED | 27 | 01f1fd89-42f1-1f30-8eb3-7d69b9facbbb |
| x-053 | SUCCEEDED | 6 | 01f1fd89-4321-1449-8c10-ac1bd0e46bad |
| x-054 | SUCCEEDED | 1 | 01f1fd89-4325-1cd5-ac5a-15ba22b6bd05 |

### Coverage after retag, run 126033531509731 (`benchmark.coverage`, SDK 0.2.3)

Own file: 54 questions, 53 cross_view + 1 breakdown (98.1% cross-view); per view customer_activity 21, sales 49, supplier_coverage 38; no unknown measure or dimension tags remain.

Combined set (group_a 28 + group_b 73 + cross_view 54): 155 questions (in 100-498), 53 cross-view (34.2%, at least 25%), per view customer_activity 49, sales 98, supplier_coverage 62 (each at least 12). Type mix: breakdown 28, cross_view 53, edge 9, filter 15, ratio 12, simple 11, synonym 12, time 15. Unknown tags: none.

Remaining combined `problems` (2, both single-view gaps in group A's view, for `docs/tuning/coverage_gaps.md`):

* metric view mv_bakehouse_retail_sales_customer_activity: measures never asked about: Repeat Customers, Repeat Customer Rate
* metric view mv_bakehouse_retail_sales_customer_activity: dimensions never asked about: Transaction ID, Customer ID, Customer Continent, Transaction Year

`docs/tuning/coverage_gaps.md` is listed as a 10c path in plan 10 but is not in this session's manifest `owned_paths`; the manifest wins, so this session did not write it (owner request in the status file).

KPI tiles (B28): 3 counter tiles, each with exactly 1 `tile:` question in the combined set (re-checked this run). Routing: not triggered (no `docs/previews/subagents.md`).

## Run 392865100863850 (earlier record, before the retag)

### Statement states (54 questions, 54 SUCCEEDED, 0 with zero rows)

| id | state | rows | statement_id |
| --- | --- | --- | --- |
| x-001 | SUCCEEDED | 2 | 01f1fd3f-5e72-1f81-baa4-e6e5e861f95d |
| x-002 | SUCCEEDED | 27 | 01f1fd3f-5e6d-1a3f-a122-a258db84a95d |
| x-003 | SUCCEEDED | 5 | 01f1fd3f-5e6b-1f13-8983-3ed3ec6abe16 |
| x-004 | SUCCEEDED | 7 | 01f1fd3f-5e6b-1440-8f26-afc0c040cf56 |
| x-005 | SUCCEEDED | 6 | 01f1fd3f-5e6f-136b-b37a-a13824e028b3 |
| x-006 | SUCCEEDED | 10 | 01f1fd3f-5e6c-10af-8382-a05f39371bbd |
| x-007 | SUCCEEDED | 5 | 01f1fd3f-5fb0-103e-87a9-e3a57a6934a2 |
| x-008 | SUCCEEDED | 1 | 01f1fd3f-5fae-1c44-919a-9dc2bc79b196 |
| x-009 | SUCCEEDED | 17 | 01f1fd3f-5fb3-13e2-be95-5335fba75705 |
| x-010 | SUCCEEDED | 3 | 01f1fd3f-5fb4-10eb-9be1-4d28008712a1 |
| x-011 | SUCCEEDED | 3 | 01f1fd3f-5fb9-1454-aedf-157307e39df9 |
| x-012 | SUCCEEDED | 1 | 01f1fd3f-5fbf-1dfa-9b77-e7adc20d71db |
| x-013 | SUCCEEDED | 1 | 01f1fd3f-604e-1fad-86bc-9281ef83f171 |
| x-014 | SUCCEEDED | 1 | 01f1fd3f-6058-1c8c-8884-181027b5442d |
| x-015 | SUCCEEDED | 9 | 01f1fd3f-6061-1496-a204-64bb85875ee0 |
| x-016 | SUCCEEDED | 9 | 01f1fd3f-605f-1472-8671-b7afa0c9a9d4 |
| x-017 | SUCCEEDED | 9 | 01f1fd3f-6063-1412-a957-5090a6b6280c |
| x-018 | SUCCEEDED | 1 | 01f1fd3f-6069-10da-89a8-6497d692d1c0 |
| x-019 | SUCCEEDED | 21 | 01f1fd3f-60fc-1ed8-9d4a-ebb82c681e4f |
| x-020 | SUCCEEDED | 162 | 01f1fd3f-60fe-1ac0-8eb5-8ecb8059b3e8 |
| x-021 | SUCCEEDED | 6 | 01f1fd3f-6145-1131-90a6-45dede696f11 |
| x-022 | SUCCEEDED | 27 | 01f1fd3f-6148-12e6-b1a3-9eaa96a186c8 |
| x-023 | SUCCEEDED | 10 | 01f1fd3f-615d-16e4-a353-73f47c60c9f8 |
| x-024 | SUCCEEDED | 131 | 01f1fd3f-6165-1909-8ce7-f05378c63278 |
| x-025 | SUCCEEDED | 9 | 01f1fd3f-619d-1c3b-939e-1d1e2e5bcc6e |
| x-026 | SUCCEEDED | 6 | 01f1fd3f-619b-1c01-adac-eeddfb3a756f |
| x-027 | SUCCEEDED | 1 | 01f1fd3f-6200-1e0a-845d-43956b7c0f98 |
| x-028 | SUCCEEDED | 3 | 01f1fd3f-6208-1f2d-b1f1-fa8a817a05a2 |
| x-029 | SUCCEEDED | 17 | 01f1fd3f-6210-1c1e-8e65-659352244303 |
| x-030 | SUCCEEDED | 3 | 01f1fd3f-621d-1ff4-adf7-6800725fb95f |
| x-031 | SUCCEEDED | 12 | 01f1fd3f-6243-160b-9935-d095d7366b44 |
| x-032 | SUCCEEDED | 2 | 01f1fd3f-625d-1978-baf8-e907176a9803 |
| x-033 | SUCCEEDED | 5 | 01f1fd3f-62a7-1c13-9063-5d2dffd1de4e |
| x-034 | SUCCEEDED | 1 | 01f1fd3f-62b4-1900-8fae-c221c1ca716e |
| x-035 | SUCCEEDED | 1 | 01f1fd3f-62b9-1dfc-88bf-06381852cf5a |
| x-036 | SUCCEEDED | 1 | 01f1fd3f-62c0-1aa7-8cce-537ee01d8a50 |
| x-037 | SUCCEEDED | 1 | 01f1fd3f-62f5-1e69-8960-db31f25cd5bb |
| x-038 | SUCCEEDED | 5 | 01f1fd3f-6309-10b5-9ae4-fa39dd256c46 |
| x-039 | SUCCEEDED | 10 | 01f1fd3f-6319-1166-8427-c3acc1d7d785 |
| x-040 | SUCCEEDED | 21 | 01f1fd3f-6337-163b-bad5-677bce8b6bed |
| x-041 | SUCCEEDED | 1 | 01f1fd3f-633b-1551-b191-6fc50ddaf432 |
| x-042 | SUCCEEDED | 9 | 01f1fd3f-633d-1d27-b9a8-da7c74bf6426 |
| x-043 | SUCCEEDED | 21 | 01f1fd3f-638f-1893-a7bd-1bb2817f1b16 |
| x-044 | SUCCEEDED | 12 | 01f1fd3f-63a5-155f-a572-b885f45bf2e0 |
| x-045 | SUCCEEDED | 1 | 01f1fd3f-63ba-19e4-97e8-424bbfcc4e7a |
| x-046 | SUCCEEDED | 27 | 01f1fd3f-63d9-1359-98a8-f5243834fba5 |
| x-047 | SUCCEEDED | 6 | 01f1fd3f-63d9-1935-a052-0c2fe76f9552 |
| x-048 | SUCCEEDED | 5 | 01f1fd3f-63d9-15d0-8626-6ca71837e1f4 |
| x-049 | SUCCEEDED | 1 | 01f1fd3f-6429-14e3-afb0-13758f59274d |
| x-050 | SUCCEEDED | 9 | 01f1fd3f-643a-1b64-850a-b3796b5ef4c0 |
| x-051 | SUCCEEDED | 3 | 01f1fd3f-6467-1956-89e0-84552ce69254 |
| x-052 | SUCCEEDED | 27 | 01f1fd3f-646d-1059-88aa-cb8998a2f5ef |
| x-053 | SUCCEEDED | 6 | 01f1fd3f-647c-1289-87a7-3520a5451424 |
| x-054 | SUCCEEDED | 1 | 01f1fd3f-6481-1654-a6b6-e32a1f56e7b1 |

### Coverage before the retag (run 392865100863850; superseded above)

Own file: 54 questions, 53 cross_view and 1 breakdown (cross-view share 98.1%). Per view: customer_activity 21, sales 49, supplier_coverage 38. (The 100-question minimum applies to the combined set, not this file.)

Combined set (group_a + group_b + cross_view): 139 questions (in range 100-498), 53 cross-view (38.1%, at least 25%), per view customer_activity 49, sales 86, supplier_coverage 58 (each at least 12). Type mix: breakdown 19, cross_view 53, edge 9, filter 12, ratio 11, simple 11, synonym 12, time 12. No duplicate ids across the three files and followups.yml.

Combined `problems` is **not empty**, so `benchmark_coverage` fails:

* Measures never asked about: customer_activity (Customer Transactions, Repeat Customers, Repeat Customer Rate); sales (Revenue, Revenue All Products, Product Mix Share (Revenue), Units All Products, Product Mix Share (Units), Transactions All Payment Methods, Payment Mix Share (Transactions), Revenue All Payment Methods, Payment Mix Share (Revenue), Selling Franchise Count, and 10 more); supplier_coverage (Supplier Record Coverage Rate).
* Dimensions never asked about: customer_activity (Transaction ID, Customer ID, Customer Continent, Transaction Year); sales (Transaction Hour, Day of Week, Franchise District, Customer Country, Customer Continent, Supplier Name, Supplier Approved); supplier_coverage (Franchise City, Supplier ID, Supplier City, Supplier Approved).
* Unknown measure tags (94 across the three files, e.g. `Gross Sales Revenue`, `Store Count`, `Supplier Record Match Rate` in this file) and unknown dimension tags (12, e.g. `customer_activity.Transaction Week`, `customer_activity.Customer Gender` in x-010, x-011, x-023, x-032, x-051).

Root cause: the frozen benchmark (version 6) carries tags that name another child's metric view fields (bakehouse2 naming, e.g. `Gross Sales Revenue` where this child's view has `Revenue`). The questions and SQL are valid (all SUCCEEDED against the source tables), but the tags do not map to this child's view fields, so coverage counts many fields as unasked. Fixing this needs either retagging frozen questions or new questions, and both change the frozen benchmark, which needs an owner decision (B39). Not changed here; see the owner request in the session status file.

### KPI tiles (B28)

`benchmark.kpi_tiles` on `ontology-genie-agents/dashboards/bakehouse_retail_sales.lvdash.json` returns 3 counter tiles; each has exactly one tagged question in the combined set: `tile:kpi_bakehouse_retail_sales_customer_activity` 1, `tile:kpi_bakehouse_retail_sales_sales` 1, `tile:kpi_bakehouse_retail_sales_supplier_coverage` 1.

### Routing

Not triggered: `docs/previews/subagents.md` does not exist (session 08c: single agent, no router). No `routing.yml` written.

# Databricks notebook source
# MAGIC %md
# MAGIC # Persona tests: regional pipelines (EMEA, Middle East, US federal)
# MAGIC
# MAGIC Row filters and masks are evaluated for the user who runs the query, so each persona must run this
# MAGIC notebook **as itself** (interactively, or as a job whose `run_as` is that persona's service principal).
# MAGIC
# MAGIC 1. A member of the governance group runs it with `mode = setup`. That maps the persona principals into the
# MAGIC    registers and writes the expected results to `security.persona_expectations`.
# MAGIC 2. Each persona runs it with `mode = check`. The notebook compares what that persona can see with the
# MAGIC    expectations and fails if anything differs.
# MAGIC
# MAGIC Personas must **not** be the governance group or the pipeline principal: both are exempt from these policies.
# MAGIC Expected counts assume the fictional sample data from `seed_regional_sample.py` and the three regional jobs.

# COMMAND ----------
for w, d in [
    ("mode", "check"),
    ("catalog", ""),
    ("emea_catalog", ""),
    ("me_catalog", ""),
    ("me_country", "SA"),
    ("usfed_catalog", ""),
    ("eu_third_country_principal", ""),
    ("eu_unmapped_principal", ""),
    ("me_in_country_principal", ""),
    ("me_group_abroad_principal", ""),
    ("me_unmapped_principal", ""),
    ("usfed_vendor_allowed_principal", ""),
    ("usfed_vendor_blocked_principal", ""),
]:
    dbutils.widgets.text(w, d)
W = {
    k: dbutils.widgets.get(k).strip()
    for k in [
        "mode",
        "catalog",
        "emea_catalog",
        "me_catalog",
        "me_country",
        "usfed_catalog",
        "eu_third_country_principal",
        "eu_unmapped_principal",
        "me_in_country_principal",
        "me_group_abroad_principal",
        "me_unmapped_principal",
        "usfed_vendor_allowed_principal",
        "usfed_vendor_blocked_principal",
    ]
}
CAT = W["catalog"]
assert CAT, "catalog is required"
EMEA, ME, US = W["emea_catalog"] or CAT, W["me_catalog"] or CAT, W["usfed_catalog"] or CAT
EXPECT = f"{CAT}.security.persona_expectations"
me_user = spark.sql("SELECT session_user() AS u").first().u
print("Running as:", me_user)

# COMMAND ----------
# MAGIC %md ## Expectations
# MAGIC Each row: persona principal, table, expected visible rows, and optional column checks:
# MAGIC `null_column` must be NULL on every visible row; `not_like_column` must never match `not_like_pattern`.


# COMMAND ----------
def expectations():
    p = W
    rows = []

    def add(principal, table, n, null_col=None, nl_col=None, nl_pat=None, note=""):
        if principal:
            rows.append((principal, table, n, null_col, nl_col, nl_pat, note))

    # EMEA: the third-country entity is admitted by the transfer register; masks still apply on Silver
    add(
        p["eu_third_country_principal"],
        f"{EMEA}.emea_global.health_claims_pseudo",
        4,
        note="register: demo-us-analytics (DPF)",
    )
    add(
        p["eu_third_country_principal"],
        f"{EMEA}.emea_silver.health_claims",
        4,
        "diagnosis",
        "customer_id",
        "C-%",
        "rows pass the gate, but IDs are pseudonymised and Art. 9 data is masked",
    )
    add(
        p["eu_unmapped_principal"], f"{EMEA}.emea_global.health_claims_pseudo", 0, note="no entity, country or approval"
    )
    add(p["eu_unmapped_principal"], f"{EMEA}.emea_silver.health_claims", 0)
    # Middle East: national data only in country; group products only for approved flows
    add(p["me_in_country_principal"], f"{ME}.me_silver.transactions", 4, note="identity attribute country = me_country")
    add(p["me_in_country_principal"], f"{ME}.me_group.transactions_pseudo", 0, note="not mapped to an approved flow")
    add(p["me_group_abroad_principal"], f"{ME}.me_silver.transactions", 0, note="outside the country")
    add(
        p["me_group_abroad_principal"],
        f"{ME}.me_group.transactions_pseudo",
        4,
        note="flow DEMO-01 (approved, unexpired)",
    )
    add(p["me_unmapped_principal"], f"{ME}.me_silver.transactions", 0)
    add(p["me_unmapped_principal"], f"{ME}.me_group.transactions_pseudo", 0)
    # US federal: vendor product only for vendors the DOJ status marks allowed
    add(
        p["usfed_vendor_allowed_principal"],
        f"{US}.usfed_vendor.claims_deid",
        2,
        note="India vendor, no country-of-concern link; Part 2 rows excluded",
    )
    add(
        p["usfed_vendor_blocked_principal"],
        f"{US}.usfed_vendor.claims_deid",
        0,
        note="parent company in a country of concern",
    )
    return rows


# COMMAND ----------
if W["mode"] == "setup":
    spark.sql(f"""CREATE TABLE IF NOT EXISTS {EXPECT} (
        principal STRING NOT NULL, table_name STRING NOT NULL, expected_rows INT NOT NULL,
        null_column STRING, not_like_column STRING, not_like_pattern STRING, note STRING)""")
    spark.sql(
        f"DELETE FROM {EXPECT} WHERE table_name LIKE '%emea_%' OR table_name LIKE '%me_%' OR table_name LIKE '%usfed_%'"
    )
    exp = expectations()
    assert exp, "set at least one persona principal widget"
    spark.createDataFrame(
        exp,
        "principal string, table_name string, expected_rows int, null_column string, "
        "not_like_column string, not_like_pattern string, note string",
    ).write.mode("append").saveAsTable(EXPECT)

    def run(sql):
        print("RUN:", sql.splitlines()[0][:110])
        spark.sql(sql)

    if W["eu_third_country_principal"]:
        run(f"DELETE FROM {CAT}.security.gdpr_principal_entity WHERE principal = '{W['eu_third_country_principal']}'")
        run(
            f"INSERT INTO {CAT}.security.gdpr_principal_entity VALUES ('{W['eu_third_country_principal']}', 'demo-us-analytics')"
        )
    if W["me_group_abroad_principal"]:
        run(f"DELETE FROM {ME}.me_gov.principal_entity WHERE principal = '{W['me_group_abroad_principal']}'")
        run(f"INSERT INTO {ME}.me_gov.principal_entity VALUES ('{W['me_group_abroad_principal']}', 'demo-group-risk')")
    if W["usfed_vendor_allowed_principal"]:
        run(
            f"UPDATE {US}.usfed_gov.vendor_registry SET principal = '{W['usfed_vendor_allowed_principal']}' WHERE vendor = 'demo-claims-vendor'"
        )
    if W["usfed_vendor_blocked_principal"]:
        run(
            f"UPDATE {US}.usfed_gov.vendor_registry SET principal = '{W['usfed_vendor_blocked_principal']}' WHERE vendor = 'demo-analytics-vendor'"
        )
    print("Setup done. Re-run the usfed_doj_gate pipeline so vendor_access_status picks up the principals,")
    print("and give each persona USE CATALOG / USE SCHEMA / SELECT on the tables it is tested against.")
    display(spark.table(EXPECT).orderBy("principal", "table_name"))
    dbutils.notebook.exit("setup complete")

# COMMAND ----------
# MAGIC %md ## Check (run as each persona)

# COMMAND ----------
from pyspark.sql import functions as F

attrs = spark.sql("SELECT user_identity_attribute_values(session_user(), 'country') AS country").first().country
print("Identity attribute country:", attrs)
exp = [r for r in spark.table(EXPECT).where(F.col("principal") == me_user).collect()]
assert exp, f"No expectations recorded for {me_user}. Run with mode = setup first."
results = []
for e in exp:
    try:
        df = spark.table(e.table_name)
        n = df.count()
        problems = []
        if n != e.expected_rows:
            problems.append(f"saw {n} rows, expected {e.expected_rows}")
        if e.null_column and n and df.where(F.col(e.null_column).isNotNull()).count():
            problems.append(f"{e.null_column} is not masked")
        if e.not_like_column and n and df.where(F.col(e.not_like_column).like(e.not_like_pattern)).count():
            problems.append(f"{e.not_like_column} shows raw values ({e.not_like_pattern})")
    except Exception as exc:  # no grant at all also proves no access when 0 rows are expected
        n, problems = (
            None,
            ([] if e.expected_rows == 0 and "PERMISSION" in str(exc).upper() else [f"error: {str(exc)[:160]}"]),
        )
    results.append((e.table_name, e.expected_rows, n, "PASS" if not problems else "FAIL", "; ".join(problems), e.note))
out = spark.createDataFrame(
    results, "table_name string, expected_rows int, seen_rows int, result string, problems string, note string"
)
display(out)
failed = [r for r in results if r[3] == "FAIL"]
assert not failed, f"{len(failed)} persona check(s) failed for {me_user}"
print(f"All {len(results)} checks passed for {me_user}")

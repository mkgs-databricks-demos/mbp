# US federal pipeline: Bronze -> typed Silver -> de-identified vendor product,
# bulk-data inventory (28 CFR 202 thresholds) and vendor access status for the DOJ gate.
from pyspark import pipelines as dp

from common import rules
from common.regional import load, register_bronze, typed_columns

CFG = load(spark, ("usfed_catalog",))
for src in CFG["bronze"]:
    register_bronze(dp, spark, CFG, src)
SRC = CFG["bronze"][0]
SIL = CFG["silver"]
VP = CFG["vendor_product"]
DOJ = CFG["doj"]


@dp.materialized_view(
    name=SIL["table"],
    cluster_by_auto=True,
    table_properties={"delta.enableChangeDataFeed": "true"},
    comment="US health claims, typed. PHI.",
)
@dp.expect_or_drop("member_present", "member_id IS NOT NULL")
@dp.expect("category_present", "data_category IS NOT NULL")
def claims_silver():
    b = spark.read.table(SRC["table"])
    return b.select("claim_id", "member_id", "service_date", *typed_columns(SIL["columns"]), "_object_metadata")


@dp.materialized_view(
    name=VP["table"], comment="De-identified (Safe Harbor-style) claims for approved vendors. No Part 2 records."
)
def claims_deid():
    return rules.deidentify(spark.read.table(SIL["table"]), VP["age_cap"], VP["exclude_part2"])


@dp.materialized_view(
    name=DOJ["inventory"],
    comment="Distinct US persons per covered data category over the lookback window vs bulk thresholds",
)
def bulk_inventory():
    return rules.bulk_inventory(
        spark.read.table(SIL["table"]), spark.read.table(DOJ["thresholds"]), DOJ["lookback_months"]
    )


@dp.materialized_view(
    name=DOJ["vendor_status"], comment="Vendor principals allowed to read vendor products under the DOJ rule"
)
def vendor_access_status():
    return rules.vendor_access(
        spark.read.table(DOJ["vendor_registry"]),
        spark.read.table(DOJ["countries_of_concern"]),
        spark.read.table(DOJ["inventory"]),
    )

# Routed Silver: shred the VARIANT payload into typed columns and publish Texas-routed
# members and everyone else to different catalogs. patient_state is the *policy* state:
# 'TX' for every Texas-routed member, so the ABAC SB 1188 filter fails closed as a second layer.
from pyspark import pipelines as dp
from pyspark.sql import functions as F
from utilities.config import load

CFG = load(spark)
RT, R = CFG["routing"], CFG["residency"]
DROP, WARN = CFG["expectations"]["routed_drop"], CFG["expectations"]["routed_warn"]
PROPS = {"delta.enableChangeDataFeed": "true"}


def routed():
    c = spark.read.table(RT["source"])
    s = spark.read.table(R["status"]).select("member_id", "route_tx", "current_state")
    shred = [F.expr(f"payload:{col['path']}::{col['type']}").alias(col["name"]) for col in CFG["silver_columns"]]
    j = c.join(s, RT["key"], "left").withColumn(
        "route_tx", F.coalesce("route_tx", F.lit(True))
    )  # no residency -> Texas
    return j.select(
        "claim_id",
        "member_id",
        F.when(F.col("route_tx"), F.lit("TX"))
        .otherwise(F.coalesce("current_state", F.lit("TX")))
        .alias("patient_state"),
        "fill_date",
        *shred,
        "route_tx",
        F.col("_metadata.file_path").alias("source_file"),
        "_object_metadata",
    )


def make_target(key, t):
    def target():
        return routed().where(t["where"])

    # Apply expectations before registering the dataset (decorator order matters)
    if t.get("leak_guard"):
        target = dp.expect_or_fail("no_texas_rows", "NOT route_tx")(target)
    target = dp.expect_all(WARN)(target)
    target = dp.expect_all_or_drop(DROP)(target)
    dp.materialized_view(
        name=t["table"],
        cluster_by_auto=True,
        table_properties=PROPS,
        comment=f"Pharmacy claims routed by residency ({key})",
    )(target)


for k, t in RT["targets"].items():
    make_target(k, t)

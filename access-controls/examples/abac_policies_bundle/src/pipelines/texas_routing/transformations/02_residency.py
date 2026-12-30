# Residency from eligibility: change view -> AUTO CDC SCD type 2 -> house SCD2 columns
# -> sticky-Texas status with Legal releases.
from pyspark import pipelines as dp
from pyspark.sql import functions as F
from utilities.config import load

R = load(spark)["residency"]


@dp.view(name=R["change_view"])
@dp.expect_or_drop("member_present", "member_id IS NOT NULL")
@dp.expect_or_drop("effective_ts_present", "effective_ts IS NOT NULL")
@dp.expect("state_present", "state IS NOT NULL")   # kept: a missing state routes to Texas
def residency_changes():
    return (spark.readStream.table(R["source"])
            .select("member_id", "effective_ts", "event_type",
                    F.upper(F.trim(F.expr(f"payload:{R['state_path']}::string"))).alias("state"),
                    F.expr(f"payload:{R['zip_path']}::string").alias("zip")))


dp.create_streaming_table(
    name=R["target"],
    comment="Member state of residence, SCD type 2 history from eligibility",
    cluster_by_auto=True,
    table_properties={"delta.enableChangeDataFeed": "true"})

dp.create_auto_cdc_flow(
    target=R["target"],
    source=R["change_view"],
    keys=R["keys"],
    sequence_by=R["sequence_by"],
    apply_as_deletes=F.col("event_type") == R["delete_event_type"],
    except_column_list=["event_type"],
    track_history_column_list=R["track_history"],
    stored_as_scd_type=2)


@dp.materialized_view(name=R["history"], cluster_by_auto=True,
                      comment="SCD2 residency with valid_from / valid_to / is_current")
def member_residency_history():
    return (spark.read.table(R["target"])
            .select("member_id", "state", "zip",
                    F.col("__START_AT").alias("valid_from"),
                    F.col("__END_AT").alias("valid_to"),
                    F.col("__END_AT").isNull().alias("is_current")))


@dp.materialized_view(name=R["status"],
                      comment="Sticky Texas: ever Texas or unknown -> Texas unless Legal released and current state is not Texas")
def member_tx_status():
    h = spark.read.table(R["history"])
    is_tx = F.coalesce(F.upper(F.trim("state")), F.lit("TX")) == "TX"
    agg = (h.groupBy("member_id")
            .agg(F.max(is_tx.cast("int")).alias("ever_tx"),
                 F.max(F.when(F.col("is_current"), F.col("state"))).alias("current_state")))
    rel = (spark.read.table(R["release_register"])
           .where("approved_by IS NOT NULL AND approved_by <> requested_by")
           .select("member_id").distinct()
           .withColumn("released", F.lit(True)))
    current_tx = F.coalesce(F.col("current_state"), F.lit("TX")) == "TX"
    return (agg.join(rel, "member_id", "left")
               .withColumn("released", F.coalesce("released", F.lit(False)))
               .withColumn("route_tx", (F.col("ever_tx") == 1) & ~(F.col("released") & ~current_tx)))

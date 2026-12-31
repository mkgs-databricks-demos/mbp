# Middle East residency pipeline: Bronze -> residency guard (quarantine vs Silver) -> group products.
from pyspark import pipelines as dp
from pyspark.sql import functions as F

from common import rules
from common.regional import load, pepper, register_bronze, typed_columns

CFG = load(spark, ("me_catalog", "me_country", "security_catalog"))
for src in CFG["bronze"]:
    register_bronze(dp, spark, CFG, src)
SRC = CFG["bronze"][0]
G = CFG["residency_guard"]
PSEUDO = CFG["products"]["pseudonymised"]
AGG = CFG["products"]["aggregates"]
BELONGS = rules.belongs_here(G["country"], G["allowed_domains"])


def typed():
    b = spark.read.table(SRC["table"])
    return b.select(
        "txn_id",
        "customer_id",
        F.upper("booking_country").alias("booking_country"),
        F.lower("data_domain").alias("data_domain"),
        *typed_columns(CFG["typed_columns"]),
        "_object_metadata",
    )


@dp.materialized_view(
    name=G["quarantine"], comment="Records for another country or sector. Kept in country, never published."
)
def residency_mismatch():
    return typed().where(~BELONGS)


@dp.materialized_view(
    name=CFG["silver"],
    cluster_by_auto=True,
    table_properties={"delta.enableChangeDataFeed": "true"},
    comment="In-country card transactions, typed.",
)
@dp.expect_or_drop("amount_present", "amount IS NOT NULL")
def transactions_silver():
    return typed().where(BELONGS)


@dp.materialized_view(
    name=PSEUDO["table"],
    cluster_by_auto=True,
    comment="Pseudonymised, stored in country; gated by the approved-flows register",
)
@dp.expect_or_fail("hashed_ids_present", "customer_id_h IS NOT NULL")
def transactions_pseudo():
    return rules.pseudonymise(
        spark.read.table(CFG["silver"]),
        pepper(spark, CFG["keys_table"]),
        PSEUDO["hash_columns"],
        PSEUDO["drop_columns"],
        generalise=[F.trunc("txn_ts", "month").alias("txn_month")],
    )


@dp.materialized_view(name=AGG["table"], comment="Aggregates for group reporting; small groups suppressed")
def transactions_agg():
    return rules.aggregate(spark.read.table(CFG["silver"]), AGG["group_by"], "txns", "amount", AGG["min_group_size"])

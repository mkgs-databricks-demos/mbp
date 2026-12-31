# EMEA transfer gate pipeline: Bronze -> typed Silver (erasure-aware) -> pseudonymised and aggregate products.
from pyspark import pipelines as dp
from pyspark.sql import functions as F

from common import rules
from common.regional import load, pepper, register_bronze, typed_columns

CFG = load(spark, ("emea_catalog", "security_catalog"))
for src in CFG["bronze"]:
    register_bronze(dp, spark, CFG, src)
SRC = CFG["bronze"][0]
SIL = CFG["silver"]
PSEUDO = CFG["products"]["pseudonymised"]
AGG = CFG["products"]["aggregates"]


@dp.materialized_view(
    name=SIL["table"],
    cluster_by_auto=True,
    table_properties={"delta.enableChangeDataFeed": "true"},
    comment="EU health claims, typed. Personal data; EU workspaces only.",
)
@dp.expect_or_drop("claim_id_present", "claim_id IS NOT NULL")
@dp.expect_or_drop("customer_id_present", "customer_id IS NOT NULL")
def health_claims_silver():
    b = spark.read.table(SRC["table"])
    typed = b.select("claim_id", "customer_id", "claim_date", *typed_columns(SIL["columns"]), "_object_metadata")
    return rules.not_erased(typed, spark.read.table(CFG["erasure_register"]))


@dp.materialized_view(
    name=PSEUDO["table"],
    cluster_by_auto=True,
    comment="Pseudonymised claims for gated third-country access. Still personal data.",
)
@dp.expect_or_fail("hashed_ids_present", "customer_id_h IS NOT NULL")
def health_claims_pseudo():
    return rules.pseudonymise(
        spark.read.table(SIL["table"]),
        pepper(spark, CFG["keys_table"]),
        PSEUDO["hash_columns"],
        PSEUDO["drop_columns"],
        generalise=[
            F.year("birth_date").alias("birth_year"),
            F.substring("postcode", 1, 2).alias("postcode_2"),
            F.trunc("claim_date", "month").alias("claim_month"),
        ],
    )


@dp.materialized_view(
    name=AGG["table"], comment="Aggregates for entities without a transfer basis; small groups suppressed"
)
def health_claims_agg():
    return rules.aggregate(
        spark.read.table(SIL["table"]), AGG["group_by"], "claims", "claim_amount", AGG["min_group_size"]
    )

"""Pure DataFrame rules used by the regional pipelines.

No pipeline imports here, so pytest can exercise the rules on a local SparkSession.
"""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def belongs_here(country: str, allowed_domains) -> "F.Column":
    """Middle East residency guard: booked in this country AND in an allowed sector.
    Missing country or domain fails closed (False)."""
    ok = (F.col("booking_country") == country) & F.col("data_domain").isin(list(allowed_domains))
    return F.coalesce(ok, F.lit(False))


def not_erased(df: DataFrame, erased: DataFrame, key: str = "customer_id") -> DataFrame:
    """Drop every subject listed in the erasure register."""
    return df.join(erased.select(key), key, "left_anti")


def pseudonymise(df: DataFrame, pepper_df: DataFrame, hash_columns, drop_columns, generalise=()) -> DataFrame:
    """Keyed SHA-256 for identifiers, drop listed columns, add generalised columns."""
    s = df.crossJoin(pepper_df)
    hashed = [F.sha2(F.concat(F.col("pepper"), F.col(c).cast("string")), 256).alias(c + "_h") for c in hash_columns]
    removed = set(hash_columns) | set(drop_columns) | {"pepper"}
    keep = [c for c in s.columns if c not in removed]
    return s.select(*hashed, *keep, *generalise)


def aggregate(df: DataFrame, group_by, count_name: str, sum_col: str, min_group_size: int) -> DataFrame:
    """Counts and amounts by group, suppressing groups smaller than min_group_size."""
    return (
        df.groupBy(*group_by)
        .agg(F.count("*").alias(count_name), F.sum(sum_col).alias("amount"))
        .where(F.col(count_name) >= min_group_size)
    )


def deidentify(df: DataFrame, age_cap: int = 90, exclude_part2: bool = True) -> DataFrame:
    """Safe Harbor-style vendor product: no IDs, year only, 3-digit ZIP, capped age.
    Part 2 records (and records with unknown Part 2 status) are excluded."""
    if exclude_part2:
        df = df.where(~F.coalesce(F.col("part2"), F.lit(True)))
    age = F.floor(F.months_between("service_date", "birth_date") / 12)
    return df.select(
        "data_category",
        "record",
        F.year("service_date").alias("service_year"),
        F.substring("zip", 1, 3).alias("zip3"),
        F.when(age >= age_cap, F.lit(f"{age_cap}+")).otherwise(age.cast("string")).alias("age"),
        "paid_amount",
    )


def bulk_inventory(claims: DataFrame, thresholds: DataFrame, lookback_months: int = 12, as_of=None) -> DataFrame:
    """Distinct US persons per covered category in the lookback window vs DOJ bulk thresholds."""
    anchor = F.current_date() if as_of is None else F.lit(as_of).cast("date")
    counts = (
        claims.where(F.col("service_date") >= F.add_months(anchor, -lookback_months))
        .groupBy("data_category")
        .agg(F.countDistinct("member_id").alias("us_persons"))
    )
    return counts.join(thresholds, "data_category", "left").withColumn(
        "over_threshold", F.coalesce(F.col("us_persons") > F.col("threshold"), F.lit(False))
    )


def vendor_access(registry: DataFrame, countries_of_concern: DataFrame, inventory: DataFrame) -> DataFrame:
    """A vendor principal may read vendor products only if neither its country nor its ultimate
    parent's country is a country of concern, it has a contract and BAA, it was not self-approved,
    and - once any covered category is over its bulk threshold - it has a CISA attestation."""
    coc = countries_of_concern.select("country_code")
    restricted = inventory.agg(
        (F.coalesce(F.max(F.col("over_threshold").cast("int")), F.lit(0)) == 1).alias("bulk_restricted")
    )
    j = (
        registry.join(coc.withColumnRenamed("country_code", "country").withColumn("cc", F.lit(True)), "country", "left")
        .join(
            coc.withColumnRenamed("country_code", "parent_country").withColumn("pc", F.lit(True)),
            "parent_country",
            "left",
        )
        .crossJoin(restricted)
    )
    allowed = (
        ~F.coalesce(F.col("cc"), F.lit(False))
        & ~F.coalesce(F.col("pc"), F.lit(False))
        & F.col("contract_ref").isNotNull()
        & F.col("baa_ref").isNotNull()
        & F.col("approved_by").isNotNull()
        & (F.col("approved_by") != F.col("requested_by"))
        & (~F.col("bulk_restricted") | F.coalesce(F.col("cisa_attested"), F.lit(False)))
    )
    return j.select(
        "vendor",
        "principal",
        "country",
        "parent_country",
        "bulk_restricted",
        F.coalesce(F.col("cisa_attested"), F.lit(False)).alias("cisa_attested"),
        F.coalesce(allowed, F.lit(False)).alias("allowed"),
    )

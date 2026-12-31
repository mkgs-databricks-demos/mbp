"""Behaviour of the regional pipeline rules (src/pipelines/common/rules.py) on fictional data."""

import datetime as dt
from decimal import Decimal

import pytest
from pyspark.sql import functions as F

from common import rules

pytestmark = pytest.mark.spark


def test_residency_guard_fails_closed(spark):
    df = spark.createDataFrame(
        [
            ("T-1", "SA", "banking"),
            ("T-2", "AE", "health"),
            ("T-3", "SA", "health"),
            ("T-4", None, "banking"),
            ("T-5", "SA", None),
        ],
        "txn_id string, booking_country string, data_domain string",
    )
    here = {r.txn_id for r in df.where(rules.belongs_here("SA", ["banking"])).collect()}
    quarantined = {r.txn_id for r in df.where(~rules.belongs_here("SA", ["banking"])).collect()}
    assert here == {"T-1"}
    assert quarantined == {"T-2", "T-3", "T-4", "T-5"}


def test_erased_subjects_are_removed(spark):
    claims = spark.createDataFrame([("C-1",), ("C-2",), ("C-3",)], "customer_id string")
    erased = spark.createDataFrame([("C-2", "DSR-1")], "customer_id string, dsr_ref string")
    assert {r.customer_id for r in rules.not_erased(claims, erased).collect()} == {"C-1", "C-3"}


def test_pseudonymise_hashes_drops_and_generalises(spark):
    df = spark.createDataFrame(
        [("C-1", "P-1", "Asthma", dt.date(1980, 5, 2), "10115", Decimal("95.00"))],
        "customer_id string, policy_id string, diagnosis string, birth_date date, postcode string, amount decimal(20,4)",
    )
    pep = spark.createDataFrame([("pepper-1",)], "pepper string")
    out = rules.pseudonymise(
        df,
        pep,
        ["customer_id", "policy_id"],
        ["diagnosis", "birth_date", "postcode"],
        generalise=[F.year("birth_date").alias("birth_year")],
    )
    assert set(out.columns) == {"customer_id_h", "policy_id_h", "amount", "birth_year"}
    row = out.collect()[0]
    assert row.customer_id_h != "C-1" and len(row.customer_id_h) == 64
    assert row.birth_year == 1980
    # Same pepper + value -> same hash (joinable); different pepper -> different hash
    again = rules.pseudonymise(df, pep, ["customer_id"], ["policy_id", "diagnosis", "birth_date", "postcode"])
    assert again.collect()[0].customer_id_h == row.customer_id_h
    other = rules.pseudonymise(
        df,
        spark.createDataFrame([("pepper-2",)], "pepper string"),
        ["customer_id"],
        ["policy_id", "diagnosis", "birth_date", "postcode"],
    )
    assert other.collect()[0].customer_id_h != row.customer_id_h


def test_aggregates_suppress_small_groups(spark):
    rows = [("DE", Decimal("1.00"))] * 10 + [("FR", Decimal("1.00"))] * 3
    df = spark.createDataFrame(rows, "country string, amount decimal(20,4)")
    out = {r.country: r.claims for r in rules.aggregate(df, ["country"], "claims", "amount", 10).collect()}
    assert out == {"DE": 10}


def test_deidentify_excludes_part2_and_caps_age(spark):
    df = spark.createDataFrame(
        [
            (
                "UC-1",
                "M-1",
                dt.date(2026, 9, 10),
                dt.date(1980, 3, 4),
                "77002",
                "personal_health",
                "Opioid visit",
                True,
                Decimal("240"),
            ),
            (
                "UC-2",
                "M-2",
                dt.date(2026, 9, 12),
                dt.date(1932, 7, 21),
                "10001",
                "personal_health",
                "Primary care",
                False,
                Decimal("95"),
            ),
            (
                "UC-3",
                "M-3",
                dt.date(2026, 9, 15),
                dt.date(1975, 12, 30),
                "60601",
                "personal_health",
                "Unknown status",
                None,
                Decimal("10"),
            ),
        ],
        "claim_id string, member_id string, service_date date, birth_date date, zip string, data_category string, "
        "record string, part2 boolean, paid_amount decimal(20,4)",
    )
    out = rules.deidentify(df).collect()
    assert len(out) == 1, "Part 2 and unknown Part 2 status are excluded"
    r = out[0]
    assert r.age == "90+" and r.zip3 == "100" and r.service_year == 2026
    assert not {"member_id", "claim_id", "birth_date", "zip", "service_date"} & set(rules.deidentify(df).columns)


def _claims(spark, n, category="personal_health", when=dt.date(2026, 9, 1)):
    return spark.createDataFrame(
        [(f"M-{i}", when, category) for i in range(n)], "member_id string, service_date date, data_category string"
    )


def _thresholds(spark):
    return spark.createDataFrame(
        [("personal_health", 10000, "US persons"), ("human_genomic", 100, "US persons")],
        "data_category string, threshold bigint, unit string",
    )


def test_bulk_inventory_threshold_and_lookback(spark):
    as_of = "2026-12-30"
    below = rules.bulk_inventory(_claims(spark, 50), _thresholds(spark), 12, as_of).collect()[0]
    assert below.us_persons == 50 and below.over_threshold is False
    genomic = rules.bulk_inventory(_claims(spark, 101, "human_genomic"), _thresholds(spark), 12, as_of).collect()[0]
    assert genomic.over_threshold is True
    old = rules.bulk_inventory(_claims(spark, 101, "human_genomic", dt.date(2025, 6, 1)), _thresholds(spark), 12, as_of)
    assert old.count() == 0, "records outside the lookback window are not counted"


REGISTRY = (
    "vendor string, principal string, country string, parent_country string, contract_ref string, "
    "baa_ref string, cisa_attested boolean, requested_by string, approved_by string"
)


def _vendors(spark):
    return spark.createDataFrame(
        [
            ("ok", "sp-ok", "IN", "IN", "MSA", "BAA", False, "mgmt", "counsel"),
            ("parent", "sp-parent", "SG", "CN", "MSA", "BAA", False, "mgmt", "counsel"),
            ("direct", "sp-direct", "RU", "RU", "MSA", "BAA", True, "mgmt", "counsel"),
            ("self", "sp-self", "IN", "IN", "MSA", "BAA", False, "mgmt", "mgmt"),
            ("nobaa", "sp-nobaa", "IN", "IN", "MSA", None, False, "mgmt", "counsel"),
            ("attested", "sp-attested", "IN", "IN", "MSA", "BAA", True, "mgmt", "counsel"),
        ],
        REGISTRY,
    )


def _coc(spark):
    return spark.createDataFrame(
        [(c,) for c in ["CN", "HK", "MO", "CU", "IR", "KP", "RU", "VE"]], "country_code string"
    )


def _inventory(spark, over):
    return spark.createDataFrame(
        [("personal_health", 100, 10000, over)],
        "data_category string, us_persons long, threshold bigint, over_threshold boolean",
    )


def test_vendor_access_below_threshold(spark):
    out = {
        r.vendor: r.allowed
        for r in rules.vendor_access(_vendors(spark), _coc(spark), _inventory(spark, False)).collect()
    }
    assert out == {"ok": True, "parent": False, "direct": False, "self": False, "nobaa": False, "attested": True}


def test_vendor_access_over_threshold_needs_cisa(spark):
    out = {
        r.vendor: r.allowed
        for r in rules.vendor_access(_vendors(spark), _coc(spark), _inventory(spark, True)).collect()
    }
    assert out["ok"] is False and out["attested"] is True and out["parent"] is False


def test_vendor_access_with_empty_inventory(spark):
    empty = spark.createDataFrame([], "data_category string, us_persons long, threshold bigint, over_threshold boolean")
    out = {r.vendor: r.allowed for r in rules.vendor_access(_vendors(spark), _coc(spark), empty).collect()}
    assert out["ok"] is True

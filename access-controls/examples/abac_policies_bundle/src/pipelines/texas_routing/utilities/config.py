"""Shared helpers for the Texas routing pipeline (imported from the pipeline root)."""

import yaml
from pyspark.sql import functions as F

CATALOG_KEYS = ("ingest_catalog", "tx_catalog", "nontx_catalog")


def load(spark):
    """Read routing.yml and substitute catalog names from pipeline configuration."""
    with open(spark.conf.get("config_path")) as f:
        raw = f.read()
    for k in CATALOG_KEYS:
        raw = raw.replace("${" + k + "}", spark.conf.get(k))
    return yaml.safe_load(raw)


def auto_loader_options(cfg):
    opts = {}
    for k, v in cfg["auto_loader"].items():
        opts["cloudFiles." + k] = str(v).lower() if isinstance(v, bool) else str(v)
    opts["singleVariantColumn"] = "payload"  # whole record as one VARIANT column
    return opts


def object_metadata(spark, cfg):
    """Custom provenance struct, same shape on every Bronze table."""
    return F.struct(
        F.lit(cfg["source_system"]).alias("source_system"),
        F.lit(str(cfg["config_version"])).alias("config_version"),
        F.lit(spark.conf.get("run_id", "unset")).alias("run_id"),
        F.lit(bool(cfg.get("synthetic", False))).alias("synthetic"),
        F.current_timestamp().alias("ingest_time"),
    ).alias("_object_metadata")

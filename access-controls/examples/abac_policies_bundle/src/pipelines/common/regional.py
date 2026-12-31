"""Shared helpers for the regional pipelines (EMEA, Middle East, US federal).
Imported from the pipeline root (root_path: src/pipelines)."""

import yaml
from pyspark.sql import functions as F


def load(spark, keys):
    """Read the pipeline's YAML config and substitute ${key} from pipeline configuration."""
    with open(spark.conf.get("config_path")) as f:
        raw = f.read()
    for k in keys:
        raw = raw.replace("${" + k + "}", spark.conf.get(k))
    return yaml.safe_load(raw)


def auto_loader_options(cfg):
    opts = {
        "cloudFiles." + k: (str(v).lower() if isinstance(v, bool) else str(v)) for k, v in cfg["auto_loader"].items()
    }
    opts["singleVariantColumn"] = "payload"
    return opts


def object_metadata(spark, cfg):
    return F.struct(
        F.lit(cfg["source_system"]).alias("source_system"),
        F.lit(str(cfg["config_version"])).alias("config_version"),
        F.lit(spark.conf.get("run_id", "unset")).alias("run_id"),
        F.lit(bool(cfg.get("synthetic", False))).alias("synthetic"),
        F.current_timestamp().alias("ingest_time"),
    ).alias("_object_metadata")


def register_bronze(dp, spark, cfg, src):
    """Bronze house pattern: typed key envelope + VARIANT payload + _metadata + _object_metadata,
    Auto Loader cleanup, and a never-cleaned Delta archive fed from Bronze."""
    opts = auto_loader_options(cfg)
    keys = [F.expr(f"payload:{c}::{t}").alias(c) for c, t in src["envelope"].items()]

    @dp.table(
        name=src["table"],
        comment=src["comment"],
        cluster_by_auto=True,
        table_properties={"delta.enableVariantShredding": "true"},
    )
    def bronze():
        return (
            spark.readStream.format("cloudFiles")
            .options(**opts)
            .load(src["landing_path"])
            .select(*keys, "payload", "_metadata", object_metadata(spark, cfg))
        )

    sink = f"{src['name']}_archive"
    dp.create_sink(name=sink, format="delta", options={"tableName": src["archive"]})

    @dp.append_flow(name=f"{sink}_flow", target=sink)
    def archive():
        return spark.readStream.table(src["table"])


def typed_columns(cols):
    """VARIANT payload paths -> typed, named columns, from YAML."""
    return [F.expr(f"payload:{c['path']}::{c['type']}").alias(c["name"]) for c in cols]


def pepper(spark, keys_table):
    """One-row DataFrame with the active pseudonymisation pepper (joined, never collected)."""
    return spark.read.table(keys_table).where("active").agg(F.max("pepper").alias("pepper"))


def keyed_hash(col):
    return F.sha2(F.concat(F.col("pepper"), F.col(col).cast("string")), 256)

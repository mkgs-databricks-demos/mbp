# Bronze: typed key envelope + VARIANT payload + _metadata + _object_metadata,
# Auto Loader cleanup, and a never-cleaned Delta archive sink fed from Bronze
# (so cleanSource cannot race it). One table + sink per entry in routing.yml.
from pyspark import pipelines as dp
from pyspark.sql import functions as F
from utilities.config import auto_loader_options, load, object_metadata

CFG = load(spark)
OPTS = auto_loader_options(CFG)


def make_bronze(src):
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
            .options(**OPTS)
            .load(src["landing_path"])
            .select(*keys, "payload", "_metadata", object_metadata(spark, CFG))
        )

    sink = f"{src['name']}_archive"
    dp.create_sink(name=sink, format="delta", options={"tableName": src["archive"]})

    @dp.append_flow(name=f"{sink}_flow", target=sink)
    def archive():
        return spark.readStream.table(src["table"])


for s in CFG["bronze"]:
    make_bronze(s)

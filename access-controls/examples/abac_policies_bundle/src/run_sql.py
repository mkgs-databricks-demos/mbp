# Databricks notebook source
# Runs one SQL template from src/sql: substitutes ${catalog}, ${governance_group},
# ${pipeline_principal}, ${ingest_catalog}, ${tx_catalog}, ${nontx_catalog} (only those used), splits on ";<newline>" and executes each statement.
# Statements containing the marker "@beta" are skipped when include_beta != "true".
import os
import re

PARAMS = [
    "catalog",
    "governance_group",
    "pipeline_principal",
    "ingest_catalog",
    "tx_catalog",
    "nontx_catalog",
    "emea_catalog",
    "me_catalog",
    "me_country",
    "me_residency",
    "usfed_catalog",
]
for w in ["sql_file", "include_beta"] + PARAMS:
    dbutils.widgets.text(w, "")
sql_file = dbutils.widgets.get("sql_file")
params = {k: dbutils.widgets.get(k) for k in PARAMS}
include_beta = dbutils.widgets.get("include_beta").strip().lower() == "true"
nb_path = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()
path = os.path.join("/Workspace" + os.path.dirname(nb_path), sql_file)
text = open(path).read()
for k, v in params.items():
    if "${" + k + "}" not in text:
        continue
    if not v:
        raise ValueError(f"Job parameter {k} is empty")
    text = text.replace("${" + k + "}", v)

# COMMAND ----------
ran = skipped = 0
for raw in re.split(r";\s*\n", text):
    body = "\n".join(line for line in raw.splitlines() if not line.strip().startswith("--")).strip()
    if not body:
        continue
    if "@beta" in raw and not include_beta:
        skipped += 1
        print("SKIP (beta):", body.splitlines()[0][:100])
        continue
    print("RUN:", body.splitlines()[0][:100])
    df = spark.sql(body)
    if body.lstrip().upper().startswith("SELECT"):
        df.collect()  # force evaluation so assert_true checks can fail the task
    ran += 1
print(f"{sql_file}: {ran} statements run, {skipped} beta statements skipped")

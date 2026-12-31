# Databricks notebook source
# Runs one SQL template from src/sql: substitutes ${catalog}, ${governance_group},
# ${pipeline_principal}, splits on ";<newline>" and executes each statement.
# Statements containing the marker "@beta" are skipped when include_beta != "true".
import os, re
for w in ["sql_file", "catalog", "governance_group", "pipeline_principal", "include_beta"]:
    dbutils.widgets.text(w, "")
sql_file = dbutils.widgets.get("sql_file")
params = {k: dbutils.widgets.get(k) for k in ["catalog", "governance_group", "pipeline_principal"]}
include_beta = dbutils.widgets.get("include_beta").strip().lower() == "true"
nb_path = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()
path = os.path.join("/Workspace" + os.path.dirname(nb_path), sql_file)
text = open(path).read()
for k, v in params.items():
    if not v:
        raise ValueError(f"Job parameter {k} is empty")
    text = text.replace("${" + k + "}", v)

# COMMAND ----------
ran = skipped = 0
for raw in re.split(r";\s*\n", text):
    body = "\n".join(l for l in raw.splitlines() if not l.strip().startswith("--")).strip()
    if not body:
        continue
    if "@beta" in raw and not include_beta:
        skipped += 1
        print("SKIP (beta):", body.splitlines()[0][:100])
        continue
    print("RUN:", body.splitlines()[0][:100])
    spark.sql(body)
    ran += 1
print(f"{sql_file}: {ran} statements run, {skipped} beta statements skipped")

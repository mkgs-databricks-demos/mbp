# Databricks notebook source
# Writes fictional sample files to the landing volume for the Texas routing pipeline.
# Members: M-1001 TX, M-1002 OK -> TX -> OK (sticky), M-1003 TX, M-1004 no state (fail closed),
# M-1005 NM. include_release=true also records a Legal release for M-1002.
import json
for w in ["ingest_catalog", "include_release"]:
    dbutils.widgets.text(w, "")
cat = dbutils.widgets.get("ingest_catalog")
include_release = dbutils.widgets.get("include_release").strip().lower() == "true"
assert cat, "Job parameter ingest_catalog is empty"
root = f"/Volumes/{cat}/tx_ingest_landing/files"

elig = [
    ("M-1001", "2024-01-15T00:00:00", "ENROLL", "TX", "75201"),
    ("M-1002", "2024-03-01T00:00:00", "ENROLL", "OK", "73102"),
    ("M-1002", "2026-06-15T00:00:00", "ADDRESS_CHANGE", "TX", "78701"),
    ("M-1002", "2026-11-02T00:00:00", "ADDRESS_CHANGE", "OK", "73102"),
    ("M-1003", "2023-09-01T00:00:00", "ENROLL", "TX", "77002"),
    ("M-1004", "2025-02-01T00:00:00", "ENROLL", None, None),
    ("M-1005", "2025-05-01T00:00:00", "ENROLL", "NM", "87501"),
]
claims = [
    ("C-9001", "M-1001", "2026-10-03", "00071015523", "Atorvastatin 20 mg", "18.40"),
    ("C-9002", "M-1002", "2026-10-05", "00093104801", "Metformin 500 mg", "9.10"),
    ("C-9003", "M-1003", "2026-10-07", "00074433902", "Adalimumab 40 mg", "6120.00"),
    ("C-9004", "M-1004", "2026-10-09", "00172375810", "Lisinopril 10 mg", "7.25"),
    ("C-9005", "M-1005", "2026-10-11", "00378180110", "Levothyroxine 50 mcg", "4.80"),
]
e_lines = [json.dumps({"member_id": m, "effective_ts": ts, "event_type": ev,
                       "address": {"state": st, "zip": z}}) for m, ts, ev, st, z in elig]
c_lines = [json.dumps({"claim_id": c, "member_id": m, "fill_date": d, "ndc": n,
                       "drug_name": dn, "paid_amount": p}) for c, m, d, n, dn, p in claims]
dbutils.fs.put(f"{root}/eligibility/eligibility_sample.json", "\n".join(e_lines), overwrite=True)
dbutils.fs.put(f"{root}/pharmacy_claims/claims_sample.json", "\n".join(c_lines), overwrite=True)
print(f"Wrote {len(e_lines)} eligibility events and {len(c_lines)} claims under {root}")

# COMMAND ----------
spark.sql(f"DELETE FROM {cat}.tx_governance.residency_releases WHERE member_id = 'M-1002'")
if include_release:
    spark.sql(f"""INSERT INTO {cat}.tx_governance.residency_releases VALUES
      ('M-1002', 'No longer a Texas resident; retention reviewed', 'claims-ops-lead',
       'privacy-counsel', 'LGL-0417', DATE'2026-12-01')""")
    print("Recorded fictional Legal release for M-1002")

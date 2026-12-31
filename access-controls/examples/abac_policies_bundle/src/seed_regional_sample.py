# Databricks notebook source
# Fictional sample files for the regional pipelines. region = emea | me | usfed.
import json

for w in ["region", "emea_catalog", "me_catalog", "me_country", "usfed_catalog"]:
    dbutils.widgets.text(w, "")
region = dbutils.widgets.get("region").strip().lower()


def put(path, rows):
    dbutils.fs.put(path, "\n".join(json.dumps(r) for r in rows), overwrite=True)
    print(f"Wrote {len(rows)} records to {path}")


if region == "emea":
    cat = dbutils.widgets.get("emea_catalog")
    put(
        f"/Volumes/{cat}/emea_landing/files/health_claims/claims_sample.json",
        [
            {
                "claim_id": "EC-1",
                "customer_id": "C-3001",
                "claim_date": "2026-10-04",
                "policy_id": "P-71",
                "country": "DE",
                "business_unit": "retail",
                "product_line": "health",
                "birth_date": "1971-05-02",
                "postcode": "10115",
                "diagnosis": "Type 2 diabetes",
                "claim_amount": "420.00",
            },
            {
                "claim_id": "EC-2",
                "customer_id": "C-3002",
                "claim_date": "2026-10-06",
                "policy_id": "P-72",
                "country": "FR",
                "business_unit": "retail",
                "product_line": "health",
                "birth_date": "1984-11-19",
                "postcode": "75001",
                "diagnosis": "Fractured wrist",
                "claim_amount": "1180.00",
            },
            {
                "claim_id": "EC-3",
                "customer_id": "C-3003",
                "claim_date": "2026-10-09",
                "policy_id": "P-73",
                "country": "NL",
                "business_unit": "corporate",
                "product_line": "health",
                "birth_date": "1990-02-27",
                "postcode": "1011",
                "diagnosis": "Asthma",
                "claim_amount": "95.00",
            },
            {
                "claim_id": "EC-4",
                "customer_id": "C-3004",
                "claim_date": "2026-10-12",
                "policy_id": "P-74",
                "country": "IE",
                "business_unit": "corporate",
                "product_line": "health",
                "birth_date": "1966-08-14",
                "postcode": "D02",
                "diagnosis": "Hypertension",
                "claim_amount": "60.00",
            },
        ],
    )
elif region == "me":
    cat, cc = dbutils.widgets.get("me_catalog"), dbutils.widgets.get("me_country") or "SA"
    put(
        f"/Volumes/{cat}/me_landing/files/transactions/txn_sample.json",
        [
            {
                "txn_id": "T-1",
                "customer_id": "K-4001",
                "booking_country": cc,
                "data_domain": "banking",
                "account_id": "A-11",
                "city": "Riyadh",
                "merchant_name": "Pharmacy",
                "amount": "85.00",
                "txn_ts": "2026-11-02T10:15:00",
            },
            {
                "txn_id": "T-2",
                "customer_id": "K-4002",
                "booking_country": cc,
                "data_domain": "banking",
                "account_id": "A-12",
                "city": "Jeddah",
                "merchant_name": "Electronics store",
                "amount": "2450.00",
                "txn_ts": "2026-11-03T18:40:00",
            },
            {
                "txn_id": "T-3",
                "customer_id": "K-4003",
                "booking_country": cc,
                "data_domain": "banking",
                "account_id": "A-13",
                "city": "Dammam",
                "merchant_name": "Fuel station",
                "amount": "120.00",
                "txn_ts": "2026-11-05T07:05:00",
            },
            {
                "txn_id": "T-4",
                "customer_id": "K-4004",
                "booking_country": cc,
                "data_domain": "banking",
                "account_id": "A-14",
                "city": "Riyadh",
                "merchant_name": "Online travel",
                "amount": "3900.00",
                "txn_ts": "2026-11-06T21:30:00",
            },
            {
                "txn_id": "T-5",
                "customer_id": "U-9001",
                "booking_country": "AE",
                "data_domain": "health",
                "account_id": None,
                "city": "Dubai",
                "merchant_name": "Clinic",
                "amount": "300.00",
                "txn_ts": "2026-11-07T09:00:00",
            },
        ],
    )
elif region == "usfed":
    cat = dbutils.widgets.get("usfed_catalog")
    put(
        f"/Volumes/{cat}/usfed_landing/files/claims/claims_sample.json",
        [
            {
                "claim_id": "UC-1",
                "member_id": "M-2001",
                "service_date": "2026-09-10",
                "birth_date": "1980-03-04",
                "zip": "77002",
                "data_category": "personal_health",
                "record": "Opioid treatment visit",
                "part2": True,
                "paid_amount": "240.00",
            },
            {
                "claim_id": "UC-2",
                "member_id": "M-2002",
                "service_date": "2026-09-12",
                "birth_date": "1932-07-21",
                "zip": "10001",
                "data_category": "personal_health",
                "record": "Primary care visit",
                "part2": False,
                "paid_amount": "95.00",
            },
            {
                "claim_id": "UC-3",
                "member_id": "M-2003",
                "service_date": "2026-09-15",
                "birth_date": "1975-12-30",
                "zip": "60601",
                "data_category": "personal_health",
                "record": "SUD counseling note",
                "part2": True,
                "paid_amount": "0.00",
            },
            {
                "claim_id": "UC-4",
                "member_id": "M-2004",
                "service_date": "2026-09-18",
                "birth_date": "1990-06-11",
                "zip": "94105",
                "data_category": "personal_health",
                "record": "Statin pharmacy fill",
                "part2": False,
                "paid_amount": "12.30",
            },
        ],
    )
else:
    raise ValueError("region must be emea, me or usfed")

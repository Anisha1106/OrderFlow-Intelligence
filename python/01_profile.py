"""Profile Olist CSVs with the Python standard library; sources remain untouched."""
from pathlib import Path
from collections import Counter
import csv, hashlib, json

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "archive"
OUT = ROOT / "data" / "profile" / "olist_profile_report.json"
KEYS = {
    "olist_customers_dataset": [["customer_id"], ["customer_unique_id"]],
    "olist_geolocation_dataset": [["geolocation_zip_code_prefix"]],
    "olist_order_items_dataset": [["order_id", "order_item_id"], ["order_id"]],
    "olist_order_payments_dataset": [["order_id", "payment_sequential"], ["order_id"]],
    "olist_order_reviews_dataset": [["review_id"], ["order_id"], ["review_id", "order_id"]],
    "olist_orders_dataset": [["order_id"], ["customer_id"]],
    "olist_products_dataset": [["product_id"]],
    "olist_sellers_dataset": [["seller_id"]],
    "product_category_name_translation": [["product_category_name"]],
}
report = {"source_directory": str(RAW), "tables": {}}
for path in sorted(RAW.glob("*.csv")):
    name = path.stem
    key_sets, distinct_sets = {}, {}
    for key in KEYS.get(name, []): key_sets["+".join(key)] = set()
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames or []
        blanks, row_count, exact_seen, exact_dups = Counter(), 0, set(), 0
        for row in reader:
            row_count += 1
            normalized = [((row.get(c) or "").strip()) for c in columns]
            for c, value in zip(columns, normalized):
                if not value: blanks[c] += 1
                if c.endswith("_id") or "zip_code_prefix" in c:
                    distinct_sets.setdefault(c, set()).add(value)
            digest = hashlib.sha256("\x1f".join(normalized).encode("utf-8")).digest()
            if digest in exact_seen: exact_dups += 1
            else: exact_seen.add(digest)
            for label in key_sets:
                parts = label.split("+")
                if all(p in row for p in parts): key_sets[label].add(tuple((row.get(p) or "").strip() for p in parts))
    keys = {}
    for label, vals in key_sets.items():
        keys[label] = {"distinct_combinations": len(vals), "duplicate_rows_by_key": row_count-len(vals), "unique": row_count == len(vals)}
    report["tables"][name] = {"file": path.name, "rows": row_count, "columns": columns, "blank_counts": dict(blanks), "exact_duplicate_rows": exact_dups, "key_checks": keys, "distinct_counts": {k: len(v) for k,v in distinct_sets.items()}}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
print(f"Wrote {OUT}")
for n,t in report["tables"].items(): print(f"{n}: {t['rows']:,} rows; exact duplicate rows={t['exact_duplicate_rows']}; blank cells={sum(t['blank_counts'].values())}")

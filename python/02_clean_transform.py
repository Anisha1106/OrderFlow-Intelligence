"""Trim cell edges, standardize blanks, validate types, and remove exact rows only."""
from pathlib import Path
from datetime import datetime
from decimal import Decimal, InvalidOperation
import csv, hashlib, json

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "archive", ROOT / "data" / "processed"
REPORT = ROOT / "data" / "profile" / "olist_cleaning_report.json"
DATE_COLS = {
 "olist_orders_dataset": ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date", "order_delivered_customer_date", "order_estimated_delivery_date"],
 "olist_order_items_dataset": ["shipping_limit_date"],
 "olist_order_reviews_dataset": ["review_creation_date", "review_answer_timestamp"],
}
NUMERIC_COLS = {
 "olist_order_items_dataset": ["order_item_id", "price", "freight_value"],
 "olist_order_payments_dataset": ["payment_sequential", "payment_installments", "payment_value"],
 "olist_order_reviews_dataset": ["review_score"],
 "olist_products_dataset": ["product_name_lenght", "product_description_lenght", "product_photos_qty", "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"],
 "olist_geolocation_dataset": ["geolocation_lat", "geolocation_lng"],
}
def check_value(value, kind):
    if value == "": return True
    try:
        if kind == "date": datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
        elif kind == "number": Decimal(value)
        return True
    except (ValueError, InvalidOperation): return False

OUT.mkdir(parents=True, exist_ok=True)
report = {"policy": "Trim whitespace at cell edges; represent blank cells as empty CSV fields; parse-check known dates and numeric fields. Remove only byte-equivalent logical rows after comparing all columns; no entity-level deduplication. IDs and ZIP prefixes remain text. Raw files are never modified.", "tables": {}}
for path in sorted(RAW.glob("*.csv")):
    name = path.stem; output = OUT / f"{name}.csv"
    with path.open(newline="", encoding="utf-8-sig") as src, output.open("w", newline="", encoding="utf-8") as dst:
        reader = csv.DictReader(src); cols = reader.fieldnames or []; writer = csv.DictWriter(dst, fieldnames=cols); writer.writeheader()
        seen, raw_rows, duplicates, blanks, errors = set(), 0, 0, 0, {}
        for row in reader:
            raw_rows += 1
            values = {c: ((row.get(c) or "").strip()) for c in cols}
            blanks += sum(v == "" for v in values.values())
            digest = hashlib.sha256("\x1f".join(values[c] for c in cols).encode("utf-8")).digest()
            if digest in seen: duplicates += 1; continue
            seen.add(digest)
            for c in DATE_COLS.get(name, []):
                if not check_value(values[c], "date"): errors[c] = errors.get(c, 0) + 1
            for c in NUMERIC_COLS.get(name, []):
                if not check_value(values[c], "number"): errors[c] = errors.get(c, 0) + 1
            writer.writerow(values)
    report["tables"][name] = {"raw_rows": raw_rows, "blank_cells_before": blanks, "exact_duplicate_rows_removed": duplicates, "output_rows": raw_rows-duplicates, "parse_errors_by_column": errors, "output_file": str(output.relative_to(ROOT))}
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
print(f"Wrote cleaned tables under {OUT}")
for n,t in report["tables"].items(): print(f"{n}: {t['raw_rows']:,} -> {t['output_rows']:,}; exact duplicates removed={t['exact_duplicate_rows_removed']}; blanks={t['blank_cells_before']}; parse errors={sum(t['parse_errors_by_column'].values())}")

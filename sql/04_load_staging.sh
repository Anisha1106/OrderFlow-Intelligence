#!/usr/bin/env bash
set -euo pipefail

: "${PGDATABASE:=orderflow_intelligence}"
: "${PROCESSED_DIR:=$(cd "$(dirname "$0")/.." && pwd)/data/processed}"
export PGDATABASE PROCESSED_DIR

psql -X -v ON_ERROR_STOP=1 -d "$PGDATABASE" <<'SQL'
TRUNCATE stg.customers, stg.orders, stg.order_items, stg.payments, stg.reviews,
         stg.products, stg.sellers, stg.geolocation, stg.category_translation;
SQL

copy_csv() {
  local table="$1" file="$2"
  local path="$PROCESSED_DIR/$file"
  if [[ ! -f "$path" ]]; then echo "Missing processed CSV: $path" >&2; exit 1; fi
  psql -X -v ON_ERROR_STOP=1 -d "$PGDATABASE" \
    -c "\\copy $table FROM '$path' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')"
}
copy_csv stg.customers olist_customers_dataset.csv
copy_csv stg.orders olist_orders_dataset.csv
copy_csv stg.order_items olist_order_items_dataset.csv
copy_csv stg.payments olist_order_payments_dataset.csv
copy_csv stg.reviews olist_order_reviews_dataset.csv
copy_csv stg.products olist_products_dataset.csv
copy_csv stg.sellers olist_sellers_dataset.csv
copy_csv stg.geolocation olist_geolocation_dataset.csv
copy_csv stg.category_translation product_category_name_translation.csv

# OrderFlow Intelligence — Data Quality

## Cleaning policy

1. Keep the Olist archive files unchanged.
2. Trim leading/trailing whitespace in each CSV cell; represent blank values as empty fields in processed CSVs.
3. Parse-check known date and numeric fields without guessing replacements for missing values.
4. Remove a row only when its complete normalized row matches another row across every column.
5. Keep source IDs and ZIP prefixes as text.
6. Preserve separate order-item, payment, and review row grains.

The cleaning report records **261,831** full-row duplicate records removed from geolocation. No full-row duplicate was found in the other eight tables. Blank optional review text, product attributes, and order timestamps remain missing.

## Validation scripts

Run from the repository root:

```bash
python3 python/01_profile.py
python3 python/02_clean_transform.py
python3 python/03_validate.py
```

`03_validate.py` checks expected cleaned row counts, candidate key uniqueness, review compound-key uniqueness, key relationships, purchase timestamps, review score range, and nonnegative payment/item values. Current CSV validation result: **20 passed, 0 failed**. See `data/profile/olist_validation_report.json`.

## Verified cleaned row counts

| Table | Rows |
|---|---:|
| Customers | 99,441 |
| Orders | 99,441 |
| Order items | 112,650 |
| Payments | 103,886 |
| Reviews | 99,224 |
| Products | 32,951 |
| Sellers | 3,095 |
| Geolocation after exact-row deduplication | 738,332 |
| Category translation | 71 |

## Key and relationship rules

- `customers.customer_id`, `orders.order_id`, `products.product_id`, and `sellers.seller_id` are unique in their respective tables.
- `orders.customer_id` is unique in this export and references `customers.customer_id`.
- Order items use (`order_id`, `order_item_id`); payments use (`order_id`, `payment_sequential`).
- Reviews use source row grain. Neither `review_id` nor `order_id` alone is unique; (`review_id`, `order_id`) is unique in these files.
- Geolocation ZIP prefix is intentionally nonunique.
- All item, payment, and review order IDs matched orders; item product and seller IDs matched their dimensions in Python validation.

## PostgreSQL checks

The `sql/run_pipeline.sh` runner executes `sql/09_data_quality_checks.sql` after loading. It checks expected stage/fact counts, business-grain uniqueness, source and dimension lookups, valid score/amount/date rules, and reconciles item price, freight, and payments to same-grain staging totals.

**PostgreSQL validation passed on a temporary local PostgreSQL 16.15 cluster** using a Unix socket and no TCP listener. All **34 SQL checks passed, 0 failed**. The warehouse loaded 99,441 orders, 112,650 order items, 103,886 payments, and 99,224 reviews. `DimDate` contains 800 dates from 2016-09-04 through 2018-11-12. Item price reconciled to **R$13,591,643.70**, freight to **R$2,251,909.54**, and payment value to **R$16,008,872.12**. See [`data/profile/postgres_validation_report.json`](../data/profile/postgres_validation_report.json), [`postgres_dq_results.txt`](../data/profile/postgres_dq_results.txt), and [`postgres_findings_results.txt`](../data/profile/postgres_findings_results.txt). The temporary database is not a persistent user server; rerun the pipeline on the target instance. If source files change, regenerate Python reports and update fixed row-count baselines before checks.

## Known limitations

- Dataset timestamps and date range describe the historical file, not current Olist operations.
- Missing values are retained; decisions to exclude or impute them require an analytical reason.
- Seller state cannot directly classify order-level payments or reviews without a business rule.
- Type conversion and checks passed on PostgreSQL 16.15. Verify again if the target PostgreSQL version or source files differ.

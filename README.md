# OrderFlow Intelligence

A portfolio project for Olist Brazilian E-Commerce analytics using Python, PostgreSQL, and Power BI. It demonstrates source profiling, grain-aware cleaning, dimensional modeling, data quality checks, DAX design, and a three-page report plan.

> **Current status:** Olist CSV profiling, cleaning, and Python validation are complete. The PostgreSQL pipeline ran on a temporary PostgreSQL 16.15 instance and all 34 SQL quality checks passed. The temporary instance is stopped after verification; Power BI Desktop/PBIX, RLS, and screenshots remain pending. Do not present the old reference PBIX or image as an OrderFlow report.

## Project objective

Make Olist order, item, payment, review, product, customer, and seller data usable for clear sales and delivery decisions while preserving each source table's grain.

## Verified source summary

- Nine CSV tables in `archive/`.
- 99,441 orders and customer records; 112,650 item rows; 103,886 payment rows; 99,224 review rows.
- 261,831 exact full-row duplicates removed from geolocation after comparing all columns; the processed file contains 738,332 rows.
- Python validation: 20 checks passed, 0 failed. See `data/profile/olist_validation_report.json`.
- Currency results and recommendations are listed in [`docs/findings.md`](docs/findings.md). Revenue is defined as item price, excluding freight.

## Architecture

```mermaid
flowchart LR
  A[Olist CSVs] --> B[Python profile, clean, validate]
  B --> C[Processed tables]
  C --> D[PostgreSQL staging]
  D --> E[Star schema]
  E --> F[Power BI semantic model]
  F --> G[Sales Overview]
  F --> H[Delivery and Reviews]
  F --> I[Product and Seller Details]
```

The full model and fact grains are in [`docs/architecture.md`](docs/architecture.md). The warehouse has four separate facts: orders, order items, payments, and reviews.

## Repository layout

```text
archive/                 Olist source CSVs
python/                  Profile, clean, and pre-load validation scripts
data/processed/          Cleaned table CSVs (generated locally)
data/profile/            JSON profile, cleaning, and validation reports
sql/                     PostgreSQL staging, dimensions, facts, load, and checks
powerbi/                 Reference PBIX (not an OrderFlow report)
docs/                    Architecture, dictionary, findings, DAX, report guide, interview prep
```

## Run the Python stages

Run from the project folder:

```bash
python3 python/01_profile.py
python3 python/02_clean_transform.py
python3 python/03_validate.py
```

Raw files in `archive/` are not modified. The processed files are written under `data/processed/`.

## Run PostgreSQL

The runner reads `PGHOST`, `PGPORT`, `PGUSER`, `PGDATABASE`, and `PROCESSED_DIR`. Start PostgreSQL, then run from the repository root with `psql` installed:

```bash
PGHOST=localhost PGPORT=5432 PGUSER="$USER" PGDATABASE=orderflow_intelligence \
  PROCESSED_DIR="$(pwd)/data/processed" ./sql/run_pipeline.sh
```

`04_load_staging.sh` uses PostgreSQL client-side `\copy` from the processed folder. The runner executes `09_data_quality_checks.sql` and `10_findings_queries.sql` after loading. The pipeline was verified on a temporary PostgreSQL 16.15 cluster; see `data/profile/postgres_validation_report.json`. Rerun on your persistent PostgreSQL instance if you use a different host/version or refreshed source files.

See [`docs/data_quality.md`](docs/data_quality.md) for expected counts, key rules, and limitations.

## Power BI report

### Connect Power BI Desktop to PostgreSQL

1. Open Power BI Desktop and choose **Home > Get data > PostgreSQL database**.
2. Enter your PostgreSQL host and database (`orderflow_intelligence`). Choose **Import**.
3. Sign in with a PostgreSQL account that has read access to the `dw` schema.
4. In Navigator, select the reporting dimensions and facts: `dim_date`, `dim_customer`, `dim_seller`, `dim_product`, `fact_orders`, `fact_order_items`, `fact_payments`, and `fact_reviews`.
5. In Power Query, rename the imported model tables to friendly aliases used in the DAX guide: `DimDate`, `DimCustomer`, `DimSeller`, `DimProduct`, `FactOrders`, `FactOrderItems`, `FactPayments`, and `FactReviews`. Keep their lower snake-case column names.
6. Create one-to-many, single-direction relationships from dimensions to facts. Do not relate facts directly. Mark `DimDate[full_date]` as the date column and sort month/day names by their numeric columns.
7. Add the DAX measures from [`docs/dax_measures.md`](docs/dax_measures.md). The measure set covers revenue, orders, average order value, previous year, YoY %, YTD, contribution %, ranking, late delivery %, delivery days, review score, and repeat customer %.

### Planned report pages

| Page | Business question | Main content |
|---|---|---|
| **Sales Overview** | How are item sales changing, and which categories contribute most? | Revenue, orders, average order value, YoY%; monthly revenue line; top categories; seller-state revenue. |
| **Delivery and Reviews** | How reliably are orders delivered, and how do review scores vary? | Late delivery %, average delivery days, review score cards; late/on-time trend; customer-state delivery comparison; review-score distribution. |
| **Product and Seller Details** | Which categories and sellers drive item revenue and freight? | Category/seller matrix, top sellers, revenue, freight, category contribution, ranking. |

The source has no human-readable product or seller names. Product detail is at category level; sellers use seller IDs. Revenue is item price and excludes freight. Payment value remains separate to avoid mixing fact grains.

### Report interactions and formatting

The build plan includes seller/category drill-through pages, a category report-page tooltip, revenue data bars, and rule-based colors for late delivery and review scores. Detailed field mappings, visual setup, and click-by-click steps are in [`docs/powerbi_report_build.md`](docs/powerbi_report_build.md).

### Row-level security and data verification

Seller-state RLS is **not implemented or tested yet**. Seller state maps directly to order-item rows, but orders, payments, and reviews have no seller key. Do not treat a seller-state slicer as security. Define and test the order-level access rule before exposing those facts to the role.

Compare Power BI revenue with `SUM(dw.fact_order_items.price)`, freight with `SUM(dw.fact_order_items.freight_value)`, payment value with `SUM(dw.fact_payments.payment_value)`, orders with `COUNT(*) FROM dw.fact_orders`, and average review score with `AVG(dw.fact_reviews.review_score)`. The temporary PostgreSQL 16.15 run passed 34 SQL checks; saved results are under `data/profile/postgres_*`.

### PBIX and screenshots status

The actual OrderFlow PBIX has **not** been built because Power BI Desktop is unavailable in this working environment. No OrderFlow report screenshots are available yet. After building and validating the report, add genuine captures to `docs/screenshots/` for Sales Overview, Delivery and Reviews, Product and Seller Details, and the seller-state RLS test. Do not use the legacy `powerbi/Sales_Analytics.pbix` or `docs/powerbi_dashboard.png` as Olist report evidence.

Publishing, licensing, gateway, and scheduled refresh steps are conditional on your Power BI license and PostgreSQL network setup; see [`docs/publishing_refresh.md`](docs/publishing_refresh.md).

## Verified findings

Read [`docs/findings.md`](docs/findings.md) for five source-data findings and bounded recommendations. They were computed from the CSVs and reproduced by `10_findings_queries.sql` on the temporary PostgreSQL instance; they are not Power BI report output.

## Interview practice

[`docs/interview_questions.md`](docs/interview_questions.md) contains 15 project-specific questions and answers.

## Data dictionary

[`docs/data_dictionary.md`](docs/data_dictionary.md) documents each source table's grain, keys, fields, and warehouse mapping.

## Needs completion on a PostgreSQL and Power BI Desktop setup

1. Run the verified pipeline on the persistent PostgreSQL instance and confirm the results match the temporary run.
2. Load the warehouse in Power BI Desktop, mark `DimDate`, create and validate measures.
3. Build the pages, drill-through, tooltip, and seller-state RLS role; test role behavior, especially order-level facts without seller keys.
4. Compare key Power BI totals with PostgreSQL and save genuine report screenshots.
5. Verify Power BI licensing, gateway/network configuration, credentials, and refresh policy before documenting publish/scheduled refresh as available.

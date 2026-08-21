# Data Engineering Pipeline Architecture

## 1. Overview

The `sales-data-engineering-pipeline` project implements an end-to-end data engineering pipeline that transforms a large raw CSV dataset into a validated SQL Server dimensional data warehouse and a Power BI analytics dashboard.

The architecture separates the pipeline into distinct processing and analytical layers:

```text
Raw Data
   ↓
Python Processing
   ↓
Processed Data
   ↓
SQL Server Staging
   ↓
Dimensional Data Warehouse
   ↓
Data Quality
   ↓
Power BI
```

---

# 2. End-to-End Architecture

```text
                         RAW DATA
                            │
                            ▼
                  sales_5000000.csv
                    5,000,000 rows
                            │
                            ▼
                    PYTHON / PANDAS
                            │
             ┌──────────────┼──────────────┐
             ▼              ▼              ▼
         Profiling       Cleaning      Validation
             │              │              │
             └──────────────┼──────────────┘
                            ▼
                  sales_clean.csv
                  2,097,152 rows
                            │
                            ▼
                  SQL SERVER STAGING
                            │
                        stg.sales
                            │
                            ▼
                  DIMENSIONAL MODEL
                            │
             ┌──────────────┼──────────────┐
             ▼              ▼              ▼
         Dimensions      FactSales      Data Quality
             │              │              │
             └──────────────┼──────────────┘
                            ▼
                         POWER BI
                            │
                            ▼
                  ANALYTICS DASHBOARD
```

---

# 3. Layer 1 — Raw Data

The source is a CSV flat file:

```text
sales_5000000.csv
```

Characteristics:

```text
5,000,000 rows
14 columns
~596 MB
```

The raw dataset contains exact duplicate rows.

The raw dataset is treated as immutable.

The pipeline never modifies the original source file.

Because of its large size, the raw CSV is excluded from the GitHub repository.

---

# 4. Layer 2 — Python Processing

Python and Pandas are used as the first processing layer.

The Python pipeline contains three scripts.

## Profiling

```text
python/01_profile.py
```

Responsibilities:

* inspect the source structure;
* identify data types;
* detect NULL values;
* analyze duplicates;
* analyze cardinality;
* validate dates;
* verify financial calculations;
* generate a profiling report.

Output:

```text
data/profile/profile_report.json
```

---

## Cleaning and Transformation

```text
python/02_clean_transform.py
```

Responsibilities:

* standardize source column names;
* remove exact duplicate rows;
* perform required transformations;
* generate the processed dataset;
* generate a cleaning report.

Output:

```text
data/processed/sales_clean.csv
data/profile/cleaning_report.json
```

The main row-count transformation is:

```text
5,000,000
    ↓
2,097,152
```

---

## Validation

```text
python/03_validate.py
```

The validation script verifies the cleaned dataset before SQL Server loading.

Output:

```text
data/profile/validation_report.json
```

Final Python validation status:

```text
PASS
```

---

# 5. Layer 3 — SQL Server Staging

Database:

```text
SalesDataEngineering
```

The staging schema is:

```text
stg
```

The main staging table is:

```text
stg.sales
```

The processed CSV is loaded into staging before dimensional transformation.

The staging layer provides a controlled intermediate representation of the cleaned source data.

---

# 6. Layer 4 — Dimensional Data Warehouse

The warehouse schema is:

```text
dw
```

The dimensional model follows a Kimball-style star schema.

The final dimensions are:

```text
dw.DimDate
dw.DimGeography
dw.DimItem
dw.DimSalesOrder
```

The central fact table is:

```text
dw.FactSales
```

---

# 7. DimDate

`DimDate` contains calendar attributes:

```text
DateKey
FullDate
CalendarYear
QuarterNumber
MonthNumber
MonthName
DayOfMonth
DayOfWeekNumber
DayOfWeekName
```

The dimension is used as a role-playing dimension.

The two date roles are:

```text
Order_Date → OrderDateKey
Ship_Date  → ShipDateKey
```

This allows the same date dimension to support both order and shipment analysis.

---

# 8. DimGeography

`DimGeography` contains:

```text
GeographyKey
Region
Country
```

The dimension contains unique `Region + Country` combinations.

Final row count:

```text
185
```

---

# 9. DimItem

`DimItem` contains:

```text
ItemKey
Item_Type
Unit_Price
Unit_Cost
```

The source analysis established:

```text
Item_Type → Unit_Price
Item_Type → Unit_Cost
```

Therefore, `Unit_Price` and `Unit_Cost` are stored in the dimension rather than duplicated in the fact table.

Final row count:

```text
12
```

---

# 10. DimSalesOrder

`DimSalesOrder` is implemented as a junk dimension.

It contains:

```text
SalesOrderKey
Sales_Channel
Order_Priority
```

The dimension stores unique combinations of:

```text
Sales_Channel + Order_Priority
```

Final row count:

```text
8
```

Combining these two low-cardinality attributes avoids maintaining two separate dimensions for them.

---

# 11. FactSales

The central fact table is:

```text
dw.FactSales
```

The grain is:

> One row represents one unique sales transaction identified by `Order_ID` for one `Item_Type`.

The fact table contains:

```text
SalesKey
Order_ID
OrderDateKey
ShipDateKey
GeographyKey
ItemKey
SalesOrderKey
Units_Sold
Total_Revenue
Total_Cost
Total_Profit
```

`Order_ID` is retained as a degenerate dimension.

The foreign keys connect the fact table to:

```text
DimDate
DimGeography
DimItem
DimSalesOrder
```

---

# 12. Final Star Schema

```text
                    DimDate
                   /       \
                  /         \
         OrderDateKey     ShipDateKey
                \             /
                 \           /
                  ┌─────────┐
DimGeography ────►│FactSales│◄──── DimItem
                  └─────────┘
                       ▲
                       │
                 DimSalesOrder
```

The fact table is the center of the model and the dimensions provide the descriptive context used for analysis.

---

# 13. Layer 5 — Data Quality

Data quality validation is performed after the warehouse load.

The SQL Server checks include:

```text
Row count
Unique Order_ID
NULL checks
Dimension lookups
Quantity validation
Revenue reconciliation
Cost reconciliation
Profit reconciliation
Cost <= Price
Ship date validation
```

All final checks passed.

Detailed documentation is available in:

```text
docs/data_quality.md
```

---

# 14. Layer 6 — Power BI

Power BI connects to the dimensional warehouse.

The final analytical model uses:

```text
DimDate
DimGeography
DimItem
DimSalesOrder
FactSales
```

The staging table is not used by the final dashboard.

The Power BI report contains:

* KPI cards;
* revenue and transaction trends;
* top item types by revenue;
* top item types by profit;
* revenue share by region;
* profit by sales channel;
* interactive slicers;
* a Reset Filters button.

---

# 15. End-to-End Data Flow

The complete pipeline can therefore be summarized as:

```text
sales_5000000.csv
        │
        ▼
Python / Pandas
        │
        ├── Profiling
        ├── Cleaning
        ├── Transformation
        └── Validation
        │
        ▼
sales_clean.csv
        │
        ▼
SQL Server
        │
        ▼
stg.sales
        │
        ▼
DimDate
DimGeography
DimItem
DimSalesOrder
        │
        ▼
FactSales
        │
        ▼
Data Quality Checks
        │
        ▼
Power BI
        │
        ▼
Sales Analytics Dashboard
```

---

# 16. Architecture Summary

The architecture separates:

* source data;
* Python processing;
* staging;
* dimensional modeling;
* data quality;
* analytics.

This separation makes the pipeline easier to understand, validate and extend while demonstrating the main components of an end-to-end data engineering workflow.

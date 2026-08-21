# Data Dictionary

## 1. Dataset Overview

### Source

**File:** `sales_5000000.csv`

**Source type:** CSV flat file

**Purpose:** Source dataset containing sales transaction data used to build a dimensional data warehouse and Power BI analytics solution.

### Source Characteristics

| Property | Value |
|---|---:|
| Raw rows | 5,000,000 |
| Columns | 14 |
| File size | ~596 MB |
| Unique `Order_ID` values | 2,097,152 |
| Raw duplicate rows | 2,902,848 |
| NULL values detected | 0 |
| `Ship_Date < Order_Date` | 0 |
| Revenue calculation errors | 0 |
| Cost calculation errors | 0 |
| Profit calculation errors | 0 |

The raw dataset contains exact duplicate rows.

Profiling confirmed that repeated `Order_ID` values correspond to identical records rather than different products or different order lines.

Therefore, exact duplicate rows are removed during the Python cleaning stage.

---

## 2. Grain

### Final Grain

> **One row represents one unique sales transaction, identified by `Order_ID`, for one `Item_Type`.**

The dataset does not contain a product identifier such as `Product_ID` or `Product_Name`.

`Item_Type` represents an item category, not an individual physical product.

For example:

```text
Order_ID = 948318660
Item_Type = Household
```

may appear multiple times in the raw dataset, but the complete 14-column record is identical in each occurrence.

Therefore, these repeated rows are treated as exact duplicates rather than separate sales transactions.

After duplicate removal:

```text
Raw rows               = 5,000,000
Final rows             = 2,097,152
Unique Order_ID values = 2,097,152
```

Consequently, `Order_ID` uniquely identifies a transaction in the cleaned dataset.

---

## 3. Source Schema

The original source columns are:

```text
Region
Country
Item Type
Sales Channel
Order Priority
Order Date
Order ID
Ship Date
Units Sold
Unit Price
Unit Cost
Total Revenue
Total Cost
Total Profit
```

During Python ingestion, source column names are standardized:

| Source column | Standardized column |
|---|---|
| `Item Type` | `Item_Type` |
| `Sales Channel` | `Sales_Channel` |
| `Order Priority` | `Order_Priority` |
| `Order Date` | `Order_Date` |
| `Order ID` | `Order_ID` |
| `Ship Date` | `Ship_Date` |
| `Units Sold` | `Units_Sold` |
| `Unit Price` | `Unit_Price` |
| `Unit Cost` | `Unit_Cost` |
| `Total Revenue` | `Total_Revenue` |
| `Total Cost` | `Total_Cost` |
| `Total Profit` | `Total_Profit` |

The raw CSV itself is never modified.

---

# 4. Column Dictionary

## 4.1 Region

**Column:** `Region`

**Category:** Dimension attribute

**Data type:** String

**Description:** Geographic region associated with the transaction's country.

**Observed cardinality:** 7 unique values.

**Examples:**

```text
Asia
Europe
North America
Sub-Saharan Africa
Australia and Oceania
Middle East and North Africa
Central America and the Caribbean
```

**Business role:** Used for geographic analysis and aggregation.

**Warehouse mapping:** `dw.DimGeography`

---

## 4.2 Country

**Column:** `Country`

**Category:** Dimension attribute

**Data type:** String

**Description:** Country associated with the sales transaction.

**Observed cardinality:** 185 unique values.

**Business role:** Used for country-level geographic analysis.

**Warehouse mapping:** `dw.DimGeography`

**Relationship:** Each country belongs to one region in the source dataset.

---

## 4.3 Item_Type

**Column:** `Item_Type`

**Category:** Dimension attribute

**Data type:** String

**Description:** Category of item associated with the sales transaction.

**Observed cardinality:** 12 unique values.

`Item_Type` identifies a product category, not an individual physical product.

**Business role:** Used for product-category analysis.

**Warehouse mapping:** `dw.DimItem`

### Important Modeling Decision

The source does not provide a `Product_ID` or equivalent individual product identifier.

Source analysis also confirmed that each `Item_Type` uniquely determines:

```text
Unit_Price
Unit_Cost
```

Therefore, the implemented `DimItem` stores:

```text
Item_Type
Unit_Price
Unit_Cost
```

---

## 4.4 Sales_Channel

**Column:** `Sales_Channel`

**Category:** Dimension attribute

**Data type:** String

**Description:** Channel through which the transaction was made.

**Observed cardinality:** 2 unique values.

**Expected values:**

```text
Online
Offline
```

**Business role:** Used to compare online and offline sales.

**Warehouse mapping:** `dw.DimSalesOrder`

`Sales_Channel` is combined with `Order_Priority` in a single junk dimension because both attributes are low-cardinality.

---

## 4.5 Order_Priority

**Column:** `Order_Priority`

**Category:** Dimension attribute

**Data type:** String in the source / `CHAR(1)` in the warehouse

**Description:** Priority assigned to the sales transaction.

**Observed cardinality:** 4 unique values.

**Expected values:**

```text
H
M
L
C
```

Where:

```text
H = High
M = Medium
L = Low
C = Critical
```

**Business role:** Used for order-priority analysis.

**Warehouse mapping:** `dw.DimSalesOrder`

`Order_Priority` is combined with `Sales_Channel` in a single junk dimension.

---

## 4.6 Order_Date

**Column:** `Order_Date`

**Category:** Date attribute

**Data type:** Date

**Description:** Date on which the sales transaction was placed.

**Observed range:**

```text
2014-01-01 → 2024-09-10
```

**Business role:** Primary date for sales analysis.

**Warehouse mapping:** `dw.DimDate`

**Fact table mapping:**

```text
Order_Date → OrderDateKey
```

---

## 4.7 Order_ID

**Column:** `Order_ID`

**Category:** Transaction identifier / degenerate dimension

**Data type:** Integer

**Observed range:**

```text
100000321 → 999999892
```

**Description:** Identifier of the sales transaction.

### Uniqueness

```text
Raw dataset:
2,097,152 unique Order_ID values

Clean dataset:
2,097,152 transactions
2,097,152 unique Order_ID values
```

Repeated `Order_ID` values in the raw dataset were confirmed to represent exact duplicate records.

**Business role:** Transaction-level identifier.

**Warehouse mapping:** Stored directly in `dw.FactSales` as a degenerate dimension / transaction attribute.

`Order_ID` is not a traditional dimension because it has no additional descriptive attributes requiring a separate dimension table.

Therefore, there is no `DimOrder` table in the final warehouse model.

---

## 4.8 Ship_Date

**Column:** `Ship_Date`

**Category:** Date attribute

**Data type:** Date

**Description:** Date on which the transaction was shipped.

**Observed range:**

```text
2014-01-01 → 2024-10-30
```

**Business role:** Used for shipment-related analysis.

**Data quality rule:**

```text
Ship_Date >= Order_Date
```

The profiling stage found:

```text
Invalid rows = 0
```

**Warehouse mapping:** `dw.DimDate`

**Fact table mapping:**

```text
Ship_Date → ShipDateKey
```

---

# 5. Numeric Attributes and Measures

## 5.1 Units_Sold

**Column:** `Units_Sold`

**Category:** Additive measure

**Data type:** Integer

**Observed range:**

```text
1 → 10,000
```

**Description:** Quantity of units associated with the transaction.

**Business rule:**

```text
Units_Sold > 0
```

**Aggregation:** `SUM`

**Typical analytical usage:**

```text
Total Units Sold
Units Sold by Country
Units Sold by Item Type
Units Sold by Sales Channel
```

**Warehouse mapping:** `dw.FactSales`

---

## 5.2 Unit_Price

**Column:** `Unit_Price`

**Category:** Numeric dimension attribute

**Data type:** Decimal

**Observed range:**

```text
9.33 → 668.27
```

**Description:** Selling price per unit.

**Business rule:**

```text
Unit_Price > 0
```

**Aggregation:** Usually not summed.

**Typical analytical usage:** Used as the unit selling price associated with an `Item_Type` and as the basis for transaction revenue.

**Warehouse mapping:** `dw.DimItem`

### Modeling Decision

The source analysis confirmed:

```text
Item_Type → Unit_Price
```

Therefore, `Unit_Price` is stored in `DimItem` rather than duplicated in `FactSales`.

---

## 5.3 Unit_Cost

**Column:** `Unit_Cost`

**Category:** Numeric dimension attribute

**Data type:** Decimal

**Observed range:**

```text
6.92 → 524.96
```

**Description:** Cost associated with one unit.

**Business rules:**

```text
Unit_Cost > 0
Unit_Cost <= Unit_Price
```

**Aggregation:** Usually not summed.

**Typical analytical usage:** Used as the unit cost associated with an `Item_Type` and as the basis for transaction cost.

**Warehouse mapping:** `dw.DimItem`

### Modeling Decision

The source analysis confirmed:

```text
Item_Type → Unit_Cost
```

Therefore, `Unit_Cost` is stored in `DimItem` rather than duplicated in `FactSales`.

---

## 5.4 Total_Revenue

**Column:** `Total_Revenue`

**Category:** Additive measure

**Data type:** Decimal

**Observed range:**

```text
9.33 → 6,682,700.00
```

**Description:** Total sales revenue generated by the transaction.

**Business rule:**

```text
Total_Revenue =
Units_Sold × Unit_Price
```

**Profiling result:**

```text
Revenue mismatches = 0
```

**Aggregation:** `SUM`

**Warehouse mapping:** `dw.FactSales`

---

## 5.5 Total_Cost

**Column:** `Total_Cost`

**Category:** Additive measure

**Data type:** Decimal

**Observed range:**

```text
6.92 → 5,249,600.00
```

**Description:** Total cost associated with the transaction.

**Business rule:**

```text
Total_Cost =
Units_Sold × Unit_Cost
```

**Profiling result:**

```text
Cost mismatches = 0
```

**Aggregation:** `SUM`

**Warehouse mapping:** `dw.FactSales`

---

## 5.6 Total_Profit

**Column:** `Total_Profit`

**Category:** Additive measure

**Data type:** Decimal

**Observed range:**

```text
2.41 → 1,738,700.00
```

**Description:** Profit generated by the transaction.

**Business rule:**

```text
Total_Profit =
Total_Revenue - Total_Cost
```

**Profiling result:**

```text
Profit mismatches = 0
```

**Aggregation:** `SUM`

**Warehouse mapping:** `dw.FactSales`

---

# 6. Data Classification

The source columns can be classified as follows.

## Dimension Attributes

```text
Region
Country
Item_Type
Sales_Channel
Order_Priority
```

These describe the context of a sales transaction.

In the final warehouse they are organized into:

```text
Region + Country
        |
        v
DimGeography

Item_Type + Unit_Price + Unit_Cost
        |
        v
DimItem

Sales_Channel + Order_Priority
        |
        v
DimSalesOrder
```

## Transaction Identifier

```text
Order_ID
```

`Order_ID` identifies the individual transaction and is retained directly in the fact table.

It is treated as a degenerate dimension rather than a separate dimension table.

## Dates

```text
Order_Date
Ship_Date
```

Both dates use the same `DimDate` table in the warehouse as a role-playing dimension:

```text
Order_Date → OrderDateKey
Ship_Date  → ShipDateKey
```

## Measures

The main additive measures are:

```text
Units_Sold
Total_Revenue
Total_Cost
Total_Profit
```

The following are numeric attributes rather than additive fact measures:

```text
Unit_Price
Unit_Cost
```

They are stored in `DimItem` because `Item_Type` uniquely determines them.

---

# 7. Final Warehouse Dimensions

Based on the source analysis and the implemented SQL Server dimensional model, the final warehouse contains four dimension tables:

```text
DimDate
DimGeography
DimItem
DimSalesOrder
```

These dimensions are connected to the central `FactSales` table.

## 7.1 DimDate

**Table:**

```text
dw.DimDate
```

**Columns:**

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

`DateKey` is the primary key.

`FullDate` is unique.

The dimension covers the complete date range required by both `Order_Date` and `Ship_Date`.

`DimDate` is used as a role-playing dimension in `FactSales`:

```text
Order_Date → OrderDateKey
Ship_Date  → ShipDateKey
```

This allows the same date dimension to support both order-date and ship-date analysis.

## 7.2 DimGeography

**Table:**

```text
dw.DimGeography
```

**Columns:**

```text
GeographyKey
Region
Country
```

`GeographyKey` is an IDENTITY surrogate key.

The dimension contains unique:

```text
Region + Country
```

combinations.

**Observed row count:** 185

The source contains:

```text
7 regions
185 countries
```

The geography dimension is used for regional and country-level sales analysis.

## 7.3 DimItem

**Table:**

```text
dw.DimItem
```

**Columns:**

```text
ItemKey
Item_Type
Unit_Price
Unit_Cost
```

`ItemKey` is an IDENTITY surrogate key.

`Item_Type` is unique in the dimension.

**Observed row count:** 12

The source analysis confirmed that each `Item_Type` uniquely determines:

```text
Unit_Price
Unit_Cost
```

The relationship is:

```text
Item_Type
    |
    +-- Unit_Price
    |
    +-- Unit_Cost
```

Therefore, these attributes are stored in `DimItem`.

`Unit_Price` and `Unit_Cost` are **not duplicated in `FactSales`**.

`Item_Type` represents an item category rather than an individual physical product because the source dataset does not contain a `Product_ID` or equivalent product identifier.

## 7.4 DimSalesOrder

**Table:**

```text
dw.DimSalesOrder
```

**Columns:**

```text
SalesOrderKey
Sales_Channel
Order_Priority
```

`SalesOrderKey` is an IDENTITY surrogate key.

The dimension contains unique combinations of:

```text
Sales_Channel + Order_Priority
```

**Observed row count:** 8

This table is implemented as a **junk dimension**.

The two low-cardinality attributes:

```text
Sales_Channel
Order_Priority
```

are combined into a single dimension instead of being maintained as two separate dimensions.

The resulting combinations are used by `FactSales` through:

```text
SalesOrderKey
```

---

# 8. Fact Table

The central fact table is:

```text
FactSales
```

**Table:**

```text
dw.FactSales
```

## Final Grain

> **One row represents one unique sales transaction identified by `Order_ID` for one `Item_Type`.**

## Implemented Structure

```text
FactSales
|
+-- SalesKey
+-- Order_ID
|
+-- OrderDateKey
+-- ShipDateKey
+-- GeographyKey
+-- ItemKey
+-- SalesOrderKey
|
+-- Units_Sold
+-- Total_Revenue
+-- Total_Cost
+-- Total_Profit
```

## Keys

`SalesKey` is a warehouse-generated surrogate key.

`Order_ID` is the original business transaction identifier and is retained directly in the fact table as a degenerate dimension.

The foreign keys are:

```text
OrderDateKey
ShipDateKey
GeographyKey
ItemKey
SalesOrderKey
```

These reference:

```text
OrderDateKey  → DimDate
ShipDateKey   → DimDate
GeographyKey  → DimGeography
ItemKey       → DimItem
SalesOrderKey → DimSalesOrder
```

## Measures

The additive measures stored in the fact table are:

```text
Units_Sold
Total_Revenue
Total_Cost
Total_Profit
```

`Unit_Price` and `Unit_Cost` are not stored in `FactSales`.

They are attributes of `DimItem` because the source analysis established that `Item_Type` uniquely determines these values.

## Final Row Count

```text
FactSales rows  = 2,097,152
Unique Order_ID = 2,097,152
```

---

# 9. Data Quality Rules

The following rules were established during source profiling and validated during the pipeline.

## Rule 1 — Schema

The source must contain exactly 14 expected columns.

## Rule 2 — NULL Values

No NULL values are expected in the source columns.

**Profiling result:**

```text
NULL values = 0
```

## Rule 3 — Duplicate Transactions

Exact duplicate rows must be removed.

The source contains:

```text
5,000,000 raw rows
2,097,152 final rows
```

## Rule 4 — Order Date

`Order_Date` must be a valid date.

## Rule 5 — Ship Date

```text
Ship_Date >= Order_Date
```

## Rule 6 — Units Sold

```text
Units_Sold > 0
```

## Rule 7 — Unit Price

```text
Unit_Price > 0
```

## Rule 8 — Unit Cost

```text
Unit_Cost > 0
Unit_Cost <= Unit_Price
```

## Rule 9 — Revenue

```text
Total_Revenue =
Units_Sold × Unit_Price
```

## Rule 10 — Cost

```text
Total_Cost =
Units_Sold × Unit_Cost
```

## Rule 11 — Profit

```text
Total_Profit =
Total_Revenue - Total_Cost
```

All three financial reconciliation checks returned zero errors during source profiling.

The final SQL Server data quality checks also passed for:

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

---

# 10. Raw vs Cleaned Dataset

The raw dataset is treated as immutable.

```text
data/raw/sales_5000000.csv
```

is never modified by the pipeline.

The Python cleaning process creates:

```text
data/processed/sales_clean.csv
```

The transformation is:

```text
Raw Dataset
5,000,000 rows
        |
        | Exact duplicate removal
        v
Clean Dataset
2,097,152 rows
        |
        v
SQL Server Staging
stg.sales
        |
        v
Dimensional Data Warehouse
        |
        +-- DimDate
        +-- DimGeography
        +-- DimItem
        +-- DimSalesOrder
        |
        v
FactSales
```

---

# 11. Final Source Model

The final conceptual model of the source is:

```text
sales_5000000.csv
|
+-- Transaction Identifier
|   +-- Order_ID
|
+-- Geographic Attributes
|   +-- Region
|   +-- Country
|
+-- Product Category
|   +-- Item_Type
|
+-- Sales Attributes
|   +-- Sales_Channel
|   +-- Order_Priority
|
+-- Dates
|   +-- Order_Date
|   +-- Ship_Date
|
+-- Numeric Attributes / Measures
    +-- Units_Sold
    +-- Unit_Price
    +-- Unit_Cost
    +-- Total_Revenue
    +-- Total_Cost
    +-- Total_Profit
```

## Final Grain

```text
One row = one unique sales transaction,
identified by Order_ID, for one Item_Type.
```

## Final Warehouse Dimensions

```text
DimDate
DimGeography
DimItem
DimSalesOrder
```

## Dimension Relationships

```text
                  DimDate
                 /                       /                OrderDateKey     ShipDateKey
              \           /
               \         /
              +-----------+
              | FactSales |
              +-----------+
              /     |                  /      |                  v       v       v
   DimGeography  DimItem  DimSalesOrder
```

## Final Fact

```text
FactSales
```

with:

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

The final warehouse implements a **Kimball-style star schema** with four dimensions and one central sales fact table.

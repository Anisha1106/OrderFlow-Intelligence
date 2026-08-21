Data Dictionary
1. Dataset Overview
Source
File: `sales\\\_5000000.csv`
Source type: CSV flat file
Purpose: Source dataset containing sales transaction data used to build a dimensional data warehouse and Power BI analytics solution.
Source characteristics
Property	Value
Raw rows	5,000,000
Columns	14
File size	~596 MB
Unique `Order\\\_ID` values	2,097,152
Raw duplicate rows	2,902,848
NULL values detected	0
`Ship\\\_Date < Order\\\_Date`	0
Revenue calculation errors	0
Cost calculation errors	0
Profit calculation errors	0
The raw dataset contains exact duplicate rows. Profiling confirmed that repeated `Order\\\_ID` values correspond to identical records rather than different products or different order lines.
Therefore, exact duplicate rows are removed during the Python cleaning stage.
---
2. Grain
Final grain
> \\\*\\\*One row represents one unique sales transaction, identified by `Order\\\_ID`, for one `Item\\\_Type`.\\\*\\\*
The dataset does not contain a product identifier such as `Product\\\_ID` or `Product\\\_Name`.
`Item\\\_Type` represents an item category, not an individual product.
For example:
```text
Order\\\_ID = 948318660
Item\\\_Type = Household
```
may appear multiple times in the raw dataset, but the complete 14-column record is identical in each occurrence.
Therefore, these repeated rows are treated as exact duplicates rather than separate sales transactions.
After duplicate removal:
```text
Raw rows               = 5,000,000
Final rows              = 2,097,152
Unique Order\\\_ID values  = 2,097,152
```
Consequently, `Order\\\_ID` uniquely identifies a transaction in the cleaned dataset.
---
3. Source Schema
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
```text
Item Type       → Item\\\_Type
Sales Channel   → Sales\\\_Channel
Order Priority  → Order\\\_Priority
Order Date      → Order\\\_Date
Order ID        → Order\\\_ID
Ship Date       → Ship\\\_Date
Units Sold      → Units\\\_Sold
Unit Price      → Unit\\\_Price
Unit Cost       → Unit\\\_Cost
Total Revenue   → Total\\\_Revenue
Total Cost      → Total\\\_Cost
Total Profit    → Total\\\_Profit
```
The raw CSV itself is never modified.
---
4. Column Dictionary
4.1 Region
Column: `Region`
Category: Dimension attribute
Data type: String
Description: Geographic region associated with the transaction's country.
Observed cardinality: 7 unique values.
Examples:
```text
Asia
Europe
North America
Sub-Saharan Africa
Australia and Oceania
Middle East and North Africa
Central America and the Caribbean
```
Business role: Used for geographic analysis and aggregation.
Warehouse mapping: `dw.DimGeography`
---
4.2 Country
Column: `Country`
Category: Dimension attribute
Data type: String
Description: Country associated with the sales transaction.
Observed cardinality: 185 unique values.
Business role: Used for country-level geographic analysis.
Warehouse mapping: `dw.DimGeography`
Relationship: Each country belongs to one region in the source dataset.
---
4.3 Item_Type
Column: `Item\\\_Type`
Category: Dimension attribute
Data type: String
Description: Category of item associated with the sales transaction.
Observed cardinality: 12 unique values.
`Item\\\_Type` identifies a product category, not an individual physical product.
Business role: Used for product-category analysis.
Warehouse mapping: `dw.DimItem`
Important: The source does not provide a `Product\\\_ID`. Therefore, `Item\\\_Type` should not be interpreted as a unique physical product.
The implemented `DimItem` also stores `Unit\\\_Price` and `Unit\\\_Cost` because the source analysis confirmed that each `Item\\\_Type` uniquely determines these values.
---
4.4 Sales_Channel
Column: `Sales\\\_Channel`
Category: Dimension attribute
Data type: String
Description: Channel through which the transaction was made.
Observed cardinality: 2 unique values.
Expected values:
```text
Online
Offline
```
Business role: Used to compare online and offline sales.
Warehouse mapping: `dw.DimSalesOrder`
`Sales\\\_Channel` is combined with `Order\\\_Priority` in a single junk dimension because both attributes are low-cardinality.
---
4.5 Order_Priority
Column: `Order\\\_Priority`
Category: Dimension attribute
Data type: String / CHAR(1) in the warehouse
Description: Priority assigned to the sales transaction.
Observed cardinality: 4 unique values.
Expected values:
```text
H
M
L
C
```
Where the source uses:
```text
H = High
M = Medium
L = Low
C = Critical
```
Business role: Used for order-priority analysis.
Warehouse mapping: `dw.DimSalesOrder`
`Order\\\_Priority` is combined with `Sales\\\_Channel` in a single junk dimension.
---
4.6 Order_Date
Column: `Order\\\_Date`
Category: Date attribute
Data type: Date
Description: Date on which the sales transaction was placed.
Observed range:
```text
2014-01-01 → 2024-09-10
```
Business role: Primary date for sales analysis.
Warehouse mapping: `dw.DimDate`
Fact table mapping:
```text
Order\\\_Date → OrderDateKey
```
---
4.7 Order_ID
Column: `Order\\\_ID`
Category: Transaction identifier / degenerate dimension
Data type: Integer
Observed range:
```text
100000321 → 999999892
```
Description: Identifier of the sales transaction.
Uniqueness:
```text
Raw dataset:

2,097,152 unique Order\\\_ID values

Clean dataset:

2,097,152 transactions
2,097,152 unique Order\\\_ID values
```
Repeated `Order\\\_ID` values in the raw dataset were confirmed to represent exact duplicate records.
Business role: Transaction-level identifier.
Warehouse mapping: Stored directly in `dw.FactSales` as a degenerate dimension / transaction attribute.
Important: `Order\\\_ID` is not a traditional dimension because it has no additional descriptive attributes requiring a separate dimension table.
There is therefore no `DimOrder` table in the final warehouse model.
---
4.8 Ship_Date
Column: `Ship\\\_Date`
Category: Date attribute
Data type: Date
Description: Date on which the transaction was shipped.
Observed range:
```text
2014-01-01 → 2024-10-30
```
Business role: Used for shipment-related analysis.
Data quality rule:
```text
Ship\\\_Date >= Order\\\_Date
```
The profiling stage found:
```text
Invalid rows = 0
```
Warehouse mapping: `dw.DimDate`
Fact table mapping:
```text
Ship\\\_Date → ShipDateKey
```
---
5. Measures and Numeric Transaction Attributes
5.1 Units_Sold
Column: `Units\\\_Sold`
Category: Additive measure
Data type: Integer
Observed range:
```text
1 → 10,000
```
Description: Quantity of units associated with the transaction.
Business rule:
```text
Units\\\_Sold > 0
```
Aggregation: `SUM`
Typical analytical usage:
```text
Total Units Sold
Units Sold by Country
Units Sold by Item Type
Units Sold by Sales Channel
```
Warehouse mapping: `dw.FactSales`
---
5.2 Unit_Price
Column: `Unit\\\_Price`
Category: Numeric dimension attribute
Data type: Decimal
Observed range:
```text
9.33 → 668.27
```
Description: Selling price per unit.
Business rule:
```text
Unit\\\_Price > 0
```
Aggregation: Usually not summed.
Typical analytical usage: Used as the unit selling price associated with an `Item\\\_Type` and as the basis for transaction revenue.
Warehouse mapping: `dw.DimItem`
Important modeling decision:
The source analysis confirmed that:
```text
Item\\\_Type → Unit\\\_Price
```
Therefore, `Unit\\\_Price` is stored in `DimItem` rather than duplicated in `FactSales`.
---
5.3 Unit_Cost
Column: `Unit\\\_Cost`
Category: Numeric dimension attribute
Data type: Decimal
Observed range:
```text
6.92 → 524.96
```
Description: Cost associated with one unit.
Business rules:
```text
Unit\\\_Cost > 0
Unit\\\_Cost <= Unit\\\_Price
```
Aggregation: Usually not summed.
Typical analytical usage: Used as the unit cost associated with an `Item\\\_Type` and as the basis for transaction cost.
Warehouse mapping: `dw.DimItem`
Important modeling decision:
The source analysis confirmed that:
```text
Item\\\_Type → Unit\\\_Cost
```
Therefore, `Unit\\\_Cost` is stored in `DimItem` rather than duplicated in `FactSales`.
---
5.4 Total_Revenue
Column: `Total\\\_Revenue`
Category: Additive measure
Data type: Decimal
Observed range:
```text
9.33 → 6,682,700.00
```
Description: Total sales revenue generated by the transaction.
Business rule:
```text
Total\\\_Revenue =
Units\\\_Sold × Unit\\\_Price
```
Profiling result:
```text
Revenue mismatches = 0
```
Aggregation: `SUM`
Warehouse mapping: `dw.FactSales`
---
5.5 Total_Cost
Column: `Total\\\_Cost`
Category: Additive measure
Data type: Decimal
Observed range:
```text
6.92 → 5,249,600.00
```
Description: Total cost associated with the transaction.
Business rule:
```text
Total\\\_Cost =
Units\\\_Sold × Unit\\\_Cost
```
Profiling result:
```text
Cost mismatches = 0
```
Aggregation: `SUM`
Warehouse mapping: `dw.FactSales`
---
5.6 Total_Profit
Column: `Total\\\_Profit`
Category: Additive measure
Data type: Decimal
Observed range:
```text
2.41 → 1,738,700.00
```
Description: Profit generated by the transaction.
Business rule:
```text
Total\\\_Profit =
Total\\\_Revenue - Total\\\_Cost
```
Profiling result:
```text
Profit mismatches = 0
```
Aggregation: `SUM`
Warehouse mapping: `dw.FactSales`
---
6. Data Classification
The source columns can be classified as follows.
Dimension Attributes
```text
Region
Country
Item\\\_Type
Sales\\\_Channel
Order\\\_Priority
```
These describe the context of a sales transaction.
In the final warehouse they are organized into:
```text
Region + Country
    ↓
DimGeography

Item\\\_Type + Unit\\\_Price + Unit\\\_Cost
    ↓
DimItem

Sales\\\_Channel + Order\\\_Priority
    ↓
DimSalesOrder
```
---
Transaction Identifier
```text
Order\\\_ID
```
`Order\\\_ID` identifies the individual transaction and is retained directly in the fact table.
It is treated as a degenerate dimension rather than a separate dimension table.
---
Dates
```text
Order\\\_Date
Ship\\\_Date
```
Both dates use the same `DimDate` table in the warehouse as a role-playing dimension:
```text
Order\\\_Date → OrderDateKey
Ship\\\_Date  → ShipDateKey
```
---
Measures
The main additive measures are:
```text
Units\\\_Sold
Total\\\_Revenue
Total\\\_Cost
Total\\\_Profit
```
The following are numeric attributes rather than additive fact measures:
```text
Unit\\\_Price
Unit\\\_Cost
```
They are stored in `DimItem` because `Item\\\_Type` uniquely determines them.
---
7. Final Warehouse Dimensions
Based on the source analysis and the implemented SQL Server dimensional model, the final warehouse contains four dimension tables:
```text
DimDate
DimGeography
DimItem
DimSalesOrder
```
These dimensions are connected to the central `FactSales` table.
---
7.1 DimDate
Table:
```text
dw.DimDate
```
Columns:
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
The dimension covers the complete date range required by both `Order\\\_Date` and `Ship\\\_Date`.
`DimDate` is used as a role-playing dimension in `FactSales`:
```text
Order\\\_Date → OrderDateKey
Ship\\\_Date  → ShipDateKey
```
This allows the same date dimension to support both order-date and ship-date analysis.
---
7.2 DimGeography
Table:
```text
dw.DimGeography
```
Columns:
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
Observed row count:
```text
185
```
The source contains:
```text
7 regions
185 countries
```
The geography dimension is used for regional and country-level sales analysis.
---
7.3 DimItem
Table:
```text
dw.DimItem
```
Columns:
```text
ItemKey
Item\\\_Type
Unit\\\_Price
Unit\\\_Cost
```
`ItemKey` is an IDENTITY surrogate key.
`Item\\\_Type` is unique in the dimension.
Observed row count:
```text
12
```
The source analysis confirmed that each `Item\\\_Type` uniquely determines:
```text
Unit\\\_Price
Unit\\\_Cost
```
The relationship is:
```text
Item\\\_Type
    ↓
Unit\\\_Price
Unit\\\_Cost
```
Therefore, these attributes are stored in `DimItem`.
`Unit\\\_Price` and `Unit\\\_Cost` are not duplicated in `FactSales`.
`Item\\\_Type` represents an item category rather than an individual physical product because the source dataset does not contain a `Product\\\_ID` or equivalent product identifier.
---
7.4 DimSalesOrder
Table:
```text
dw.DimSalesOrder
```
Columns:
```text
SalesOrderKey
Sales\\\_Channel
Order\\\_Priority
```
`SalesOrderKey` is an IDENTITY surrogate key.
The dimension contains unique combinations of:
```text
Sales\\\_Channel + Order\\\_Priority
```
Observed row count:
```text
8
```
This table is implemented as a junk dimension.
The two low-cardinality attributes:
```text
Sales\\\_Channel
Order\\\_Priority
```
are combined into a single dimension instead of being maintained as two separate dimensions.
The resulting combinations are used by `FactSales` through:
```text
SalesOrderKey
```
---
8. Fact Table
The central fact table is:
```text
FactSales
```
Table:
```text
dw.FactSales
```
Final grain
> \\\*\\\*One row represents one unique sales transaction identified by `Order\\\_ID` for one `Item\\\_Type`.\\\*\\\*
The implemented structure is:
```text
FactSales

├── SalesKey
├── Order\\\_ID
│
├── OrderDateKey
├── ShipDateKey
├── GeographyKey
├── ItemKey
├── SalesOrderKey
│
├── Units\\\_Sold
├── Total\\\_Revenue
├── Total\\\_Cost
└── Total\\\_Profit
```
Keys
`SalesKey` is a warehouse-generated surrogate key.
`Order\\\_ID` is the original business transaction identifier and is retained directly in the fact table as a degenerate dimension.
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
Measures
The additive measures stored in the fact table are:
```text
Units\\\_Sold
Total\\\_Revenue
Total\\\_Cost
Total\\\_Profit
```
`Unit\\\_Price` and `Unit\\\_Cost` are not stored in `FactSales`. They are attributes of `DimItem` because the source analysis established that `Item\\\_Type` uniquely determines these values.
Final row count
```text
FactSales rows       = 2,097,152
Unique Order\\\_ID      = 2,097,152
```
---
9. Data Quality Rules
The following rules were established during source profiling and validated during the pipeline.
Rule 1 — Schema
The source must contain exactly 14 expected columns.
Rule 2 — NULL values
No NULL values are expected in the source columns.
Profiling result:
```text
NULL values = 0
```
Rule 3 — Duplicate transactions
Exact duplicate rows must be removed.
The source contains:
```text
5,000,000 raw rows
2,097,152 final rows
```
Rule 4 — Order date
`Order\\\_Date` must be a valid date.
Rule 5 — Ship date
```text
Ship\\\_Date >= Order\\\_Date
```
Rule 6 — Units sold
```text
Units\\\_Sold > 0
```
Rule 7 — Unit price
```text
Unit\\\_Price > 0
```
Rule 8 — Unit cost
```text
Unit\\\_Cost > 0
Unit\\\_Cost <= Unit\\\_Price
```
Rule 9 — Revenue
```text
Total\\\_Revenue =
Units\\\_Sold × Unit\\\_Price
```
Rule 10 — Cost
```text
Total\\\_Cost =
Units\\\_Sold × Unit\\\_Cost
```
Rule 11 — Profit
```text
Total\\\_Profit =
Total\\\_Revenue - Total\\\_Cost
```
All three financial reconciliation checks returned zero errors during source profiling.
The final SQL Server data quality checks also passed for:
```text
Row count
Unique Order\\\_ID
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
10. Raw vs Cleaned Dataset
The raw dataset is treated as immutable.
```text
data/raw/sales\\\_5000000.csv
```
is never modified by the pipeline.
The Python cleaning process creates:
```text
data/processed/sales\\\_clean.csv
```
The transformation is:
```text
Raw dataset

5,000,000 rows
       │
       │ exact duplicate removal
       ▼
Clean dataset

2,097,152 rows
       │
       ▼
SQL Server staging

stg.sales
       │
       ▼
Dimensional Data Warehouse

DimDate
DimGeography
DimItem
DimSalesOrder
FactSales
```
---
11. Final Source Model
The final conceptual model of the source is:
```text
sales\\\_5000000.csv
│
├── Transaction Identifier
│   └── Order\\\_ID
│
├── Geographic Attributes
│   ├── Region
│   └── Country
│
├── Product Category
│   └── Item\\\_Type
│
├── Sales Attributes
│   ├── Sales\\\_Channel
│   └── Order\\\_Priority
│
├── Dates
│   ├── Order\\\_Date
│   └── Ship\\\_Date
│
└── Numeric Attributes / Measures
    ├── Units\\\_Sold
    ├── Unit\\\_Price
    ├── Unit\\\_Cost
    ├── Total\\\_Revenue
    ├── Total\\\_Cost
    └── Total\\\_Profit
```
Final Grain
```text
One row = one unique sales transaction,
identified by Order\\\_ID, for one Item\\\_Type.
```
Final warehouse dimensions
```text
DimDate
DimGeography
DimItem
DimSalesOrder
```
Dimension relationships
```text
                    DimDate
                   /       \\\\
                  /         \\\\
         OrderDateKey     ShipDateKey
                \\\\             /
                 \\\\           /
                  ┌─────────┐
DimGeography ────►│FactSales│◄──── DimItem
                  └─────────┘
                       ▲
                       │
                 DimSalesOrder
```
Final fact
```text
FactSales
```
with:
```text
SalesKey
Order\\\_ID
OrderDateKey
ShipDateKey
GeographyKey
ItemKey
SalesOrderKey
Units\\\_Sold
Total\\\_Revenue
Total\\\_Cost
Total\\\_Profit
```
The final warehouse implements a Kimball-style star schema with four dimensions and one central sales fact table.
# Sales Data Engineering Pipeline

An end-to-end data engineering and analytics project built to demonstrate a complete data pipeline using Python, Pandas, SQL Server, Kimball dimensional modeling, Power BI, DAX, and data quality validation.

The project transforms a large raw sales dataset into a validated SQL Server data warehouse and an interactive Power BI analytics dashboard.

---

## Project Overview

The pipeline processes a raw CSV dataset containing 5 million sales records.

The main transformation is:

```text
5,000,000 raw rows
        ↓
Python / Pandas
        ↓
Exact duplicate removal
        ↓
2,097,152 validated transactions
        ↓
SQL Server Staging
        ↓
Kimball Star Schema
        ↓
Data Quality Validation
        ↓
Power BI
        ↓
Sales Analytics Dashboard
```

The project demonstrates how raw transactional data can be transformed into a structured analytical data warehouse and consumed by a business intelligence layer.

---

## Business Problem

A large raw sales dataset is difficult to use directly for analytical reporting because it contains:

* exact duplicate records;
* raw source column names and structures;
* transactional attributes that need to be organized for analytics;
* multiple business dimensions;
* data quality requirements;
* relationships between order, shipping, geography, item and sales attributes.

The objective is to build a reliable end-to-end pipeline that:

1. profiles the raw data;
2. cleans and validates the dataset;
3. loads the cleaned data into SQL Server;
4. transforms the staging data into a Kimball star schema;
5. validates the warehouse data;
6. provides an analytical Power BI dashboard.

---

## Architecture

The implemented pipeline follows this architecture:

```text
Raw CSV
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
Processed CSV
   │
   ▼
SQL Server Staging
   │
   ▼
Kimball Star Schema
   │
   ├── DimDate
   ├── DimGeography
   ├── DimItem
   ├── DimSalesOrder
   │
   └── FactSales
   │
   ▼
Data Quality Checks
   │
   ▼
Power BI
   │
   ▼
Analytics Dashboard
```

Detailed architecture documentation is available in:

```text
docs/architecture.md
```

---

## Dataset

The source dataset contains:

| Property                                 |     Value |
| ---------------------------------------- | --------: |
| Raw rows                                 | 5,000,000 |
| Columns                                  |        14 |
| Approximate file size                    |   ~596 MB |
| Unique `Order_ID` values                 | 2,097,152 |
| Final rows after exact duplicate removal | 2,097,152 |

The raw dataset contains exact duplicate rows.

Profiling confirmed that repeated `Order_ID` values represented identical complete records rather than different products or order lines.

Therefore, exact duplicate rows are removed during the Python cleaning stage.

### Dataset availability

The raw and processed CSV files are intentionally **not included in the GitHub repository** because of their large file sizes.

The expected local structure is:

```text
data/
├── raw/
│   ├── README.md
│   └── sales_5000000.csv
│
├── processed/
│   ├── README.md
│   └── sales_clean.csv
│
└── profile/
    ├── cleaning_report.json
    ├── profile_report.json
    └── validation_report.json
```

See the README files inside `data/raw/` and `data/processed/` for details.

---

## Technologies

### Programming & Data Processing

* Python
* Pandas

### Database & Data Engineering

* Microsoft SQL Server
* SQL
* ETL
* Data Cleaning
* Data Validation
* Data Quality

### Data Modeling

* Kimball Dimensional Modeling
* Star Schema
* Fact Tables
* Dimension Tables
* Surrogate Keys
* Degenerate Dimensions
* Junk Dimensions
* Role-Playing Dimensions

### Business Intelligence

* Power BI
* DAX

### Version Control

* Git
* GitHub

---

# Python ETL Pipeline

The Python layer is responsible for profiling, cleaning, transformation and validation before the data reaches SQL Server.

## 1. Profiling

Script:

```text
python/01_profile.py
```

The profiling stage analyzes:

* dataset structure;
* column names;
* data types;
* NULL values;
* duplicate records;
* cardinality;
* value distributions;
* date validity;
* financial calculation consistency.

Output:

```text
data/profile/profile_report.json
```

---

## 2. Cleaning and Transformation

Script:

```text
python/02_clean_transform.py
```

The cleaning stage:

* standardizes column names;
* removes exact duplicate rows;
* performs required transformations;
* prepares the dataset for SQL Server;
* generates the processed dataset.

Output:

```text
data/processed/sales_clean.csv
```

Cleaning report:

```text
data/profile/cleaning_report.json
```

Main result:

```text
5,000,000 raw rows
        ↓
2,097,152 final rows
```

---

## 3. Validation

Script:

```text
python/03_validate.py
```

The validation stage verifies the cleaned dataset before loading it into SQL Server.

The validation includes checks for:

* row count;
* `Order_ID` uniqueness;
* NULL values;
* expected structure;
* valid values;
* final grain.

Output:

```text
data/profile/validation_report.json
```

Final status:

```text
PASS
```

---

# SQL Server Data Warehouse

Database:

```text
SalesDataEngineering
```

The database is organized into two main schemas:

```text
stg
dw
```

### Staging Layer

The staging table is:

```text
stg.sales
```

The processed CSV is loaded into this table before dimensional transformation.

### Data Warehouse Layer

The warehouse uses a Kimball-style star schema.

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

# Kimball Star Schema

The final model is:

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

## DimDate

Contains calendar attributes used for both order-date and ship-date analysis.

The same dimension is used as a role-playing dimension:

```text
Order_Date → OrderDateKey
Ship_Date  → ShipDateKey
```

## DimGeography

Contains:

```text
GeographyKey
Region
Country
```

The dimension contains 185 unique `Region + Country` combinations.

## DimItem

Contains:

```text
ItemKey
Item_Type
Unit_Price
Unit_Cost
```

The source analysis established that:

```text
Item_Type → Unit_Price
Item_Type → Unit_Cost
```

Therefore, `Unit_Price` and `Unit_Cost` are stored in `DimItem` rather than duplicated in `FactSales`.

## DimSalesOrder

Contains:

```text
SalesOrderKey
Sales_Channel
Order_Priority
```

This is implemented as a junk dimension combining the two low-cardinality attributes.

## FactSales

The final grain is:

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

---

# Data Quality

The pipeline includes validation at both the Python and SQL Server stages.

The final SQL Server checks include:

* row count;
* unique `Order_ID`;
* NULL checks;
* dimension lookups;
* quantity validation;
* revenue reconciliation;
* cost reconciliation;
* profit reconciliation;
* `Unit_Cost <= Unit_Price`;
* `Ship_Date >= Order_Date`.

All final data quality checks passed.

Detailed documentation:

```text
docs/data_quality.md
```

---

# Power BI Dashboard

Power BI is connected to the dimensional warehouse.

The dashboard uses:

```text
DimDate
DimGeography
DimItem
DimSalesOrder
FactSales
```

The staging table is not used by the final dashboard.

## Dashboard

The dashboard is titled:

**Sales Data Analytics Dashboard**

Subtitle:

**Sales performance, profitability and transaction analysis**

### KPI Cards

* Total Units Sold
* Total Revenue
* Total Profit
* Profit Margin

### Visualizations

* Revenue & Transactions Over Time
* Top 5 Item Types by Revenue
* Top 5 Item Types by Profit
* Revenue Share by Region
* Profit by Sales Channel

### Filters

* Calendar Year
* Region
* Item Type
* Sales Channel

A **Reset Filters** button using a Power BI bookmark returns the dashboard to its default filter state.

---

## DAX Measures

The dashboard uses measures including:

```text
Total Units Sold
Total Revenue
Total Cost
Total Profit
Total Transactions
Profit Margin
Average Transaction Value
```

Power BI totals were validated against the SQL Server `FactSales` table.

---

# Key Results

The final validated warehouse contains:

```text
FactSales rows:
2,097,152

Unique Order_ID:
2,097,152

Total Units Sold:
10,486,803,584

Total Revenue:
2,791,312,901,134.26

Total Cost:
1,967,789,425,867.73

Total Profit:
823,523,475,266.53

Profit Margin:
29.50%
```

The main transformation can therefore be summarized as:

```text
5M raw rows
      ↓
Exact duplicate removal
      ↓
2.1M validated transactions
      ↓
SQL Server Data Warehouse
      ↓
Kimball Star Schema
      ↓
Power BI Analytics
```

---

# Project Structure

```text
sales-data-engineering-pipeline/
│
├── data/
│   ├── raw/
│   │   └── README.md
│   │
│   ├── processed/
│   │   └── README.md
│   │
│   └── profile/
│       ├── cleaning_report.json
│       ├── profile_report.json
│       └── validation_report.json
│
├── docs/
│   ├── architecture.md
│   ├── data_dictionary.md
│   ├── data_quality.md
│   ├── powerbi_dashboard.png
│   └── star_schema.png
│
├── powerbi/
│   └── Sales_Analytics.pbix
│
├── python/
│   ├── 01_profile.py
│   ├── 02_clean_transform.py
│   └── 03_validate.py
│
├── sql/
│   ├── 01_create_database.sql
│   ├── 02_create_schemas.sql
│   ├── 03_create_staging.sql
│   ├── 04_load_staging.sql
│   ├── 05_create_dimensions.sql
│   ├── 06_create_fact.sql
│   ├── 07_load_dimensions.sql
│   ├── 08_load_fact.sql
│   └── 09_data_quality_checks.sql
│
├── .gitignore
├── README.md
└── requirements.txt
```

The large CSV files are intentionally excluded from the GitHub repository.

---

# How to Run

## 1. Clone the repository

```text
git clone <repository-url>
cd sales-data-engineering-pipeline
```

## 2. Install Python dependencies

Create a virtual environment if desired:

```text
python -m venv .venv
```

Activate it on Windows:

```text
.venv\Scripts\activate
```

Install dependencies:

```text
pip install -r requirements.txt
```

## 3. Add the raw dataset

Place the original dataset at:

```text
data/raw/sales_5000000.csv
```

The dataset is not included in GitHub because of its large size.

## 4. Run Python profiling

```text
python python/01_profile.py
```

## 5. Run cleaning and transformation

```text
python python/02_clean_transform.py
```

This generates:

```text
data/processed/sales_clean.csv
```

## 6. Run Python validation

```text
python python/03_validate.py
```

The expected result is:

```text
FINAL STATUS = PASS
```

## 7. Create the SQL Server database

Run the SQL scripts in order:

```text
sql/01_create_database.sql
sql/02_create_schemas.sql
sql/03_create_staging.sql
```

## 8. Load staging

Run:

```text
sql/04_load_staging.sql
```

The processed dataset should contain:

```text
2,097,152 rows
```

## 9. Create the dimensional model

Run:

```text
sql/05_create_dimensions.sql
sql/06_create_fact.sql
```

## 10. Load dimensions

Run:

```text
sql/07_load_dimensions.sql
```

The expected dimension row counts are approximately:

```text
DimDate        = 3,956
DimGeography   = 185
DimItem        = 12
DimSalesOrder  = 8
```

## 11. Load the fact table

Run:

```text
sql/08_load_fact.sql
```

Expected result:

```text
FactSales = 2,097,152 rows
```

## 12. Run data quality checks

Run:

```text
sql/09_data_quality_checks.sql
```

All final checks should return:

```text
PASS
```

## 13. Open the Power BI report

Open:

```text
powerbi/Sales_Analytics.pbix
```

Connect to the local `SalesDataEngineering` SQL Server database if required by the local environment.

---

# Screenshots

## Power BI Dashboard

![Power BI Dashboard](docs/powerbi_dashboard.png)

## Star Schema

![Star Schema](docs/star_schema.png)

---

# Documentation

Additional project documentation:

* [Data Dictionary](docs/data_dictionary.md)
* [Architecture](docs/architecture.md)
* [Data Quality](docs/data_quality.md)

---

# Future Improvements

Potential future improvements include:

* automated pipeline orchestration;
* incremental data loading;
* automated scheduled execution;
* cloud deployment;
* automated CI/CD validation;
* additional Power BI analytical pages;
* monitoring and alerting;
* larger-scale production data ingestion.

These improvements are outside the current project scope.

---

# Project Goal

This project was developed as a portfolio project for **Data Engineer Internship / Junior Data Engineer** roles.

It demonstrates practical experience with:

```text
Python / Pandas
SQL Server
SQL
ETL
Data Cleaning
Data Validation
Data Quality
Kimball Dimensional Modeling
Star Schema
Power BI
DAX
Git / GitHub
```

The project demonstrates the complete flow from raw data ingestion to analytical reporting.

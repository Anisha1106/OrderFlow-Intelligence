# Data Quality

## 1. Overview

Data quality validation is performed at multiple stages of the pipeline to ensure that the data is structurally correct, logically consistent and suitable for analytical reporting.

Validation is performed during:

```text
Python processing
        ↓
SQL Server warehouse loading
        ↓
Final FactSales validation
        ↓
Power BI validation
```

The final SQL Server data quality checks returned:

```text
PASS
```

---

# 2. Source Data Quality

The raw dataset contains:

```text
5,000,000 rows
14 columns
```

Profiling identified exact duplicate rows.

After removing exact duplicates:

```text
2,097,152 rows
```

The cleaned dataset contains:

```text
2,097,152 unique Order_ID values
```

---

# 3. Data Quality Rules

## Rule 1 — Schema Validation

The source dataset must contain exactly the expected 14 columns.

Expected columns:

```text
Region
Country
Item_Type
Sales_Channel
Order_Priority
Order_Date
Order_ID
Ship_Date
Units_Sold
Unit_Price
Unit_Cost
Total_Revenue
Total_Cost
Total_Profit
```

**Result: PASS**

---

## Rule 2 — NULL Validation

The pipeline checks for missing values.

Expected result:

```text
NULL values = 0
```

**Result: PASS**

---

## Rule 3 — Exact Duplicate Validation

The raw dataset contains exact duplicate rows.

The cleaning process removes these duplicates.

Transformation:

```text
5,000,000 raw rows
        ↓
2,097,152 final rows
```

**Result: PASS**

---

## Rule 4 — Order_ID Uniqueness

The final dataset must contain one unique transaction per `Order_ID`.

Validation:

```text
Row count:
2,097,152

Unique Order_ID:
2,097,152
```

Therefore:

```text
Row count = Unique Order_ID count
```

**Result: PASS**

---

## Rule 5 — Units Sold Validation

Every transaction must contain a positive quantity.

Rule:

```text
Units_Sold > 0
```

**Result: PASS**

---

## Rule 6 — Unit Price Validation

Every item must have a positive selling price.

Rule:

```text
Unit_Price > 0
```

**Result: PASS**

---

## Rule 7 — Unit Cost Validation

Every item must have a positive cost that does not exceed its selling price.

Rules:

```text
Unit_Cost > 0
Unit_Cost <= Unit_Price
```

**Result: PASS**

---

## Rule 8 — Ship Date Validation

The shipping date cannot occur before the order date.

Rule:

```text
Ship_Date >= Order_Date
```

Invalid rows found:

```text
0
```

**Result: PASS**

---

# 4. Financial Reconciliation

The financial calculations are validated against the source data.

## Revenue

Expected calculation:

```text
Total_Revenue =
Units_Sold × Unit_Price
```

Revenue mismatches:

```text
0
```

**Result: PASS**

---

## Cost

Expected calculation:

```text
Total_Cost =
Units_Sold × Unit_Cost
```

Cost mismatches:

```text
0
```

**Result: PASS**

---

## Profit

Expected calculation:

```text
Total_Profit =
Total_Revenue - Total_Cost
```

Profit mismatches:

```text
0
```

**Result: PASS**

---

# 5. Dimension Lookup Validation

The fact table contains foreign keys to the dimensional tables.

The following relationships are validated:

```text
FactSales.OrderDateKey
        ↓
DimDate.DateKey

FactSales.ShipDateKey
        ↓
DimDate.DateKey

FactSales.GeographyKey
        ↓
DimGeography.GeographyKey

FactSales.ItemKey
        ↓
DimItem.ItemKey

FactSales.SalesOrderKey
        ↓
DimSalesOrder.SalesOrderKey
```

Every fact record must resolve to a valid dimension record.

**Result: PASS**

---

# 6. Fact Table Validation

Final `FactSales` characteristics:

```text
Rows:
2,097,152

Unique Order_ID:
2,097,152
```

The final fact table therefore preserves the expected grain:

> One row represents one unique sales transaction identified by `Order_ID` for one `Item_Type`.

**Result: PASS**

---

# 7. Final SQL Server Validation

The final aggregate validation produced:

```text
Row_Count:
2,097,152

Unique_Order_IDs:
2,097,152

Total_Units_Sold:
10,486,803,584

Total_Revenue:
2,791,312,901,134.26

Total_Cost:
1,967,789,425,867.73

Total_Profit:
823,523,475,266.53
```

The `Units_Sold` aggregation uses:

```sql
SUM(CAST(Units_Sold AS BIGINT))
```

to avoid `INT` overflow when aggregating the large dataset.

---

# 8. Power BI Validation

The Power BI dashboard was validated against the SQL Server `FactSales` table.

The main KPI values correspond to the SQL Server totals:

```text
Total Units Sold:
10,486,803,584

Total Revenue:
2,791,312,901,134.26

Total Profit:
823,523,475,266.53

Profit Margin:
29.50%
```

Power BI displays some values using abbreviated formatting:

```text
10bn
2.79T
823.52bn
```

These are display formats and represent the same underlying SQL Server totals.

**Result: PASS**

---

# 9. Final Data Quality Summary

| Check                    | Result |
| ------------------------ | ------ |
| Schema validation        | PASS   |
| NULL validation          | PASS   |
| Exact duplicate handling | PASS   |
| Unique `Order_ID`        | PASS   |
| Units validation         | PASS   |
| Unit price validation    | PASS   |
| Unit cost validation     | PASS   |
| Dimension lookups        | PASS   |
| Revenue reconciliation   | PASS   |
| Cost reconciliation      | PASS   |
| Profit reconciliation    | PASS   |
| Ship date validation     | PASS   |
| Fact table validation    | PASS   |
| Power BI validation      | PASS   |

---

# 10. Conclusion

The final pipeline passed the defined structural, business-rule and reconciliation checks.

The validated data was successfully transformed from:

```text
5,000,000 raw rows
```

into:

```text
2,097,152 validated transactions
```

and loaded into the SQL Server dimensional warehouse.

The validated `FactSales` data is then used by Power BI for analytical reporting.

USE SalesDataEngineering;
GO


/* =========================================================
   1. Row count
   FactSales must contain the same number of rows as staging.
   ========================================================= */

SELECT
    'Row count' AS Check_Name,
    CASE
        WHEN COUNT(*) = (SELECT COUNT(*) FROM stg.sales)
        THEN 'PASS'
        ELSE 'FAIL'
    END AS Status,
    COUNT(*) AS Fact_Row_Count,
    (SELECT COUNT(*) FROM stg.sales) AS Staging_Row_Count
FROM dw.FactSales;
GO


/* =========================================================
   2. Unique Order_ID
   ========================================================= */

SELECT
    'Unique Order_ID' AS Check_Name,
    CASE
        WHEN COUNT(*) = COUNT(DISTINCT Order_ID)
        THEN 'PASS'
        ELSE 'FAIL'
    END AS Status,
    COUNT(*) AS Total_Rows,
    COUNT(DISTINCT Order_ID) AS Unique_Order_IDs
FROM dw.FactSales;
GO


/* =========================================================
   3. NULL checks
   ========================================================= */

SELECT
    'NULL check' AS Check_Name,
    CASE
        WHEN COUNT(*) = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS Status,
    COUNT(*) AS Invalid_Rows
FROM dw.FactSales
WHERE
       Order_ID IS NULL
    OR OrderDateKey IS NULL
    OR ShipDateKey IS NULL
    OR GeographyKey IS NULL
    OR ItemKey IS NULL
    OR SalesOrderKey IS NULL
    OR Units_Sold IS NULL
    OR Total_Revenue IS NULL
    OR Total_Cost IS NULL
    OR Total_Profit IS NULL;
GO


/* =========================================================
   4. Dimension lookup validation
   Every foreign key in FactSales must match a dimension row.
   ========================================================= */

SELECT
    'Dimension lookup' AS Check_Name,
    CASE
        WHEN COUNT(*) = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS Status,
    COUNT(*) AS Invalid_Rows
FROM dw.FactSales AS f

LEFT JOIN dw.DimDate AS d_order
    ON f.OrderDateKey = d_order.DateKey

LEFT JOIN dw.DimDate AS d_ship
    ON f.ShipDateKey = d_ship.DateKey

LEFT JOIN dw.DimGeography AS g
    ON f.GeographyKey = g.GeographyKey

LEFT JOIN dw.DimItem AS i
    ON f.ItemKey = i.ItemKey

LEFT JOIN dw.DimSalesOrder AS so
    ON f.SalesOrderKey = so.SalesOrderKey

WHERE
       d_order.DateKey IS NULL
    OR d_ship.DateKey IS NULL
    OR g.GeographyKey IS NULL
    OR i.ItemKey IS NULL
    OR so.SalesOrderKey IS NULL;
GO


/* =========================================================
   5. Quantity validation
   ========================================================= */

SELECT
    'Quantity validation' AS Check_Name,
    CASE
        WHEN COUNT(*) = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS Status,
    COUNT(*) AS Invalid_Rows
FROM dw.FactSales
WHERE Units_Sold <= 0;
GO


/* =========================================================
   6. Revenue reconciliation
   Total_Revenue = Units_Sold × Unit_Price
   ========================================================= */

SELECT
    'Revenue reconciliation' AS Check_Name,
    CASE
        WHEN COUNT(*) = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS Status,
    COUNT(*) AS Invalid_Rows
FROM dw.FactSales AS f

INNER JOIN dw.DimItem AS i
    ON f.ItemKey = i.ItemKey

WHERE
    ABS(
        f.Total_Revenue
        - (CAST(f.Units_Sold AS DECIMAL(18,2)) * i.Unit_Price)
    ) > 0.01;
GO


/* =========================================================
   7. Cost reconciliation
   Total_Cost = Units_Sold × Unit_Cost
   ========================================================= */

SELECT
    'Cost reconciliation' AS Check_Name,
    CASE
        WHEN COUNT(*) = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS Status,
    COUNT(*) AS Invalid_Rows
FROM dw.FactSales AS f

INNER JOIN dw.DimItem AS i
    ON f.ItemKey = i.ItemKey

WHERE
    ABS(
        f.Total_Cost
        - (CAST(f.Units_Sold AS DECIMAL(18,2)) * i.Unit_Cost)
    ) > 0.01;
GO


/* =========================================================
   8. Profit reconciliation
   Total_Profit = Total_Revenue - Total_Cost
   ========================================================= */

SELECT
    'Profit reconciliation' AS Check_Name,
    CASE
        WHEN COUNT(*) = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS Status,
    COUNT(*) AS Invalid_Rows
FROM dw.FactSales
WHERE
    ABS(
        Total_Profit
        - (Total_Revenue - Total_Cost)
    ) > 0.01;
GO


/* =========================================================
   9. Cost <= Price
   ========================================================= */

SELECT
    'Cost <= Price' AS Check_Name,
    CASE
        WHEN COUNT(*) = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS Status,
    COUNT(*) AS Invalid_Rows
FROM dw.DimItem
WHERE Unit_Cost > Unit_Price;
GO


/* =========================================================
   10. Ship date >= Order date
   ========================================================= */

SELECT
    'Ship date validation' AS Check_Name,
    CASE
        WHEN COUNT(*) = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS Status,
    COUNT(*) AS Invalid_Rows
FROM dw.FactSales AS f

INNER JOIN dw.DimDate AS d_order
    ON f.OrderDateKey = d_order.DateKey

INNER JOIN dw.DimDate AS d_ship
    ON f.ShipDateKey = d_ship.DateKey

WHERE d_ship.FullDate < d_order.FullDate;
GO


/* =========================================================
   11. Dimension row counts
   ========================================================= */

SELECT
    'DimDate' AS Table_Name,
    COUNT(*) AS Row_Count
FROM dw.DimDate

UNION ALL

SELECT
    'DimGeography',
    COUNT(*)
FROM dw.DimGeography

UNION ALL

SELECT
    'DimItem',
    COUNT(*)
FROM dw.DimItem

UNION ALL

SELECT
    'DimSalesOrder',
    COUNT(*)
FROM dw.DimSalesOrder;
GO


/* =========================================================
   12. Final warehouse summary
   BIGINT is used for total Units_Sold to avoid INT overflow.
   ========================================================= */

SELECT
    COUNT(*) AS Row_Count,
    COUNT(DISTINCT Order_ID) AS Unique_Order_IDs,

    SUM(
        CAST(Units_Sold AS BIGINT)
    ) AS Total_Units_Sold,

    SUM(Total_Revenue) AS Total_Revenue,
    SUM(Total_Cost) AS Total_Cost,
    SUM(Total_Profit) AS Total_Profit

FROM dw.FactSales;
GO


PRINT 'Data quality checks completed.';
GO
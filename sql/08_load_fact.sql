USE SalesDataEngineering;
GO

/* =========================================================
   Load FactSales
   Grain:
   One row = one unique sales transaction
   identified by Order_ID for one Item_Type
   ========================================================= */

INSERT INTO dw.FactSales
(
    Order_ID,
    OrderDateKey,
    ShipDateKey,
    GeographyKey,
    ItemKey,
    SalesOrderKey,
    Units_Sold,
    Total_Revenue,
    Total_Cost,
    Total_Profit
)
SELECT
    s.Order_ID,

    /* Order Date → DimDate */
    d_order.DateKey AS OrderDateKey,

    /* Ship Date → DimDate
       Same dimension, different role */
    d_ship.DateKey AS ShipDateKey,

    /* Geography dimension */
    g.GeographyKey,

    /* Item dimension */
    i.ItemKey,

    /* Junk dimension */
    so.SalesOrderKey,

    /* Measures */
    s.Units_Sold,
    s.Total_Revenue,
    s.Total_Cost,
    s.Total_Profit

FROM stg.sales AS s

INNER JOIN dw.DimDate AS d_order
    ON d_order.FullDate = s.Order_Date

INNER JOIN dw.DimDate AS d_ship
    ON d_ship.FullDate = s.Ship_Date

INNER JOIN dw.DimGeography AS g
    ON g.Region = s.Region
   AND g.Country = s.Country

INNER JOIN dw.DimItem AS i
    ON i.Item_Type = s.Item_Type

INNER JOIN dw.DimSalesOrder AS so
    ON so.Sales_Channel = s.Sales_Channel
   AND so.Order_Priority = s.Order_Priority;
GO


PRINT 'FactSales loaded successfully.';
GO


/* =========================================================
   Fact load summary
   ========================================================= */

SELECT
    COUNT(*) AS Row_Count,
    COUNT(DISTINCT Order_ID) AS Unique_Order_IDs,
    SUM(CAST(Units_Sold AS BIGINT)) AS Total_Units_Sold,
    SUM(Total_Revenue) AS Total_Revenue,
    SUM(Total_Cost) AS Total_Cost,
    SUM(Total_Profit) AS Total_Profit
FROM dw.FactSales;
GO
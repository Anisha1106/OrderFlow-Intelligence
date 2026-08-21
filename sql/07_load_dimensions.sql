USE SalesDataEngineering;
GO

/* =========================================================
   1. DimDate
   Covers both Order_Date and Ship_Date
   ========================================================= */

SET LANGUAGE English;
GO

;WITH DateRange AS
(
    SELECT
        MIN(MinDate) AS StartDate,
        MAX(MaxDate) AS EndDate
    FROM
    (
        SELECT
            MIN(Order_Date) AS MinDate,
            MAX(Order_Date) AS MaxDate
        FROM stg.sales

        UNION ALL

        SELECT
            MIN(Ship_Date) AS MinDate,
            MAX(Ship_Date) AS MaxDate
        FROM stg.sales
    ) AS Dates
),
CalendarDates AS
(
    SELECT
        StartDate AS FullDate,
        EndDate
    FROM DateRange

    UNION ALL

    SELECT
        DATEADD(DAY, 1, FullDate),
        EndDate
    FROM CalendarDates
    WHERE FullDate < EndDate
)
INSERT INTO dw.DimDate
(
    DateKey,
    FullDate,
    CalendarYear,
    QuarterNumber,
    MonthNumber,
    MonthName,
    DayOfMonth,
    DayOfWeekNumber,
    DayOfWeekName
)
SELECT
    CONVERT(INT, CONVERT(CHAR(8), FullDate, 112)) AS DateKey,
    FullDate,
    YEAR(FullDate) AS CalendarYear,
    DATEPART(QUARTER, FullDate) AS QuarterNumber,
    MONTH(FullDate) AS MonthNumber,
    DATENAME(MONTH, FullDate) AS MonthName,
    DAY(FullDate) AS DayOfMonth,
    DATEPART(WEEKDAY, FullDate) AS DayOfWeekNumber,
    DATENAME(WEEKDAY, FullDate) AS DayOfWeekName
FROM CalendarDates
OPTION (MAXRECURSION 0);
GO


/* =========================================================
   2. DimGeography
   ========================================================= */

INSERT INTO dw.DimGeography
(
    Region,
    Country
)
SELECT DISTINCT
    Region,
    Country
FROM stg.sales;
GO


/* =========================================================
   3. DimItem
   Item_Type uniquely determines Unit_Price and Unit_Cost
   ========================================================= */

INSERT INTO dw.DimItem
(
    Item_Type,
    Unit_Price,
    Unit_Cost
)
SELECT
    Item_Type,
    MAX(Unit_Price) AS Unit_Price,
    MAX(Unit_Cost) AS Unit_Cost
FROM stg.sales
GROUP BY Item_Type;
GO


/* =========================================================
   4. DimSalesOrder
   Junk dimension:
   Sales_Channel + Order_Priority
   ========================================================= */

INSERT INTO dw.DimSalesOrder
(
    Sales_Channel,
    Order_Priority
)
SELECT DISTINCT
    Sales_Channel,
    Order_Priority
FROM stg.sales;
GO


/* =========================================================
   5. Load summary
   ========================================================= */

SELECT
    'DimDate' AS Dimension_Name,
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


PRINT 'All dimensions loaded successfully.';
GO
USE SalesDataEngineering;
GO

IF OBJECT_ID('stg.sales', 'U') IS NOT NULL
BEGIN
    DROP TABLE stg.sales;
END;
GO

CREATE TABLE stg.sales
(
    Region          NVARCHAR(100) NOT NULL,
    Country         NVARCHAR(100) NOT NULL,
    Item_Type       NVARCHAR(50)  NOT NULL,
    Sales_Channel   NVARCHAR(20)  NOT NULL,
    Order_Priority  CHAR(1)       NOT NULL,
    Order_Date      DATE         NOT NULL,
    Order_ID        BIGINT       NOT NULL,
    Ship_Date       DATE         NOT NULL,
    Units_Sold      INT          NOT NULL,
    Unit_Price      DECIMAL(18,2) NOT NULL,
    Unit_Cost       DECIMAL(18,2) NOT NULL,
    Total_Revenue   DECIMAL(18,2) NOT NULL,
    Total_Cost      DECIMAL(18,2) NOT NULL,
    Total_Profit    DECIMAL(18,2) NOT NULL
);
GO

PRINT 'Table stg.sales created.';
GO
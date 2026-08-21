USE SalesDataEngineering;
GO

IF OBJECT_ID('dw.FactSales', 'U') IS NOT NULL
BEGIN
    DROP TABLE dw.FactSales;
END;
GO


CREATE TABLE dw.FactSales
(
    SalesKey         BIGINT IDENTITY(1,1) NOT NULL,

    /* Degenerate dimension */
    Order_ID         BIGINT          NOT NULL,

    /* Dimension foreign keys */
    OrderDateKey     INT             NOT NULL,
    ShipDateKey      INT             NOT NULL,
    GeographyKey     INT             NOT NULL,
    ItemKey          INT             NOT NULL,
    SalesOrderKey    INT             NOT NULL,

    /* Measures */
    Units_Sold       INT             NOT NULL,
    Total_Revenue    DECIMAL(18,2)   NOT NULL,
    Total_Cost       DECIMAL(18,2)   NOT NULL,
    Total_Profit     DECIMAL(18,2)   NOT NULL,

    CONSTRAINT PK_FactSales
        PRIMARY KEY (SalesKey),

    CONSTRAINT UQ_FactSales_OrderID
        UNIQUE (Order_ID),

    /* Date relationships */
    CONSTRAINT FK_FactSales_OrderDate
        FOREIGN KEY (OrderDateKey)
        REFERENCES dw.DimDate(DateKey),

    CONSTRAINT FK_FactSales_ShipDate
        FOREIGN KEY (ShipDateKey)
        REFERENCES dw.DimDate(DateKey),

    /* Dimension relationships */
    CONSTRAINT FK_FactSales_Geography
        FOREIGN KEY (GeographyKey)
        REFERENCES dw.DimGeography(GeographyKey),

    CONSTRAINT FK_FactSales_Item
        FOREIGN KEY (ItemKey)
        REFERENCES dw.DimItem(ItemKey),

    CONSTRAINT FK_FactSales_SalesOrder
        FOREIGN KEY (SalesOrderKey)
        REFERENCES dw.DimSalesOrder(SalesOrderKey)
);
GO


PRINT 'FactSales table created successfully.';
GO
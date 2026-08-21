USE SalesDataEngineering;
GO

/* =========================================================
   DimDate
   ========================================================= */

CREATE TABLE dw.DimDate
(
    DateKey          INT           NOT NULL,
    FullDate         DATE          NOT NULL,
    CalendarYear     SMALLINT      NOT NULL,
    QuarterNumber    TINYINT       NOT NULL,
    MonthNumber      TINYINT       NOT NULL,
    MonthName        NVARCHAR(20)  NOT NULL,
    DayOfMonth       TINYINT       NOT NULL,
    DayOfWeekNumber  TINYINT       NOT NULL,
    DayOfWeekName    NVARCHAR(20)  NOT NULL,

    CONSTRAINT PK_DimDate
        PRIMARY KEY (DateKey),

    CONSTRAINT UQ_DimDate_FullDate
        UNIQUE (FullDate)
);
GO


/* =========================================================
   DimGeography
   ========================================================= */

CREATE TABLE dw.DimGeography
(
    GeographyKey INT IDENTITY(1,1) NOT NULL,
    Region       NVARCHAR(100)     NOT NULL,
    Country      NVARCHAR(100)     NOT NULL,

    CONSTRAINT PK_DimGeography
        PRIMARY KEY (GeographyKey),

    CONSTRAINT UQ_DimGeography
        UNIQUE (Region, Country)
);
GO


/* =========================================================
   DimItem
   ========================================================= */

CREATE TABLE dw.DimItem
(
    ItemKey      INT IDENTITY(1,1) NOT NULL,
    Item_Type    NVARCHAR(50)      NOT NULL,
    Unit_Price   DECIMAL(18,2)     NOT NULL,
    Unit_Cost    DECIMAL(18,2)     NOT NULL,

    CONSTRAINT PK_DimItem
        PRIMARY KEY (ItemKey),

    CONSTRAINT UQ_DimItem
        UNIQUE (Item_Type)
);
GO


/* =========================================================
   DimSalesOrder
   Junk dimension:
   Sales_Channel + Order_Priority
   ========================================================= */

CREATE TABLE dw.DimSalesOrder
(
    SalesOrderKey  INT IDENTITY(1,1) NOT NULL,
    Sales_Channel  NVARCHAR(20)      NOT NULL,
    Order_Priority CHAR(1)           NOT NULL,

    CONSTRAINT PK_DimSalesOrder
        PRIMARY KEY (SalesOrderKey),

    CONSTRAINT UQ_DimSalesOrder
        UNIQUE (Sales_Channel, Order_Priority)
);
GO


PRINT 'Dimension tables created successfully.';
GO
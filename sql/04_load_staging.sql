USE SalesDataEngineering;
GO

TRUNCATE TABLE stg.sales;
GO

BULK INSERT stg.sales
FROM 'D:\Projects\sales-data-engineering-pipeline\data\processed\sales_clean.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDQUOTE = '"',
    TABLOCK,
    BATCHSIZE = 100000
);
GO

PRINT 'Staging load completed.';
GO
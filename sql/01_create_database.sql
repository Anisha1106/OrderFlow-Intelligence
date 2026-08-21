USE master;
GO

IF DB_ID('SalesDataEngineering') IS NULL
BEGIN
    CREATE DATABASE SalesDataEngineering;
END;
GO

PRINT 'Database SalesDataEngineering is ready.';
GO
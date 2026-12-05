/* Mínimo privilegio (OWASP A01 / ISO 25010 seguridad): la aplicación web NO usa "sa".
   app_elite solo puede LEER el DW y el TPS, y ESCRIBIR únicamente conteos y devoluciones.
   La clave la pone datos/crear_usuario_app.py (se reemplaza @@CLAVE@@; nunca se guarda en el repositorio). */
USE master;
IF SUSER_ID('app_elite') IS NULL CREATE LOGIN app_elite WITH PASSWORD = '@@CLAVE@@', CHECK_POLICY = ON;
ELSE ALTER LOGIN app_elite WITH PASSWORD = '@@CLAVE@@';
GO
USE DW_Elite_Retail_Destino;
IF USER_ID('app_elite') IS NULL CREATE USER app_elite FOR LOGIN app_elite;
GRANT SELECT ON SCHEMA::dbo TO app_elite;
GRANT VIEW DEFINITION TO app_elite;          -- el administrador ve el tamaño de las tablas (sys.partitions)
DENY INSERT, UPDATE, DELETE ON SCHEMA::dbo TO app_elite;
DENY SELECT ON dbo.dim_cliente(full_name, email, phone, street_address, postcode, date_of_birth) TO app_elite;  -- datos personales
GO
USE TPS_Elite_Retail;
IF USER_ID('app_elite') IS NULL CREATE USER app_elite FOR LOGIN app_elite;
GRANT SELECT ON SCHEMA::dbo TO app_elite;
GRANT INSERT ON dbo.inventario_conteos TO app_elite;
GRANT INSERT ON dbo.devoluciones_registradas TO app_elite;
DENY SELECT ON dbo.customers_master TO app_elite;   -- datos personales: la app no los necesita
GO

/* ETL (etl_elite): lee el TPS y escribe el DW. No crea bases ni objetos (eso lo hace la instalación con sa). */
USE master;
IF SUSER_ID('etl_elite') IS NULL CREATE LOGIN etl_elite WITH PASSWORD = '@@CLAVE_ETL@@', CHECK_POLICY = ON;
ELSE ALTER LOGIN etl_elite WITH PASSWORD = '@@CLAVE_ETL@@';
GO
USE DW_Elite_Retail_Destino;
IF USER_ID('etl_elite') IS NULL CREATE USER etl_elite FOR LOGIN etl_elite;
ALTER ROLE db_datareader ADD MEMBER etl_elite;
ALTER ROLE db_datawriter ADD MEMBER etl_elite;
GO
USE TPS_Elite_Retail;
IF USER_ID('etl_elite') IS NULL CREATE USER etl_elite FOR LOGIN etl_elite;
ALTER ROLE db_datareader ADD MEMBER etl_elite;
GO

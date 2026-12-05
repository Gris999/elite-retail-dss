"""Carga el sistema transaccional (TPS_Elite_Retail) con el DATASET OFICIAL DEL CASO enviado por el docente:
Kaggle «Elite Retail Transaction Dataset - UK» (Noah Taylson, CC BY 4.0). Es el origen (OLTP) del DW del docente.
Archivos: sales_raw_oltp (1.000.000 ventas 2025), customers_master (100.000), products_catalog (2.000), product_categories (10),
store_locations (20), staff_records (500), supplier_directory (100).
Los datos se cargan TAL CUAL (con sus problemas de calidad): detectarlos y tratarlos es trabajo del ETL.
"""

import os
import subprocess
import time
import pandas as pd
import pymssql

B = os.path.dirname(os.path.abspath(__file__)) + "/.."
K = f"{B}/datos/kaggle"
env = dict(linea.strip().split("=", 1) for linea in open(f"{B}/.env") if "=" in linea)


def conn(db="master"):
    return pymssql.connect(
        server=env["MSSQL_HOST"], port=env["MSSQL_PORT"], user="sa", password=env["MSSQL_SA_PASSWORD"], database=db, autocommit=True
    )


TABLAS = {  # tabla TPS: (archivo, DDL)
    "sales_raw_oltp": (
        "sales_raw_oltp.csv",
        "txn_id BIGINT PRIMARY KEY, customer_id INT, product_id INT, store_id INT, staff_id INT, quantity INT, payment_method NVARCHAR(40), event_time DATETIME2(6)",
    ),
    "customers_master": (
        "customers_master.csv",
        "customer_id INT PRIMARY KEY, first_name NVARCHAR(100), last_name NVARCHAR(100), email NVARCHAR(255), phone NVARCHAR(60), "
        "date_of_birth DATE, gender NVARCHAR(30), street_address NVARCHAR(300), city NVARCHAR(120), postcode NVARCHAR(30), country NVARCHAR(120), loyalty_tier NVARCHAR(40), registration_date DATE",
    ),
    "products_catalog": (
        "products_catalog.csv",
        "product_id INT PRIMARY KEY, product_name NVARCHAR(250), sku_code NVARCHAR(100), category_id INT, supplier_id INT, "
        "unit_cost DECIMAL(19,4), retail_price DECIMAL(19,4), weight_kg DECIMAL(18,4), is_active BIT, reorder_level INT, brand NVARCHAR(120), color NVARCHAR(80), material NVARCHAR(120)",
    ),
    "product_categories": (
        "product_categories.csv",
        "category_id INT PRIMARY KEY, category_name NVARCHAR(150), department NVARCHAR(150), manager_name NVARCHAR(200)",
    ),
    "store_locations": (
        "store_locations.csv",
        "store_id INT PRIMARY KEY, store_name NVARCHAR(200), store_type NVARCHAR(100), region NVARCHAR(150), manager_id INT, opening_year SMALLINT, square_footage DECIMAL(18,2)",
    ),
    "staff_records": (
        "staff_records.csv",
        "staff_id INT PRIMARY KEY, staff_name NVARCHAR(200), job_title NVARCHAR(150), store_id INT, hire_date DATE, is_full_time BIT",
    ),
    "supplier_directory": (
        "supplier_directory.csv",
        "supplier_id INT PRIMARY KEY, company_name NVARCHAR(250), contact_person NVARCHAR(200), contact_email NVARCHAR(255), "
        "phone_number NVARCHAR(60), address NVARCHAR(300), city NVARCHAR(120), country NVARCHAR(120), credit_limit DECIMAL(19,2), payment_terms NVARCHAR(150)",
    ),
}
t0 = time.time()
c = conn()
cur = c.cursor()
for db in ("DW_Elite_Retail_Destino", "TPS_Elite_Retail"):
    cur.execute(f"IF DB_ID('{db}') IS NOT NULL BEGIN ALTER DATABASE {db} SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE {db}; END")
cur.execute("CREATE DATABASE TPS_Elite_Retail")
c.close()
c = conn("TPS_Elite_Retail")
cur = c.cursor()
tmp = f"{B}/datos/kaggle/_tmp.tsv"
for t, (fn, ddl) in TABLAS.items():
    cur.execute(f"CREATE TABLE {t}({ddl})")
    df = pd.read_csv(f"{K}/{fn}", dtype=str, keep_default_na=False)
    for col in df.columns:
        df[col] = df[col].str.replace(r"[\t\r\n]", " ", regex=True)
        if df[col].isin(["True", "False"]).all():
            df[col] = df[col].map({"True": "1", "False": "0"})
    df.to_csv(tmp, sep="\t", index=False, header=False, encoding="utf-16")
    subprocess.run(["docker", "cp", tmp, "elite_mssql:/tmp/_tmp.tsv"], check=True)  # noqa: S603,S607 - comando fijo del administrador
    cur.execute(f"BULK INSERT {t} FROM '/tmp/_tmp.tsv' WITH (FIELDTERMINATOR='\\t', ROWTERMINATOR='\\n', DATAFILETYPE='widechar', TABLOCK)")
    cur.execute(f"SELECT COUNT(*) FROM {t}")
    print(f"{t}: {cur.fetchone()[0]:,} filas")
os.remove(tmp)

# Tablas operativas nuevas (lo que faltaba en el diseño): las alimenta la app desde la tienda
cur.execute("""CREATE TABLE inventario_conteos(conteo_id INT IDENTITY PRIMARY KEY, fecha DATE NOT NULL, store_id INT NOT NULL, product_id INT NOT NULL,
               stock_sistema INT NOT NULL, stock_contado INT NOT NULL, registrado_por NVARCHAR(60), registrado_en DATETIME2 DEFAULT SYSDATETIME())""")
cur.execute("""CREATE TABLE devoluciones_registradas(devolucion_id INT IDENTITY PRIMARY KEY, fecha DATE NOT NULL, store_id INT NOT NULL, product_id INT NOT NULL,
               quantity INT NOT NULL CHECK(quantity>0), motivo NVARCHAR(150), registrado_por NVARCHAR(60), registrado_en DATETIME2 DEFAULT SYSDATETIME())""")
# Metas: promedio mensual de cada tienda + 5 % (supuesto declarado: la fuente no trae metas)
cur.execute("""CREATE TABLE metas(store_id INT, anio INT, mes INT, meta_ventas DECIMAL(19,2));
  WITH m AS (SELECT s.store_id, YEAR(event_time) a, MONTH(event_time) m, SUM(s.quantity*p.retail_price) v FROM sales_raw_oltp s JOIN products_catalog p ON p.product_id=s.product_id
             GROUP BY s.store_id, YEAR(event_time), MONTH(event_time))
  INSERT INTO metas SELECT m.store_id, m.a, m.m, ROUND(AVG(v) OVER(PARTITION BY m.store_id)*1.05, 0) FROM m""")
print(f"TPS oficial cargado en {time.time() - t0:.0f} s")

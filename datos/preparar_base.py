"""Instalación (una sola vez, con la cuenta sa). Después NADIE usa sa en el día a día:
  1. Crea el Data Warehouse (script del docente) y aplica las mejoras (02).
  2. Crea los usuarios de base con mínimo privilegio: app_elite (app web) y etl_elite (ETL) → sql/03_usuario_app.sql.
  3. Crea la tabla de usuarios de la app con contraseñas en hash (PBKDF2) y los carga desde APP_CLAVE_*.
  4. Guarda las claves nuevas en .env (nunca en el repositorio).
Uso:  .venv/bin/python datos/cargar_tps_oficial.py  &&  .venv/bin/python datos/preparar_base.py
"""

import os
import re
import secrets
import sys

import pymssql
from werkzeug.security import generate_password_hash

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, f"{B}/app")
from seguridad import USUARIOS_DEMO, cargar_config  # noqa: E402

env = cargar_config(f"{B}/.env", requeridas=("MSSQL_HOST", "MSSQL_PORT", "MSSQL_SA_PASSWORD"))


def conexion(base="master"):
    return pymssql.connect(
        server=env["MSSQL_HOST"], port=env["MSSQL_PORT"], user="sa", password=env["MSSQL_SA_PASSWORD"], database=base, autocommit=True
    )


def ejecutar(texto, base="master"):
    c = conexion(base)
    cur = c.cursor()
    for lote in re.split(r"^\s*GO\s*$", texto, flags=re.M | re.I):
        if lote.strip():
            cur.execute(lote)
    c.close()


def crear_dw():
    c = conexion()
    cur = c.cursor()
    cur.execute("SELECT DB_ID('DW_Elite_Retail_Destino')")
    existe = cur.fetchone()[0] is not None
    c.close()
    if not existe:  # el script del docente no es re-ejecutable (CREATE INDEX sin IF NOT EXISTS)
        ejecutar(open(f"{B}/sql/01_DW_Elite_Retail_Destino_original.sql", encoding="utf-8").read())
    ejecutar(open(f"{B}/sql/02_mejoras_propuestas.sql", encoding="utf-8").read())


def crear_logins(clave_app, clave_etl):
    sql = open(f"{B}/sql/03_usuario_app.sql", encoding="utf-8").read()
    ejecutar(sql.replace("@@CLAVE_ETL@@", clave_etl.replace("'", "''")).replace("@@CLAVE@@", clave_app.replace("'", "''")))


def crear_usuarios_app():
    c = conexion("TPS_Elite_Retail")
    cur = c.cursor()
    cur.execute(
        "IF OBJECT_ID('usuarios') IS NULL CREATE TABLE usuarios(usuario NVARCHAR(40) PRIMARY KEY, clave_hash NVARCHAR(300), "
        "rol NVARCHAR(20), nombre NVARCHAR(100), store_id INT NULL, staff_id INT NULL)"
    )
    # Un DSS es para quien decide: se quitan los roles operativos de versiones anteriores (vendedor, encargado).
    cur.execute("DELETE FROM usuarios WHERE rol NOT IN ('compras', 'gerente', 'admin')")
    for u, (rol, nombre, tienda, empleado) in USUARIOS_DEMO.items():
        cur.execute(
            "IF NOT EXISTS (SELECT 1 FROM usuarios WHERE usuario=%s) INSERT INTO usuarios VALUES(%s,%s,%s,%s,%s,%s)",
            (u, u, generate_password_hash(env[f"APP_CLAVE_{u.upper()}"]), rol, nombre, tienda, empleado),
        )
    c.close()


def guardar_en_env(valores):
    nuevos = {k: v for k, v in valores.items() if k not in env}
    if nuevos:
        with open(f"{B}/.env", "a", encoding="utf-8") as f:
            f.write("\n" + "".join(f"{k}={v}\n" for k, v in nuevos.items()))


if __name__ == "__main__":
    clave_app = env.get("MSSQL_APP_PASSWORD") or "Ap1-" + secrets.token_urlsafe(24)
    clave_etl = env.get("MSSQL_ETL_PASSWORD") or "Et1-" + secrets.token_urlsafe(24)
    crear_dw()
    crear_logins(clave_app, clave_etl)
    ejecutar(open(f"{B}/sql/04_decisiones.sql", encoding="utf-8").read())
    crear_usuarios_app()
    guardar_en_env(
        {"MSSQL_APP_USER": "app_elite", "MSSQL_APP_PASSWORD": clave_app, "MSSQL_ETL_USER": "etl_elite", "MSSQL_ETL_PASSWORD": clave_etl}
    )
    print("Base preparada: DW, usuarios app_elite y etl_elite, usuarios de la app. Claves guardadas en .env.")

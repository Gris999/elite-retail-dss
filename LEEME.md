# Proyecto Elite Retail UK: sistema de soporte a decisiones

**Datos:** dataset oficial del caso enviado por el docente, «Elite Retail Transaction Dataset – UK» (Kaggle), en `datos/kaggle/`.
Es el sistema de ventas (TPS) de la empresa: 1.000.000 de ventas de 2025, 100.000 clientes, 2.000 productos, 20 tiendas, 500 empleados y 100 proveedores.
**Único supuesto:** las metas de venta (promedio mensual de cada tienda + 5 %).
(Lo de la versión anterior con otros datos está en `_archivo_version_anterior/`: ya no se usa.)

## Carpetas
- `sql/01_...original.sql`: el script del docente, sin cambios.
- `sql/02_mejoras_propuestas.sql`: lo que se agregó (fecha diaria, inventario, devoluciones, metas, bitácora, rechazos y vistas sin datos personales).
- `datos/cargar_tps_oficial.py`: carga el dataset oficial en el sistema de ventas (TPS).
- `etl/etl_elite_retail.py`: ETL automático, incremental y con control de calidad (equivale a SSIS).
- `analisis/analisis.py`: KPIs, calidad de datos, 3 regresiones, escenario, RFM y optimización. Genera `resultados.json` y `graficos/`.
- `app/servidor.py` + `app/static/index.html`: el sistema por roles (vendedor, encargado, compras, gerente, admin). Diseño sobre Tabler (github.com/tabler/tabler, MIT); los archivos están en `app/static/vendor/` (funciona sin internet).
- `informe/latex/`: informe en LaTeX (carpeta lista para subir a Overleaf) y su PDF en `informe/Informe_Elite_Retail_LaTeX.pdf`.
- `informe/diagramas.py`: arquitectura, modelo estrella e Ishikawa.
- `informe/`: BORRADORES (el informe sigue las 6 fases de la plantilla; Anexo A = requisitos IEEE 830, Anexo B = continuidad ISO 22301) del informe y del PPT, y la guía de defensa. Hay que revisarlos y redactarlos con sus palabras.

## Ejecutar (con Docker Desktop abierto)
```bash
docker start elite_mssql
.venv/bin/python app/servidor.py      # luego abrir http://localhost:8800
```
- **Usuarios:** `vendedor`, `encargado`, `compras`, `gerente`, `admin`.
- **Contraseñas:** están en `.env` (`APP_CLAVE_...`). No compartas ese archivo.

**Con Docker Compose (todo junto):** copiar `.env.example` a `.env`, poner claves propias y ejecutar `docker compose up -d` y abrir **https://localhost**.

**Instalación (una sola vez, única vez que se usa `sa`):** `.venv/bin/python datos/preparar_base.py` crea el DW y los usuarios de base `app_elite` (app web) y `etl_elite` (ETL y análisis), crea los usuarios de la app y guarda las claves en `.env`.

## Carga nocturna (cron)

```bash
crontab etl/crontab.txt      # instala: 0 2 * * * etl/cron_etl.sh
tail logs/etl_cron.log       # ver el resultado de cada noche
```

La Mac debe estar encendida y despierta a las 02:00 (macOS: Ajustes → Batería → evitar reposo, o `pmset`).

## Verlo en el celular (misma Wi-Fi)

1. IP de la Mac: `ipconfig getifaddr en0` (ej. 192.168.0.12).
2. Levantar con la IP: `APP_DOMINIO="localhost, 192.168.0.12" APP_SNI=192.168.0.12 docker compose up -d`
   (si SQL Server ya corre fuera de compose: agregar `MSSQL_HOST_DOCKER=host.docker.internal MSSQL_PORT_DOCKER=14333` y `--no-deps app caddy`).
3. En el celular abrir `https://192.168.0.12`. El certificado es local de Caddy: aceptar la advertencia o instalar en el celular el certificado raíz
   (`docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt movil/certificado_caddy.crt`; la carpeta `movil/` no se sube a git).

## Calidad y pruebas
Evidencia completa en [CALIDAD.md](CALIDAD.md) (ISO/IEC 25010, trazabilidad RF → CU → prueba, pendientes). API: [docs/openapi.yaml](docs/openapi.yaml). Cambios: [CHANGELOG.md](CHANGELOG.md).
```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/ruff check app etl tests analisis datos
.venv/bin/pytest --cov=app
ELITE_DB=1 .venv/bin/pytest -m integracion   # con SQL Server encendido
```

**Rehacer todo desde cero (opcional):**
```bash
.venv/bin/python datos/cargar_tps_oficial.py
.venv/bin/python datos/preparar_base.py
.venv/bin/python etl/etl_elite_retail.py
.venv/bin/python analisis/analisis.py
.venv/bin/python informe/diagramas.py
.venv/bin/python informe/generar_documentos.py
.venv/bin/python informe/generar_latex.py   # informe en LaTeX → Informe_Elite_Retail_LaTeX.pdf (requiere tectonic)
```

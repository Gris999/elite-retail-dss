# Calidad del código — evidencia verificable

Base: ISO/IEC 25010 (modelo de calidad del producto). Cada fila dice qué se hizo y dónde comprobarlo.
Cómo reproducir todas las evidencias:

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/ruff check app etl tests analisis datos/cargar_tps_oficial.py datos/preparar_base.py
.venv/bin/ruff format --check app etl tests analisis datos/cargar_tps_oficial.py datos/preparar_base.py
.venv/bin/pytest --cov=app                        # pruebas unitarias y de API (sin base de datos)
ELITE_DB=1 .venv/bin/pytest -m integracion        # pruebas del ETL contra SQL Server real
.venv/bin/pip-audit -r requirements.txt
docker compose config -q
```

## 1. Factor de calidad → qué se hizo → evidencia

| Factor (ISO 25010) | Qué se hizo en el código | Evidencia | Estado |
|---|---|---|---|
| **Correcto** (adecuación funcional) | Validación de entradas en el backend (tipos, rangos, motivo de una lista cerrada, el producto debe existir). Cada RF tiene prueba automatizada (matriz §2). | `app/seguridad.py` (`validar_conteo`, `validar_devolucion`, `validar_busqueda`), `servidor._producto_existe`; `tests/test_seguridad.py`, `tests/test_api.py`, `tests/test_etl_integracion.py` → **33 + 6 pruebas pasan** | ✅ |
| **Eficiente** | Consultas con JOIN y agregación en SQL (sin N+1). Caché de 10 min para lecturas del DW, que se vacía al correr el ETL; el TPS siempre se lee en vivo. Límite de filas (`TOP n`) en los listados. | `servidor.Q` + `test_cache_del_dw_y_tps_en_vivo`. **Medido (20 pedidos por endpoint, caché caliente): p95 entre 3 y 106 ms.** Sin caché el p95 era de 284–421 ms. | ✅ en caliente · ⚠️ primera consulta en frío 300–400 ms |
| **Fiable** | Errores con formato uniforme `{codigo, error}` (400/401/403/404/429/500) y registro en log; conexiones cerradas en `finally`; tiempos límite de conexión y consulta; ETL con bitácora OK/ERROR, idempotente; `/api/salud` y `HEALTHCHECK` en Docker. | `servidor._invalida/_http/_error`, `db(login_timeout, timeout)`, `test_ruta_inexistente_404_json`, `test_etl_idempotente_y_con_bitacora` (la 2.ª carga = 0 filas), contenedor probado: `/api/salud → {"estado":"ok"}` | ✅ |
| **Fácil de usar** | Mensajes de error claros en español; estados "Cargando…" y de error en cada vista; diseño responsive (Tabler). Accesibilidad: etiquetas asociadas a cada campo, enlace "Saltar al contenido", foco visible (contraste 5:1), pestaña activa con `aria-current`, avisos con `aria-live`, gráficos con texto alternativo y lista de productos usable con teclado. | `tests/accesibilidad/auditar.js` (axe-core 4.14, WCAG 2.1 A/AA) → **0 incumplimientos en 12 vistas** (login + todas las pestañas de los 5 roles); `tests/accesibilidad/teclado.js`: login, pestañas y selección de producto solo con teclado | ✅ · ⚠️ falta prueba con lector de pantalla real (VoiceOver/NVDA) |
| **Mantenible** | PEP 8 con `ruff format`; linter `ruff` (E, F, W, B, S = seguridad, C90 = complejidad ≤ 10) sin errores; reglas en un módulo aparte y probado; funciones de ≈40 líneas o menos; un solo idioma (español) en los nombres. | `pyproject.toml`, `ruff check` → *All checks passed*; cobertura: `seguridad.py` **98 %**, `servidor.py` **83 %**, total `app/` **86 %** (la CI exige ≥ 70 %); API documentada en `docs/openapi.yaml`, con una prueba que verifica que cubre todas las rutas; `CHANGELOG.md` | ✅ |
| **Seguro e íntegro** | Usuarios de base con mínimo privilegio: `app_elite` (app) y `etl_elite` (ETL y análisis, sin permisos para crear o borrar objetos); `sa` solo se usa al instalar (`datos/preparar_base.py`); token CSRF en toda escritura; HTTPS (Caddy) con HSTS; CSP estricta sin `'unsafe-inline'`; sin secretos en el código (`.env` fuera del repositorio, `.env.example` de muestra); la app no arranca sin `APP_SECRET`; contraseñas con hash (werkzeug, PBKDF2); autorización por rol en **cada** endpoint; consultas parametrizadas; escape HTML de los datos en el frontend (XSS); límite de 5 intentos de login cada 5 min; cookie HttpOnly + SameSite + expiración de 8 h; cabeceras CSP, X-Frame-Options y nosniff; logs sin contraseñas; dependencias auditadas. | `seguridad.cargar_config`, `LimiteIntentos`, `CABECERAS`; `test_rol_sin_permiso_403`, `test_login_bloquea_tras_5_fallos`, `test_cabeceras_de_seguridad_y_cookie`, `test_devolucion_rechaza_motivo_libre`, `test_config_exige_variables`, `test_escritura_sin_token_csrf_403`, `test_app_usa_usuario_de_minimo_privilegio`, `test_etl_usa_usuario_sin_ddl` (verifican permisos con `HAS_PERMS_BY_NAME`, sin modificar datos); prueba de HTTPS: `HTTP/2 200` con `strict-transport-security`; recorrido de las 9 vistas sin violaciones de CSP; `pip-audit` → *No known vulnerabilities found* | ✅ · ⚠️ ver §3 |
| **Portable** | `docker compose up` levanta SQL Server, la app y el proxy HTTPS; configuración por variables de entorno (el ETL y el análisis también); rutas relativas; versiones fijadas; imagen con usuario sin privilegios. | `Dockerfile`, `docker-compose.yml` (`docker compose config -q` OK), `requirements.txt` con `==`; imagen construida y probada (usuario `elite`) | ✅ · ⚠️ probado solo en macOS |
| **Compatibilidad** | API versionada `/api/v1/...` (alias de `/api/...`); respuestas JSON. | `test_api_v1_y_salud` | ✅ |

## 2. Matriz de trazabilidad (IEEE 830 / ISO/IEC/IEEE 29148)

| Requisito | Caso de uso | Prueba automatizada |
|---|---|---|
| RF-01 Carga nocturna incremental | CU10 | `test_etl_idempotente_y_con_bitacora` |
| RF-02 Rechazar o marcar filas con motivo | CU10 | `test_rechazos_con_motivo`, `test_sin_duplicados_en_hechos` |
| RF-03 Bitácora de cada carga | CU11 | `test_etl_idempotente_y_con_bitacora` |
| RF-04 Acceso por rol | CU12 | `test_rol_sin_permiso_403`, `test_sin_sesion_401`, `test_login_incorrecto_responde_401_uniforme` |
| RF-05 Registrar conteos y devoluciones | CU04, CU05 | `test_conteo_valido_se_guarda`, `test_conteo_invalido_no_se_guarda`, `test_devolucion_rechaza_motivo_libre`, `test_conteo_invalido` |
| RF-06 KPIs, calidad, modelos y matriz | CU02, CU03, CU06–CU09 | `tests/test_tableros.py` (meta del vendedor, clientes a llamar, exactitud de conteos, unión ventas-meta, estado del sistema) |
| RF-07 Ejecutar la carga desde la app | CU10 | `test_rol_sin_permiso_403` (solo admin) + `test_etl_idempotente_y_con_bitacora` |
| RNF-02 Contraseñas con hash, análisis sin datos personales | — | `test_vista_anonima_sin_datos_personales`, `test_login_*` |
| RNF-03 ETL idempotente | CU10 | `test_etl_idempotente_y_con_bitacora` |

## 3. Lo que todavía falta (y por qué)

| Pendiente | Situación | Cómo cerrarlo |
|---|---|---|
| CI ejecutándose y Pull Requests | El repositorio git ya existe y `.github/workflows/ci.yml` está listo (lint, pruebas, cobertura ≥ 70 %, pip-audit, build). Falta publicarlo en GitHub. | Primer commit, crear el repositorio en GitHub y trabajar con ramas y Pull Requests. |
| Límite de intentos en memoria | Sirve para un solo proceso. | Redis si se usan varios procesos. |
| Pruebas de integración y de accesibilidad fuera de la CI | Necesitan SQL Server con 1 millón de ventas y la app corriendo. | Servicio SQL Server en la CI con una muestra pequeña de datos. |
| HTTPS en desarrollo local | `python app/servidor.py` corre en HTTP solo en `127.0.0.1`; el HTTPS está en Docker Compose. | Usar `docker compose up` para la demostración. |

## 4. Normas aplicadas y dónde

| Norma | Dónde se aplica |
|---|---|
| ISO/IEC 25010 | Este documento (§1) |
| IEEE 830 / ISO/IEC/IEEE 29148 | Requisitos con ID (RF-01…RNF-05) en el informe, Anexo A; trazabilidad en §2 |
| IEEE 828 / IEEE 730 | git + CI (`.github/workflows/ci.yml`), `CHANGELOG.md` con Conventional Commits |
| ISO/IEC/IEEE 29119 | `tests/`: casos de prueba con el requisito en el nombre o en el docstring |
| OWASP Top 10 / ASVS nivel 1 | A01 control de acceso (`rol`, CSRF, usuario de base con mínimo privilegio), A02 HTTPS y HSTS, A03 inyección (consultas parametrizadas, escape XSS, CSP estricta), A05 configuración (cabeceras, sin secretos), A07 autenticación (hash, límite de intentos, expiración) |
| ISO 22301 | Bitácora, ETL idempotente, `/api/salud`, plan en el Anexo B del informe |

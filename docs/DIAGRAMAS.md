# Diagramas UML 2.5 y C4 — Elite Retail UK

Se hicieron en Enterprise Architect 17.2 (modelo: `informe/Modelo_UML_Elite_Retail.qea`; script que los genera: `informe/ea_build.js`).
Se siguen las reglas de `PROMPT_MAESTRO_DIAGRAMAS.md`: primero el inventario con evidencia; nada se inventa; lo que no está en el código se marca «propuesto».

## 1. Inventario (Regla 0)

| Elemento | Tipo | Dónde corre REALMENTE | Puerto / protocolo | Evidencia (archivo:línea) |
|---|---|---|---|---|
| Navegador web (Chrome/Safari) | cliente | **LOCAL**: PC/Mac del usuario | HTTPS :443 (Compose) · HTTP :8800 (desarrollo) | `app/static/index.html:1`, `Caddyfile:3` |
| Mac del desarrollador | dispositivo | **LOCAL**: es el único equipo donde corre hoy todo el sistema | — | `docker-compose.yml:1-2`, `.claude/launch.json` |
| Docker Desktop | entorno de ejecución | LOCAL (Mac) | — | `docker-compose.yml:3` |
| Caddy (proxy de entrada) | servicio | LOCAL, contenedor `caddy:2` | entrada :443 (HTTPS) y :80 (redirige) → `app:8800` (HTTP) | `docker-compose.yml:33-36`, `Caddyfile:3-5` |
| App web Flask (`servidor.py`) | servicio | LOCAL, contenedor `python:3.12-slim` con usuario `elite` · en desarrollo: venv en la Mac | HTTP :8800 (solo red interna de Docker) | `Dockerfile:2,11,13`, `docker-compose.yml:27-28`, `app/servidor.py:454` |
| Frontend (SPA: `index.html`, `app.js`, `app.css`, Tabler, Chart.js) | artefacto | lo sirve Flask; se ejecuta en el navegador | HTTP(S) GET `/static/*` | `app/static/index.html:6-7` |
| API REST JSON (14 rutas, `/api` y `/api/v1`) | interfaz | dentro de la app Flask | HTTPS + JSON | `app/servidor.py` (`@app.get/post`), `docs/openapi.yaml` |
| SQL Server 2022 | BD | LOCAL, contenedor `elite_mssql` | TDS :1433 dentro de Docker; :14333 publicado en la Mac | `docker-compose.yml:5-11` |
| BD `TPS_Elite_Retail` (sistema de ventas) | BD | dentro de SQL Server | TDS | `datos/cargar_tps_oficial.py` |
| BD `DW_Elite_Retail_Destino` (estrella) | BD | dentro de SQL Server | TDS | `sql/01_DW_Elite_Retail_Destino_original.sql`, `sql/02_mejoras_propuestas.sql` |
| ETL (`etl_elite_retail.py`) | proceso por lotes | LOCAL: lo lanza el administrador (botón → subproceso de la app) o a mano | TDS :14333/:1433 con `etl_elite` | `app/servidor.py` (`correr_etl`), `etl/etl_elite_retail.py` |
| Análisis (`analisis.py`) | proceso por lotes | LOCAL, a mano | TDS con `etl_elite`; escribe `analisis/resultados.json` | `analisis/analisis.py:20-30` |
| Instalación (`cargar_tps_oficial.py`, `preparar_base.py`) | script | LOCAL, una sola vez con `sa` | TDS + `docker cp` | `datos/preparar_base.py` |
| Usuarios de base `app_elite` / `etl_elite` | seguridad | dentro de SQL Server | — | `sql/03_usuario_app.sql` |
| Dataset de Kaggle (Elite Retail Transaction Dataset) | **EXTERNO** | kaggle.com; se descarga a mano | HTTPS (descarga manual) | `datos/cargar_tps_oficial.py:15` |
| GitHub (repositorio privado + Actions) | **EXTERNO** | github.com | HTTPS / git | `.github/workflows/ci.yml` |
| Cron nocturno 02:00 | programador | **«propuesto»**: está documentado pero NO instalado (`crontab -l` vacío) | — | `etl/etl_elite_retail.py:7` |
| Servidor de producción | dispositivo | **«propuesto»**: no existe; hoy no hay nada DESPLEGADO | — | — |

**Zonas:** DESPLEGADO = *ninguno todavía* · LOCAL = todo lo anterior · EXTERNO = Kaggle y GitHub.
No hay app móvil (no existe APK/IPA): solo el navegador. El diseño es responsive, pero en el celular no se probó.

## 2. Dudas para confirmar (todo lo «propuesto»)

1. **Servidor de producción**: ¿se publica en algún servidor o nube (ej. VPS con Docker) o la defensa es en la Mac? Hoy todo es LOCAL.
2. **Cron nocturno**: ¿se instala (`0 2 * * *`) en la Mac o en el servidor? Mientras no exista, "Programador de tareas" es un actor «propuesto».
3. **Navegador del celular**: ¿se debe demostrar? No se probó en un teléfono real.
4. **GitHub Actions**: la primera ejecución terminó en `startup_failure` sin llegar a correr ningún job. Revisar los minutos y la facturación de Actions de la cuenta.

## 3. Diagramas (imágenes en `informe/img/`)

| # | Diagrama | Archivo | (a) Propósito | (d) Disposición |
|---|---|---|---|---|
| 1 | Casos de uso | `uml_casos_uso.png` | Qué hace cada rol con el sistema (CU01–CU12) | Actores principales a la izquierda, el cron «propuesto» a la derecha; «include» → CU12 |
| 2 | Despliegue | `uml_despliegue.png` | Dónde corre cada pieza (todo LOCAL en la Mac) | Usuario a la izquierda; Mac → Docker → caddy / app / elite_mssql; venv y cron abajo; Kaggle y GitHub fuera, a la derecha |
| 3 | Paquetes en 4 capas | `uml_paquetes.png` | Organización del código | 4 capas de arriba abajo con «use» punteado hacia abajo |
| 4 | C4 nivel 1 a 4 | `c4_1_contexto.png` … `c4_4_codigo.png` | Zoom: sistema → contenedores → componentes de la API → código de `seguridad.py` | Usuarios arriba, sistema al centro, externos a los lados |
| 5 | Clases del DW | `uml_clases_dw.png` | Modelo estrella con multiplicidades y «enumeration» | Hechos al centro, dimensiones alrededor |
| 6 | Secuencias SD1–SD4 | `uml_sec_login/conteo/etl/gerente.png` | Un escenario por CU principal (CU12, CU04, CU10, CU07) | Lifelines de izquierda a derecha en orden de llamada; alt/opt/loop con guardas |
| 7 | Estados ST1–ST3 | `uml_est_carga/venta/sesion.png` | Ciclo de vida de la carga, de una venta y de la sesión | Flujo de izquierda a derecha |
| 8 | Actividad | `uml_actividad_etl.png` | De la tienda a la decisión, con carriles | 4 carriles; decisiones con guarda en cada salida |
| 9 | Componentes | `uml_componentes.png` | Interfaces ofrecidas (bola) y requeridas (enchufe); puerto de datos hexagonal | Fila de entrada arriba, datos abajo |

(b) Elementos y evidencia: los del inventario §1, con los mismos nombres en todos los diagramas. (c) Relaciones: cada línea lleva protocolo:puerto o acción. (e) Formato: Enterprise Architect 17.2, generado por `informe/ea_build.js` (modelo `informe/Modelo_UML_Elite_Retail.qea`).

### Autoverificación (todos los diagramas)

- [x] Cada elemento tiene evidencia o está marcado «propuesto» (cron, servidor de producción)
- [x] Zonas respetadas: nada DESPLEGADO; LOCAL = Mac; EXTERNO = Kaggle, GitHub
- [x] Celular = navegador (no hay app nativa)
- [x] Proxy Caddy con :443/:80 → app:8800; TDS :1433/:14333
- [x] Estereotipos UML («device», «executionEnvironment», «artifact», «database», «external»); sin íconos de laptop
- [x] Multiplicidades en ambos extremos en clases; respuestas punteadas en secuencias
- [x] Un nivel de abstracción por diagrama
- [x] Sin superposiciones ni textos cortados (revisado imagen por imagen tras la última generación)
- [x] Mismos nombres en todos los diagramas

Limitación: la versión de prueba de EA pone una marca de agua en las imágenes; con licencia se exportan limpias.

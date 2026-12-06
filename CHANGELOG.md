# Changelog

Formato: [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). Versiones: [SemVer](https://semver.org/lang/es/).
Los commits siguen [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/): `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `ci:`, `chore:`.


## 1.6.0 · Registro de decisiones y app móvil
- **Decisiones**: el gerente aprueba una alternativa, asigna responsable, fecha límite e indicador con meta; la app guarda el valor inicial y muestra el avance real (tabla `decisiones` en el TPS, `sql/04_decisiones.sql`). Cierra el ciclo analizar → decidir → ejecutar → medir.
- API `GET/POST /api/decisiones` y `POST /api/decisiones/{id}/estado` (solo gerente, validadas, con bitácora).
- **App iPhone «Elite Retail»**: pantallas nativas por rol con las mismas pestañas que la web, exportación a Excel (CSV), UMA en 3D como botón flotante.

## 1.5.0 · UMA, asistente con IA
- **UMA**: asistente con chat, voz («Oye UMA» y micrófono) y avatar animado en todas las pantallas.
- Cerebro: Gemini (rápido, en internet) con respaldo automático a Ollama local (`qwen3:4b`, sin internet).
- 3 modelos entrenados por el equipo (`analisis/ia_entrenar.py`): pronóstico (error 16,5 % vs 24,5 % ingenuo),
  riesgo de abandono (AUC 0,80 con clientes reales UCI; 0,5 con el dataset sintético) e Isolation Forest de anomalías.
- Herramientas filtradas por rol; límite de 20 preguntas por minuto; pruebas en `tests/test_uma.py`.

## [1.4.0] - 2026-12-05 · Diseño basado en referencias open source

### Cambiado
- Nuevo diseño inspirado en shadcn/ui (MIT, ejemplo *dashboard*) y Tremor (Apache-2.0, *KPI card* y *BarList*): barra lateral por rol, tarjetas sobrias, cifras grandes.
- Mucho menos texto: título corto y una etiqueta de fecha; sin frases introductorias ni subtítulos.
- Listas con barra de fondo (BarList) en categorías, proveedores, alternativas y calidad de datos.
- Números con separador de miles siempre (£ 8.622, no £ 8622).

## [1.3.0] - 2026-12-05 · Nuevo diseño de la app

### Cambiado
- Rediseño completo del frontend: sistema visual propio (tipografía del sistema, una escala de tamaños, un solo color de acento, tarjetas con aire).
- Cada pantalla abre con una frase que dice la conclusión; las tarjetas se titulan con la pregunta o la decisión.
- Las tablas pasan a listas simples; el detalle técnico queda en «Ver detalle».
- Gerente: de 9 a 5 pestañas (Resumen, Clientes, Decisiones, Análisis, Calidad de datos); se quitan las vistas repetidas de otros roles.
- Se eliminan avisos repetidos (calidad de datos aparecía en 4 pantallas).

## [1.2.0] - 2026-12-05 · Sin `sa` y accesibilidad

### Seguridad
- La app, el ETL y el análisis ya no usan `sa`: usan `app_elite` y `etl_elite` (este último sin permisos para crear o borrar objetos). `sa` queda solo para instalar (`datos/preparar_base.py`).

### Accesibilidad (WCAG 2.1 AA)
- Etiquetas asociadas a los campos, enlace "Saltar al contenido", foco visible, `aria-current`, `aria-live`, texto alternativo en los gráficos y lista de productos usable con teclado.
- Auditoría automática con axe-core: 0 incumplimientos en 12 vistas (`tests/accesibilidad/`).

### Documentación
- 17 diagramas UML 2.5 y C4 en Enterprise Architect (casos de uso, despliegue, paquetes en 4 capas, C4 niveles 1–4, clases, 4 secuencias, 3 máquinas de estados, actividad y componentes) con inventario y evidencia en `docs/DIAGRAMAS.md`.
- Casos de uso renumerados CU01–CU12.

### Cambiado
- Textos de la app en lenguaje de negocio por rol (sin DW, ETL, R², β, CLV ni RFM en las vistas de vendedor, encargado, compras y gerente); las cifras estadísticas quedan en una nota "Detalle técnico".

- Pulido de interacción: respuesta al presionar botones, aviso y lista de sugerencias con entrada suave, cambio de pestaña con transición corta, gráficos en 250 ms, hover solo con mouse y respeto a "reducir movimiento".
- La barra superior pasa a dos filas hasta 980 px (tablet sin desbordes).

### Agregado
- Cron nocturno instalado (`etl/cron_etl.sh`, `etl/crontab.txt`, registro en `logs/etl_cron.log`).
- Acceso desde el celular por la Wi-Fi: Caddy con `APP_DOMINIO`/`APP_SNI` y barra de navegación adaptada a pantallas de 375 px.

### Corregido
- Segmentación RFM reproducible: el orden de la consulta ahora es fijo, así los empates de los cuartiles no cambian entre corridas.

## [1.1.0] - 2026-12-05 · Calidad y seguridad

### Seguridad
- La app web usa el usuario de base `app_elite` con mínimo privilegio (`sql/03_usuario_app.sql`, `datos/preparar_base.py`): solo lee, escribe solo conteos y devoluciones y no ve datos personales.
- Token CSRF obligatorio (`X-CSRF-Token`) en toda escritura.
- HTTPS con Caddy en Docker Compose; HSTS y cookie `Secure` con `APP_HTTPS=1`.
- CSP estricta sin `'unsafe-inline'`: el JavaScript y el CSS salen del HTML (`app/static/app.js`, `app/static/app.css`).
- Escape HTML de los datos en el frontend (corrige un XSS por el motivo de devolución).
- Límite de 5 intentos de login cada 5 minutos; cookie HttpOnly y SameSite con expiración de 8 h; cabeceras de seguridad.
- La configuración sale de variables de entorno; la app no arranca sin `APP_SECRET`. Se agrega `.env.example`.

### Agregado
- Validación de entradas en el backend (`app/seguridad.py`).
- Errores con formato uniforme `{codigo, error}`.
- `/api/salud` y la API versionada `/api/v1`.
- Caché de 10 min para las lecturas del DW, que se vacía al correr el ETL.
- Pruebas automatizadas: unitarias, de API, de tableros, del contrato OpenAPI y de integración con SQL Server.
- Documentación de la API en `docs/openapi.yaml`.
- `Dockerfile`, `docker-compose.yml`, `requirements*.txt` con versiones fijas y CI en GitHub Actions.
- `CALIDAD.md` con la evidencia ISO/IEC 25010.

### Cambiado
- Código formateado a PEP 8 con `ruff format`, linter `ruff` sin errores y funciones divididas en partes de unas 40 líneas.

## [1.0.0] - 2026-12-04 · Entrega del caso
- ETL del TPS al DW con rechazos y advertencias, bitácora y carga idempotente.
- Análisis: regresiones, RFM, CLV, matriz de decisión y programación lineal.
- Aplicación web por rol (Tabler + Chart.js).
- Informe en LaTeX con diagramas UML 2.5 hechos en Enterprise Architect.

"""Reglas de validación y seguridad sin dependencias de base de datos (se prueban en tests/).
ISO/IEC 25010: seguridad e integridad · OWASP ASVS nivel 1: V2 (autenticación), V5 (validación de entradas).
"""

import datetime as dt
import math
import os
import re
import time

MOTIVOS = ("Producto dañado", "No era lo pedido", "Llegó tarde", "Cliente cambió de opinión")
MAX_CANTIDAD = 100_000
MAX_BUSQUEDA = 50


class EntradaInvalida(ValueError):
    """Error de validación: se responde 400 con un mensaje para el usuario."""


APP_REQUERIDAS = ("MSSQL_HOST", "MSSQL_PORT", "MSSQL_APP_USER", "MSSQL_APP_PASSWORD", "APP_SECRET")
ETL_REQUERIDAS = ("MSSQL_HOST", "MSSQL_PORT", "MSSQL_ETL_USER", "MSSQL_ETL_PASSWORD")

# usuarios de demostración de la app: usuario -> (rol, nombre, store_id, staff_id); las claves salen de APP_CLAVE_<USUARIO>
USUARIOS_DEMO = {
    "vendedor": ("vendedor", "James Perkins", 1, 210),
    "encargado": ("encargado", "Encargado East Jamesbury", 1, None),
    "compras": ("compras", "Jefe de Compras", None, None),
    "gerente": ("gerente", "Gerencia General", None, None),
    "admin": ("admin", "Administrador de sistemas", None, None),
}


def cargar_config(ruta_env, requeridas=APP_REQUERIDAS):
    """Variables de entorno primero; el archivo .env solo completa las que falten. Nunca hay claves por defecto."""
    cfg = {}
    if os.path.exists(ruta_env):
        with open(ruta_env, encoding="utf-8") as f:
            cfg = dict(linea.strip().split("=", 1) for linea in f if "=" in linea and not linea.startswith("#"))
    cfg.update({k: v for k, v in os.environ.items() if k.startswith(("MSSQL_", "APP_", "GEMINI_", "OLLAMA_"))})
    faltan = [k for k in requeridas if not cfg.get(k)]
    if faltan:
        raise RuntimeError(f"Faltan variables de entorno: {', '.join(faltan)} (ver .env.example)")
    return cfg


def _entero(d, campo, minimo):
    try:
        v = int(d[campo])
    except (KeyError, TypeError, ValueError):
        raise EntradaInvalida(f"El campo '{campo}' es obligatorio y debe ser un número entero") from None
    if not minimo <= v <= MAX_CANTIDAD:
        raise EntradaInvalida(f"El campo '{campo}' debe estar entre {minimo} y {MAX_CANTIDAD}")
    return v


def validar_conteo(d):
    """RF-05: conteo de inventario. Devuelve (product_id, stock_sistema, stock_contado)."""
    if not isinstance(d, dict):
        raise EntradaInvalida("Se esperaba un objeto JSON")
    return _entero(d, "product_id", 1), _entero(d, "stock_sistema", 0), _entero(d, "stock_contado", 0)


def validar_devolucion(d):
    """RF-05: devolución. Devuelve (product_id, quantity, motivo); el motivo debe ser uno de la lista."""
    if not isinstance(d, dict):
        raise EntradaInvalida("Se esperaba un objeto JSON")
    motivo = d.get("motivo") or MOTIVOS[0]
    if motivo not in MOTIVOS:
        raise EntradaInvalida("Motivo no válido")
    return _entero(d, "product_id", 1), _entero(d, "quantity", 1), motivo


KPIS_DECISION = {
    "ventas_mes": "Ventas del mes",
    "margen_pct": "Margen %",
    "ticket": "Ticket promedio",
}
ESTADOS_DECISION = ("Aprobada", "En curso", "Hecha", "Descartada")


def _texto(d, k, maximo, requerido=True):
    v = str(d.get(k) or "").strip()
    if requerido and not v:
        raise EntradaInvalida(f"Falta {k}")
    if len(v) > maximo:
        raise EntradaInvalida(f"{k} es muy largo")
    return v


def validar_decision(d):
    """Decisión del gerente: qué, quién, para cuándo y qué indicador la mide."""
    if not isinstance(d, dict):
        raise EntradaInvalida("Se esperaba un objeto JSON")
    kpi = d.get("kpi")
    if kpi not in KPIS_DECISION:
        raise EntradaInvalida("Indicador no válido")
    meta = _numero(d.get("meta"), "La meta")
    limite = str(d.get("fecha_limite") or "").strip() or None
    if limite:
        try:
            dt.date.fromisoformat(limite)
        except ValueError:
            raise EntradaInvalida("Fecha límite no válida") from None
    return _texto(d, "alternativa", 200), _texto(d, "responsable", 100), limite, kpi, meta, _texto(d, "nota", 300, False) or None


def _numero(v, nombre):
    try:
        n = float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        raise EntradaInvalida(f"{nombre} debe ser un número") from None
    if not math.isfinite(n) or abs(n) > 1e13:
        raise EntradaInvalida(f"{nombre} está fuera de rango")
    return n


def validar_estado(d):
    """Nuevo estado y comentario opcional (el motivo queda en el historial)."""
    if not isinstance(d, dict) or d.get("estado") not in ESTADOS_DECISION:
        raise EntradaInvalida("Estado no válido")
    return d["estado"], _texto(d, "comentario", 300, False) or None


def validar_medicion(d):
    if not isinstance(d, dict):
        raise EntradaInvalida("Se esperaba un objeto JSON")
    return _numero(d.get("valor"), "El valor"), _texto(d, "nota", 300, False) or None


def validar_busqueda(q):
    q = (q or "").strip()
    if len(q) > MAX_BUSQUEDA:
        raise EntradaInvalida(f"La búsqueda admite hasta {MAX_BUSQUEDA} caracteres")
    return q.replace("[", "[[]").replace("%", "[%]").replace("_", "[_]")  # comodines LIKE literales


class LimiteIntentos:
    """Rate limiting de login (OWASP ASVS 2.2.1): máximo `maximo` fallos por clave en `ventana` segundos."""

    def __init__(self, maximo=5, ventana=300, reloj=time.monotonic):
        self.maximo, self.ventana, self.reloj, self.fallos = maximo, ventana, reloj, {}

    def bloqueado(self, clave):
        ahora = self.reloj()
        self.fallos[clave] = [t for t in self.fallos.get(clave, []) if ahora - t < self.ventana]
        return len(self.fallos[clave]) >= self.maximo

    def fallo(self, clave):
        self.fallos.setdefault(clave, []).append(self.reloj())

    def exito(self, clave):
        self.fallos.pop(clave, None)


CABECERAS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'",
}

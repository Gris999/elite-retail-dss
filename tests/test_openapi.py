import re
"""La documentación de la API (docs/openapi.yaml) es válida y cubre todas las rutas del servidor."""

import os

import yaml
from openapi_spec_validator import validate

import servidor

SPEC = yaml.safe_load(open(os.path.join(os.path.dirname(__file__), "..", "docs", "openapi.yaml"), encoding="utf-8"))


def test_openapi_valido():
    validate(SPEC)


def test_todas_las_rutas_documentadas():
    rutas = {
        (re.sub(r"<(?:\w+:)?(\w+)>", r"{\1}", r.rule[len("/api/v1") :]), m.lower())
        for r in servidor.app.url_map.iter_rules()
        if r.rule.startswith("/api/v1/")
        for m in r.methods - {"HEAD", "OPTIONS"}
    }
    documentadas = {(p, m) for p, ops in SPEC["paths"].items() for m in ops}
    assert rutas == documentadas

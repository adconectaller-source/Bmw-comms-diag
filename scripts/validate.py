#!/usr/bin/env python3
"""
validate.py — Valida los datos del repo contra los JSON Schema.

Comprueba:
  - cada fichero en cases/**/*.yaml (excepto _TEMPLATE) contra schema/case.schema.json
  - cada entrada de data/dtc_catalog.yaml contra schema/dtc.schema.json
  - que todos los YAML de data/ y lessons/ parsean sin error

Uso:
  python scripts/validate.py
Salida: codigo 0 si todo valida; 1 si hay errores (lista detallada).

Requisitos: pyyaml, jsonschema  (pip install pyyaml jsonschema)
"""
import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: falta pyyaml. Instala con: pip install pyyaml jsonschema")
    sys.exit(2)

try:
    from jsonschema import Draft202012Validator
except ImportError:
    print("ERROR: falta jsonschema. Instala con: pip install pyyaml jsonschema")
    sys.exit(2)

ROOT = Path(__file__).resolve().parent.parent
errors = []


def load_yaml(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_schema(name):
    with open(ROOT / "schema" / name, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_obj(obj, validator, label):
    found = sorted(validator.iter_errors(obj), key=lambda e: e.path)
    for e in found:
        loc = "/".join(str(p) for p in e.path) or "(raiz)"
        errors.append(f"  [{label}] {loc}: {e.message}")


def main():
    # --- Casos ---
    case_schema = load_schema("case.schema.json")
    case_validator = Draft202012Validator(case_schema)
    case_files = [p for p in (ROOT / "cases").rglob("*.yaml")
                  if p.name != "_TEMPLATE.yaml"]
    for p in case_files:
        try:
            obj = load_yaml(p)
        except yaml.YAMLError as ex:
            errors.append(f"  [YAML] {p.relative_to(ROOT)}: no parsea: {ex}")
            continue
        if obj is None:
            continue
        validate_obj(obj, case_validator, str(p.relative_to(ROOT)))

    # --- Catalogo DTC ---
    dtc_schema = load_schema("dtc.schema.json")
    dtc_validator = Draft202012Validator(dtc_schema)
    dtc_path = ROOT / "data" / "dtc_catalog.yaml"
    if dtc_path.exists():
        try:
            doc = load_yaml(dtc_path)
            # El catalogo puede ser una lista de entradas, o llevar cabecera.
            entries = doc if isinstance(doc, list) else doc.get("dtcs", doc)
            if isinstance(entries, list):
                for i, entry in enumerate(entries):
                    validate_obj(entry, dtc_validator, f"dtc_catalog[{i}]")
            else:
                errors.append("  [dtc_catalog] formato inesperado: se esperaba lista de entradas")
        except yaml.YAMLError as ex:
            errors.append(f"  [YAML] dtc_catalog.yaml: no parsea: {ex}")

    # --- Parseo de todos los YAML de data/ y lessons/ ---
    for p in list((ROOT / "data").rglob("*.yaml")) + list((ROOT / "lessons").rglob("*.yaml")):
        try:
            load_yaml(p)
        except yaml.YAMLError as ex:
            errors.append(f"  [YAML] {p.relative_to(ROOT)}: no parsea: {ex}")

    # --- Integridad referencial: modulos del catalogo DTC existen en modules.yaml ---
    mods_path = ROOT / "data" / "modules.yaml"
    if mods_path.exists() and dtc_path.exists():
        try:
            mods = load_yaml(mods_path)
            mod_keys = {m.get("key") for m in mods.get("modules", [])}
            doc = load_yaml(dtc_path)
            entries = doc if isinstance(doc, list) else doc.get("dtcs", doc)
            if isinstance(entries, list):
                for i, e in enumerate(entries):
                    m = e.get("module")
                    if m and m not in mod_keys:
                        errors.append(f"  [ref] dtc_catalog[{i}]: modulo '{m}' no existe en modules.yaml")
        except yaml.YAMLError:
            pass  # ya reportado arriba

    # --- Resultado ---
    if errors:
        print("VALIDACION FALLIDA:")
        print("\n".join(errors))
        sys.exit(1)
    print("OK: todos los datos validan correctamente.")
    sys.exit(0)


if __name__ == "__main__":
    main()

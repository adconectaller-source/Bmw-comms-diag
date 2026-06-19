# BMW Diag Copilot — Herramienta de diagnóstico co-pilotado (E46→F-series)

Repositorio de referencia para **diagnóstico eléctrico, electrónico y de comunicaciones** en BMW **E-series y F-series (E46 en adelante; G-series fuera de alcance en Fase 1)**. Pensado como base de conocimiento estructurada y consultable que alimenta a un copiloto de IA en taller, y como referencia de trabajo en sí misma.

> **Filosofía**: el copiloto razona (no adivina), distingue lo verificado de lo no verificado, y **mejora acumulando casos cerrados** — no front-loadeando hechos. La salsa que lo hace tuyo es el registro de lecciones (`lessons/`) y los casos (`cases/`).

---

## Estructura

```
bmw-diag-copilot/
├── README.md                  # este fichero
├── AGENT_PROMPT.md            # system prompt del copiloto (reescrito desde cero)
├── CONTRIBUTING.md            # reglas de mantenimiento (procedencia, confianza, no inventar)
├── LICENSE                    # placeholder — elegir licencia antes de publicar
├── schema/
│   ├── case.schema.json       # valida cada caso de diagnostico
│   └── dtc.schema.json        # valida cada entrada del catalogo DTC
├── data/
│   ├── modules.yaml           # modulos canonicos por chasis (bus, ubicacion, alias, SGBD/CAFD)
│   ├── terminals.yaml         # sistema de terminales Klemmen (DIN 72552 + ampliacion BMW)
│   ├── dtc_catalog.yaml       # hex -> modulo -> motor -> causa, con confianza + procedencia
│   ├── tools_matrix.yaml      # capacidades de herramientas (ingenieria + taller)
│   ├── protocol_uds.yaml      # SIDs UDS, status byte, EDIABAS/SGBD, errores IFH
│   └── bus_topology/
│       ├── _TEMPLATE.yaml
│       ├── E60.yaml  E65.yaml  E70.yaml  E90.yaml  F30.yaml   # semilla; ampliar por chasis
├── cases/
│   └── _examples/
│       ├── _TEMPLATE.yaml
│       └── BMW-F10-2026-0001.yaml      # caso de ejemplo (TRSVC surround-view)
├── lessons/
│   └── lessons.yaml           # registro de lecciones aprobadas (gating estricto)
├── scripts/
│   ├── validate.py            # valida datos contra los JSON Schema
│   └── requirements.txt
└── .github/workflows/
    └── validate.yml           # CI: valida en cada push/PR
```

---

## Las tres ideas de diseño que importan

1. **Un DTC es específico de módulo (y a veces de motor).** El mismo hex significa cosas distintas según quién lo reporte. El catálogo liga cada código a `module` + `engine` + `chassis`; si el significado difiere, son **entradas separadas**. Nunca se usa una tabla hex→significado global.

2. **Procedencia y confianza en cada dato.** Cada entrada DTC lleva `source_tier` (`bmw_sib_tis` | `iso_standard` | `practitioner`), `confidence` y `validated_against_ista`. El copiloto **afirma con seguridad** lo de BMW/ISO y **marca con ⚠️** lo de foro hasta validarlo. Esto es la defensa anti-alucinación.

3. **Mejora por casos, con gating.** Las lecciones (`lessons/lessons.yaml`) solo se proponen tras cerrar un caso (`closed_solved`) y **requieren aprobación explícita** antes de añadirse. Los casos exigen `verification` con valores medidos.

---

## Estado actual (Fase 1, base)

**Completo y validable:**
- Prompt del agente, schemas, validador y CI funcionando.
- `modules.yaml`, `terminals.yaml`, `protocol_uds.yaml`, `tools_matrix.yaml` con datos semilla de las tres pasadas de investigación.
- `bus_topology/` con E60, E65, E70, E90 y F30 (el resto se añade con la plantilla).
- `dtc_catalog.yaml` con un extracto representativo (VANOS, Valvetronic, NOx N43/N53, ABS E46/F30, transfer xDrive, estera de ocupación, EWS/DME).
- Registro de lecciones con las dos primeras entradas; un caso de ejemplo completo.

**Pendiente (se rellena con el tiempo, no es bloqueante):**
- Ampliar el catálogo DTC a cobertura más completa por módulo/chasis.
- Completar `bus_topology/` para el resto de chasis.
- Huecos de conocimiento finos identificados: **valores normales de live-data/adaptaciones**, **catálogos de activación/funciones de servicio por módulo**, **datos de cableado/pinout circuito a circuito** (problema de licencia/integración más que de búsqueda).
- **Validar contra ISTA/TIS** los DTC marcados como `practitioner`.
- G-series + NCD Secure Coding + híbridos/EV (fuera de Fase 1).

---

## Uso

### Validar los datos
```bash
pip install -r scripts/requirements.txt
python scripts/validate.py
```

### Subir a GitHub
```bash
cd bmw-diag-copilot
git init
git add .
git commit -m "Base inicial: prompt, schemas, datos semilla, CI"
git branch -M main
git remote add origin <URL-de-tu-repo>
git push -u origin main
```

### Alimentar el copiloto
Inyecta `AGENT_PROMPT.md` como system prompt junto con los ficheros de `data/` y `lessons/lessons.yaml` como contexto/fuente canónica. El prompt instruye al copiloto a tratarlos como verdad y a marcar/declarar lo que no sepa con ≥80% de confianza en vez de inventarlo.

---

## Avisos

- **Inmovilizador / llaves / ISN**: solo para reparación legítima con prueba de propiedad.
- **Emuladores** (estera de ocupación, ELV): solo reparación legítima. Nunca silla infantil en el asiento del pasajero con emulador de estera.
- **No inventar números de pieza ni DTCs.** Los placeholders del catálogo (p.ej. el hex del actuador VTG, pendiente de capturar en ISTA) están marcados a propósito como pendientes en vez de rellenados.
- **Confirmar siempre por VIN** (RealOEM / SVT / NewTIS): ubicaciones de terminadores, módulos y versiones son sensibles a opción y fecha de fabricación.
- Niveles de fuente: BMW ST/SBT/SIB/TIS e ISO = autoridad; foros/vendedores = nivel de taller (verificar).

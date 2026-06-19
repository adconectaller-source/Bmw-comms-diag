# Como contribuir / mantener este repositorio

## Reglas de oro
1. **No inventar datos.** Numeros de pieza, DTCs, valores de adaptacion y rutas
   de codificacion solo se añaden si estan corroborados. Marca la procedencia.
2. **Procedencia y confianza obligatorias** en cada entrada del catalogo DTC:
   - `source_tier`: `bmw_sib_tis` | `iso_standard` | `practitioner`
   - `confidence`: `high` | `med` | `low`
   - `validated_against_ista`: `true` solo si se ha contrastado en un coche real.
3. **Los DTC de foro entran como `practitioner` + `validated_against_ista: false`.**
   El copiloto los marcara como no validados hasta confirmarlos contra ISTA/TIS.
4. **Un DTC es especifico de modulo (y a veces de motor).** Si el mismo hex
   significa cosas distintas, crea entradas separadas (no lo mezcles).

## Flujo para añadir un caso cerrado
1. Copia `cases/_examples/_TEMPLATE.yaml` a `cases/<CHASIS>/<case_id>.yaml`.
2. Rellena con valores MEDIDOS (el campo `verification` exige valores reales).
3. `status: closed_solved` solo si la reparacion esta confirmada.
4. Si procede una leccion: proponla (no la añadas directa). Tras aprobacion del
   tecnico, añadela a `lessons/lessons.yaml` con `aprobada_por_tecnico: true`.

## Validar antes de hacer commit
```bash
pip install -r scripts/requirements.txt
python scripts/validate.py
```
La CI (`.github/workflows/validate.yml`) ejecuta esto en cada push/PR.

## Convenciones
- Claves YAML en ingles; contenido tecnico en español (ES/EN/DE permitido).
- `case_id`: `BMW-<CHASIS>-<ANIO>-<NNNN>`.
- No subir VIN completo: solo `vin_short` (ultimos 7).

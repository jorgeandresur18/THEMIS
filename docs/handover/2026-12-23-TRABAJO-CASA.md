# THEMIS — Relevo TRABAJO → CASA principal (2026-12-23)

THEMIS es una iniciativa personal e independiente del Ing. Jorge Andrés Urgilés. Solo datos sintéticos. Las Puertas B y B-R están cerradas y R1 no está autorizado.

## Ramas

| Rama | Commit | Estado |
|---|---|---|
| `main` | `8849947` | No se ha tocado. Cabeza Alembic `0011_temporal_attribution` |
| `work/her-07-design` | El último commit publicado de este relevo | HER-07 a HER-09. Cabeza Alembic `0012_ued_directory`, solo en perfiles desechables |
| `work/r1-preparation-e0` (E2) | `13f593c` | No se ha tocado |

## Estado de HERMES (UED)

- **HER-08:** conforme para R0/S0, pero el cierre técnico formal sigue pendiente del responsable. Tras V-01, su nueva huella de referencia es `51447a48fdc52c12658b2f8a06852a4c23a60e6c040321b44242221f1db47354` (`SYN0000000106` ya no se publica). Se recomienda formalizar el cierre sobre el commit que contiene V-01 y V-02 ([verificación de HER-09 §5](../HERMES-HER-09-VERIFICATION.md#5-condiciones-para-formalizar-el-cierre-de-her-08)).
- **HER-09:** implementado ([registro](../HERMES-HER-09-RECORD.md)), **sin cierre técnico**.
  - La [verificación focalizada](../HERMES-HER-09-VERIFICATION.md) sobre `65c1009` dictaminó NO CONFORME por V-01 y V-02.
  - V-01, V-02, V-03 y V-05 se corrigieron y verificaron (acta §8): 86 pruebas sin base de datos y 6 en PostgreSQL desechable, todas aprobadas.
- **HER-10:** no autorizado. La propuesta de dividirlo en 10a (instantánea) y 10b (selector) está pendiente de aprobación (acta §7).

## Tareas para CASA principal

1. **`scripts/test-dike.ps1 -Build`** con la cabeza `0012`. Necesita red para construir las imágenes `themis-*:test`, y solo en perfiles desechables. Confirma que la suite de DIKE y su ciclo de degradación funcionan con `0012`. No migrar DEV ni DEMO.
2. **`scripts/test-ued.ps1 -Source <copia montable por Docker>`**: una sola ejecución, si se quiere confirmar en CASA.
3. **Revisión independiente** de las correcciones V-01, V-02, V-03 y V-05 (acta §8) por una persona o un agente distinto del autor.
4. **Decisiones del responsable:**
   - corregir V-04 y V-06 o aceptarlos como residuales;
   - formalizar el cierre de HER-08;
   - aprobar o ajustar el alcance de HER-10 (acta §7);
   - decidir sobre O-9, O-11 y O-13.
5. **Pendientes anteriores de E2 (sin cambios):**
   - `check_form.ps1`;
   - el recorrido en Edge;
   - `check_history.ps1 -E1Commit 004b7bf -E1Revision r0004_withdrawal`;
   - `check_archive.ps1`;
   - lint, comprobación de tipos y compilación de `web`.

## Pendientes registrados de HER-09 (sin corregir)

V-03b (manifiesto frente a la base), V-04 (metadatos al reutilizar una entrega), V-06 (filas omitidas en P3), V-07 (huella P2 opcional y truncado sin longitud), V-08 (plazo total), V-09 (gzip con miembros adicionales), V-10 (carrera con la revocación), V-11 (valores en errores de PostgreSQL), V-12 (`assemble` directo), V-13 (pruebas débiles), V-14 (propietario capaz de desactivar los disparadores), AC28-33 parcial, procesamiento por flujo antes de cualquier fuente real (R-H9-4). Riesgos R-H9-1 a R-H9-5 en el [registro de riesgos](../RISK-REGISTER.md).

## Notas de entorno

- En TRABAJO, Docker no puede montar `H:`. Se usa una copia en `%TEMP%\opencode\her08`, sincronizada con `robocopy /MIR`, y los guiones auxiliares van fuera de ella. En CASA puede montarse el repositorio directamente si Docker tiene acceso.
- La identidad de Git debe tener ámbito local y coincidir con `54473a3` antes de cada commit.

# THEMIS — Relevo CPU-B → CPU-A (2026-12-23)

THEMIS es una iniciativa personal e independiente del Ing. Jorge Andrés Urgilés. Solo datos sintéticos. Las Puertas B y B-R están cerradas y R1 no está autorizado.

## Flujo de trabajo vigente

| Puesto | Uso |
|---|---|
| **CPU-A** | Computadora principal; repositorio local en `D:\THEMIS` |
| **CPU-B** | Computadora secundaria; trabaja directamente desde `H:\jorge\themis` |
| **Unidad portátil** | Repositorio Git actualizado (`H:\jorge\themis`) y evidencias autorizadas de relevo (`H:\jorge\themis-relevo`) |
| **GitHub** | Referencia central para sincronizar ambas copias (`origin`) |

Este documento sustituye la nomenclatura TRABAJO/CASA de su primera versión. Los documentos de relevo anteriores no se modifican.

## Referencias al cierre en CPU-B

Comprobadas contra `origin` tras `git fetch`. Las ramas locales y las remotas coinciden y el árbol está limpio.

| Rama | SHA | Estado |
|---|---|---|
| `main` | `884994736b26abb880a30d9157696a8c330ef10c` | No se ha tocado. Cabeza Alembic `0011_temporal_attribution` |
| `work/her-07-design` | Commit de este relevo; su padre es `74a8c7dfc37498ef84a167cddfb897d95e722d49` | HER-07 a HER-09. Cabeza Alembic `0012_ued_directory`, solo en perfiles desechables |
| `work/r1-preparation-e0` (E2) | `13f593c0cb247e98292ec748bf9a2f08c4aa95e7` | No se ha tocado |

**Código corregido de HER-09** (V-01, V-02, V-03 y V-05): `d79e83cc530d4e755589c9bae90ea53c274ee7c0`.

Commits de esta jornada en `work/her-07-design`:

- `65c1009`: implementación de HER-09.
- `7d12e4c`: verificación focalizada.
- `d79e83c`: correcciones.
- `74a8c7d`: verificación de las correcciones.
- Commit de este relevo.

## Estado de HERMES (UED)

- **HER-08:** conforme para R0/S0, pero el cierre técnico formal sigue pendiente del responsable. Su huella de referencia vigente es `51447a48fdc52c12658b2f8a06852a4c23a60e6c040321b44242221f1db47354`, desde `d79e83c` (`SYN0000000106` ya no se publica).
- **HER-09:** implementado ([registro](../HERMES-HER-09-RECORD.md)), **sin cierre técnico**.
  - La [verificación](../HERMES-HER-09-VERIFICATION.md) sobre `65c1009` dictaminó NO CONFORME por V-01 y V-02.
  - V-01, V-02, V-03 y V-05 se corrigieron y verificaron (acta §8): 86 pruebas sin base de datos y 6 en PostgreSQL 17 desechable, todas aprobadas.
- **HER-10:** no autorizado. La propuesta de dividirlo en 10a (instantánea) y 10b (selector) está pendiente de aprobación (acta §7).

## Pendientes

**HER-08**

- Formalizar el cierre técnico sobre `d79e83c` o un commit posterior, con la huella `51447a48…7354`.
- Actualizar en el acta los textos desfasados del registro: «solo P1», la limitación 11 y «§5 pendiente».
- Decidir sobre O-9, O-11 y O-13. O-15 pasa a ser condición de entrada de HER-10.

**HER-09**

- `scripts/test-dike.ps1 -Build` con la cabeza `0012`. Necesita red para construir las imágenes `themis-*:test`, y solo en perfiles desechables; nunca DEV ni DEMO.
- Revisión independiente de las correcciones (acta §8) por una persona o un agente distinto del autor.
- Corregir o aceptar como residuales:
  - V-03b: manifiesto frente a la base;
  - V-04: metadatos al reutilizar una entrega;
  - V-06: filas omitidas en P3.
- Registrados para más adelante:
  - V-07: huella P2 opcional y truncado sin longitud;
  - V-08: plazo total;
  - V-09: miembros gzip adicionales;
  - V-10: carrera con la revocación;
  - V-11: valores en errores de PostgreSQL;
  - V-12: `assemble` directo;
  - V-13: pruebas débiles;
  - V-14: propietario capaz de desactivar los disparadores.
- AC28-33 parcial.
- Procesamiento por flujo antes de cualquier fuente real (R-H9-4).
- Riesgos R-H9-1 a R-H9-5.
- Aprobar o ajustar el alcance de HER-10.

**E2 (`work/r1-preparation-e0`, sin cambios)**

- `check_form.ps1` y el recorrido en Edge.
- `check_history.ps1 -E1Commit 004b7bf -E1Revision r0004_withdrawal`.
- `check_archive.ps1`.
- Lint, comprobación de tipos y compilación de `web`.
- P10-06, P10-10 y LIM-M10-5.
- Revisiones humanas D-24, D-25, D-26 y CP-12.
- El ancla rota ya existente en BACKLOG (MNE-08 §7).

**Futura auditoría integral de calidad del código** (requiere autorización expresa; no iniciada)

- Alcance propuesto: `apps/api` (dominios A y B, `themis.hermes.ued` y `ued_store`), migraciones, `apps/web`, guiones `scripts/` e `infra/postgres`.
- Revisión independiente de un agente o una persona que no sea el autor, en una sesión nueva abierta desde el repositorio.
- Criterios: arquitectura (ADR-0001, ADR-0008, ADR-0021, ADR-0028), privacidad de registros y errores, permisos de base de datos, cobertura según `TEST-PLAN.md`, pruebas débiles (V-13), deuda técnica y coherencia entre la documentación y el código.
- Entrada: los hallazgos abiertos de HER-08 y HER-09 y el inventario de riesgos.

## Evidencias de relevo

`H:\jorge\themis-relevo\2026-12-23-CPU-B\`, con `SHA256SUMS.txt`:

- copias de los informes;
- sondas sintéticas de la verificación;
- mediciones de HER-09;
- referencias Git.

No contiene credenciales ni datos reales, y los originales no se han eliminado.

## Continuar en CPU-A

1. En `D:\THEMIS`: `git fetch origin`, `git switch work/her-07-design` y `git pull --ff-only`. Confirma que `HEAD` es el commit de este relevo y que `git status` está limpio.
2. Comprueba la identidad local con `git config --show-origin --show-scope user.name` y `user.email`: debe ser de ámbito local y coincidir con `54473a3`.
3. Si quieres, comprueba la integridad de las evidencias de `H:\jorge\themis-relevo\2026-12-23-CPU-B\` con `SHA256SUMS.txt`.
4. Ejecuta los pendientes de HER-09 por orden: `test-dike.ps1 -Build` y la revisión independiente. Luego, tus decisiones sobre V-03b, V-04, V-06, HER-08 y HER-10.

## Notas de entorno de CPU-B

- Docker no puede montar `H:`. Se usó una copia en `%TEMP%\opencode\her08`, sincronizada con `robocopy /MIR`, con los guiones auxiliares en `%TEMP%\opencode\her08-tools`. Ambas carpetas son temporales y prescindibles; no son evidencias originales.
- No quedan contenedores ni redes de prueba `themis-ued-*` ni `themis-dike-*`.

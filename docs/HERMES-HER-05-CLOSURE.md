# THEMIS — Cierre técnico de HER-05 para R0/S0

**024-D.11 · 2026-12-19 · CASA.** El Ing. Jorge Andrés Urgilés aceptó el dictamen independiente 024-D.10 y autorizó el **cierre técnico de HER-05 exclusivamente para R0/S0**. Base normativa:
- [ERS v0.8](THEMIS-ERS-v0.8.md);
- [ADR-0021](adr/0021-almacenamiento-cientifico-independiente.md) y [ADR-0022](adr/0022-armonizacion-contadores-admision.md), con las sustituciones parciales PCB-01 a PCB-13;
- [ADR-0023](adr/0023-importacion-atomica-lotes-canal-c.md) y el [complemento S0 v0.4](MNEMOSYNE-S0-v0.4-BATCH-COUNTERS-ADDENDUM.md), ambos en revisión 4 y aceptados solo para R0/S0 en el [acta 024-D.7](HERMES-HER-05-DESIGN-ACCEPTANCE.md).

Los registros anteriores conservan sus huellas y su redacción histórica, con rótulos como «en curso», «sin cierre», «pendiente de CASA» o «Propuesto». Son el [paquete de revisión](HERMES-HER-05-REVIEW-PACKAGE.md), el [registro de implementación](HERMES-HER-05-IMPLEMENTATION.md), el [procedimiento de CASA](HERMES-HER-05-CASA-PROCEDURE.md) y el [registro de integración en CASA](HERMES-HER-05-CASA-INTEGRATION.md). **Esta acta registra las decisiones posteriores y prevalece sobre esos rótulos.**

## 1. Declaraciones

En la línea de ADR-0021 AC-22, esta acta declara:

1. **PA-16 queda sin acreditar.** Ninguna evidencia de HER-05 la acredita.
2. **El instrumento no está congelado para R1** (`FROZEN_FOR_R1 = False`).
3. **R1 no está autorizado**, tampoco la recopilación de datos reales. Las Puertas B y B-R siguen cerradas.

RF-42 sigue **parcial**. Todo lo cerrado usa solo datos SINTÉTICOS con prefijo `SYN`, en perfiles desechables locales. No hay datos reales, servicios externos ni dependencias nuevas. **No hay migraciones ni cambios en DEV o DEMO.**

## 2. Alcance cerrado

Importación atómica de lotes del canal C en el dominio B (ADR-0023), dentro de `themis.research`:
- **E1 (`c7b9bc4`):** parametrización de los recursos de evidencia (O-1) sobre `r0001`. Es el entorno compatible con `r0001` de ADR-0023 §11.
- **E2 (`r0002_batch_intake`):** incluye:
  - `admission.batches`;
  - los contadores CNT-19 y CNT-20, y la casilla residual de CNT-13, CNT-19 y CNT-20;
  - las cuatro acciones de lote en la bitácora;
  - el rol `research_importer` y las funciones `batch_status`, `batch_capacity` y `admit_batch`;
  - el servicio `intake` (L0 a N3, simulación) y el adaptador `storage/batches.py`;
  - el comando local `import_batch.py`;
  - `schema_revision` en el manifiesto de respaldo y la negativa a restaurar volcados `r0001` con el código de `r0002` (N23-08).
- **Arnés de verificación:** `check_batches.py`, `check_history.ps1` e `inventory_evidence.ps1`, y las correcciones D-01 a D-03 (024-D.9).

**No se cierra ni se integra en ningún proceso `api` ni `web`.** La importación solo se ejecuta como comando local en el perfil científico desechable. HER-06, MNE-09 y MNE-11 siguen sin autorización.

## 3. Actividades

| Actividad | Resultado |
|---|---|
| 024-D.6 y 024-D.6.1 | Implementación de E1 y E2. Atención de T-01 a T-11 ([registro](HERMES-HER-05-IMPLEMENTATION.md)) |
| 024-D.7 | Cotejo final del diseño. S0 v0.4 y ADR-0023 aceptados solo para R0/S0. Observaciones OC-01 a OC-06 ([acta](HERMES-HER-05-DESIGN-ACCEPTANCE.md)) |
| 024-D.9 | Verificación en PostgreSQL 17.12 en CASA, pasos 0 a 9 en `OK`. Defectos del arnés D-01 a D-03 corregidos ([registro](HERMES-HER-05-CASA-INTEGRATION.md)) |
| 024-D.10 (verificación independiente final, H5-16) | **FAVORABLE, sin bloqueantes.** D-01 a D-03 resueltos. OC-04 y OC-06 conformes en el comportamiento. Mejoras M-1 a M-5. El informe se comunicó al responsable y no está versionado; su evidencia se resume en §4 |
| 024-D.11 | Esta acta. Prueba negativa de N23-09 (§4.3) |

## 4. Evidencia

### 4.1 Verificación independiente final (024-D.10, sobre `a8c7c70`)

Reproducción en proyectos desechables propios (`themis-research-v10*`), a partir de exportaciones limpias con `git archive`. Se usaron PostgreSQL **17.12**, la imagen `postgres:17-alpine@sha256:69bacad2…cd67` y `themis-api:test` = `themis-api:her04-r0` = `sha256:a17385b4…adf87`.

| Comprobación | Resultado |
|---|---|
| Manifiestos históricos sobre `d085c40` | Revisión **3/3** e implementación **49/49**. Ninguno cambia en `HEAD` |
| Huellas posteriores a D-01–D-03 | Las cuatro coinciden en el blob de `a8c7c70`, en el árbol de trabajo y en la exportación (§7) |
| D-01 y D-02 en Windows PowerShell 5.1 | Defectos reproducidos con la versión antigua (resumen vacío, error de `sh`, plantilla inválida). La versión corregida funciona. PRH-7 da `ok` con el respaldo íntegro y `bad` con cuatro alteraciones hechas sobre copias internas del contenedor |
| D-03 | El patrón `SYN-CONS-Z%` es el que exige N23-06 (ADR-0023). La corrección no relaja la prueba |
| E1 (`c7b9bc4` más solo D-02, `r0001`) | `check_postgres` 5/5, `extended` 55/55; `check_archive` con `PREFLIGHT: OK`, **36/36** y `failures=0` |
| E2 (`a8c7c70`, `r0002`) | `check_postgres` 5/5, `extended` 55/55, **`check_batches` 24/24**, `check_gate` T01–T15, `check_domain_separation` 20/20, `scan_logs` 239 líneas sin hallazgos, **`check_archive` 36/36** con paridad de `batches` |
| PRH (run `9a41593abb`) | PRH-0 a PRH-7 **OK**, `failures=0` |
| H5-12 y H5-13 (Python 3.12.0) | `-k research`: **89** aprobadas y 137 subcasos. Transformación T: 433 registros, 404 admitidas, 29 duplicadas; huella de oro `9bffd291…b8b9` |
| OC-04 | §5 |
| OC-06 (sonda externa) | La variante E-04 con columna `ruc` da `invalid`, CNT-20 +1 en la versión del lote, 0 llamadas al analizador y nada guardado. La variante E-01 con `ruc` da `invalid`, CNT-20 en la casilla residual y 0 llamadas |
| N23-06 (volcado completo como `research_backup`) | No aparecen `SYN-CONS-Z`, `SYN-INSTR-S0-v9.9`, `ruc`, ni ninguna de las 9 huellas de claves o archivos rechazados. El control positivo sí aparece |
| H5-17 | `existing evidence unchanged: OK`, con el mismo inventario antes y después. Todas las líneas del inventario final de 024-D.9 siguen idénticas |
| DEV y DEMO | Las huellas de contenido de `themis-dev_*` y `themis-demo_*` y el estado de sus contenedores coinciden con los de 024-D.9, antes y después. No se iniciaron |
| Calidad | `ruff check` y `ruff format --check` de `check_batches.py` sin errores, ejecutados desde `apps/api` con su configuración |

### 4.2 Evidencia de 024-D.9 (CASA) y de TRABAJO

- **024-D.9:** pasos 0 a 9 con los mismos resultados de §4.1, en los proyectos `themis-research-h05e1b-*`, `-h05e2b-*` y `-prh-*` ([registro](HERMES-HER-05-CASA-INTEGRATION.md)).
- **TRABAJO, Python 3.13.17** ([registro de implementación](HERMES-HER-05-IMPLEMENTATION.md) §4):
  - **89** aprobadas en `-k research` y MNE-08 **167/167**;
  - Ruff, formato y mypy estricto sin errores en `src tests` y en los scripts tocados;
  - H5-13 (T-09) acreditado en 3.13.17.
- **No repetido en CASA:** mypy estricto.

### 4.3 Prueba negativa de N23-09 (024-D.11)

Se ejecutaron `check_archive.ps1` y `check_history.ps1` con nombres de recursos ya existentes (`themis-research-v10e1-*` y `themis-research-v10prh-*`):
- ambos abortan en la comprobación previa, con `refusing to touch existing resources` y salida 1, antes de actuar;
- el inventario completo de `themis-research-*` (60 volúmenes y 71 contenedores) queda idéntico antes y después.

## 5. OC-04: precisión documental sobre `transaction_timeout`

**El límite transaccional de 120 segundos está probado y funciona** en las conexiones del importador. Lo verificó 024-D.10 dentro de la transacción real del adaptador `PostgresBatchStorage`, como `research_importer`:

- `transaction_timeout = 2min`, con origen `user`, es decir, la configuración del rol en `init-research.sh` y `add_importer_role.sql`;
- los otros tres límites tienen origen `session` (`SET LOCAL`);
- `pg_db_role_setting` no tiene ninguna configuración que lo anule;
- **prueba activa:** sentencias de 25 s encadenadas en una misma transacción, cada una por debajo de `statement_timeout` y sin inactividad. Terminaron las cuatro primeras, y la transacción se cortó a los **120,0 s**, durante la quinta;
- **control:** una sentencia de 31 s se corta a los 30,0 s por `statement_timeout`.

**Precisión, aceptada para R0/S0.** La tabla de ADR-0023 §5.5 indica «configuración del rol y `SET LOCAL`» para los cuatro límites. En la implementación cerrada, `transaction_timeout` se aplica **solo por la configuración del rol**, y los otros tres por ambas vías. El texto de ADR-0023 no se modifica: esta precisión rige como interpretación aceptada. Como el ADR los trata como controles de recursos, no de seguridad, no se exige `SET LOCAL transaction_timeout`. Si en un cambio posterior se añade, la configuración del rol debe mantenerse.

## 6. Estado de los criterios

Ninguna marca acredita PA-16, CP-12 ni B-07. Los mecanismos trazados a RF-33, RF-34 (parcial) y PA-18 (mecanismo) quedan verificados **solo para R0/S0 y con datos sintéticos**. Esto no acredita PA-18 ni RF-33 a efectos de R1.

| Estado | Criterios |
|---|---|
| **Satisfechos para R0/S0** | H5-01 a H5-19, de acuerdo con el reparto TRABAJO/CASA del [paquete §4](HERMES-HER-05-REVIEW-PACKAGE.md#4-criterios-de-aceptación-de-her-05). H5-16 lo satisfacen 024-D.10 y esta acta. AC23-01 a AC23-19. N23-01 a N23-09 (N23-06 reforzado con el barrido de §4.1; N23-09, con §4.3) |
| **Satisfecho con precisión aceptada** | ADR-0023 §5.5 en lo relativo a `transaction_timeout` (§5) |
| **Condicionados de HER-04 resueltos** | AC-07 (lote) con AC23-04; AC22-09, sustituido por AC23-03 (PCB-07); prueba 26 con AC23-05 (26′); casilla de versión de CNT-13 con AC23-02 |
| **Observación O-1 de HER-04** | **Resuelta**: recursos de evidencia parametrizados (E1) y usados con nombres propios en 024-D.9 y 024-D.10. Ya no condiciona HER-06 ni MNE-11 |
| **O-B, O-D y errores de mypy de HER-04** | Atendidos en HER-05 según el registro de implementación (TRABAJO). Esta acta no los verifica de nuevo |
| **Sin cambio** | AC-17, AC-18 (aplicación), prueba 9 y separación OpenAPI siguen trasladados a HER-06. AC-25 y AC22-07 siguen en MNE-09; el retiro extremo a extremo (AC-26) y la prueba 30, en MNE-11. O-A y O-C se mantienen |

## 7. Decisiones del responsable (024-D.11)

| Decisión | Alcance |
|---|---|
| Aceptación del dictamen 024-D.10 y cierre técnico de HER-05 | Exclusivamente R0/S0 |
| Precisión OC-04 (§5) | Exclusivamente R0/S0. ADR-0023 no se modifica |
| M-1 a M-5 como mejoras no bloqueantes (§8) | Sin plazo vinculante. Se atienden en el próximo cambio que toque el archivo afectado |
| OC-06 | Comportamiento conforme. La ampliación del arnés queda como M-1 |
| Integración de `work/her-05-r0` en `main` | Por avance rápido, en esta sesión, tras el commit de esta acta |

## 8. Mejoras no bloqueantes registradas

| ID | Mejora | Archivo |
|---|---|---|
| M-1 | Añadir al arnés la variante E-04 de SYN-C4-55 con columna identificativa y espía del analizador (OC-06) | `scripts/research/check_batches.py` |
| M-2 | Extender N23-06 con un barrido del volcado completo (huellas de lotes y K02 rechazados, `SYN-CONS-Z`, versiones no reconocidas). Ahora solo consulta `audit.events.object_code` | `scripts/research/check_batches.py` |
| M-3 | Proteger frente a la expansión de nombres de archivo la expresión `[[:space:]]*` sin comillas de PRH-7 (`set -f`). Hoy es inocua | `scripts/research/check_history.ps1` |
| M-4 | Registrar permisos y directorios vacíos en el resumen de contenido del inventario | `scripts/research/inventory_evidence.ps1` |
| M-5 | El prefijo por omisión de PRH (`themis-research-prh`) no depende de la ejecución, de modo que una segunda ejecución con el valor por omisión la rechaza la comprobación previa. Documentar el uso de `-Prefix` o derivarlo de la ejecución | `scripts/research/check_history.ps1` |

## 9. Limitaciones y riesgos residuales

1. **Solo verificación local**, en un único equipo con Docker Desktop, sin CI alojada. Python 3.13 solo se verificó en TRABAJO.
2. **Límites de tiempo.** Son controles de recursos: la propia sesión del importador puede cambiarlos (ADR-0023 §5.5).
3. **LIM-01.** Es provisional hasta PP-03 y está acotado por el límite de 120 s.
4. **Superusuario de arranque.** Las pruebas lo usan solo como accesorio de plazo, bloqueo, precondición y fallo.
5. **Recursos conservados.** Los proyectos de 024-D.9 (`themis-research-h05*` y `themis-research-prh-*`) y de 024-D.10 (`themis-research-v10*`) siguen detenidos, sin `down -v` y sin datos reales.
6. **Siguen pendientes antes de R1:** PP-03 (LIM-01), CNT-18 y NC-03′, CP-17 y PP-10 por canal, D-24 (DH4-08), DH4-02, DH4-03, la correlación transaccional y el preregistro. También O-A y O-C de HER-04.

## 10. Integridad

- **Manifiestos históricos, conservados sin cambios:**
  - [revisión](HERMES-HER-05-REVIEW-SHA256.txt): `ce1328e5aa4e5f71e79b87a8ed148b5d8b37196d41064d5f22bbc0c4c9ff84c1` (3/3 sobre `d085c40`);
  - [implementación](HERMES-HER-05-IMPLEMENTATION-SHA256.txt): `3658470b06ac564c7c9258530b785ba5ae9bd6ed38bb4d51f41873f537ca13a6` (49/49 sobre `d085c40`).
- **Arnés corregido en `a8c7c70`** (huellas verificadas por 024-D.10):

| Archivo | SHA-256 |
|---|---|
| `scripts/research/check_archive.ps1` | `1475cb66a9665546fdec1d5e9d27409d764aa05f5dccdc3420ad7538582d6e1e` |
| `scripts/research/check_batches.py` | `504b480bf2f3fda2ea2af70ddc7d993680b6f845a17c2a066c03fa43d7b5cdef` |
| `scripts/research/check_history.ps1` | `d00891d2fcd092e1fb6ec992a9e8e2567911e97671677dacd2f767969affdbd2` |
| `scripts/research/inventory_evidence.ps1` | `55c2b2e283e1978c4a1bdafe7eea7fbc8d79d72b60fa822117fed6c8aafd7e14` |

- **Documentos de estado que modifica el cierre**, con su huella en `a8c7c70`:

| Archivo | Huella anterior al cierre |
|---|---|
| `AGENTS.md` | `2bc2fa89…bcb0` |
| `docs/BACKLOG.md` | `18ed3b80…2fdf` |
| `docs/ROADMAP.md` | `4a299413…ae66` |
| `docs/TRACEABILITY-MATRIX.md` | `9d4baa88…0851` |
| `docs/TEST-PLAN.md` | `26dcc582…6e6f` |
| `docs/SECURITY.md` | `277d9eee…6376` |
| `docs/DATA-MODEL.md` | `23719f4d…35b6` |

- **Manifiesto de cierre:** las huellas posteriores al cierre, las de esta acta, las del arnés corregido, la del registro de integración y las de los dos manifiestos históricos están en el [manifiesto de cierre](HERMES-HER-05-CLOSURE-SHA256.txt).

Este cierre no introduce cambios funcionales: no modifica código, migraciones, anclajes, fixtures, ADR, ERS ni documentos cerrados.

## 11. Estado posterior

- **HER-05 cerrado técnicamente para R0/S0** e integrado en `main`.
- **HER-06, MNE-09 y MNE-11 siguen sin autorización.**
  - HER-06 debe acreditar AC-17, AC-18 (aplicación), la prueba 9 y la separación OpenAPI.
  - MNE-09 requiere antes la revisión O-A.
  - La condición O-1 ya está resuelta.
- **Sin migraciones en DEV ni DEMO.** `r0002` solo existe en perfiles científicos desechables.
- PA-16 sigue sin acreditar, RF-42 parcial y el instrumento sin congelar para R1. **R1 no está autorizado, tampoco la recopilación de datos reales.** Puertas B y B-R cerradas.

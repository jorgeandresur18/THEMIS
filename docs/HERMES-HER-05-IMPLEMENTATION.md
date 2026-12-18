# THEMIS — Registro de implementación de HER-05 (R0/S0)

- **Estado:** **implementación en curso, sin cierre.** Autorizada en PROMPT 024-D.6 por el Ing. Jorge Andrés Urgilés, que enumeró los artefactos del [inventario del paquete](HERMES-HER-05-REVIEW-PACKAGE.md#3-inventario-exhaustivo-de-artefactos-b-05) y las etapas E1 y E2.
- **Rama:** `work/her-05-r0`, que parte de `main` en `54473a3`. **No se integra en `main`** mientras falten las verificaciones de PostgreSQL (024-D.6 §4).
- **Base normativa:** [complemento S0 v0.4](MNEMOSYNE-S0-v0.4-BATCH-COUNTERS-ADDENDUM.md) y [ADR-0023](adr/0023-importacion-atomica-lotes-canal-c.md), ambos en revisión 3 y **Propuestos**. Su aceptación queda autorizada (024-D.6) en cuanto una sesión independiente coteje R-01 y R-02. Esta sesión los redactó y no puede hacer ese cotejo.
- **Ámbito:** exclusivamente R0/S0 y datos SINTÉTICOS `SYN`. PA-16 sin acreditar, RF-42 parcial, instrumento no congelado para R1, R1 no autorizado. Puertas B y B-R cerradas. DEV y DEMO sin tocar. **Ninguna migración ejecutada.**

## 1. Etapas y commits

| Etapa | Commit | Contenido | Estado |
|---|---|---|---|
| E1 | `c7b9bc4` | Parametrización O-1 sobre `r0001`, sin cambio de esquema: es el **entorno compatible con `r0001`** (ADR-0023 §11) | Código y pruebas unitarias en TRABAJO. A-2 con nombres propios pendiente en CASA |
| E2 | Commit siguiente de la rama | `r0002`, importación atómica, rol importador, bitácora, arneses de integración, PRH y documentación | Código y pruebas sin base de datos en TRABAJO. PostgreSQL pendiente en CASA |

## 2. Qué se implementó

| Elemento | Archivos |
|---|---|
| Revisión de esquema compartida por compuerta, respaldo y restauración | `research/domain/schema.py` (E1: `r0001`; E2: `r0002_batch_intake`) |
| O-1 (B-03) | `lifecycle/pg_archive.py` (`EvidenceVolumes`, etiqueta `themis.evidence.run`), `scripts/research/archive.py`, `compose.archive.yaml`, `check_archive.ps1` (parámetros, comprobación previa, sin `-ResetEvidence`), `check_gate.ps1`, `check_domain_separation.ps1`, `inventory_evidence.ps1` |
| O-D | `tests/test_research_restore_inputs.py` (temporales del sistema) |
| O-B | `domain/rules.py` (mapeo coherente con `item.variable`) y `tests/test_research_version_rules.py` |
| Migración `r0002` | `research_migrations/versions/r0002_batch_intake.py` y `r0002_batch_intake/01_batches.sql` |
| Rol importador | `infra/postgres/init-research.sh`, `scripts/research/add_importer_role.sql`, `compose.yaml`, `compose.restore.yaml` |
| Importación | `research/intake/` (`manifest.py`, `parser.py`, `validation.py`, `report.py`, `service.py`), `research/storage/batches.py`, `scripts/research/import_batch.py` |
| Respaldo ligado a la revisión (N23-08) | `lifecycle/restore.py` y `lifecycle/pg_archive.py` (`schema_revision` en el manifiesto) |
| Regresión de arneses de HER-04 | `check_postgres_extended.py` (matriz rol × función, privilegios, columnas y los cuatro errores de mypy), `check_gate.ps1` (T10), `check_archive.ps1` (paridad e importador), `check_domain_separation.ps1`, `scan_logs.py` |
| Integración CASA | `compose.integration.yaml` (perfiles `intake` e `integration-batches`), `scripts/research/check_batches.py` |
| B-06 | `scripts/research/build_reference_batch.py` (transformación T, huella de oro) |
| B-04 | `scripts/research/check_history.ps1` (PRH-0 a PRH-7) |
| Pruebas unitarias nuevas | `tests/test_research_intake.py`, `tests/test_research_batches.py` y reglas de arquitectura en `tests/test_research_architecture.py` |

## 3. Desviaciones respecto del paquete (defectos menores resueltos en la implementación)

| ID | Desviación | Motivo |
|---|---|---|
| IMP-01 | `batch_status()` y `batch_capacity()` devuelven el resultado previsto concreto en lugar de `reject` | La simulación debe poder informar el resultado (DC4-11). Sin efectos. ADR-0023 §5.1 actualizado |
| IMP-02 | El manifiesto del respaldo incluye `schema_revision`, que se exige antes de restaurar. Modifica `lifecycle/restore.py`, que el inventario daba como «sin cambios previstos» | Sin este cambio, un volcado `r0001` se habría restaurado antes de detectar la revisión, y el destino no quedaría vacío (N23-08). Con él, E2 rechaza los manifiestos de E1, y viceversa, sin tocar el destino |
| IMP-03 | `intake/service.py` define protocolos y no importa `storage`. Es `storage/batches.py` el que importa los tipos de `intake` | Dependencias más estrictas (AC23-12): `intake` solo usa la biblioteca estándar y `research.domain`. Lo verifica la prueba de arquitectura |
| IMP-04 | En L9 la base exige que las claves de `answers` sean **exactamente** las de la versión | Más estricto que `admit()`, que exige un subconjunto. Coherente con la importación atómica |
| IMP-05 | La versión de consentimiento admitida (parte de E-06) la decide la base; `intake` solo comprueba la afirmación y la sintaxis | `research_importer` no lee `instrument.version_consents`. La atribución es la misma (CNT-20) |
| IMP-06 | No hace falta reconstruir `themis-api:test` | HER-05 no cambia dependencias: el ejecutor solo aporta Python y dependencias, y el código se monta. Se conserva la etiqueta adicional `themis-api:her04-r0` como protección |

## 4. Verificación en TRABAJO (Python 3.13.17, sin Docker)

| Comprobación | Resultado |
|---|---|
| `apps/api`: `pytest -q` | **100 aprobadas, 40 omitidas** (requieren la base del dominio A, igual que en HER-04), 137 subcasos |
| `pytest -q -k research` | **85 aprobadas** (HER-04 tenía 51) |
| MNE-08 (`research/mnemosyne`) | **167/167** |
| Puerto frente al oráculo (`check-research-port.py`) | 433 filas, 8 mutaciones, 2 huellas y 1 alteración detectada |
| Transformación T (`build_reference_batch.py`) | Oráculo: 404 aceptadas, 29 duplicadas, 0 rechazadas; HER-05: lote válido, decisión prevista 433/404/29; 3 mutaciones con la misma posición y regla. **Huella de oro** `9bffd2912a92d9e1590d29cd27700ce27a746b1d595beadd60ea102fc2d9b8b9` (74 175 bytes) |
| Ruff y `ruff format --check` | Sin errores en `apps/api` y `scripts/research` |
| mypy estricto | Sin errores en `src tests` (91 archivos) y en los seis scripts Python de `scripts/research` tocados o nuevos, incluidos los cuatro errores preexistentes corregidos |
| Sintaxis de los scripts PowerShell | Sin errores de análisis en `check_archive`, `check_gate`, `check_domain_separation`, `inventory_evidence` y `check_history` |

**Criterios verificables sin base de datos, cubiertos por pruebas:** AC23-11 (espías de N1 y N3), AC23-15 en la parte de `intake`, AC23-12, H5-03, H5-13 y H5-14, más las partes de TRABAJO de H5-01, H5-05 y H5-10.

## 5. Pendiente en CASA (PostgreSQL 17.12)

Variables nuevas, desechables y distintas: `RESEARCH_DB_IMPORTER_PASSWORD` y `RESEARCH_RESTORE_IMPORTER_PASSWORD`. Ningún paso usa nombres de HER-04.

| Paso | Orden |
|---|---|
| 0 | `docker tag themis-api:test themis-api:her04-r0` y registro de `docker image inspect` (identificadores de imagen) |
| 1 | `scripts/research/inventory_evidence.ps1 -Output <fuera del repositorio>\before.txt -ExcludePrefix themis-research-h05` |
| 2 (E1) | Con el código de `c7b9bc4`, proyecto `themis-research-h05e1-src`: migración, aprovisionamiento, `integration-extended`, y después `check_archive.ps1 -Source themis-research-h05e1-src -Environment SYN-CASA-H05E1 -LifecycleVolume themis-research-h05e1-journal -BackupVolume themis-research-h05e1-backup -TargetPrefix themis-research-h05e1-restore` (36/36) |
| 3 (E2) | Proyecto nuevo `themis-research-h05e2-src`: perfiles `migration`, `provision`, `integration`, `integration-extended` e `integration-batches` (`check_batches.py`) |
| 4 (E2) | `check_gate.ps1 -Project themis-research-h05e2-src`, `check_domain_separation.ps1 -ResearchProject themis-research-h05e2-src`, `check_archive.ps1` con nombres `h05e2`, y `scan_logs.py` sobre los registros |
| 5 | `scripts/research/check_history.ps1 -E1Commit c7b9bc4` (PRH-0 a PRH-7) |
| 6 | Inventario final con `-Compare before.txt` (H5-17) |
| 7 | Regresión en Python 3.12.0 local de CASA: `pytest -k research` y `build_reference_batch.py` (la huella de oro debe coincidir) |
| 8 | Verificación independiente final y propuesta de acta (H5-16) |

**Riesgo conocido que se debe verificar en CASA:** la guarda de una decisión por transacción usa una tabla temporal creada dentro de `admit_batch` (ADR-0023 §5.4). Si PostgreSQL 17.12 no la admitiera, `check_batches.py` (SYN-C4-44) lo detectará y habrá que sustituir el mecanismo antes del cierre.

## 6. Condiciones abiertas

| ID | Condición |
|---|---|
| T-01 a T-11 | Observaciones trasladables del dictamen 024-D.5. **El dictamen no estuvo disponible en esta sesión**, así que no se han podido atender una por una |
| T-03 | **Debe resolverse antes de ejecutar `r0002`** (024-D.6). Su contenido no se conoce en esta sesión. `r0002` no se ha ejecutado |
| COT-R | Cotejo independiente de R-01 y R-02, y la consiguiente aceptación del complemento y de ADR-0023 |
| PG | Pasos 0 a 8 de §5 |
| — | PP-03 (LIM-01), CNT-18 y NC-03′, CP-17 y PP-10 por canal, D-24 y correlación transaccional antes de R1 |

## 7. Integridad

El [manifiesto de implementación](HERMES-HER-05-IMPLEMENTATION-SHA256.txt) contiene las huellas SHA-256, en LF, de todos los archivos creados o modificados en la rama, en el estado del commit E2. El manifiesto del paquete de revisión es [HERMES-HER-05-REVIEW-SHA256.txt](HERMES-HER-05-REVIEW-SHA256.txt).

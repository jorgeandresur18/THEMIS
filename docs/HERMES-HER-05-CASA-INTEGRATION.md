# THEMIS — Verificación de HER-05 en CASA (PostgreSQL 17.12)

- **Sesión:** 024-D.9 · 2026-12-19 · CASA · rol Build · R0/S0 exclusivamente, datos SINTÉTICOS `SYN`.
- **Base:** `work/her-05-r0` en `ea48353` (igual que `origin`); `main` en `54473a3`; `work/her-06-form-prototype` en `6db8e38`, sin cambios.
- **Procedimiento:** [HERMES-HER-05-CASA-PROCEDURE.md](HERMES-HER-05-CASA-PROCEDURE.md), con las correcciones del [acta 024-D.7](HERMES-HER-05-DESIGN-ACCEPTANCE.md) §4 (OC-01 y OC-02).
- **Resultado:** pasos 0 a 9 completados. Se encontraron y corrigieron **tres defectos del arnés de verificación** (D-01 a D-03, §3); ningún defecto en el código de `themis.research` ni en la migración `r0002`. Con las correcciones, todas las comprobaciones dan `OK` y `failures=0`.
- **Este registro no cierra HER-05.** Falta la verificación independiente final (H5-16) y el acta de cierre que autorice el responsable.

## 1. Preparación (pasos 0 a 2)

| Comprobación | Resultado |
|---|---|
| Identidad de autoría | `git config --local`: Jorge Andrés Urgilés, la misma de `54473a3` (AGENTS.md §8.6) |
| Árbol | Sin cambios versionados. Hay tres borradores sin seguimiento ajenos a HER-05 (`docs/AFFILIATION-EVIDENCE-SPEC-DRAFT.md`, `docs/DEPLOYMENT-ARCHITECTURE-CANDIDATE.md`, `docs/THEMIS-ERS-v0.7-AFFILIATION-ADDENDUM-DRAFT.md`); no están en la rama y no se tocaron |
| Manifiestos sobre `d085c40` (OC-02) | Revisión **3/3** (`ce1328e5…84c1`); implementación **49/49** (`3658470b…13a6`). `HEAD` difiere de `d085c40` solo en los archivos del acta §6 |
| Docker | Engine 29.10.1 (Docker Desktop iniciado en esta sesión) |
| `themis-api:test` = `themis-api:her04-r0` | `sha256:a17385b4f784d2f431347cd9b12f02fffb32ffa47f767e0d412f3326fe5adf87` (sin reconstruir, IMP-06) |
| `postgres:17-alpine` fijada | `sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67` |
| `apps/api/uv.lock` | `8466e2e44874a33ebb8d593db5260ae105c399dbb2c336ff5e8bc598931baf34` |
| Python de CASA | `apps/api/.venv`, Python 3.12.0 |
| T-03 con `-SimpleMatch` (OC-01) | Orden 1 sin resultados; `pg_archive.py:400` y `check_archive.ps1:197`. Conforme |

## 2. Ejecución (pasos 3 a 9)

| Paso | Proyecto o artefacto | Resultado |
|---|---|---|
| 3. Inventario inicial | `%USERPROFILE%\themis-her05-evidence\before.txt` (25 volúmenes, 35 contenedores; SHA-256 `09ac1d10…1d8`) | Válido tras corregir D-01 |
| 5. E1 (`c7b9bc4`, `r0001`) | `themis-research-h05e1b-*`, `SYN-CASA-H05E1B` | Migración, aprovisionamiento, `check_postgres.py` y `check_postgres_extended.py` OK. `check_archive.ps1`: `PREFLIGHT: OK`, **36 OK**, `failures=0` (con D-02 corregido en la copia exportada) |
| 6. E2 (`r0002`) | `themis-research-h05e2b-*`, `SYN-CASA-H05E2B` | Ver §2.1 |
| 7. PRH | `themis-research-prh-*`, run `7ed6898c89` | PRH-0 a PRH-7 **OK**, `failures=0`. PRH-7 acredita solo la integridad del respaldo de HER-04 (T-11) |
| 8. Inventario final (H5-17) | `after.txt` (SHA-256 idéntico a `before.txt`) | `H5-17: existing evidence unchanged: OK` |
| 9. Regresión 3.12 (H5-12, H5-13) | `pytest -q -k research` | **89 aprobadas**, 137 subcasos. Transformación T: 433 registros, 404 admitidas, 29 duplicadas; huella de oro `9bffd291…b8b9`, igual a la esperada |

### 2.1 Etapa E2

| Comprobación | Resultado |
|---|---|
| Migración `r0001 → r0002` | Sin error; `ops.alembic_version` = `r0002_batch_intake` |
| OC-04, como `research_importer` | `transaction_timeout=2min`, `statement_timeout=30s`, `lock_timeout=5s`, `idle_in_transaction_session_timeout=30s`. El valor procede de la configuración del rol; `storage/batches.py` no lo fija con `SET LOCAL`. Queda para el acta de cierre decidir si basta |
| `check_postgres.py` | 5 pruebas OK |
| `check_postgres_extended.py` | 55 pruebas OK |
| `check_batches.py` | **24 pruebas OK** (tras D-03), entre ellas SYN-C4-44 (la tabla temporal `ON COMMIT DROP` funciona en PostgreSQL 17.12), C4-31 (LIM-01), C4-52 (`lock_timeout`), C4-REF (433/404/29 y huella de oro) y N23 |
| `check_gate.ps1` | T01 a T15 OK (T10 con `r9999_unexpected`), puerta final 0, `failures=0` |
| `check_domain_separation.ps1` | 20 OK, incluido el importador; proyecto desechable del dominio A eliminado al final |
| `scan_logs.py` | 212 líneas, sin patrones prohibidos |
| `check_archive.ps1` | `PREFLIGHT: OK`, **36 OK**, `failures=0`, con paridad de `batches` y de la bitácora |

**DEV y DEMO:** resumen de contenido de `themis-dev_*` y `themis-demo_*` y estado de sus contenedores idénticos antes y después (`domainA-before.txt` y `domainA-after.txt`). No se iniciaron ni migraron.

## 3. Defectos encontrados y corregidos

Los tres afectan solo a scripts de verificación, nunca a evidencias: D-01 y D-02 fallaron sin escribir, y D-03 era una aserción.

| ID | Archivo | Defecto | Corrección |
|---|---|---|---|
| D-01 | `scripts/research/inventory_evidence.ps1` y PRH-7 de `check_history.ps1` | Windows PowerShell 5.1 elimina las comillas dobles internas al pasar argumentos a `docker` (`cut -d" "` → `cut -d`). Los resúmenes salían **vacíos**, de modo que H5-17 habría pasado sin comparar nada; PRH-7 habría dado `bad` | Script `sh` sin comillas dobles (`find -print0 \| sort -z \| xargs -0 sha256sum`, `cut -c1-64`); el inventario aborta si un resumen no tiene 64 hexadecimales; PRH-7 exige un resumen válido antes de comparar. Probado sobre `themis-research-backup` (positivo) y en copias temporales alteradas (negativos) |
| D-02 | `scripts/research/check_archive.ps1` (F13, añadido en `c7b9bc4`) | Mismo origen: `--format '{{index .Labels "…"}}'` llega sin comillas y la plantilla falla. F13 abortaba con `journal volume not owned by run` | Lectura de las etiquetas como JSON con `ConvertFrom-Json`. En E1 se aplicó el mismo cambio, y solo ese, a la copia exportada de `c7b9bc4` |
| D-03 | `scripts/research/check_batches.py` (N23-06) | `object_code LIKE 'SYN-CONS%'` captura también `SYN-CONSENT-S0-v0.1`, que registra y aprueba el aprovisionamiento de HER-04. ADR-0023 N23-06 pide buscar `SYN-CONS-Z` | Patrón `'SYN-CONS-Z%'`. Antes de relanzar, la consulta corregida dio 0 sobre la base del intento fallido |

Huellas tras la corrección (SHA-256):

| Archivo | SHA-256 |
|---|---|
| `scripts/research/check_archive.ps1` | `1475cb66a9665546fdec1d5e9d27409d764aa05f5dccdc3420ad7538582d6e1e` |
| `scripts/research/check_batches.py` | `504b480bf2f3fda2ea2af70ddc7d993680b6f845a17c2a066c03fa43d7b5cdef` |
| `scripts/research/check_history.ps1` | `d00891d2fcd092e1fb6ec992a9e8e2567911e97671677dacd2f767969affdbd2` |
| `scripts/research/inventory_evidence.ps1` | `55c2b2e283e1978c4a1bdafe7eea7fbc8d79d72b60fa822117fed6c8aafd7e14` |

El manifiesto de implementación (`d085c40`) se conserva como registro histórico. Estos cuatro archivos ya no coinciden con él, y la verificación independiente debe cotejarlos con esta tabla. `ruff check` y `ruff format --check` no dan errores en `check_batches.py`.

## 4. Desviaciones del procedimiento

- **Regla de parada.** La secuencia se detuvo en cada fallo. Para continuar, por instrucción del responsable (024-D.9: «resuelve los defectos encontrados»), se corrigió el script y se relanzó la etapa con **nombres nuevos**. Los recursos fallidos no se borraron ni se reutilizaron:
  - `before-D01-defective.txt`: inventario defectuoso, conservado junto al válido;
  - `themis-research-h05e1-*` (run `run-73a54323f542`, incluido `…-journal-hold`): E1 interrumpida en F13;
  - `themis-research-h05e2-src`: E2 interrumpida en `check_batches.py`.
- **Secretos.** Cada etapa se ejecutó en un único proceso de PowerShell con secretos generados en memoria. Nunca se escribieron en disco.
- **Paso 0.** `git status --short` no estaba vacío por los tres borradores sin seguimiento (§1).

## 5. Estado y pendientes

- **Recursos.** Todos los proyectos `themis-research-h05*` y `themis-research-prh-*` están detenidos y se conservan, sin `down -v`. No queda ningún contenedor científico en marcha.
- **Criterios.** Este registro aporta la evidencia CASA de H5-12, H5-13, H5-15 y H5-17, de la ejecución de AC23 y N23 en `check_batches.py` y de PRH (AC23-18, N23-08). **No los acredita**: eso corresponde a la verificación independiente y al acta de cierre.
- **Pendiente antes del cierre:**
  1. verificación independiente final (H5-16), con el cotejo de D-01 a D-03;
  2. decisión sobre OC-04 (`SET LOCAL transaction_timeout` o precisión en el acta);
  3. OC-06 (ampliar SYN-C4-55 a la variante E-04): recomendación no bloqueante, no atendida;
  4. revisión del prototipo HER-06 y su integración, solo después del cierre y con autorización.
- **Sigue igual:** PA-16 sin acreditar; RF-42 parcial; instrumento no congelado para R1; HER-06, MNE-09 y MNE-11 sin autorizar; nada integrado en `main`; Puertas B y B-R cerradas.

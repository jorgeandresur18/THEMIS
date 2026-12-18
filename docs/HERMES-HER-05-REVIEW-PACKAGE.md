# THEMIS — Paquete de revisión de HER-05: PROP-CNT-03, ADR-0023 y migración `r0002`

- **Estado:** **BORRADOR, revisión 4** (T-01 a T-11 de 024-D.5 atendidos en 024-D.6.1). Ajustado en 024-D.6 por R-01 y R-02 del dictamen 024-D.5, con las desviaciones menores de la implementación (IMP-01 a IMP-06 del [registro](HERMES-HER-05-IMPLEMENTATION.md)). Preparado en PROMPT 024-D.2 y remediado en 024-D.4 (TRABAJO, 18-12-2026) tras el dictamen independiente 024-D.3 (comunicado por el responsable; no versionado). **No autoriza HER-05**, no acepta documentos, no ejecuta migraciones ni usa datos reales. Puertas B y B-R cerradas.
- **Base:** `main` en `54473a3fc85bc873e400ace7e224c9984ec421bc`; manifiestos de HER-04 61/61 en `2a83dac` y 8/8 en `54473a3`.
- **Protegidos sin cambios:** HER-04 (código, `r0001`, anclajes, fixtures, actas), MNE-05 a MNE-08, complementos S0 v0.2 y v0.3, ADR-0021, ADR-0022 y todas las ERS.

## 1. Contenido y remediación

| Documento | Función |
|---|---|
| [Complemento S0 v0.4](MNEMOSYNE-S0-v0.4-BATCH-COUNTERS-ADDENDUM.md) (rev. 3) | Metodología: CNT-19, CNT-20, CNT-13 residual; niveles N0 a N3; canales; manifiesto; matriz L0–L10; DV-01 a DV-12 y transformación T; casos SYN-C4 |
| [ADR-0023](adr/0023-importacion-atomica-lotes-canal-c.md) (Propuesto, rev. 3) | Arquitectura: funciones, una decisión por transacción, límites, rol, bitácora, garantías reales de PostgreSQL, entorno `r0001`, O-1, AC23 y N23 |
| Este documento | Diseño de `r0002`, inventario de artefactos, criterios H5, plan E1/E2 con PRH y trazabilidad |
| [Manifiesto SHA-256](HERMES-HER-05-REVIEW-SHA256.txt) | Huellas de los tres documentos |

### 1.1 Bloqueantes de 024-D.3

| ID | Decisión del responsable | Resolución |
|---|---|---|
| B-01 | Comprobación previa de capacidad sin contabilización, con el mismo bloqueo | `batch_capacity()`; decisión e incrementos solo en `admit_batch()` (ADR-0023 §5.1 a §5.3; S0 v0.4 DC4-09) |
| B-02 | Armonizar el orden de inspección con LIM-01; distinguir bytes de interpretación | Niveles N0 a N3 (S0 v0.4 §3.2; ADR-0023 §5.3); columna «Nivel máximo» en la matriz; LIM-01 acotado por `transaction_timeout` |
| B-03 | O-1 en HER-05 sin destruir ni modificar evidencias | ADR-0023 §12; etapa E1 (§5.1); H5-17 |
| B-04 | Opción A: entorno `r0001` identificado y prueba de recuperación histórica | ADR-0023 §11; PRH (§5.3); AC23-18 |
| B-05 | Inventario exhaustivo de artefactos | §3 |
| B-06 | Divergencias con MNE-08 y transformación reproducible | S0 v0.4 §9 (DV-01 a DV-13, T) y SYN-C4-REF |

### 1.2 Observaciones de 024-D.3

El dictamen no está versionado y no estuvo disponible en la sesión de remediación. Por eso las observaciones se atienden por los temas que el responsable enumeró en 024-D.4. **La verificación focalizada debe cotejar O-01 a O-14 con esta tabla.**

| Tema (024-D.4) | Resolución |
|---|---|
| Auditabilidad sin respuestas, identificadores ni marcas innecesarias | Un evento por decisión contabilizada de lote, sin huellas, K02, consentimientos, valores ni recuentos (ADR-0023 §9.1; AC23-17; SYN-C4-53) |
| Riesgo de correlación por metadatos transaccionales | Declarado: `xmin`, orden físico y hora del evento; roles afectados; mitigaciones y revisión antes de R1 (ADR-0023 §9.2; S0 v0.4 §8) |
| Afirmaciones sobre garantías de PostgreSQL | Tabla de lo que la base verifica y lo que no; consecuencias para el modelo de confianza; precisión sobre `READ COMMITTED`, `FOR UPDATE` y `UNIQUE` (ADR-0023 §10) |
| Simulaciones sin contadores | La simulación no llama a la decisión (ADR-0023 §5.6; S0 v0.4 §6.2; AC23-15; SYN-C4-42, 43) |
| CP-17 y PP-10 no ratificados; canales en métricas de duplicados | PL-CH3; distinción exacta por canal sin contador nuevo (PL-CH2, IB-07; AC23-16; SYN-C4-54) |
| Deduplicación entre canales | PL-CH1 (SYN-C4-03, 45, 46) |
| Límites de filas, tamaño y duración | 1 000 filas, 2 MiB, manifiesto de 16 KiB y límites de tiempo (S0 v0.4 §5.5; ADR-0023 §5.5; SYN-C4-47 a 49, 52) |
| Una única decisión por transacción | ADR-0023 §5.4; IB-01; AC23-14; SYN-C4-44 |
| Casos sintéticos y restricciones del manifiesto | S0 v0.4 §5.1 y casos C4-40 a C4-54 y C4-REF |

## 2. Diseño de la migración `r0002`

**Implementado en 024-D.6** en `apps/api/research_migrations/versions/r0002_batch_intake/01_batches.sql`, **sin ejecutar**. El SQL de este apartado es un resumen; prevalece el archivo.

### 2.1 Identidad

| Campo | Valor |
|---|---|
| Revisión | `r0002_batch_intake` |
| `down_revision` | `r0001_scientific_storage` |
| Archivos | `r0002_batch_intake.py` y `r0002_batch_intake/01_batches.sql` |
| Degradación | `RuntimeError`; la reversión es la restauración de B0 con E1 (ADR-0023 §11) |
| Ejecutor | `research_migrator`, solo en perfiles desechables |

### 2.2 Comprobaciones previas (falla cerrada, en la misma transacción)

1. `ops.alembic_version` = `r0001_scientific_storage`.
2. Existe `research_importer` con `LOGIN`, `NOINHERIT`, sin `SUPERUSER`, `BYPASSRLS`, `CREATEROLE`, `CREATEDB` ni `REPLICATION`, sin ser miembro de otro rol y sin que otro rol sea miembro suyo.
   - **T-03 (resuelto):** `r0002` **no** comprueba `CONNECT` sobre `themis_research_restore`, porque esa base no existe en el clúster de prueba.
   - Que el importador no puede conectarse al destino de restauración se verifica donde esa base existe: en `pg_archive.py` (`PostgresRestoreTarget._require_closed`) y en `check_archive.ps1` (E09).
   - Antes de ejecutar `r0002` en CASA se confirma con el paso 2 del [procedimiento](HERMES-HER-05-CASA-PROCEDURE.md).
3. Las restricciones que se sustituyen se localizan por el **conjunto exacto de columnas** que cubren (sus nombres los generó `r0001`) y por un fragmento de su definición en `pg_constraint`. Debe haber exactamente una por cada una (`STRICT`):
   - el dominio de códigos y la casilla residual de `admission.counters`;
   - el dominio de `audit.events.action`.
4. Ningún contador tiene códigos fuera de la lista de `r0001`.
5. `pg_extension` contiene solo `plpgsql` (precisión AC-10).

### 2.3 Cambios

```sql
-- Ilustrativo.
-- (a) Contadores: dominio (PCB-05) y casilla residual (PCB-06).
ALTER TABLE admission.counters DROP CONSTRAINT <code_domain_by_definition>;
ALTER TABLE admission.counters ADD CONSTRAINT counters_code_domain CHECK (code IN (
    'CNT-01','CNT-01c','CNT-02','CNT-03','CNT-04','CNT-05','CNT-06','CNT-07','CNT-08',
    'CNT-09','CNT-10','CNT-11','CNT-12','CNT-13','CNT-16','CNT-17','CNT-19','CNT-20'));
ALTER TABLE admission.counters DROP CONSTRAINT <residual_slot_by_definition>;
ALTER TABLE admission.counters ADD CONSTRAINT counters_residual_slot CHECK (
    instrument_version IS NOT NULL OR code IN (
    'CNT-07','CNT-09','CNT-11','CNT-12','CNT-13','CNT-16','CNT-17','CNT-19','CNT-20'));

-- (b) Bitácora: cuatro acciones nuevas (ADR-0023 §9.1); el resto de la lista no cambia.
ALTER TABLE audit.events DROP CONSTRAINT <action_domain_by_definition>;
ALTER TABLE audit.events ADD CONSTRAINT events_action_domain CHECK (action IN (
    'register_algorithm','register_retired_code','register_version','approve_version',
    'retire_version','approve_campaign','configure_campaign','request_campaign_transition',
    'transition_campaign','correct_campaign',
    'admit_batch','reject_batch_closed','reject_batch_capacity','reject_batch_invalid'));

-- (c) Lotes admitidos (ADR-0023 §4).
CREATE TABLE admission.batches (
    campaign instrument.synthetic_code NOT NULL REFERENCES admission.campaigns,
    batch_code instrument.synthetic_code NOT NULL CHECK (batch_code ~ '^SYN-BATCH-[A-Za-z0-9._-]{1,64}$'),
    file_digest bytea NOT NULL CHECK (octet_length(file_digest) = 32),
    instrument_version instrument.synthetic_code NOT NULL,
    declared_rows integer NOT NULL CHECK (declared_rows BETWEEN 1 AND 1000),
    admitted_rows integer NOT NULL CHECK (admitted_rows >= 0),
    duplicate_rows integer NOT NULL CHECK (duplicate_rows >= 0),
    actor name NOT NULL DEFAULT session_user,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    PRIMARY KEY (campaign, batch_code),
    UNIQUE (campaign, file_digest),
    FOREIGN KEY (campaign, instrument_version) REFERENCES admission.campaign_versions,
    CHECK (admitted_rows + duplicate_rows = declared_rows)
);
CREATE TRIGGER batches_immutable BEFORE UPDATE OR DELETE ON admission.batches
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();

-- (d) Funciones internas (sin EXECUTE para roles de conexión).
CREATE FUNCTION admission.increment_by(p_campaign text, p_version text, p_code text, p_amount bigint) ...;  -- T-07: NULL o negativo, excepción; cero, sin escritura
CREATE FUNCTION admission.batch_precheck(p_campaign text, p_file_digest bytea, p_batch_code text, p_instrument text, OUT result text, OUT recognized text, OUT saved bigint, OUT status text) ...;  -- L1–L6, E-01 y E-04 sin efectos (R-01)
CREATE FUNCTION admission.batch_unique_rows(p_campaign text, p_digests bytea[]) ...;  -- filas únicas
CREATE FUNCTION admission.batch_reject(p_campaign text, p_version text, p_counter text, p_action text, p_result text) ...;  -- un contador, un evento

-- (e) Funciones de ADR-0023 §5 (SECURITY DEFINER, search_path = pg_catalog, READ COMMITTED).
CREATE FUNCTION admission.batch_status(p_campaign text, p_file_digest bytea, p_batch_code text, p_instrument text) RETURNS text ...;
CREATE FUNCTION admission.batch_capacity(p_campaign text, p_file_digest bytea, p_batch_code text, p_instrument text, p_k02 bytea[]) RETURNS text ...;
CREATE FUNCTION admission.admit_batch(
    p_campaign text, p_batch_code text, p_file_digest bytea, p_instrument text,
    p_declared_rows integer, p_rows jsonb, p_structure_ok boolean, p_content_ok boolean
) RETURNS jsonb ...;

REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA admission FROM PUBLIC;
GRANT USAGE ON SCHEMA admission, instrument TO research_importer;
GRANT SELECT ON instrument.approved_versions TO research_importer;
GRANT EXECUTE ON FUNCTION admission.batch_status(text, bytea, text, text),
    admission.batch_capacity(text, bytea, text, text, bytea[]),
    admission.admit_batch(text, text, bytea, text, integer, jsonb, boolean, boolean)
    TO research_importer;
```

**Reglas de implementación:**
- Las filas L2, L3 y L6 reutilizan los criterios de `admission.evaluate`. Si se extraen a una función interna común, `admit()` y `reject_invalid()` deben producir exactamente los mismos resultados: regresión de AC22-01, AC22-04 y las 51 pruebas de HER-04.
- `admit()`, `reject_invalid()`, `record_event()` y las funciones de operación no se modifican.
- La guarda de una decisión por transacción (ADR-0023 §5.4) se implementa dentro de `admit_batch` con nombres de esquema explícitos.
- `quality_flags` se calcula con la misma expresión que en `admission.evaluate`.

### 2.4 Efectos sobre compuerta, respaldo y restauración

| Componente | Efecto |
|---|---|
| `version_gate.py` | `SCHEMA_REVISION = "r0002_batch_intake"` |
| `pg_archive.py` | Revisión esperada `r0002_batch_intake` (consultas de las líneas 100 y 348); `CONNECT` negado también a `research_importer` en el destino; nombres de evidencia parametrizados (O-1) |
| Volcados `r0001` | Solo los restaura E1 (ADR-0023 §11); con E2, N23-08 |
| Inventario y anclajes | Sin cambios |
| Paridad de A-2 (`check_archive.ps1`) | Añade `admission.batches` y el recuento de eventos por acción |

## 3. Inventario exhaustivo de artefactos (B-05)

Las rutas son relativas a la raíz del repositorio. «HER-04» indica un artefacto del paquete cerrado, cuya modificación debe enumerar la autorización.

### 3.1 Código de aplicación

| Archivo | Etapa | Origen | Cambio |
|---|---|---|---|
| `apps/api/src/themis/research/lifecycle/pg_archive.py` | E1, E2 | HER-04 | E1: `LIFECYCLE_VOLUME` y `BACKUP_VOLUME` parametrizados (líneas 86 y 87). E2: revisión (100, 348) y `CONNECT` del importador (313 a 316) |
| `apps/api/src/themis/research/storage/version_gate.py` | E2 | HER-04 | `SCHEMA_REVISION` (línea 13) |
| `apps/api/src/themis/research/domain/rules.py` | E2 | HER-04 | O-B: rechazar claves del mapeo distintas de `item.variable` |
| `apps/api/src/themis/research/domain/schema.py` | E1, E2 | Nuevo | Revisión de esquema compartida por compuerta, respaldo y restauración |
| `apps/api/src/themis/research/lifecycle/restore.py` | E2 | HER-04 | **Añadido en la implementación (IMP-02):** `schema_revision` en `BackupManifest`, comprobado antes de restaurar (N23-08) |
| `apps/api/research_migrations/versions/r0002_batch_intake.py` y `r0002_batch_intake/01_batches.sql` | E2 | Nuevo | §2 |
| `apps/api/src/themis/research/intake/__init__.py`, `manifest.py`, `parser.py`, `validation.py`, `report.py`, `service.py` | E2 | Nuevo | ADR-0023 §8 |
| `apps/api/src/themis/research/storage/batches.py` | E2 | Nuevo | Adaptador |
| `apps/api/research_migrations/env.py`, `apps/api/research-alembic.ini`, `storage/startup.py`, `storage/postgres.py`, `storage/provision.py`, `storage/submissions.py`, `storage/versions.py`, `lifecycle/journal.py`, `lifecycle/inventory_manifest.py`, `lifecycle/anchors.py`, `domain/instrument.py`, `domain/catalog.py`, `domain/inventory.py` | — | HER-04 | **Sin cambios previstos.** `intake/service.py` reutiliza `verify_database_identity(connection, "research_importer")`. Cualquier cambio no previsto exige ampliar la autorización |

### 3.2 Pruebas unitarias

| Archivo | Etapa | Origen | Cambio |
|---|---|---|---|
| `apps/api/tests/test_research_pg_archive.py` | E1, E2 | HER-04 | Parámetros de evidencia; revisión (líneas 53 y 75) |
| `apps/api/tests/test_research_architecture.py` | E2 | HER-04 | Reglas de `intake` |
| `apps/api/tests/test_research_restore_inputs.py` | E1 | HER-04 | O-D: temporales en el directorio del sistema |
| `apps/api/tests/test_research_version_rules.py` | E2 | HER-04 (ampliación) | O-B: casos de claves del mapeo distintas de `item.variable` |
| `apps/api/tests/test_research_intake_manifest.py`, `test_research_intake_parser.py`, `test_research_intake_validation.py`, `test_research_intake_service.py`, `test_research_batches.py` | E2 | Nuevo | L0, N1/N2, N3, secuencia y espías (AC23-11, AC23-15), adaptador |
| Demás `test_research_*.py` | — | HER-04 | Sin cambios; regresión |

### 3.3 Infraestructura y scripts

| Archivo | Etapa | Origen | Cambio |
|---|---|---|---|
| `infra/postgres/init-research.sh` | E2 | HER-04 | `research_importer` (§7 de ADR-0023), `CONNECT` solo si `allow_app`, `ALTER ROLE … SET` de límites |
| `scripts/research/compose.yaml` | E2 | HER-04 | `RESEARCH_DB_IMPORTER_PASSWORD` |
| `scripts/research/compose.restore.yaml` | E2 | HER-04 | `RESEARCH_RESTORE_IMPORTER_PASSWORD` (el rol existe sin `CONNECT`) |
| `scripts/research/compose.integration.yaml` | E2 | HER-04 | Servicio nuevo `research-integration-batches` (perfil propio) con el secreto del importador; servicios existentes sin cambios |
| `scripts/research/compose.archive.yaml` | E1 | HER-04 | Nombres de volúmenes por variable con el valor por omisión actual (líneas 43 y 46) |
| `scripts/research/archive.py` | E1 | HER-04 | Argumentos de nombres de evidencia; `--source-project` ya existe |
| `scripts/research/check_archive.ps1` | E1, E2 | HER-04 | E1: parámetros (líneas 17 a 20, 40 a 49, 140 a 147), comprobación previa, retirada de `-ResetEvidence`, F08 derivado. E2: paridad con `admission.batches` y eventos; `research_importer` en la línea 166 |
| `scripts/research/check_gate.ps1` | E1, E2 | HER-04 | E1: contenedor parametrizado (línea 10). E2: T10 deja de usar `r0002_unexpected` (líneas 41 y 42) |
| `scripts/research/check_domain_separation.ps1` | E1, E2 | HER-04 | E1: proyecto parametrizado (línea 11). E2: importador en AC-02 (líneas 44 y 90 a 104) |
| `scripts/research/check_postgres_extended.py` | E2 | HER-04 | Matriz rol × función y privilegios (515 a 563); lista de columnas (1278 en adelante) con `admission.batches`; acciones de bitácora; corrección de los cuatro errores de mypy (566, 806, 807, 1033) |
| `scripts/research/scan_logs.py` | E2 | HER-04 | Patrones de huellas de lote, K02 de lotes, columnas identificativas sintéticas y valores de prueba |
| `scripts/research/check_postgres.py`, `check_postgres_resumption.py`, `scripts/check-research-port.py`, `scripts/research/fixtures/*` | — | HER-04 | Sin cambios; regresión |
| `scripts/research/import_batch.py` | E2 | Nuevo | Comando con `--dry-run` |
| `scripts/research/add_importer_role.sql` | E2 | Nuevo | Creación del rol en clústeres `r0001` existentes (superusuario de arranque) |
| `scripts/research/build_reference_batch.py` | E2 | Nuevo | Transformación T (S0 v0.4 §9.2) |
| `scripts/research/check_batches.py` | E2 | Nuevo | SYN-C4 contra PostgreSQL |
| `scripts/research/check_history.ps1` | E2 | Nuevo | PRH (§5.3) |
| `scripts/research/inventory_evidence.ps1` | E1 | Nuevo | Inventario de solo lectura de las evidencias existentes (H5-17) |

### 3.4 Recursos locales (CASA)

| Recurso | Tratamiento |
|---|---|
| Imagen `themis-api:test` | Etiqueta adicional `themis-api:her04-r0` y registro de su identificador antes de construir; HER-05 usa otra etiqueta |
| Imagen `postgres:17-alpine@sha256:69bacad2…cd67` | Se conserva |
| Volúmenes `themis-research-lifecycle-data`, `themis-research-backup`, proyectos `themis-research-test`, `themis-research-resume`, `themis-research-restore-a2`, `themis-research-restore-a2-neg` y demás evidencias de HER-04 | No se inician, modifican ni eliminan; solo inventario `:ro` |
| DEV y DEMO | No se tocan |

### 3.5 Documentos (solo al cierre, con autorización)

`AGENTS.md`, `docs/BACKLOG.md`, `docs/ROADMAP.md`, `docs/TRACEABILITY-MATRIX.md`, `docs/TEST-PLAN.md`, `docs/DATA-MODEL.md`, `docs/SECURITY.md`, `docs/THEMIS-SAD-v0.1.md` (Q-07), `docs/ATLAS-ENVIRONMENTS.md` (secreto del importador, parámetros de evidencia, entorno E1), `docs/adr/README.md` (al aceptar ADR-0023), y documentos nuevos de HER-05: registro de integración, acta y manifiestos. **No se editan:** las actas y registros de HER-04, MNE-05 a MNE-08, los complementos S0 v0.2 y v0.3, ADR-0021, ADR-0022 ni las ERS.

## 4. Criterios de aceptación de HER-05

| ID | Origen | Criterio | Dónde |
|---|---|---|---|
| H5-01 | RF-33, PA-18 | Identificativas o columnas fuera del diccionario rechazan el lote; errores sin valores (AC23-09) | TRABAJO + CASA |
| H5-02 | RF-33, PA-18 | Reimportación idempotente, también en simultaneidad (AC23-06) | CASA |
| H5-03 | RF-33, DA-06 | Manifiesto y límites de S0 v0.4 §5.1 y §5.5 | TRABAJO |
| H5-04 | RF-33, DC4-11 | Simulación sin decisión ni efectos (AC23-15) | TRABAJO (espías) + CASA |
| H5-05 | RF-34 (parcial) | Validación por la versión anclada; sin imputación; `quality_flags` iguales a la vía individual. La exclusión y la limpieza trazables quedan en MNE-09 | TRABAJO + CASA |
| H5-06 | PROP-CNT-03 | AC23-01 a AC23-03 | CASA |
| H5-07 | AC-07, prueba 26 | AC23-04, AC23-05, 26′ | CASA |
| H5-08 | DC4-05, DC4-06, DC4-09 | AC23-07, AC23-11 | TRABAJO + CASA |
| H5-09 | DA-01 | AC23-08; N23-01, 02, 07 | CASA |
| H5-10 | DA-04 | AC23-10 | TRABAJO + CASA |
| H5-11 | DA-09 | AC23-12; AC-01 a AC-03 y AC-10 siguen satisfechos | TRABAJO + CASA |
| H5-12 | Preservación | SYN-C4-39; regresión completa de HER-04 (51 pruebas `-k research` y comprobaciones de integración) en 3.12 y 3.13 | TRABAJO + CASA |
| H5-13 | B-06 | SYN-C4-REF: transformación T y equivalencia por fila salvo DV-01 a DV-13; huella de oro idéntica en 3.12 y 3.13. **T-09:** acreditado en Python 3.13.17 (TRABAJO) mediante `build_reference_batch.py` (huella `9bffd291…b8b9`); falta reproducirlo en 3.12 (CASA) | TRABAJO + CASA (3.12) |
| H5-14 | Calidad | Ruff, formato y mypy estricto sin errores en `apps/api` y en los scripts tocados; MNE-08 167/167 | TRABAJO |
| H5-15 | Registros | `scan_logs.py` y N23-06 sin hallazgos | CASA |
| H5-16 | Cierre | Verificación independiente final y acta con las declaraciones de AC-22 | — |
| H5-17 | B-03 | Evidencias de HER-04 idénticas antes y después (inventario `:ro`); N23-09; A-2 reproducido con nombres propios en E1 (AC23-19) | CASA |
| H5-18 | B-04 | PRH superada (AC23-18); N23-08 | CASA |
| H5-19 | IB-01, §9 | AC23-13, AC23-14, AC23-16 y AC23-17 | CASA |

## 5. Plan de implementación (tras la autorización)

### 5.1 Etapa E1: parametrización O-1 sobre `r0001`

| Paso | Lugar | Actividad | Resultado |
|---|---|---|---|
| E1-1 | TRABAJO | Parametrizar `pg_archive.py`, `archive.py`, `compose.archive.yaml`, `check_archive.ps1`, `check_gate.ps1` y `check_domain_separation.ps1`; O-D | Pruebas unitarias; Ruff y mypy |
| E1-2 | TRABAJO | `inventory_evidence.ps1` (solo lectura) | Revisión de código |
| E1-3 | CASA | Inventario inicial `:ro` de las evidencias de HER-04 | Línea base de H5-17 |
| E1-4 | CASA | A-2 completo (E01 a E10, F01 a F14) con nombres propios `themis-research-h05e1-*` y entorno `SYN-CASA-H05E1` | 36/36; N23-09 |
| E1-5 | CASA | Inventario final `:ro` | Igual a la línea base |
| E1-6 | — | Commit de E1 (si se autoriza): **entorno compatible con `r0001`** | Identificador del commit registrado |

### 5.2 Etapa E2: `r0002` e importación

| Paso | Lugar | Actividad | Resultado |
|---|---|---|---|
| E2-1 | TRABAJO | O-B en `rules.py` | Pruebas unitarias |
| E2-2 | TRABAJO | `intake` completo con espías de N1 y N3 | AC23-11, AC23-15; SYN-C4-10 a 21, 40 a 43, 47 a 51 en memoria |
| E2-3 | TRABAJO | `build_reference_batch.py` y comparación con el oráculo | H5-13 |
| E2-4 | TRABAJO | `r0002` y `batches.py` redactados, sin ejecutar | Revisión de código |
| E2-5 | TRABAJO | Arquitectura, Ruff, formato, mypy, MNE-08 y regresión sin base de datos | H5-11, H5-14 |
| E2-6 | CASA | Etiquetar `themis-api:her04-r0`; construir la imagen de HER-05 con otra etiqueta | Identificadores registrados |
| E2-7 | CASA | Proyecto nuevo `themis-research-h05e2-*`; `r0001` → `r0002`; falla cerrada sin rol | §2.2 |
| E2-8 | CASA | `check_batches.py`: SYN-C4-01 a 54 contra la base | H5-06, 07, 09, 19 |
| E2-9 | CASA | Concurrencia (C4-29, 30, 34, 52) | AC23-04 |
| E2-10 | CASA | Compuerta, A-2 con `r0002` (nombres propios), separación de dominios, `scan_logs.py` | H5-11, H5-15 |
| E2-11 | CASA | PRH (§5.3) | H5-18 |
| E2-12 | CASA | Inventario final `:ro` | H5-17 |
| E2-13 | — | Verificación independiente y propuesta de acta | H5-16 |

### 5.3 Prueba de recuperación histórica (PRH)

Todo con nombres propios `themis-research-prh-*` y entorno `SYN-CASA-PRH`, solo con datos sintéticos.

| Paso | Entorno | Actividad | Criterio |
|---|---|---|---|
| PRH-1 | E1 | Origen `r0001` nuevo; migración, aprovisionamiento y ejercicio sintético (`check_postgres.py`); evidencias propias; respaldo **B0** | Manifiesto de B0 válido |
| PRH-2 | E1 | Restaurar B0 en un destino nuevo | Paridad E07/E08 con el origen |
| PRH-3 | E2 | Intentar restaurar B0 | Se niega; destino vacío (N23-08) |
| PRH-4 | E2 | Guion `add_importer_role.sql` como superusuario de arranque; migrar el origen a `r0002`; importar SYN-C4-01; respaldo **B1** | Migración correcta; §7.7 |
| PRH-5 | E2 | Restaurar B1 en un destino nuevo | Paridad, incluidos `admission.batches` y los eventos |
| PRH-6 | E1 | Restaurar B0 de nuevo (reversión) | Estado anterior a la migración: sin lotes, contadores y respuestas de PRH-1 |
| PRH-7 | E1 | Verificación de solo lectura de los respaldos de HER-04: huella del volcado igual a la de su manifiesto, sin restaurarlos | Coincidencia; ningún recurso de HER-04 modificado. **T-11:** acredita su integridad, no su recuperación; esta solo se infiere (ADR-0023 §11) |

## 6. Trazabilidad

| Requisito / decisión | S0 v0.4 | ADR-0023 | H5 | Casos |
|---|---|---|---|---|
| RF-33 (identificativas, diccionario) | §5.2, §5.3 | §6, AC23-09 | H5-01 | C4-10 a 12, 25 |
| RF-33 (idempotencia), PA-18 | PL-08, PL-10 | L1, AC23-06 | H5-02 | C4-32 a 37 |
| RF-33 (manifiesto, simulación) | §5.1, §6.2 | §5.6, §6 | H5-03, H5-04 | C4-19, 20, 42, 43, 47 a 50 |
| RF-34 (parcial) | PL-C3, §5.3 | §6, §10 | H5-05, H5-10 | C4-13 a 18, 51 |
| PA′-3, PA′-4, PROP-CNT-03 | §4, §6 | AC23-03 | H5-06 | C4-05 a 07, 26, 27, 40 |
| PA′-5, AC-07, prueba 26 | §4, §6 | AC23-04, 05, 26′ | H5-07 | C4-22 a 31, 41 |
| PA′-2, PP-03 (provisional) | §6.1, LIM-01 | §5.3, §5.4 | H5-07, H5-19 | C4-29 a 31, 34, 44, 52 |
| DC4-05, 06, 09, 10 | §3.2, §5.4 | IB-03, IB-06, AC23-07, 11 | H5-08 | C4-05, 06, 22, 24, 35, 40, 41 |
| DA-01 | — | §7, AC23-08 | H5-09 | — |
| DA-08, RNF-22 | §5.1 | §6, N23-06 | H5-01, H5-15 | C4-07, 10, 14 |
| DA-09, RF-35 | — | §8, AC23-12 | H5-11 | — |
| Auditoría y correlación | §8 | §9, AC23-17 | H5-19 | C4-53 |
| Canales (CP-17 y PP-10 sin ratificar) | §3.3 | IB-07, AC23-16 | H5-19 | C4-45, 46, 54 |
| Garantías de PostgreSQL | — | §10 | H5-05 | N23-05 |
| B-03 / O-1 | — | §12, AC23-19 | H5-17 | N23-09 |
| B-04 | — | §11, AC23-18 | H5-18 | PRH-1 a 7; N23-08 |
| B-06 | §9 | — | H5-13 | C4-REF |
| Preservación (DC4-08, §7.7) | §8 | IB-05 | H5-12 | C4-39 |

## 7. Problemas que impiden implementar HER-05

**Técnicos: ninguno conocido.** El diseño está listo para implementarse por etapas. Solo quedan condiciones de procedimiento:

| ID | Condición |
|---|---|
| ACC | Cotejo independiente de R-01 y R-02; después, aceptación ya autorizada (024-D.6) |
| AUT | **Concedida en 024-D.6** (artefactos de §3, etapas E1 y E2) |
| ENV-T | **Autorizada y ejecutada (T-09):** el responsable autorizó instalar Python 3.13 junto con el prompt 024-D.3, y lo instaló la sesión de redacción, no la verificación 024-D.3. Python 3.13.17 está en `%LOCALAPPDATA%\THEMIS\venv-py313`, con las 40 dependencias de `uv.lock` verificadas por huella. El registro se conserva |
| PG | Verificaciones de PostgreSQL según el [procedimiento de CASA](HERMES-HER-05-CASA-PROCEDURE.md); T-03 queda confirmado en su paso 2 antes de ejecutar `r0002` |

Lo provisional no impide implementar, pero se declara: PP-03 y LIM-01, la guarda de una decisión por transacción (que se verifica en CASA, ADR-0023 §5.4), CP-17 y PP-10, CNT-18 y NC-03′, D-24, y la correlación transaccional antes de R1.

## 8. Integridad

- El [manifiesto](HERMES-HER-05-REVIEW-SHA256.txt) contiene las huellas SHA-256 de los tres documentos de la revisión 2, en LF y sin BOM. No se incluye a sí mismo.
- Revisión 1 (024-D.2): manifiesto `9ef43091…4aa0`; revisión 2 (024-D.4): `8749b1cf…ea5f`; `32ccf063…a4d0` (revisión 3, 024-D.6); todos sustituidos por el de la revisión 4.
- En 024-D.6 el paquete se versiona en la rama de trabajo `work/her-05-r0`, junto con la implementación, sin integrarse en `main`.

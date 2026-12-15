# DIKE — Remediación estructural previa a DIK-09 (PROMPT 023-B)

Corrige A-01, A-02, A-03 y M-01–M-05 de la auditoría HEPHAESTUS (PROMPT 022) sin implementar DIK-09, ejecutar ni activar AFF-001 ni abrir superficies probatorias (OBS-02 sigue pendiente). Migración nueva: `0011_temporal_attribution`. ERS v0.7, paquete R2 y ADR aceptados no se modifican. La reauditoría corresponde a PROMPT 023-C.

## 1. A-03 — Dominio temporal común

**Decisión.** Un único dominio sintético diario `[2024-01-01, 2025-12-31]`, días civiles de `America/Guayaquil`, intervalos y `as_of` inclusivos. Rige para períodos trabajados y de afiliación de DIK-06 y para todas las fechas probatorias (dominio `atlas.evidence_date`, máscaras de comprobación y vigencia documental). Extremos desconocidos siguen siendo `null`: no se completan ni se convierten en intervalos abiertos. Dos períodos consecutivos no superpuestos se escriben sin día compartido (`… 03-31 | 04-01 …`); varios períodos representan discontinuidades.

**Contrato.** `GET work-periods|affiliation-periods` publica `date_min`/`date_max` en lugar de la lista trimestral `dates`; la ficha usa campos de fecha con esos límites. OpenAPI y tipos web regenerados. Fechas de expediente (`SYN-CASEWORK`) y de finanzas conservan su catálogo: no forman parte de A-03.

**Efectos sobre datos.** No se reinterpreta ningún registro: los períodos anteriores conservan sus fechas trimestrales; si dos de ellos comparten el día de frontera, ese solape declarado permanece hasta que el titular lo rectifique. El rollback a 0010 se bloquea si existen fechas fuera del catálogo anterior, en lugar de truncarlas.

**Conflicto registrado.** [Aceptación R2](AFFILIATION-EVIDENCE-ACCEPTANCE-v0.7-R2.md) indica que sus ejemplos «no amplían el catálogo operativo de DIK-06». La ampliación no se deriva de esos ejemplos: la autoriza expresamente el responsable en PROMPT 023-B (A-03) y conserva la semántica aprobada (días civiles inclusivos, zona horaria, `as_of`). No se edita el documento aprobado; la próxima revisión de la ERS/R2 debe reflejar el dominio diario.

## 2. A-01 — Modelo temporal de evidencias

| Atributo | Persistencia | Estados explícitos |
|---|---|---|
| Ocurrencia (período de la evidencia) | `start_*`/`end_*` exactos, acotados o desconocidos | sin cambios |
| Observación | `observed_on`, `observed_state`, `observation_of` | `known` / `unknown` |
| Emisión | `issued_on`, `issued_state`, `emission_of` | `known` / `unknown` / `not_applicable` (solo declaraciones) |
| Vigencia documental | `validity`, `validity_state` | `known` / `unknown` / `not_applicable` solo si `evidence_catalog.validity_rule` lo autoriza (hoy: ninguno) |
| Comprobación | `checked_at` (≤ registro; nunca futura) y `recorded_at` | — |
| Origen y atribución de cada revisión | `change_kind`, `recorded_by`, `approval_id` | `initial`, `transcription`, `new_observation`, `retirement`, `unspecified` (solo legado) |

Una transcripción o un retiro conservan el acto de observación previo y su fecha (no se aceptan fechas distintas); una observación nueva aporta las suyas. Los registros previos quedan con `unknown` donde no había dato, emisión `known` del catálogo para documentos, vigencia `unknown`, `checked_at = recorded_at`. **Adaptador:** `themis.dike.evidence_view` lee las revisiones persistidas y aplica el filtro temporal de DIK-08 sin completar datos. Las pruebas demuestran respaldo documental positivo y negativo elegible, y exclusión de documentos con vigencia desconocida.

## 3. A-02 — Catálogo verificable de reglas (ADR-0005)

Lógica empaquetada en `themis/dike/rules/catalog/<slug>/v<maj>_<min>_<pat>.py` (el slug es la forma Python del código: `AFF-001` → `aff_001`); módulos compartidos en carpetas `_*`. El servidor lee los metadatos como literales (`ast`, sin importar ni ejecutar), calcula SHA-256 del módulo y de cada dependencia y construye el manifiesto; el llamador no aporta huellas. `LOCK.json` fija las huellas publicadas y una prueba falla si cambian (sustituye a la CI de ADR-0005, no autorizada). Activación y selección re-verifican el contenido empaquetado: un código alterado produce `dependency_not_available`. Registro (`rules_admin`), revisión técnica (`legal_reviewer`) y activación (`rules_admin`, distinto del revisor) son operaciones separadas. **AFF-001 0.1.0** sigue como borrador histórico sin lógica; el catálogo de producción está vacío y la activación de cualquier versión de AFF-001 está bloqueada en la base hasta que DIK-09 se autorice.

## 4. M-01 — Límite de confianza

`themis_app` ya no puede invocar `rule_register`/`rule_change`. Las escrituras del registro exigen el login dedicado `themis_rules` (sin membresías ni `BYPASSRLS`, provisto aparte con `infra/postgres/rules-role-grants.sql`), que no lee sesiones, identidades ni expedientes, **y** una sesión humana viva del rol requerido. Pruebas negativas: rol de aplicación, sesiones falsas o de otro rol, revisor que activa, persona con ambos roles, elevación a `validated`, modificación y borrado de filas del registro. El detalle de explotación de los hallazgos originales no se versiona.

## 5. M-02 / M-03 — Atribución histórica

`atlas.casework_employer_history` registra solo cambios de empleador del expediente (disparador), con una línea base en la migración; las demás ediciones no afectan. Un vínculo período→ámbito exige que el empleador vigente cuando se registró **esa revisión** del período coincida con la sociedad fija del ámbito. Antes de la línea base el empleador es desconocido y el período queda sin atribuir. Un ámbito ya adquirido sigue utilizable después de rectificar el empleador; adquirir uno nuevo exige el empleador actual del catálogo.

## 6. M-04 / M-05 y hallazgos bajos

- **Pruebas:** escenarios independientes; OBS-01/CA-01 exacto con permutación del orden; concurrencia; RLS en ambos modos (incluida la tabla nueva); migración con datos heredados de 0010 y rollback; cobertura con `sys.monitoring` de la biblioteca estándar (`pytest -p _coverage`); `scripts/check-environments.py` convierte las verificaciones de PROMPT 023-A en una prueba reproducible.
- **Documentación:** DATA-MODEL, API-SPEC, SAD, BACKLOG, TRACEABILITY, ATLAS y DIKE actualizados. B-02: el commit `77a6793` corresponde a la extensión de DIK-06/DIK-04 con controles DIK-02/12/13, **no** a DIK-07 (cuestionario, RF-09).
- **Bajos:** B-04 (auditoría con `request_id` del llamador), B-05 (transiciones solo hacia adelante y filas del registro no borrables) y B-06 (mismo acto conserva su fecha) corregidos. B-03 (ERS aún dice «privado») y B-07 (aprobador y operador vinculados a personas distintas) quedan pendientes.

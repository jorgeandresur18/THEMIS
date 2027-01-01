# THEMIS: Modelo de datos

**Revisión:** 0.1 | **Fecha:** 13 de diciembre de 2026 | **Fase:** ATHENA | **Estado:** borrador para revisión  
**Base:** [ERS v0.7](THEMIS-ERS-v0.7.md) §5; ADR-0003, 0005, 0006, 0007, 0010, 0017, 0020.

**PROMPT 020:** `0009_affiliation_evidence` añade la base probatoria privada descrita en [Base interna de afiliación](DIKE-AFFILIATION-EVIDENCE.md), conforme a la ERS v0.7 y al diseño R2. Las tablas de DIK-06 y el contrato HTTP conservan su estructura.
**Motor:** PostgreSQL (versión a fijar en ATLAS). Extensiones solo con sus consumidores; ADR-0011 especifica normalización en aplicación.

**024-C.10 · dominio B.** El esquema científico aprobado para R0/S0 se define en [ADR-0021 §4](adr/0021-almacenamiento-cientifico-independiente.md#4-estructura-del-almacenamiento), con las sustituciones de [ADR-0022](HERMES-ADR-0022-ACCEPTANCE.md). Todavía no hay migración científica. El formato de diario incluye secuencia, huella anterior, entorno, tipo, huella de K01 y estado; nunca K01 en claro ni fechas (adaptación de ADR-0020, pendiente de D-24/DH4-08). La preverificación contrasta el volcado, el entorno, la cadena y el anclaje del diario; no restaura ni reabre.

**024-C.12 · migración científica aplicada en local:** `r0001_scientific_storage` crea los esquemas `instrument`, `admission`, `corpus`, `audit`, `ops`, `withdrawal`, `snapshot` y `aggregate`, propiedad de `research_owner`. La lista cerrada de columnas que verifica `check_postgres_extended.py` (AC-09) figura en el [registro de integración](HERMES-HER-04-CASA-INTEGRATION.md). Al restaurar, `ops.restore_verification` se crea únicamente en el destino aislado.

**024-D.6 · HER-05, migración `r0002_batch_intake` (preparada, no ejecutada):**

> **Actualización 024-D.11:** `r0002_batch_intake` se ejecutó y verificó en perfiles científicos desechables con PostgreSQL 17.12 (024-D.9 y 024-D.10). HER-05 está cerrado para R0/S0 ([acta](HERMES-HER-05-CLOSURE.md)). No se ha aplicado a DEV ni a DEMO, que pertenecen al dominio A.
- Crea `admission.batches`, solo para lotes admitidos: campaña, código de lote, huella del archivo, versión y recuentos declarados, admitidos y duplicados, más actor y `dataset_kind`. No tiene marca temporal, posiciones de fila ni vínculo con `corpus.responses`, y es inmutable.
- Amplía el dominio de contadores con CNT-19 y CNT-20, y la casilla residual con CNT-13, CNT-19 y CNT-20.
- Amplía `audit.events.action` con cuatro acciones de lote.
- El manifiesto de respaldo incluye `schema_revision`.
- Detalle en el [paquete de HER-05 §2](HERMES-HER-05-REVIEW-PACKAGE.md#2-diseño-de-la-migración-r0002) y en el [registro de implementación](HERMES-HER-05-IMPLEMENTATION.md).

**024-E.3 - MNE-09, migración `r0003_snapshots` (cerrado técnicamente para R0/S0 en 024-E.6; ADR-0024 *Aceptado* solo para R0/S0):**
- Crea en `snapshot` las tablas inmutables `snapshots`, `versions`, `rows` y `counters`, y `salts` (sin concesiones explícitas; la leen `research_owner` y su miembro `research_migrator`, el superusuario de arranque y `research_backup`, por `pg_read_all_data`).
- Las filas se escriben ordenadas por `sort_key`, de modo que su orden físico no reproduce el de llegada (024-E.4 DB-1).
- `rows` guarda `sort_key = sha256(sal ‖ K01)`, versión, consentimiento y respuestas; nunca K01, K02, hora ni `quality_flags`. Las fechas de cabecera son de día, en `America/Guayaquil`.
- `snapshot.freeze(campaña, código)` congela una campaña en pausa o cerrada, todo o nada, y se niega si `withdrawal` contiene objetos.
- `aggregate` sigue sin usar. Detalle en [ADR-0024 D9-02](adr/0024-analisis-descriptivo-instantaneas-supresion.md#d9-02-migración-r0003_snapshots).

**024-E.9 - MNE-11, migración `r0004_withdrawal` (implementada, sin cierre; [ADR-0026](adr/0026-retiro-sintetico-con-codigo.md) *Propuesto*):**
- `withdrawal.codes (code_digest PK, response_id UNIQUE → corpus.responses ON DELETE CASCADE, requested)`: la huella SHA-256 del código es el único vínculo seudónimo y desaparece con la respuesta. El código nunca se guarda.
- `withdrawal.applied_entries (sequence PK, campaign)`, inmutable: secuencias del diario ya aplicadas, sin K01 ni huella de respuesta.
- `withdrawal.failed_attempts (window_start PK, failures)`: cubo horario global de solicitudes fallidas, sin IP, dispositivo ni código.
- `snapshot.publications (snapshot PK, campaign, position, document_fingerprint UNIQUE, markdown_fingerprint, previous_fingerprints, recorded_on, actor)`, inmutable: registro de publicaciones; `previous_fingerprints` son todas las publicaciones previas de la campaña, en orden. En R0/S0, `CHECK (position BETWEEN 1 AND 2)`: como máximo dos publicaciones por campaña (ADR-0026 D11-10, 024-E.10.6).
- `admission.admit` pasa a 7 parámetros (huella del código). `admit_batch` exige `withdrawal_digest` por fila y devuelve `coded_digests`. Nuevas funciones: `withdrawal.request`, `withdrawal.pending`, `withdrawal.apply` y `snapshot.record_publication`.
- `snapshot.freeze` se niega con retiros solicitados sin aplicar y escribe `schema_revision = 'r0004_withdrawal'`. Acciones de auditoría nuevas: `apply_withdrawal` y `record_publication`.
- Las respuestas anteriores a r0004 no tienen código. Sin bajada: se revierte restaurando un respaldo previo.

**024-F.1 E2 - migración `r0005_robust_submission` (implementada en `work/r1-preparation-e0`, sin integrar en `main` y sin cierre; [ADR-0027](adr/0027-envio-y-retiro-robustos-con-minimizacion.md) *Propuesto*; solo R0/S0):**
- Sin tablas, columnas ni contadores nuevos. No guarda la K02 en claro ni vincula la K02 con una respuesta.
- `admission.evaluate` (sustituida): ante una K02 ya admitida responde `duplicate_coded` si la huella del código enviado sigue en `withdrawal.codes`, y `duplicate` si no. Cuenta CNT-07 en ambos casos. La API deriva ese código de la K02 (D27-03), así que un reintento recupera el mismo código.
- `admission.submission_status(campaña, huella K02, huella código)` (nueva, solo `research_app`): `stored_coded`, `stored`, `not_stored` o `invalid`. No cuenta ni escribe nada. Espera con `FOR SHARE` a una admisión en curso de la campaña.
- `withdrawal.request` (sustituida): ya no devuelve `throttled`. `withdrawal.failed_attempts` se conserva como señal agregada de U2.
- `withdrawal.failure_windows()` (nueva, solo `research_operator`) lee esa señal: ventanas horarias y fallos, como máximo del día anterior.
- Disparadores `no_truncate` (`BEFORE TRUNCATE`, por sentencia) en las 13 tablas con disparador de inmutabilidad (RR-M11-8). La migración falla si falta alguno.
- `snapshot.freeze` no cambia: las instantáneas siguen registrando el formato `schema_revision = 'r0004_withdrawal'`.
- Las respuestas anteriores a r0005 conservan sus códigos aleatorios. Sin bajada: se revierte restaurando un respaldo previo.

**024-F.15 - HER-10b, migración `r0005_campaign_selector` (implementada, sin cierre; solo perfiles desechables, R0/S0; [registro](HERMES-HER-10B-RECORD.md)):**
- `admission.campaign_selectors (campaign PK → admission.campaigns, code, format, fingerprint, dataset_kind)`, inmutable (`instrument.no_mutation`): la única instantánea del selector que fija una campaña S1. `format` solo admite `UED-SEL v1` (AC28-40) y `code` solo `SYN-UED-SEL-x.y.z`. Nunca guarda el contenido de la instantánea, y las respuestas no llevan ni su código ni su huella (AC28-14).
- `admission.register_selector(campaña, código, formato, huella)`, solo `research_operator` y solo con la campaña en borrador; acción de auditoría nueva `register_selector`. `admission.selector_pin(campaña)` la lee `research_app` para la apertura.
- `instrument.register_version` admite además las variables `P18` y `PAR` (procedencias de S1, diccionario `SYN-DICT-S1-v0.1`), con el resto del cuerpo de r0001 sin cambios.
- `corpus.responses` no cambia: V18, P18, V20 y PAR se guardan como las demás respuestas de la versión S1. `snapshot.freeze` sigue escribiendo `r0004_withdrawal`, porque el formato de las instantáneas no cambia, y el análisis rechaza S1. Sin bajada.

**024-F.28 - reconciliación de E2 y HER-10b (rama `work/r1-reconciliation`, sin integrar en `main`; solo R0/S0; [registro](R1-RECONCILIATION-RECORD.md)):**
- Cadena científica única y lineal: `r0004_withdrawal` → `r0005_robust_submission` (E2) → **`r0006_campaign_selector`** (HER-10b, antes `r0005_campaign_selector`, con el mismo contenido). `SCHEMA_REVISION = 'r0006_campaign_selector'`.
- `admission.campaign_selectors` recibe también el disparador `no_truncate` (SC-02, R10B-06): son **14 tablas** con protección contra TRUNCATE y r0006 falla si falta alguno.
- Un clúster existente migrado a r0006 debe ejecutar de nuevo `research-provision`, que solo registra las entradas del inventario que faltan (diccionario e instrumento S1) y rechaza las incompatibles; sin ese paso, la compuerta lo rechaza (REC-02).
- `snapshot.freeze` sigue escribiendo `r0004_withdrawal`. Sin bajada: se revierte restaurando un respaldo previo.

**027 - `r0007_operator_purge` (rama `work/her-11-sri`, sin integrar en `main`; solo R0/S0; [registro](PILOT-027-DECISIONS.md) §2):**
- `SCHEMA_REVISION = 'r0007_operator_purge'`, después de `r0006_campaign_selector`. Sin tablas, columnas ni roles nuevos, y sin cambios en el inventario.
- `withdrawal.purge_failed_attempts()`: borra los recuentos horarios de códigos desconocidos con más de un día y devuelve cuántos (R-E2-2).
- `withdrawal.close_campaign(campaña)`: borra las huellas de los códigos de retiro de una campaña **cerrada** sin retiros solicitados pendientes y devuelve cuántas; es idempotente. No toca respuestas, contadores ni instantáneas. Acción de auditoría nueva `close_withdrawals` (plazo de retiro, D-24).
- Ambas son `SECURITY DEFINER` y solo para `research_operator`. Sin bajada.

**028 - `r0008_h11_selector` (rama `work/her-11-sri`, sin integrar en `main`; solo R0/S0; [ADR-0030](adr/0030-catalogo-h11-en-campana-s1-piloto.md)):**
- `SCHEMA_REVISION = 'r0008_h11_selector'`, después de `r0007_operator_purge`.
- El CHECK del código de `admission.campaign_selectors` pasa a `^(SYN|H11)-UED-SEL-<x.y.z>`: una campaña S1 sintética puede fijar la instantánea H11 de organizaciones reales. Solo se guardan el código, el formato y la huella; la tabla sigue siendo inmutable y con protección contra TRUNCATE.
- Sin tablas, columnas, roles ni funciones nuevas; `dataset_kind` sigue en `'synthetic'`. Sin bajada.

**029 - `r0009_organisation_ref` (rama `work/her-11-sri`, sin integrar en `main`; solo R0/S0; [ADR-0031](adr/0031-referencia-empresarial-y-catalogo-dpa.md)):**
- `SCHEMA_REVISION = 'r0009_organisation_ref'`, después de `r0008_h11_selector`.
- Columna nueva `corpus.responses.organisation_ref text`, **fuera de `answers`**:
  - forma `^ORG-[0-9a-f]{32}$` (HMAC-SHA-256 del RUC con la clave independiente de la API; nunca el RUC);
  - solo con `answers->>'P18' = 'derived'` (CHECK `responses_organisation_ref_route`);
  - ningún rol tiene permisos concedidos sobre la tabla salvo su propietario (la migración lo comprueba antes de cambiar nada): no la leen `research_app`, `research_analyst`, `research_operator`, `research_approver` ni `research_importer`; solo los roles que ya leen todo el corpus (superusuario de arranque, `research_migrator` como miembro del propietario y `research_backup`); las instantáneas copian solo `answers`; el retiro y la purga la borran con la fila.
- `admission.evaluate` pasa a 9 argumentos (el último, la referencia). `admission.admit` de 8 argumentos es la del canal A (`research_app`); la de 7 se conserva sin referencia para los demás llamadores; `reject_invalid` se redefine sin cambios de resultado.
- Sin tablas, roles ni funciones de vinculación nuevos; `dataset_kind` sigue en `'synthetic'`. Sin bajada.
- Versiones nuevas en el inventario: `SYN-CAT-DPA2026` (artefacto que fija por SHA-256 el archivo externo del catálogo, sin su contenido) y `SYN-INSTR-S1-v0.2`.

**030 - THEMIS RC1 (rama `work/her-11-sri`, sin integrar en `main`; solo R0/S0; [ADR-0032](adr/0032-instrumento-s1-v03-rc1.md)):** **sin migración**; `SCHEMA_REVISION` sigue en `r0009_organisation_ref`.
- Versiones nuevas en el inventario: `SYN-DICT-S1-v0.3` y `SYN-INSTR-S1-v0.3` (14 artefactos anclados).
- 035: `SYN-DICT-S1-v0.4` y `SYN-INSTR-S1-v0.4`, con el código `uninvoiced_services` en V04 (16 artefactos anclados). Sin migración: las respuestas siguen en `corpus.responses.answers`.
- Variables nuevas de S1 v0.3 dentro de `answers` (r0006 ya admite variables con prefijo V):
  - `V21`, la ocupación: `ciuo_XX` (43 subgrupos CIUO 08), NS, PNR, OM o AB. Nunca el título ni el texto de búsqueda;
  - `V06a_P`, la procedencia de V06a: `derived` solo si `V05 = yes` (y entonces `V06a = yes`); si no, `declared` (RL-04 (j));
  - `V14_02`, `V14_03` y `V14_04`, los décimos y las utilidades: `received`, `not_received`, `not_due_yet`, NA, NS, PNR, OM o AB. Nunca SE.
- Los catálogos CIUO 08 y el mapa de píxeles son archivos externos de la web, fuera de la base y del repositorio.
**057 - `r0013_microdata` (rama `work/her-11-sri`; [ADR-0036](adr/0036-microdatos-del-responsable-y-exportacion-cifrada.md), propuesto):**
- `SCHEMA_REVISION = 'r0013_microdata'`, después de `r0012_panel_distributions`. Sin cambios en las tablas existentes.
- Rol `research_microdata`: sin privilegios sobre tablas; en un clúster existente se crea antes con `infra/postgres/microdata-role.sql`.
- Esquema `microdata`:
  - `access_log`: solo inserción y protegida contra TRUNCATE. Guarda la cuenta (`research_admin-NNN` u `operator`), el propósito (`list`, `view`, `export` o `seal`), el seudónimo, las filas, la marca de retiros, la exportación y el SHA-256 del CSV. Un solo sello por exportación.
  - `responses(cuenta, propósito)`, `response(cuenta, seudónimo)`, `seal(cuenta, sha256)` y `exports()`: SECURITY DEFINER, concedidas solo a `research_microdata`. Sirven el seudónimo, las versiones y las respuestas sin K01, K02, M02 ni `organisation_ref`. En un perfil real, solo con las hojas P-v1.0 (`THM-CONSENT-S1-v1.0` y `THM-CHECK-CONSENT-S1-v1.0`). `exports()` marca obsoleta una exportación cuando después se aplicó un retiro.
  - `rows()` y `watermark()`: internas, no concedidas a nadie.

**056 - `r0012_panel_distributions` (rama `work/her-11-sri`):**
- `SCHEMA_REVISION = 'r0012_panel_distributions'`, después de `r0011_panel_monitor`. Sin cambios en las tablas.
- `monitor.marginal(variable)` amplía su lista cerrada a las preguntas cerradas de S1 (V17, V02, V03, V21, V04, V10, V11, V07, V08, V05, V06a, V06b, V06c, V09, V12, V13, V14_01 a V14_04, V18 y V20) y a las procedencias V06a_P, P18 y PAR. V16 (cantón) sigue fuera.
- Dos funciones nuevas, también SECURITY DEFINER y concedidas solo a `research_monitor`:
  - `monitor.shape('V13')`, el número de respuestas con un conjunto de códigos;
  - `monitor.indicator(código)`, los recuentos por clase (V, F, NAP, I_UNK, I_OMIT) de CD-3, CD-4 y CD-5.
- `monitor.cd_class(código, respuestas)` clasifica una respuesta como `rules.derive`. Es IMMUTABLE, no lee tablas y no se concede a nadie. `check_postgres_extended.py` la compara con la derivación de Python en todas las combinaciones de sus entradas.

**053-A - `r0011_panel_monitor` (rama `work/her-11-sri`; [ADR-0035](adr/0035-apertura-r1-por-el-responsable-y-panel-privado.md), aceptado):**
- `SCHEMA_REVISION = 'r0011_panel_monitor'`, después de `r0010_dataset_profile`. Sin cambios en las tablas.
- Esquema `monitor` con cuatro funciones SECURITY DEFINER de agregados: `campaigns()`, `counters()`, `totals()` y `marginal(variable)`. `marginal` solo admite V02, V03, V18 y V20.
- Las ejecuta solo `research_monitor`: `NOINHERIT`, de solo lectura por omisión, sin privilegios sobre tablas y con `EXECUTE` sobre `instrument.dataset_profile()`. Lo crea `init-research.sh` en un clúster nuevo, y `up.sh` en uno anterior a 053.

**041 - `r0010_dataset_profile` (rama `work/her-11-sri`, sin integrar en `main`; [ADR-0033](adr/0033-perfil-de-datos-reales-puerta-b.md), propuesto):**
- `SCHEMA_REVISION = 'r0010_dataset_profile'`, después de `r0009_organisation_ref`.
- **Todos los perfiles:** tabla `ops.dataset_profile`, con una sola fila inmutable (`kind`, `purpose`, `database`, `code_prefix`, `recorded_at`), fijada por el nombre de la base. La lee la función `instrument.dataset_profile()` (SECURITY DEFINER), concedida a `research_app`, `research_operator`, `research_approver` y `research_backup`. **En el clúster sintético no cambia nada más.**
- **Perfiles reales** (`themis_research_realcheck` con `THM-CHECK-` y `themis_research_real` con `THM-`), en un clúster vacío:
  - el dominio `instrument.synthetic_code` conserva su nombre, pero exige el prefijo del perfil (más `SYN-FP-1` y `SYN-FP-2`);
  - todas las columnas `dataset_kind`: `DEFAULT 'real'` y `CHECK (dataset_kind = 'real')`;
  - `instrument.versions.approval_scope`: `real_verification` o `real_production`;
  - `corpus.responses.response_id`: prefijo del perfil;
  - `admission.campaign_selectors.code`: solo `H11-UED-SEL-*`;
  - disparadores por sentencia `refuse_in_real_profile` en `admission.batches`, `snapshot.snapshots` y `snapshot.publications`;
  - tabla inmutable `admission.real_authorizations` (`campaign`, `act`, `authorized_by`, `authorized_at`);
  - función `admission.authorize_real_campaign(campaña, acta)`, solo para `research_approver`, con la acción de auditoría `authorize_real_campaign`;
  - disparador `require_real_authorization`, que rechaza el paso de `draft` a `open` sin autorización.
- Sin bajada. Un clúster existente no cambia de perfil: se crea uno nuevo.
- Inventarios por perfil: el gemelo de verificación `THM-CHECK-*-S1-v0.4` ([anclajes](HERMES-RESEARCH-ANCHORS-REAL-CHECK.json)); producción vacía hasta B-6 ([anclajes](HERMES-RESEARCH-ANCHORS-REAL.json), `{}`).

---

## 1. Convenciones

| Aspecto | Convención |
|---|---|
| Nombres | Inglés, `snake_case`, tablas en plural |
| Claves primarias | `id uuid` generado por la aplicación (ver SAD §8) |
| Dinero | `numeric(12,2)` + `currency char(3) DEFAULT 'USD' CHECK (currency = 'USD')`; `CHECK (amount >= 0)` |
| Fechas de negocio | `date` (zona `America/Guayaquil`) |
| Marcas de tiempo | `timestamptz` en UTC |
| Desconocido | `NULL`; nunca 0 ni cadena vacía (RB-10) |
| Enumeraciones | Tipos `enum` de PostgreSQL o `text` con `CHECK`; decisión técnica en ATLAS (preferencia: `text` + `CHECK` por facilidad de migración) |
| Borrado | Lógico y registrado independientemente; purga operativa dentro de 30 días (ADR-0020) |
| Auditoría | Columnas `created_at`, `updated_at` en tablas mutables |

## 2. Esquemas

| Esquema | Contenido | Clasificación (DATA-GOVERNANCE §2) |
|---|---|---|
| `identity` | Usuarios, roles, invitaciones, sesiones, intentos de login | C2 |
| `directory` | Fuentes, importaciones, empresas | C0 / C1 |
| `casework` | Expedientes y sus datos | C3 |
| `rules` | Reglas, versiones, revisiones | C1 |
| `evaluation` | Evaluaciones, hallazgos, evaluaciones neutrosóficas | C3 |
| `demo` | Certificados patronales sintéticos, escenarios APOLLO | C0 (sintético) |
| `audit` | Bitácora; el registro de restauración es independiente | C1 |

## 3. Enumeraciones del dominio

| Nombre | Valores | Origen |
|---|---|---|
| `role` | `worker`, `data_admin`, `legal_reviewer`, `rules_admin`, `auditor`, `research_admin` (053, `0013_research_admin`: solo el panel privado `themis.admin`; no concede nada en la API), `researcher` (reservado) | ERS §1.1; ADR-0035 |
| `license_status` | `unverified`, `permitted`, `synthetic`, `revoked` | ADR-0010 |
| `tax_id_kind` | `ruc`, `synthetic` | RB-14 |
| `taxpayer_type` | `company` (sociedad), `natural_person`, `unknown` | D-07 (solo `company` se admite) |
| `dataset_kind` | `synthetic`, `real` | RF-05 (solo `synthetic` en 0.1) |
| `declared_modality` | `employment_contract`, `professional_services_invoice`, `verbal_agreement`, `other`, `unknown` | RF-05 (catálogo provisional, revisión jurídica) |
| `verification_level` | `declared`, `documentary`, `official` | RB-07 |
| `obligation_concept` | `agreed_remuneration`, `other_agreed_payment` | RF-06 (sin conceptos legales calculados) |
| `answer` | `yes`, `no`, `unknown`, `not_applicable` | RF-09 |
| `dimension` | `D1_PAYMENTS`, `D2_AFFILIATION`, `D3_PATRONAL`, `D4_CONTRACT` | RB-13 |
| `finding_status` | `no_discrepancy_detected`, `possible_discrepancy`, `indeterminate`, `not_applicable` | RB-01 |
| `rule_lifecycle` | `draft`, `reviewed`, `active`, `retired` | RF-14 |
| `rule_maturity` | `experimental`, `validated` | RF-14 |
| `review_decision` | `approve`, `reject`, `request_changes` | CU-04 |
| `certificate_status` | `arrears_capital`, `no_arrears_recorded`, `unknown`, `outdated` | RF-23 |
| `epistemic_label` | `support_predominant`, `refutation_predominant`, `conflict`, `insufficient`, `weak` | RESEARCH-METHODOLOGY §4 |
| `audit_outcome` | `success`, `failure`, `denied` | RF-13 |

## 4. Tablas

### 4.1 `identity`

DIK-01 usa el esquema físico `atlas` ya provisionado, con prefijo `identity_` en sus tablas y `atlas.audit_events` independiente. Esto evita elevar el rol de migración con `CREATE` sobre toda la base. `themis_app` tiene solo acceso por tabla/columna; no accede a `atlas.alembic_version` ni puede administrar el esquema.

**users**
| Columna | Tipo | Nulo | Restricciones / notas |
|---|---|---|---|
| id | uuid | no | PK |
| email | text | no | UNIQUE; formato canónico en minúsculas `rol-NNN@example.test`, 001–999, validado también en BD; nunca se guarda un correo suministrado por el participante |
| password_hash | text | no | argon2id (formato PHC) |
| status | text | no | `active`, `disabled`, `deleted` |
| created_at, updated_at | timestamptz | no | |
| deleted_at | timestamptz | sí | Borrado lógico de cuenta |

**user_roles**: PK (`user_id`, `role`); `granted_by uuid` FK users; `granted_at timestamptz`. Cada alta o baja genera un evento de auditoría.

**invitations**
| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| id | uuid | no | PK |
| token_hash | bytea | no | UNIQUE; hash del token de un solo uso |
| intended_role | text | no | normalmente `worker` |
| intended_identity | text | no | Identidad de prueba asignada por el emisor; alta y consumo en la misma transacción |
| intended_password_hash | text | sí | Obligatorio mientras esté pendiente; transferir al alta y quitar de la invitación consumida |
| created_by | uuid | sí | FK users; nulo para el emisor de consola local (actor de sistema auditado) |
| expires_at | timestamptz | no | |
| consumed_at | timestamptz | sí | |
| consumed_by | uuid | sí | FK users |

**sessions**: `id uuid PK`, `user_id FK`, `token_hash bytea UNIQUE`, `csrf_hash bytea`, `created_at`, `last_seen_at`, `expires_at`, `revoked_at`. No almacena IP ni agente de usuario en claro.

**login_attempts**: `bucket_key`, `window_start`, `count`, PK por clave y ventana. Usar identidades de prueba reconocidas, un cupo uniforme para entradas no reconocidas y un límite global de la instancia local; sin IP ni hash de texto libre. Purga a las 24 h.

El primer rol se asigna en la transacción de consumo. `granted_by` admite un actor de sistema local (`NULL`). El catálogo `researcher` queda reservado; no es asignable en DIK-01. Las sesiones guardan hashes SHA-256 de tokens opacos aleatorios de 256 bits, nunca el token. La expiración absoluta es de 12 h y la inactiva de 30 min. El rol vigente se lee de BD en cada solicitud protegida.

### 4.2 `directory`

**Implementación local:** `atlas.directory_companies` conserva las 36 sociedades de `0003_synthetic_directory` y sus columnas generadas. En `0004_hermes_imports`, `atlas.hermes_sources` registra el código autorizado; `atlas.hermes_manifest_versions` fija orden, fecha y SHA-256 de cada revisión; `atlas.hermes_imports` conserva intentos terminales y la huella hexadecimal del CSV; `atlas.hermes_row_errors` conserva solo fila, campo y código. `atlas.directory_publications` relaciona cada posición confirmada con su importación. La vista `atlas.directory_current` muestra su procedencia vigente y conserva la referencia de DIK-03 para posiciones sin importación. Nombre, licencia sintética y generador se derivan del código cerrado. La API tiene lectura de las sociedades; la escritura de procedencia requiere la función restringida `atlas.hermes_publish`, sin permisos directos de escritura sobre la tabla publicada.

**data_sources**
| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| id | uuid | no | PK |
| code | text | no | UNIQUE (p. ej. `SYN-DIRECTORY`) |
| name | text | no | |
| license_status | text | no | `license_status` |
| terms_reference | text | sí | Referencia a términos de reutilización verificados |
| verified_by, verified_at | uuid, timestamptz | sí | Obligatorios si `permitted` |

**source_imports**
| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| id | uuid | no | PK |
| source_id | uuid | no | FK data_sources |
| source_version | text | no | Versión declarada por la fuente |
| file_sha256 | bytea | no | |
| dry_run | boolean | no | |
| status | text | no | `validating`, `rejected`, `previewed`, `committed`, `failed` |
| rows_total, rows_ok, rows_rejected | int | sí | |
| imported_by | uuid | no | FK users |
| started_at, finished_at | timestamptz | | |

Única confirmación por (`source_id`, `source_version`), mediante índice parcial para `committed`. Mismo hash repite el resultado; hash distinto para la misma versión se rechaza. El manifiesto define el orden de las versiones; bloquear la fuente durante la confirmación y no aplicar una versión anterior a la última aceptada.

**import_row_errors**: `import_id FK`, `row_number int`, `field text`, `error_code text`. **No almacena el valor rechazado.**

**companies**
| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| id | uuid | no | PK |
| tax_id_kind | text | no | `ruc` o `synthetic` |
| tax_id | text | no | UNIQUE (`tax_id_kind`, `tax_id`) |
| legal_name | text | no | Razón social autorizada |
| legal_name_norm | text | no | Minúsculas, sin tildes (ADR-0011); índice GIN `gin_trgm_ops` |
| taxpayer_type | text | no | `CHECK (taxpayer_type = 'company')` |
| tax_status | text | sí | NULL ⇒ «desconocido» |
| sector_code | text | sí | Clasificación a definir con la fuente |
| province | text | sí | |
| source_id | uuid | no | FK data_sources |
| last_import_id | uuid | no | FK source_imports |
| source_updated_at | date | sí | Fecha de actualización informada por la fuente |
| is_synthetic | boolean | no | |

Restricciones (ADR-0010):
- `CHECK (tax_id_kind <> 'synthetic' OR tax_id ~ '^SYN[0-9]{10}$')`
- `CHECK (tax_id_kind <> 'ruc' OR tax_id ~ '^[0-9]{13}$')`
- `CHECK (is_synthetic = (tax_id_kind = 'synthetic'))`
- `CHECK (NOT is_synthetic OR legal_name ILIKE '%SINTÉTICA%')`
- En 0.1, `CHECK (is_synthetic)` y lista cerrada de fuentes sintéticas. Fuente/importación deben corresponder entre sí (FK compuesta o restricción equivalente); la aplicación verifica el contenido contra el manifiesto. No se usa el marcador de nombre como único control.

### 4.3 `casework`

PROMPT 010 materializa `cases` como `atlas.casework_cases` en `0005_synthetic_cases`. Las claves foráneas apuntan a `atlas.identity_users` y `atlas.directory_companies`. El índice de propietario cubre casos visibles y orden de listado. El catálogo `SYN-CASEWORK` 1.0.0 admite ocho fechas (inicios de trimestre de 2024–2025), modalidad de §3 y sociedad sintética opcional. El estado de datos básicos y la procedencia se derivan al leer. En PROMPT 011, `0006_deletion_recovery` añade `atlas.lifecycle_checkpoint` (identidad, época, secuencia y huella) y las funciones de borrado lógico con privilegios restringidos; la API no recibe permisos directos sobre `deleted_at` ni permisos de purga. El registro de intención vive fuera de PostgreSQL. La política `casework_owner` sigue sin activar RLS en 0.1 (ADR-0017).

**cases**
| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| id | uuid | no | PK |
| owner_id | uuid | no | FK users; índice |
| company_id | uuid | sí | FK companies |
| declared_modality | text | no | `declared_modality` (por defecto `unknown`) |
| start_date, end_date | date | sí | `CHECK (end_date IS NULL OR start_date IS NULL OR end_date >= start_date)` |
| dataset_kind | text | no | En 0.1 `CHECK (dataset_kind = 'synthetic')`, que se retirará por migración tras la Puerta B |
| created_at, updated_at | timestamptz | no | |
| deleted_at | timestamptz | sí | |

**work_periods** y **affiliation_periods**: `id`, `case_id FK ON DELETE CASCADE`, `start_date date NULL`, `end_date date NULL`, `verification_level`, `declared_origin text NULL` (solo afiliación), `created_at`, `updated_at`. CHECK de orden de fechas cuando ambas existen.

**PROMPT 023-B:** `0011_temporal_attribution` sustituye el catálogo trimestral de períodos por el dominio diario `[2024-01-01, 2025-12-31]` compartido con las evidencias, añade `atlas.casework_employer_history` (cambios de empleador con línea base; borrado en cascada con el expediente) y los estados temporales y de atribución de evidencias. Detalle y efectos sobre datos existentes en la [remediación](DIKE-REMEDIATION-023B.md).

`0008_case_periods` materializa `atlas.casework_work_periods` y `atlas.casework_affiliation_periods`. Cada fila es una revisión con PK `(case_id, id, revision)` y `recorded_at` en UTC; la API deriva creación de la primera revisión y actualización de la vigente. Rectificar o retirar añade una revisión bajo bloqueo del expediente. Si la última tiene `removed=true`, el período no se lista. La sociedad y las fechas generales de la relación permanecen en el expediente; la comparación usa los períodos trabajados explícitos. RLS de los hijos consulta el expediente visible; la purga borra todas sus revisiones en cascada.

**Comparación descriptiva:** la ficha recorta los intervalos conocidos al `as_of` inclusivo, une solapes y adyacencias y compara la unión trabajada con la unión de afiliaciones declaradas. Los tramos sin coincidencia muestran falta de evidencia; si hay afiliaciones incompletas pertinentes al corte, muestran indeterminación. Los tramos laborales con extremos desconocidos quedan fuera de la comparación y se señalan. Las colecciones se consultan por separado en sus revisiones vigentes; una edición concurrente puede requerir recargar la ficha. El corte no reconstruye qué sabía la aplicación en esa fecha. Este incremento no incluye aportaciones, acreditación, polaridad probatoria ni las instantáneas transaccionales de ADR-0006.

**obligations**

`0007_case_finance` materializa las tres tablas en `atlas` con prefijo `casework_`. Obligaciones y abonos conservan `catalog_version`, `revision`, `created_at`, `updated_at` y verificación `declared`. Cada modificación o reemplazo de asignaciones incrementa la revisión correspondiente. Las marcas operativas de anulación son distintas de la fecha declarada del abono.
| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| id | uuid | no | PK |
| case_id | uuid | no | FK ON DELETE CASCADE |
| concept | text | no | `obligation_concept` |
| period_start, period_end | date | sí | |
| amount | numeric(12,2) | no | ≥ 0 |
| currency | char(3) | no | USD |
| due_date | date | sí | NULL ⇒ atraso indeterminado |
| verification_level | text | no | |

**payments**
| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| id | uuid | no | PK |
| case_id | uuid | no | FK ON DELETE CASCADE |
| amount | numeric(12,2) | no | > 0 |
| currency | char(3) | no | USD |
| paid_on | date | sí | |
| verification_level | text | no | |
| voided_at | timestamptz | sí | Anulación (p. ej. duplicado); conserva historial |
| void_reason | text | sí | `duplicate`, `entry_error` |

**payment_allocations**
| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| payment_id | uuid | no | FK ON DELETE CASCADE |
| obligation_id | uuid | no | FK ON DELETE CASCADE |
| amount | numeric(12,2) | no | > 0 |

- PK (`payment_id`, `obligation_id`).
- Invariante: Σ asignaciones de cada abono ≤ importe del abono. Reemplazar asignaciones, reducir importe, anular o borrar una obligación asignada en transacciones que bloqueen primero el abono padre (varios abonos en orden de ID) y vuelvan a comprobar totales bajo el bloqueo. Restringir escrituras a ese camino transaccional; un trigger diferible sin bloqueo no basta. Eliminar obligación asignada devuelve conflicto hasta desasignarla en 0.1.
- Añadir `case_id` a asignaciones y FKs compuestas a abono y obligación. Rechazar referencias ajenas sin revelar existencia. Un abono anulado conserva filas para historial, no admite más cambios y no contribuye al cálculo.
- Implementación: `allocated_amount` del abono se sincroniza en la misma transacción que el reemplazo de filas. PostgreSQL comprueba `0 ≤ allocated_amount ≤ amount`; la aplicación no puede escribir directamente en asignaciones ni en el total. Las mutaciones bloquean el expediente; la sustitución, la rectificación de un abono, su anulación y el borrado de obligaciones bloquean primero los abonos afectados (por ID cuando hay varios). Los hijos se purgan en cascada con el expediente. La lectura exige padre visible y propiedad; las políticas RLS preparadas consultan al padre, conforme a ADR-0017.

**Conciliación histórica (`as_of`, inclusiva).** Se evalúa la revisión capturada del caso, no se reconstruye qué sabía la aplicación en una fecha pasada. En esa revisión, una rectificación o anulación corrige el hecho declarado incluso en una reevaluación de un corte anterior; los resultados ya guardados permanecen intactos.

1. Contar solo abonos no anulados con `paid_on ≤ as_of`. Un abono de fecha posterior no pertenece al corte. Los de fecha desconocida no se cuentan como pagados: se muestran por separado, con su posible efecto.
2. Por obligación, `aplicado = suma asignada elegible`, `pendiente = max(importe − aplicado, 0)`, `sobrepago = max(aplicado − importe, 0)`. Por abono elegible, `crédito no asignado = importe del abono − suma de todas sus asignaciones`. No reasignar ni sumar sobrepago al crédito no asignado. Mostrar saldos **conocidos** y marcar que son parciales si hay asignaciones sin fecha.
3. Solo hay saldo vencido al corte cuando `due_date < as_of` y queda saldo. Si hay asignaciones sin fecha que podrían cambiar la conclusión, devolver `indeterminate` (usar el límite inferior del saldo si todas se hubieran pagado y el superior usando solo pagos conocidos; un saldo estrictamente positivo en ambos permite detectar atraso). Vencimiento desconocido: `indeterminate` para atraso; el cálculo aritmético se conserva. En el propio vencimiento no hay atraso. Separar el atraso histórico ya saldado: se determina con lo asignado y pagado hasta el vencimiento inclusivo, únicamente si `as_of > due_date`, aplicando los mismos límites ante fechas desconocidas.
4. Caso obligatorio: obligación USD 500, vence el 10, abono asignado USD 500 el 20. Al 15: pendiente y vencido USD 500. Al 20: pendiente USD 0, atraso histórico sí. `500 − 150 − 160 = 190` si ambos pagos son elegibles. No redondear ni aceptar más de dos decimales.

**questionnaire_versions**: `id`, `version text UNIQUE`, `items jsonb` (código, texto, ayuda, orden), `status` (`draft`, `active`, `retired`), `created_at`.

**questionnaire_answers**: PK (`case_id`, `questionnaire_version_id`, `question_code`); `answer`; `updated_at`.

### 4.4 `rules`

**PROMPT 023-B (`0011_temporal_attribution`).** Escrituras del registro solo mediante el login `themis_rules` más sesión humana; transiciones de ciclo de vida solo hacia adelante; filas de `legal_rules`, `legal_rule_versions`, `evidence_policy_versions` y `rule_reviews` no borrables; activación de AFF-001 bloqueada hasta DIK-09. Ver [remediación](DIKE-REMEDIATION-023B.md).

**PROMPT 021.** [Modelo implementado](DIKE-VERSIONED-RULES.md) en `0010_versioned_rules`. `legal_rules` usa identificador entero interno y código estable; `legal_rule_versions` añade manifiesto canónico, rango de vigencia, referencia exacta a `evidence_policy_versions` y restricciones de no solapamiento. `logic_ref` y `logic_sha256` admiten nulo para un borrador sin implementación; no se habilita madurez `validated`. `rule_reviews` conserva la revisión técnica sobre la huella exacta sin conclusiones jurídicas; `rule_registry` incrementa su generación en la misma transacción. El detalle general de abajo conserva el diseño completo previsto, incluidas funciones diferidas.

**legal_rules**: `id`, `code text UNIQUE`, `title`, `dimension`.

**legal_rule_versions**
| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| id | uuid | no | PK |
| rule_id | uuid | no | FK |
| version | text | no | UNIQUE (`rule_id`, `version`) |
| lifecycle | text | no | `rule_lifecycle` |
| maturity | text | no | `rule_maturity` |
| jurisdiction | text | no | `EC` |
| valid_from | date | sí | |
| valid_to | date | sí | |
| source_citation | text | sí | Obligatoria para `validated` (RB-06) |
| source_url | text | sí | |
| logic_ref | text | no | Ruta del módulo Python |
| logic_sha256 | bytea | no | |
| activated_by, activated_at | uuid, timestamptz | sí | |
| created_at | timestamptz | no | |

Restricciones:
- `CHECK (maturity <> 'validated' OR source_citation IS NOT NULL)`.
- La separación de funciones (el revisor aprobador ≠ `activated_by`) se valida en el servicio.
- Revisiones referencian el manifiesto exacto aprobado (lógica y dependencias, fuente oficial, jurisdicción, vigencia). Transiciones y resolución temporal: ADR-0005. Los campos del manifiesto no se modifican tras publicar; la transición operativa de estado queda auditada.

**rule_reviews**: `id`, `rule_version_id FK`, `reviewer_id FK users`, `decision`, `observations text`, `interpretive_discrepancy text NULL`, `reviewed_at`. Solo inserción.

### 4.5 `evaluation`

**evaluations** (inmutable: trigger que impide UPDATE y DELETE salvo por el proceso de purga)
| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| id | uuid | no | PK |
| case_id | uuid | no | FK ON DELETE CASCADE |
| as_of | date | no | Fecha de corte (ADR-0006) |
| engine_version | text | no | |
| ruleset_manifest | jsonb | no | `{code: {version, logic_sha256, maturity}}` |
| input_snapshot | jsonb | no | Forma canónica |
| input_sha256 | bytea | no | |
| created_by | uuid | no | |
| created_at | timestamptz | no | |

**findings**
| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| id | uuid | no | PK |
| evaluation_id | uuid | no | FK ON DELETE CASCADE |
| rule_version_id | uuid | no | FK |
| dimension | text | no | |
| status | text | no | `finding_status` |
| maturity | text | no | Copia de la madurez al evaluar |
| explanation_key | text | no | |
| explanation_params | jsonb | no | |
| inputs_used | jsonb | no | |
| legal_basis | text | sí | NULL si la regla es experimental sin fuente |
| missing_data | jsonb | no | Lista |
| limitations | jsonb | no | Lista |

La evaluación conserva `result_sha256`, resultado canónico e HTML congelado (o sus entradas y artefactos de renderizado exactos), incluidos alcance, procedencia, fecha y limitaciones. Hallazgos y artefactos son inmutables hasta purga. APOLLO posterior no modifica el informe existente. Véase ADR-0006.

**neutrosophic_assessments**
| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| id | uuid | no | PK |
| finding_id | uuid | no | FK ON DELETE CASCADE; demo anónima sin persistencia |
| proposition | text | no | Texto de la proposición evaluada |
| method_code | text | no | En evaluación privada 0.1: `apollo.nc`; comparación en demo |
| method_version | text | no | |
| rubric_code, rubric_version, rubric_sha256 | text, text, bytea | no | |
| params | jsonb | no | Umbrales y operadores usados |
| t, i, f | numeric(5,4) | no | Proyección redondeada de NC |
| contradiction_intensity | numeric(5,4) | sí | K_abs |
| contradiction_peak | numeric(5,4) | sí | K_peak |
| contradiction_balance | numeric(5,4) | sí | B; NULL si indefinido |
| epistemic_label | text | no | |
| criteria | jsonb | no | Detalle por criterio (t_k, i_k, f_k, w_k, evidencias) |
| method_output | jsonb | no | Resultado canónico de NC con banderas y abstención separadas |
| input_sha256 | bytea | no | |
| created_at | timestamptz | no | |

- CHECK de rangos [0,1].

### 4.6 `demo`

**patronal_certificates**
| Columna | Tipo | Nulo | Notas |
|---|---|---|---|
| id | uuid | no | PK |
| is_synthetic | boolean | no | `CHECK (is_synthetic)` (RF-23) |
| company_id | uuid | no | FK companies (sintética) |
| capital_usd | numeric(12,2) | sí | NULL ⇒ desconocido; ≥ 0 |
| issued_at | date | sí | |
| cutoff_date | date | sí | Fecha de corte del documento |
| valid_until | date | sí | |
| scope | text | sí | Alcance documental |
| source | text | no | p. ej. `SYNTHETIC-GENERATOR v0.1` |
| verification_state | text | no | `synthetic` |

El estado (`certificate_status`) **no se almacena**: lo calcula la regla PAT-001 respecto de la fecha de corte del análisis, para evitar extrapolar al presente (RB-10).

**apollo_scenarios**: `id`, `code text UNIQUE`, `title`, `proposition`, `rubric_code`, `rubric_version`, `evidence jsonb`, `expected_label text NULL` (etiqueta por construcción, solo para pruebas), `generator_version`, `seed`.

### 4.7 `audit`

**audit_events** (DIK-01: solo SELECT/INSERT para aplicación y trigger que rechaza UPDATE/DELETE/TRUNCATE, incluso para el dueño del esquema mientras exista el trigger)
| Columna | Tipo | Notas |
|---|---|---|
| id | bigint identity | PK |
| occurred_at | timestamptz | |
| request_id | uuid | |
| actor_id | uuid NULL | Usuario o NULL para el sistema |
| actor_role | text NULL | |
| action | text | Catálogo cerrado (SECURITY §7) |
| target_type | text NULL | |
| target_id | uuid NULL | |
| outcome | text | `audit_outcome` |
| metadata | jsonb | Lista blanca por acción; sin importes, nombres ni correos |

El registro mínimo de restauración es independiente del conjunto respaldado (ADR-0020). Una tabla local en la BD, si se utiliza para seguimiento de purga, no sustituye ese registro. Referencias históricas a cuentas (p. ej. revisión o importación) no retienen la cuenta: FKs opcionales `ON DELETE SET NULL` cuando se requiera trazabilidad, con evento separado de auditoría y plazo acotado. Sesiones, invitaciones asociadas y roles de la cuenta se eliminan; evaluar las referencias de otros objetos al purgar.

### 4.8 `ued` (HER-09, solo en la rama `work/her-07-design` y en perfiles desechables)

`0012_ued_directory` (después de `0011_temporal_attribution`) añade al esquema `atlas` el almacenamiento sintético del Directorio Unificado de Empleadores (ADR-0028 D28-01, aceptado solo para R0/S0). No se ha aplicado en DEV ni en DEMO, y `main` no la contiene.

| Tabla | Clave y restricciones principales |
|---|---|
| `ued_sources` | PK `code` (`SYN-…`). `license_status` `synthetic` o `revoked`, coherente con `revoked_at`. Solo admite la revocación, una única vez |
| `ued_source_releases` | PK identidad. FK a `ued_sources`. `mode` P1/P2/P3. `origin` nulo en P1 y de bucle local en P2 y P3. Huellas SHA-256 de entrada, contrato y registros; `minimized`; filas leídas ≥ admitidas. Única por (`source_code`, `input_sha256`, `contract_sha256`, `records_sha256`) |
| `ued_rejection_counts` | PK (`source_release_id`, `reason`). Motivo cerrado y recuento > 0, sin valores |
| `ued_organizations` | PK identidad. Única por (`id_kind` = `synthetic`, `identifier` `SYN` + 10 dígitos) |
| `ued_establishments` | PK (`organization_id`, `code` de tres dígitos) |
| `ued_claims` | PK (`source_release_id`, `organization_id`, `attribute`). `value` y `value_norm` jsonb (este último solo para nombres). La clase solo admite las cinco clases de organización |
| `ued_precedence_sets` | PK `version` (`SYN-PREC-n.n`); `rule` jsonb |
| `ued_catalog_releases` | PK `code` (`SYN-UED-x.y.z`). Huella única igual a `sha256(manifest)`. FK al conjunto de precedencia y a la versión anterior |
| `ued_catalog_sources`, `ued_catalog_carried` | Composición de cada versión y organizaciones arrastradas como cerradas |

- **Inmutabilidad:** todas las tablas rechazan `UPDATE`, `DELETE` y `TRUNCATE` (`ued_immutable`), salvo la revocación en `ued_sources`.
- **Fuentes revocadas:** no admiten nuevas entregas ni nuevas versiones de catálogo (`ued_source_revoked`).
- **Degradación:** se rechaza si hay datos.
- **Privilegios:** retirados a `PUBLIC`. `themis_app` no tiene ninguno. El login dedicado `themis_ued_importer` (`infra/postgres/ued-role-grants.sql`) puede leer, insertar y revocar.
- **Contenido:** no se guardan personas naturales ni archivos originales.
- Detalle en el [registro de HER-09](HERMES-HER-09-RECORD.md#3-esquema-0012_ued_directory).

`0013_research_admin` (053, ADR-0035, propuesto; después de `0012_ued_directory`) amplía el catálogo de identidad con el rol `research_admin` y sus cuentas `research_admin-NNN@example.test`. También añade a `atlas.audit_events` las acciones `research.panel_read` y `research.export`, con el objetivo `research`, que nunca es una respuesta. Solo cambia restricciones `CHECK`. La reversión se niega mientras existan el rol o sus eventos. Se aplica en el dominio A del servidor del piloto con `up.sh update`; **no se aplica en DEV ni en DEMO**.
- **Instantánea del selector (HER-10a):** es un archivo estático en formato `UED-SEL v1`, generado desde una versión escrita y verificada del catálogo. No es una tabla ni cambia el esquema. Su formato está en el [registro de HER-10a §2](HERMES-HER-10A-RECORD.md#2-formato-ued-sel-v1-du-10).

## 5. Diagrama entidad-relación

```mermaid
erDiagram
    users ||--o{ user_roles : tiene
    users ||--o{ sessions : abre
    users ||--o{ cases : posee
    data_sources ||--o{ source_imports : origina
    data_sources ||--o{ companies : procede
    source_imports ||--o{ import_row_errors : reporta
    companies |o--o{ cases : "empleador opcional"
    cases ||--o{ work_periods : contiene
    cases ||--o{ affiliation_periods : contiene
    cases ||--o{ obligations : contiene
    cases ||--o{ payments : contiene
    payments ||--o{ payment_allocations : asigna
    obligations ||--o{ payment_allocations : recibe
    cases ||--o{ questionnaire_answers : responde
    questionnaire_versions ||--o{ questionnaire_answers : versiona
    cases ||--o{ evaluations : evalua
    evaluations ||--o{ findings : produce
    legal_rules ||--o{ legal_rule_versions : versiona
    legal_rule_versions ||--o{ rule_reviews : revisa
    legal_rule_versions ||--o{ findings : aplica
    findings |o--o{ neutrosophic_assessments : "experimental"
    companies ||--o{ patronal_certificates : "sintético"
```

## 6. Seguridad a nivel de fila (ADR-0017)

- DIKE fija el contexto transaccional al introducir operaciones de propietario, a partir de la sesión validada, nunca de datos suministrados por el cliente.
- Antes de la Puerta B: `ENABLE` y `FORCE ROW LEVEL SECURITY` sobre tablas de propietario; `USING` y `WITH CHECK` comprueban identidad válida, caso visible y no eliminado, también a través de las claves de las tablas hijas. Contexto ausente o vacío deniega acceso. Lectura pública de escenarios se mantiene separada de resultados privados.
- La API se conecta con un rol sin `BYPASSRLS`. Las migraciones usan un rol propietario distinto.

## 7. Retención y purga (ADR-0020)
| Dato | Retención | Mecanismo |
|---|---|---|
| Expediente eliminado y dependientes | Dentro de 30 días (provisional) | Purga en cascada; registro independiente para restauración |
| Sesiones expiradas o revocadas | 7 días | Purga |
| Intentos de login | 24 h | Purga |
| Invitaciones expiradas | 30 días | Purga |
| Bitácora de auditoría | A definir (jurídico) | Solo inserción; contiene identificadores sin contenido |
| Importaciones y errores | Mientras exista la fuente | — |

## 8. Datos sintéticos de semilla (MNEMOSYNE)
- Generador con semilla fija versionada en `research/synthetic/`.
- Directorio: hasta 100 000 sociedades `SYN##########` «EMPRESA SINTÉTICA NNNNNN S.A.» para RNF-04.
- Expedientes de demostración asociados a cuentas de demo.
- Certificados patronales sintéticos que cubren los cuatro estados.
- Escenarios APOLLO S01 a S15 (RESEARCH-METHODOLOGY §5).

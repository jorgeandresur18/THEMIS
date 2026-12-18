# ADR-0023: Importación atómica de lotes del canal C en el dominio B (HER-05)

- **Estado:** **Propuesto, revisión 4** (T-01 a T-11 de 024-D.5 atendidos en 024-D.6.1). Ajustado en 024-D.6 por R-01 y R-02 del dictamen 024-D.5. Su aceptación queda autorizada (024-D.6) en cuanto una sesión independiente coteje R-01 y R-02. Redactado en PROMPT 024-D.2 y remediado en 024-D.4 (TRABAJO, 2026-12-18) tras el dictamen independiente 024-D.3 (no versionado), por autorización expresa del responsable. **No está aceptado:** requiere verificación focalizada y aceptación expresa. No autoriza HER-05, migraciones, servicios, dependencias ni datos.
- **Ámbito:** exclusivamente R0/S0 y datos sintéticos. Puertas B y B-R cerradas.
- **Fecha:** 2026-12-18.
- **Decisores:** Ing. Jorge Andrés Urgilés (responsable). Redactado con asistencia de IA.
- **Requisitos relacionados:**
  - RF-31, RF-33, RF-34 (parcial), RF-35, RF-36/RB-21 (respaldos); RNF-16, RNF-18, RNF-22; PA-18 (mecanismo).
  - Protocolo MNE-05: RL-01, RL-03, RL-04, RL-07, PA′-2 a PA′-5, PA′-11, PA′-13; §12.3; PP-03 (provisional).
  - Diccionario MNE-06 §2.2 y §8, con los complementos S0 v0.3 y [S0 v0.4](../MNEMOSYNE-S0-v0.4-BATCH-COUNTERS-ADDENDUM.md) (en revisión).
  - Compromiso O-1 del [acta de cierre de HER-04](../HERMES-HER-04-CLOSURE.md) §7.
- **Relación con otros ADR:**
  - **Sustituye parcialmente a [ADR-0021](0021-almacenamiento-cientifico-independiente.md)** y a **[ADR-0022](0022-armonizacion-contadores-admision.md)** solo en los puntos de §2. Sus textos aceptados **no se modifican**.
  - Respeta ADR-0008, ADR-0010, ADR-0012 (sin rutas en HER-05), ADR-0014, ADR-0020 y la [precisión AC-10](../HERMES-AC-10-PLPGSQL-PRECISION.md) (ninguna extensión nueva).

## Contexto

HER-04 quedó cerrado técnicamente para R0/S0 (024-C.17) y dejó condicionados a HER-05 el lote de AC-07, AC22-09, la prueba 26 y la casilla de versión de CNT-13. ADR-0021 §7.6 fijó solo el esqueleto de `admit_batch()`. En 024-D.2 el responsable aprobó la opción D (CNT-19) y las decisiones DA-01 a DA-09. El dictamen 024-D.3 señaló seis bloqueantes, resueltos en 024-D.4 como sigue:
- B-01: comprobación previa de capacidad sin contabilización;
- B-02: niveles de procesamiento armonizados con LIM-01;
- B-03: O-1 incluido en HER-05;
- B-04: entorno compatible con `r0001` y prueba de recuperación histórica;
- B-05: inventario exhaustivo;
- B-06: divergencias con MNE-08 y transformación reproducible.

También atiende sus observaciones.

## Alcance

| Incluido | Excluido |
|---|---|
| Importación de archivos sintéticos conformes al diccionario (canal C, D-17) mediante un comando local, con simulación previa | CSV de formularios externos (fuente pendiente de evaluación de tercero) |
| `themis.research.intake` y el adaptador de almacenamiento de lotes | Rutas HTTP, OpenAPI y consumo por `api` o `web` (HER-06) |
| Funciones `batch_status()`, `batch_capacity()` y `admit_batch()`; tabla `admission.batches`; rol `research_importer`; eventos de bitácora de lotes | Retiro (MNE-11), instantáneas y T-14 (MNE-09), CNT-08 (MNE-09) |
| Contadores CNT-13 (casilla residual), CNT-19 y CNT-20 | Cambios en la admisión individual, el versionado o el diario |
| Diseño de `r0002`, entorno compatible con `r0001` y parametrización O-1 | Ejecución de migraciones |

## Decisión

### 1. Decisiones incorporadas

| ID | Decisión | Dónde |
|---|---|---|
| DA-01 | Rol importador independiente con privilegios mínimos | §7 |
| DA-02 | Importación atómica | §3, §5 |
| DA-03 | Atribución expresa de contadores ante el rechazo, sin unidades ambiguas | §3 (CNT-20) |
| DA-04 | Consentimiento sintético explícito por respuesta | §6 |
| DA-05 | Idempotencia de lotes admitidos | §3 (L1), §4 |
| DA-06 | Manifiesto obligatorio y verificación de integridad | §6 |
| DA-07 | Rechazo de columnas identificativas | §6 |
| DA-08 | Errores sin valores recibidos | §6.4 |
| DA-09 | Separación estricta de los dominios A y B | §8 |
| B-01 (DC4-09) | Comprobación previa de capacidad sin contabilización, con el mismo bloqueo; decisión e incrementos solo en `admit_batch()` | §5 |
| B-02 (DC4-10) | Lectura de bytes para la integridad distinta de la interpretación de respuestas, armonizada con LIM-01 | §5.3 |
| B-03 | O-1 en HER-05, sin destruir ni modificar evidencias existentes | §12 |
| B-04 | Opción A: entorno compatible con `r0001` y prueba de recuperación histórica | §11 |
| B-05 | Inventario exhaustivo de artefactos | Paquete, §3 |
| B-06 | Divergencias con MNE-08 (DV-01 a DV-13) y transformación reproducible | S0 v0.4 §9 |

Rigen además DC4-01 a DC4-12 del complemento S0 v0.4.

### 2. Puntos de ADR-0021 y ADR-0022 afectados

| PCB | Punto | Tipo | Contenido |
|---|---|---|---|
| PCB-01 | ADR-0021 §7.6 completo | **Sustituye** | §3 a §5 |
| PCB-02 | ADR-0021 §7.5, fila CNT-08 | **Sustituye** | CNT-08 en MNE-09 |
| PCB-03 | ADR-0021 §9, fila `research_app` («y, cuando se autoricen, las funciones de HER-05») | **Sustituye** | Funciones de lotes exclusivas de `research_importer` |
| PCB-04 | ADR-0021 §3, fila `intake/` | **Complementa** | §8 |
| PCB-05 | ADR-0022 §6 y AC22-05 | **Sustituye** la lista | CNT-01, CNT-01c, CNT-02 a CNT-13, CNT-16, CNT-17, **CNT-19**, **CNT-20**; CNT-18 sigue sin existir |
| PCB-06 | ADR-0022 §6 (casilla de CNT-13) | **Resuelve** | Casilla residual para CNT-13, CNT-19 y CNT-20 |
| PCB-07 | ADR-0022 AC22-09 | **Sustituye** | AC23-03 |
| PCB-08 | ADR-0021 AC-07 (lotes) y prueba 26 | **Complementa** | AC23-04, AC23-05, prueba 26′ |
| PCB-09 | ADR-0021 AC-04, AC-15, pruebas 4, 5 y 8 | **Complementa** | AC23-08 |
| PCB-10 | ADR-0021 §10 (lista cerrada de columnas) | **Complementa** | Columnas de `admission.batches` |
| PCB-11 | ADR-0021 anexo C.3 (V-03) y ADR-0022 §7 | **Complementa** | §13 |
| PCB-12 | ADR-0021 §9, bitácora («la admisión individual no genera eventos por respuesta») | **Complementa** | La admisión individual sigue sin eventos; cada **decisión contabilizada de lote** genera un evento (§9) |
| PCB-13 | ADR-0021 §8.4 y §9 (respaldos) | **Complementa** | Entorno compatible con `r0001` y recuperación histórica (§11); parametrización de evidencias (§12) |

**Sin cambios:** el resto de ADR-0021 y ADR-0022, en particular la matriz de admisión individual, AV-01 a AV-08, ASIM-B, I-01 a I-06, el invariante §7.7, «K02 solo en el éxito», los roles existentes, el diario, A-1, A-2, P-AC10-01 a 03, V-01 y DH4-01 a DH4-08.

### 3. Matriz y invariantes

Se adopta la matriz L0 a L10 del complemento S0 v0.4 §6. **Solo `admit_batch()` decide e incrementa contadores**; las comprobaciones previas nunca cuentan ni cambian el estado.

| Orden | Resultado | Lo evalúa | Contador |
|---|---|---|---|
| L0 | `manifest_rejected` | `intake`, antes de abrir la transacción | Ninguno |
| L1 | `already_admitted` | Base | Ninguno |
| L2, L3, L6 | Cierre, vencimiento, límite | Base | CNT-19 |
| L4, L5 | `not_open`, `paused` | Base | Ninguno |
| L7 | `invalid` (estructura) | `intake` (veredicto) y base (versión, código de lote, recuento) | CNT-20 |
| L8 | `capacity` | Base | CNT-13 |
| L9 | `invalid` (contenido) | `intake` (veredicto) y base (§10) | CNT-20 |
| L10 | `admitted` | Base | CNT-06 + únicas; CNT-07 + descartadas |

**Atribución invariante:** el resultado depende solo del archivo, su manifiesto, el estado de la campaña y el instante tomado por `admit_batch()` tras el bloqueo, nunca de la capa que detecta el defecto.

| ID | Invariante |
|---|---|
| IB-01 | Cada transacción de importación contiene **como máximo una decisión** (§5.4). Una decisión de rechazo incrementa como máximo un contador en una unidad. |
| IB-02 | Un lote admitido incrementa CNT-06 exactamente en las filas guardadas y CNT-07 exactamente en las descartadas; ningún otro contador. |
| IB-03 | Ningún resultado distinto de `admitted` guarda respuestas, huellas de K02, huella de lote ni código de lote. |
| IB-04 | `already_admitted`, `not_open`, `paused`, `manifest_rejected`, `retry_required`, las comprobaciones previas y las simulaciones no modifican contadores, estado, tablas ni bitácora. |
| IB-05 | `C_g ≤ 500`; se conserva el invariante §7.7 de ADR-0021. |
| IB-06 | Si la comprobación previa determina L1 a L6, la base no recibe cabecera ni filas. Si determina `capacity`, la base recibe solo huellas de K02. |
| IB-07 | Por campaña y versión, `Σ admitted_rows` y `Σ duplicate_rows` de `admission.batches` son la parte del canal C de CNT-06 y CNT-07 (S0 v0.4, PL-CH2). |

### 4. Almacenamiento

**`admission.batches`** (solo lotes admitidos; DC4-05): `campaign`, `batch_code`, `file_digest` (32 bytes), `instrument_version`, `declared_rows` (1 a 1 000), `admitted_rows`, `duplicate_rows`, `actor` (`session_user`) y `dataset_kind`. Restricciones:
- `PRIMARY KEY (campaign, batch_code)` y `UNIQUE (campaign, file_digest)`;
- FK a `admission.campaign_versions`;
- `admitted_rows + duplicate_rows = declared_rows`;
- inmutable mediante `instrument.no_mutation()`.

**Sin marca temporal ni posiciones**, y sin columna que enlace con `corpus.responses`. Esto **no impide** la correlación por metadatos de transacción (§9.2).

**Contadores:** se sustituyen las restricciones de dominio y de casilla residual de `admission.counters` (PCB-05, PCB-06).

**Bitácora:** se amplía el dominio de `audit.events.action` con `admit_batch`, `reject_batch_closed`, `reject_batch_capacity` y `reject_batch_invalid` (§9).

### 5. Funciones y secuencia

Todas son `SECURITY DEFINER`, con `search_path = pg_catalog`, nombres con esquema y `READ COMMITTED` obligatorio, y toman `SELECT … FOR UPDATE` sobre la campaña. Ese bloqueo es el mismo de la admisión individual y se mantiene hasta el final de la transacción.

#### 5.1 Comprobaciones previas (sin contabilización)

| Función | Entrada | Evalúa | Devuelve | Efectos |
|---|---|---|---|---|
| `admission.batch_status(campaign, file_digest, batch_code, instrument_version)` | Datos del manifiesto (N0) | L1 a L6 y las causas de L7 evaluables en N0: E-01 y E-04 (R-01) | El resultado previsto de esas filas (`already_admitted`, `closed_limit`, `closed_deadline`, `closed_early`, `deadline`, `not_open`, `paused`, `limit` o `invalid`) o `proceed` | **Ninguno**, salvo el bloqueo |
| `admission.batch_capacity(campaign, file_digest, batch_code, instrument_version, k02_digests)` | Huellas de K02 (N2) | Lo mismo que `batch_status`, más L8 | Los de `batch_status`, `capacity` o `fits` | **Ninguno**, salvo el bloqueo |

En la tabla y en §5.3, «`reject`» designa cualquier resultado previsto de L2 a L6. Las funciones devuelven el resultado concreto, para que la simulación pueda informarlo (corrección menor de la implementación, 024-D.6).

No transicionan la campaña aunque el plazo haya vencido: la transición la hace solo la decisión.

#### 5.2 Decisión: `admission.admit_batch(...)`

Parámetros: `campaign`, `batch_code`, `file_digest`, `instrument_version`, `declared_rows`, `rows` (JSON o nulo), `structure_ok` (booleano o nulo) y `content_ok` (booleano o nulo).

- Toma su propio `t` tras el bloqueo y aplica L1 a L10 completos. Es la **única** que incrementa contadores, transiciona la campaña, inserta filas y escribe la bitácora de lotes.
- `rows`: arreglo de hasta 1 000 objetos con `k02_digest` y, si `content_ok` es verdadero, `consent_affirmed`, `consent_version`, `instrument_version` y `answers`. Si `content_ok` es falso o nulo, cada objeto contiene **solo** `k02_digest`.
- **Resultados de coherencia:** si los datos recibidos no permiten llegar a la fila que corresponde según el estado actual, devuelve `retry_required` sin efectos (NC-09). Por ejemplo:
  - `rows` nulo con una campaña que ya no rechaza;
  - `content_ok` nulo con un lote que ya cabe.
- En L10 inserta las respuestas (con `quality_flags` calculado igual que en la vía individual) y las huellas de K02 únicas, incrementa CNT-06 y CNT-07, registra el lote, escribe `admit_batch` en la bitácora y cierra por límite si `C_g` llega a 500.
- Devuelve el resultado y, si se admite, `admitted_rows` y `duplicate_rows`. Nunca devuelve huellas ni valores.

#### 5.3 Secuencia obligatoria de `intake` y niveles de procesamiento

| Paso | Acción | Nivel máximo alcanzado |
|---|---|---|
| 1 | L0: manifiesto y huella y tamaño del archivo | N0 |
| 2 | Abrir **una** transacción como `research_importer`, fijar límites locales (§5.5) y llamar a `batch_status` | N0 |
| 3 | `already_admitted` → confirmar. `reject` o `invalid` → `admit_batch` con `rows` y `structure_ok` nulos, que decide L1 a L6 o E-01/E-04 y cuenta; confirmar. **El CSV no se abre** | N0 |
| 4 | `proceed` → N1: cabecera, comparación con la lista de permitidas y con `columns` del manifiesto, recuento y forma (R-01). Si falla → `admit_batch` con `structure_ok = false`; confirmar | N1 |
| 5 | N2: huellas de K02; `batch_capacity`. `capacity` → `admit_batch` con solo huellas de K02 y `content_ok` nulo; confirmar | N2 |
| 6 | `fits` → N3: validación con la versión anclada; `admit_batch` con `content_ok`; confirmar | N3 |

- **DC4-06 y DC4-09 se cumplen por construcción**: el analizador N1 no se invoca tras `reject`, y el validador N3 no se invoca tras `capacity` (AC23-11).
- **LIM-01:** con el bloqueo retenido, solo el paso del tiempo puede cambiar el resultado entre los pasos 2 y 6. Si vence el plazo, `admit_batch` decide L3 y cuenta CNT-19. El lote puede haber llegado a N3; nada se guarda. Queda acotado por `transaction_timeout`. Provisional hasta PP-03.

#### 5.4 Una sola decisión por transacción

- `admit_batch` comprueba si en la transacción ya existe la tabla temporal `pg_temp.themis_batch_decision`. Si existe, **lanza una excepción**, que revierte toda la transacción. Si no existe, la crea con `ON COMMIT DROP`.
- Cualquier intento de crear antes ese objeto provoca la misma excepción: el mecanismo falla cerrado y no persiste nada.
- `intake` además estructura la transacción para una sola llamada.
- **Verificación obligatoria en CASA** (SYN-C4-44). Si PostgreSQL 17.12 no permitiera este mecanismo dentro de una función `SECURITY DEFINER` con `search_path` fijo, se sustituirá por otro equivalente sin metadatos persistentes, sometido a la misma prueba, antes del cierre.

#### 5.5 Límites

| Límite | Valor | Dónde |
|---|---|---|
| Archivo | 2 MiB | L0 |
| Manifiesto | 16 KiB | L0 |
| Filas | 1 000 | L0 y L7 (`admit_batch` rechaza además `rows` de longitud distinta de `declared_rows`) |
| `lock_timeout` | 5 s | Configuración del rol en el arranque y `SET LOCAL` en `intake` |
| `statement_timeout` | 30 s | Igual |
| `idle_in_transaction_session_timeout` | 30 s | Igual |
| `transaction_timeout` (PostgreSQL 17) | 120 s | Igual |

Los límites de tiempo son **controles de recursos, no de seguridad**: la propia sesión puede cambiarlos. Su agotamiento es un error interno que revierte todo (NC-04).

#### 5.6 Simulación previa (DC4-11)

Ejecuta los pasos 1 a 6 **sin llamar a `admit_batch`**, calcula el resultado previsto y revierte la transacción. No incrementa contadores, no transiciona, no escribe la bitácora y no conserva nada (AC23-15).

### 6. `intake`

- **Manifiesto (DA-06):** restricciones del complemento S0 v0.4 §5.1. Se lee con un analizador JSON que rechaza claves duplicadas y valores no finitos.
- **Anclajes autorizados (T-05).** `intake` solo valida con una versión que supere estas cuatro comprobaciones:
  1. **Archivo de anclajes del repositorio.** `scripts/research/import_batch.py` lee solo `docs/HERMES-RESEARCH-ANCHORS.json`, montado de solo lectura en `/research/anchors.json`, mediante `load_inventory_manifest`. Esa función rechaza claves duplicadas y exige que cada anclaje coincida con la carga reproducida por el inventario fijado en el código. El comando no acepta anclajes ni instrumentos de prueba.
  2. **Compuerta previa.** El servicio `research-import` depende de `research-gate`, que verifica la base frente a esos anclajes, la revisión `r0002_batch_intake` y las extensiones antes de cualquier importación. Debe ejecutarse **sin** `--no-deps`.
  3. **Resolución en la base.** `AnchoredVersions` lee `instrument.approved_versions` como `research_importer`. Solo acepta una versión aprobada, de tipo instrumento y anclada, cuya huella recalculada coincida con el anclaje, cuya carga sea canónica y cuyas reglas sean representables.
  4. **Sin vuelta atrás.** Cualquier otro caso deja la versión sin resolver y el lote se rechaza por E-01, sin recurrir a S0 v0.2.
- **Huella de K02 (T-04):** `intake.parser.k02_digest` es SHA-256 de los bytes ASCII de K02, la misma función que `storage/submissions.py`. Una prueba unitaria lo comprueba frente a la vía individual.
- **Columnas (DA-07):** lista de permitidas de PL-C1. No se usa una lista de denegación heurística.
- **Consentimiento (DA-04):** PL-C3, sin normalización ni imputación.
- **Errores (DA-08):** el informe contiene solo resultado, regla, posición de fila y ordinal de columna. Nunca contiene valores, nombres de columnas no admitidas, la versión no reconocida, K02, consentimientos, la huella ni el nombre o la ruta del archivo. Se emite por la salida del comando y no se persiste.

### 7. Rol `research_importer` (DA-01)

| Aspecto | Regla |
|---|---|
| Creación | En `init-research.sh`: `LOGIN`, `NOINHERIT`, sin `CREATEDB`, `CREATEROLE` ni `BYPASSRLS`, sin pertenencia a otros roles; límites de §5.5 con `ALTER ROLE … SET` |
| `CONNECT` | Solo en `themis_research_test`. En el clúster de restauración el rol existe sin `CONNECT` (`allow_app=false`). **T-03:** esto se verifica en el destino de restauración (`pg_archive.py`, `PostgresRestoreTarget`; `check_archive.ps1`, E09), nunca en la migración `r0002`, porque en el clúster de prueba no existe `themis_research_restore` |
| Permisos | `USAGE` en `admission` e `instrument`; `SELECT` sobre `instrument.approved_versions`; `EXECUTE` solo sobre `batch_status`, `batch_capacity` y `admit_batch` |
| Prohibido | Privilegios de tabla en `corpus`, `admission`, `audit`, `withdrawal`, `snapshot`, `aggregate` y `ops`; `admit`, `reject_invalid`, `record_event` y funciones de operador o aprobador |
| `research_app` | Sin `EXECUTE` sobre funciones de lotes |
| Credenciales | Solo en el servicio local de importación (`RESEARCH_DB_IMPORTER_PASSWORD`, desechable); nunca en `api` ni en `web` |

### 8. Código y separación de dominios (DA-09)

| Ruta | Contenido | Reglas |
|---|---|---|
| `research/intake/manifest.py` | L0 | Solo biblioteca estándar |
| `research/intake/parser.py` | N1 y N2 | Solo biblioteca estándar |
| `research/intake/validation.py` | N3 con la versión anclada | Usa `research.domain` |
| `research/intake/report.py` | Informe sin valores | Solo biblioteca estándar |
| `research/intake/service.py` | Secuencia de §5.3 y simulación | Usa `research.storage` |
| `research/storage/batches.py` | Llamadas a las tres funciones | Como `storage` |
| `scripts/research/import_batch.py` | Comando local (`--dry-run`) | Credenciales de `research_importer` |

Los módulos `research/*` cuelgan de `apps/api/src/themis/`. `intake` no importa `themis.hermes`, `dike`, `apollo` ni el acceso a datos de `core`; ningún paquete del dominio A importa `intake`; no se reutiliza `themis.hermes.imports`; no hay dependencias nuevas.

### 9. Auditoría y minimización

#### 9.1 Eventos de bitácora de lotes

| Decisión | Acción | `object_code` | Otros campos |
|---|---|---|---|
| L10 | `admit_batch` | `batch_code` | `actor`, `occurred_at` |
| L2, L3, L6 | `reject_batch_closed` | Campaña | Igual |
| L8 | `reject_batch_capacity` | Campaña | Igual |
| L7, L9 | `reject_batch_invalid` | Campaña | Igual |

- **Se registra:** cada operación privilegiada que cambia el estado del almacenamiento, en la misma transacción (ADR-0021 AC-12).
- **No se registran** huellas de archivo o de K02, versiones no reconocidas, consentimientos, valores, número de filas ni el código de un lote rechazado (DC4-05).
- **Sin evento:** L0, L1, L4, L5, `retry_required`, comprobaciones previas y simulaciones, porque no cambian nada (IB-04).
- La admisión individual sigue sin eventos (ADR-0021 §9).

#### 9.2 Riesgo residual de correlación por metadatos transaccionales

- **Lote:** las filas de un lote admitido, sus huellas de K02, el registro de `admission.batches` y el evento `admit_batch` se escriben en la misma transacción. Comparten `xmin` y quedan físicamente contiguos. Quien pueda leer directamente las tablas puede saber qué respuestas llegaron juntas, en qué lote y cuándo (por la hora del evento):
  - `research_owner` y `research_migrator`;
  - `research_backup`, por `pg_read_all_data`;
  - el superusuario de arranque.
- **Envíos individuales:** su `xmin` también es correlativo con su orden de admisión (ADR-0021 §6.1).
- **Mitigaciones vigentes:**
  - `research_app`, `research_importer` y `research_analyst` no leen esas tablas;
  - `track_commit_timestamp = off` (AC-09);
  - las instantáneas y exportaciones no usan `ctid` ni `xmin` (AC-25, MNE-09).
- **Lo que la restauración no mitiga (T-08):**
  - La restauración lógica asigna identificadores de transacción nuevos, pero **no es una garantía de anonimato**.
  - El volcado y la restauración conservan en la práctica el orden de las filas, de modo que **la proximidad física de las filas de un lote puede sobrevivir** en el destino restaurado y en los respaldos sucesivos.
- **No mitigado en R0:** el orden físico (en el origen y en los restaurados) y el `xmin` en el clúster de origen. Se declara y **debe revisarse antes de R1**. La hora del evento de bitácora es de importación, no de respuesta.

### 10. Garantías reales de PostgreSQL (corrige la revisión 1)

| La base **verifica** en `admit_batch` | La base **no verifica** (depende de `intake`) |
|---|---|
| Estado, plazo y límite de la campaña bajo bloqueo, con `clock_timestamp()` | Que la huella recibida sea la del archivo; la base no ve el archivo |
| Versión del lote reconocida, admitida y aprobada | Manifiesto, cabecera, codificación y estructura del CSV |
| Por fila: versión igual a la del lote; `consent_affirmed` verdadero; consentimiento admitido para la versión | Que `consent_affirmed` proceda de una afirmación explícita en el archivo |
| Que `answers` sea un objeto JSON y que sus **claves de primer nivel** pertenezcan a la versión | **Valores**: códigos admitidos, saltos, reglas de V13, coherencia de cantón, unidades especiales, estados (RL-04 sobre valores) |
| Longitud de 32 bytes de cada huella de K02; unicidad de K02 por campaña | Formato de K02 antes de calcular su huella |
| Unicidad de lote por huella y por código; `rows` igual a `declared_rows` y como máximo 1 000 | Veracidad de `structure_ok` y `content_ok` |
| `dataset_kind = 'synthetic'` y prefijo `SYN` (dominios) | — |

- **Consecuencia:** un titular de la credencial del importador que eluda `intake` puede guardar filas con valores inválidos pero con claves válidas, o eludir la idempotencia declarando otra huella. Es el mismo modelo de confianza que HER-04 aplica a `research_app` con `admit()`. Se mitiga con el confinamiento de la credencial (§7) y se declara (§13).
- **Concurrencia (precisión):**
  - En `READ COMMITTED` cada sentencia de PL/pgSQL toma una instantánea nueva, de modo que, tras obtener el bloqueo, las consultas ven lo confirmado por la transacción anterior en el orden del bloqueo.
  - Las restricciones `UNIQUE` son una defensa adicional, no el mecanismo de orden.
  - `FOR UPDATE` no impide lecturas sin bloqueo: las funciones previas y la decisión deben releer tras bloquear.

### 11. Entorno compatible con `r0001` y reversibilidad (B-04, opción A)

**Implementación en dos etapas.** El código de `54473a3` fija los nombres de los volúmenes de evidencia, y en CASA esos nombres ya pertenecen a la evidencia de HER-04. Por eso ese código no puede generar ni restaurar respaldos nuevos sin tocar la evidencia existente. HER-05 se implementa en dos etapas:
- **E1:** solo la parametrización O-1 (§12) sobre el esquema `r0001`, con la regresión A-2 completa. El commit de E1 es el **entorno compatible con `r0001`**.
- **E2:** `r0002` y la importación.

| Elemento | Identificación que se conserva |
|---|---|
| Código | **Commit de E1** (`r0001` con evidencias parametrizadas), que desciende de `54473a3fc85bc873e400ace7e224c9984ec421bc` (cierre de HER-04; mismo código que `2a83dac`). El formato de volcado, manifiesto y diario no cambia entre `54473a3` y E1 |
| Dependencias | `apps/api/uv.lock` en ese commit, identificado por su SHA-256 |
| PostgreSQL | `postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67` (17.12), que no se elimina del equipo CASA |
| Imagen de ejecución | La imagen `themis-api:test` vigente en CASA. Antes de cualquier construcción de HER-05 se etiqueta además como `themis-api:her04-r0` y se registra su identificador; HER-05 construye con otra etiqueta y no sobrescribe esa |
| Python | 3.13.18 (imagen) y 3.12.0 (local de CASA), como en el acta de HER-04 |

- **Clústeres `r0001` existentes:** el rol importador lo crea el arranque de E2 solo en clústeres nuevos. Para actualizar un clúster `r0001` existente, el superusuario de arranque ejecuta antes un guion de E2 que crea el rol con los atributos de §7. Sin ese paso, `r0002` falla cerrado.
- **Reversibilidad:** `r0002` no tiene degradación. La reversión consiste en restaurar, con el entorno E1, el **respaldo previo a la migración** (B0), tomado con A-2. Se pierden los datos sintéticos posteriores a B0.
- **Recuperación histórica (prueba PRH, obligatoria para el cierre de HER-05):** ver el paquete, §5.3.
- **Alcance de lo demostrado (T-11):**
  - **Demostrado por PRH (PRH-1 a PRH-6):** la recuperación, con el entorno E1, de respaldos `r0001` **creados en la propia prueba**, y su rechazo por E2 sin tocar el destino.
  - **Solo inferido:** que los respaldos `r0001` anteriores (los de HER-04) son recuperables con E1. Se basa en que el formato de volcado, manifiesto y diario no cambia entre `54473a3` y E1 (la única diferencia son los nombres de evidencia, que son parámetros) y en la verificación de solo lectura de su integridad (PRH-7). **Esos respaldos no se restauran**, para no tocar la evidencia de HER-04.
  - Demostrar también su recuperabilidad exigiría una autorización específica para restaurarlos en destinos propios.
- El entorno se conserva mientras existan respaldos `r0001` (plazo final ligado a D-24).

### 12. Parametrización de evidencias (B-03, O-1)

- Nombres de volúmenes de evidencia, entorno, proyecto de origen y prefijo de destinos **parametrizados**, con valores por omisión iguales a los actuales. Afecta a `pg_archive.py`, `archive.py`, `compose.archive.yaml`, `check_archive.ps1`, `check_gate.ps1` y `check_domain_separation.ps1`.
- **Comprobación previa obligatoria** en `check_archive.ps1`: si existe **cualquiera** de los recursos que va a crear, iniciar, detener o eliminar (volúmenes, proyectos o contenedores), se aborta **antes de actuar**.
- **Se retira `-ResetEvidence`**: ningún script elimina volúmenes que no haya creado en la misma ejecución. Esos volúmenes se etiquetan con `themis.evidence.run` y solo se eliminan los que llevan la etiqueta de esa ejecución.
- **El entorno ajeno de F08 se deriva del parámetro.** Ya no se usa el literal `SYN-CASA-HER05`, que colisionaría con el entorno de HER-05.
- **Evidencias de HER-04 intactas:** antes y después de las pruebas de HER-05 se inventarían en modo de solo lectura los volúmenes y proyectos existentes (nombre, etiquetas y huella del contenido montado `:ro`) y deben coincidir (H5-17).

### 13. Riesgo residual (complementa V-03 y ADR-0022 §7)

- `research_importer` puede:
  - inflar CNT-07 (lotes), CNT-13, CNT-19 y CNT-20;
  - guardar valores inválidos con claves válidas eludiendo `intake` (§10);
  - eludir la idempotencia con huellas falsas.

  No puede reducir contadores, crear códigos ni superar `C_g = 500`.
- LIM-01 (§5.3), acotado por `transaction_timeout` y provisional hasta PP-03.
- Correlación transaccional (§9.2).
- Una reexportación con otra huella y otro código no duplica respuestas (K02), pero incrementa CNT-07.

## Criterios de aceptación verificables

| ID | Sustituye o complementa | Criterio |
|---|---|---|
| AC23-01 | AC-23, AC22-01 | Cada fila L0 a L10 produce exactamente el resultado, contador, persistencia, transición y evento indicados. |
| AC23-02 | Sustituye AC22-05 | Solo existen los códigos de PCB-05; CNT-18 u otro se rechaza; CNT-06 nunca residual; CNT-13, 19 y 20 admiten la casilla residual. |
| AC23-03 | Sustituye AC22-09 | Lote con la campaña cerrada en la comprobación previa: CNT-19 +1 por la decisión y la base no recibe cabecera ni filas. |
| AC23-04 | AC-07 | Concurrencia de envíos y lotes cerca de 500: `C_g ≤ 500`; IB-01, IB-02 y §7.7. |
| AC23-05 | Prueba 26 | Lote que excede la capacidad: nada se guarda; CNT-13 +1 (26′). |
| AC23-06 | RF-33, PA-18 (mecanismo) | Reimportación de un lote admitido: `already_admitted` sin cambios, también cerrada la campaña y en simultaneidad. |
| AC23-07 | DC4-05 | Tras un rechazo, ni la huella, ni el código de lote, ni las K02 aparecen en la base, la bitácora ni los registros. |
| AC23-08 | AC-04, AC-15 | Matriz rol × función y privilegios de §7. |
| AC23-09 | DA-07, DA-08 | Identificativas, K01, M02 y marcas temporales rechazan el lote; informe y registros sin valores ni nombres no admitidos. |
| AC23-10 | DA-04 | Una fila sin `consent_affirmed = yes` exacto o con consentimiento no admitido → CNT-20; nunca se imputa. |
| AC23-11 | DC4-06, DC4-09 | Con `reject`, el analizador N1 no se invoca; con `capacity`, el validador N3 no se invoca (verificable sin base de datos). |
| AC23-12 | Separación | Arquitectura ampliada a `intake`; lista cerrada de columnas con `admission.batches`, sin columnas de tiempo. |
| AC23-13 | AC-24 | Un error interno en `admit_batch` no deja filas, huellas, lote, incrementos ni eventos. |
| AC23-14 | IB-01 | Una segunda decisión en la misma transacción revierte la transacción entera. |
| AC23-15 | DC4-11 | Las simulaciones y comprobaciones previas no cambian contadores, estado, tablas ni bitácora. |
| AC23-16 | IB-07, PL-CH1 | La distinción por canal es exacta y la deduplicación entre canales se cumple. |
| AC23-17 | §9 | Bitácora conforme a §9.1, sin datos prohibidos. |
| AC23-18 | §11 | PRH superada. |
| AC23-19 | §12 | Las pruebas de HER-05 se ejecutan con recursos propios y las evidencias de HER-04 quedan intactas. |

## Pruebas negativas

- **26′.** Lote que excede la capacidad: nada se guarda; CNT-13 +1 en la casilla de PL-06.
- **N23-01.** `research_app`, `research_operator`, `research_approver`, `research_analyst` y `research_backup` llamando a las funciones de lotes: rechazo.
- **N23-02.** `research_importer` con acceso directo a tablas o llamando a `admit()`, `reject_invalid()`, `record_event()` u operaciones: rechazo.
- **N23-03.** `UPDATE` o `DELETE` sobre `admission.batches`: rechazo.
- **N23-04.** Datos insuficientes para el estado actual: `retry_required`, sin efectos.
- **N23-05.** Claves de `answers` ajenas a la versión con `content_ok` verdadero: CNT-20.
- **N23-06.** Búsqueda de huellas de lotes rechazados, sus K02, `SYN-CONS-Z` y versiones no reconocidas en la base, la bitácora y los registros: ninguna.
- **N23-07.** `research_importer` conectando a la base de restauración: rechazo.
- **N23-08.** Restaurar un volcado `r0001` con el código de `r0002`: se niega y el destino queda vacío.
- **N23-09.** `check_archive.ps1` con nombres que ya existen: aborta antes de actuar.

## Alternativas consideradas

| Alternativa | Motivo de descarte |
|---|---|
| Admisión parcial (como el oráculo MNE-08) | Contradice DA-02 |
| CNT-09 por filas en lugar de CNT-20 | Unidad ambigua |
| Comprobaciones previas que cuentan | Doble conteo; rompe IB-01 |
| Capacidad evaluada solo en la decisión | Obliga a interpretar respuestas de lotes que no caben (B-01) |
| Comprobaciones previas sin bloqueo | Amplía LIM-01 a cierres por envíos concurrentes |
| Funciones de lotes para `research_app` | Contradice DA-01 |
| Cierre antes que reimportación | Contaría como rechazado un lote admitido |
| Sin bitácora de lotes (revisión 1) | Deja sin traza operaciones privilegiadas (024-D.3) |
| Bitácora con huellas o recuentos | Innecesario; añade correlación |
| Degradación de `r0002` | Riesgo sobre datos; la reversión por B0 es verificable (B-04) |

## Consecuencias

- **Positivas:**
  - resuelve PROP-CNT-03 y la casilla de CNT-13;
  - PA′-3 a PA′-5 en el canal C;
  - idempotencia;
  - credenciales separadas;
  - minimización por niveles;
  - auditoría sin datos de participantes;
  - recuperación histórica verificable;
  - evidencias reproducibles sin destruir las anteriores.
- **Negativas:**
  - modifica artefactos cerrados de HER-04 (paquete, §3);
  - un lote se rechaza entero por una fila;
  - aumenta el riesgo residual de inflado;
  - mantener el entorno `r0001` tiene un coste.
- **Neutras:** sin cambios en `C_g`, denominadores, admisión individual ni diario.

## Condiciones para implementar

1. Cotejo independiente de R-01 y R-02 sobre esta revisión y la del complemento (024-D.6).
2. Aceptación expresa del complemento y, aparte, de este ADR. Queda autorizada en cuanto se coteje la condición 1.
3. Autorización expresa de HER-05 que enumere los artefactos del paquete §3. **Concedida en 024-D.6.**
4. Entorno de TRABAJO (T-09): Python 3.13.17 en `%LOCALAPPDATA%\THEMIS\venv-py313`, con las dependencias de `uv.lock`. Lo instaló la sesión de redacción, no la verificación 024-D.3, por autorización expresa del responsable comunicada junto con el prompt 024-D.3 (registro ENV-T, que se conserva). CASA: PostgreSQL 17.12, la imagen fijada y el entorno `r0001` conservado (§11).
5. Al aceptarse, registrar en `docs/adr/README.md` las sustituciones parciales. **No se edita el índice en 024-D.4.**

## Validación pendiente

- Verificación y aceptación (condiciones 1 y 2).
- PP-03 (LIM-01), CNT-18 y NC-03′, CP-17 y PP-10 (por canal), D-24 y la correlación transaccional antes de R1.
- Actualización del preregistro antes de R1.

## Historial

| Revisión | Origen | Resumen |
|---|---|---|
| 1 | PROMPT 024-D.2 | Redacción inicial |
| 2 | PROMPT 024-D.4 | Remediación de B-01 a B-06 y de las observaciones de 024-D.3: `batch_capacity`, niveles N0 a N3, una decisión por transacción, límites, simulación sin decisión, bitácora de lotes, correlación transaccional, garantías reales de PostgreSQL, entorno `r0001`, O-1, AC23-14 a AC23-19 y N23-08 a N23-09 |
| 3 | PROMPT 024-D.6 | R-01: `batch_status` y `batch_capacity` reciben la versión y el código de lote y devuelven `invalid` para E-01 y E-04 sin abrir el CSV; la comparación de `columns` con la cabecera pasa a N1 (L7). R-02: DV-13 en el complemento. Primera implementación en la rama `work/her-05-r0` |
| 4 | PROMPT 024-D.6.1 | T-03: la comprobación de `CONNECT` del importador en `themis_research_restore` se hace solo en el destino de restauración, no en `r0002`. T-04: huella ASCII de K02 compartida. T-05: obtención y verificación de anclajes, y compuerta obligatoria antes de importar. T-07: `increment_by` rechaza cantidades negativas o nulas y no escribe con cero. T-08: la proximidad física sobrevive a la restauración. T-09: atribución de la instalación de Python y registro ENV-T. T-11: recuperación demostrada frente a inferida |

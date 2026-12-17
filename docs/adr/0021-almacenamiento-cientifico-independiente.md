# ADR-0021: Almacenamiento científico independiente del dominio B (HER-04)

- **Estado:** **Aceptado exclusivamente para R0/S0** (PROMPT 024-C.5, 2026-12-17), sobre la revisión 2 verificada en el dictamen independiente 024-C.4 (SHA-256 de la revisión evaluada: `d01aa35f0667f889eb14415cf09283f96d69fce13e88f7e05722307d84fec2d5`). Es una aceptación **arquitectónica**: **no autoriza la implementación**, migraciones, servicios ni datos, no acredita cumplimiento funcional y no autoriza investigación real. Véase el anexo C.
- **Fecha:** 2026-12-17 (redacción, remediación y aceptación)
- **Decisores:** Ing. Jorge Andrés Urgilés (responsable). Redactado en PROMPT 024-C.1 y corregido en 024-C.3, con asistencia de IA, conforme al dictamen independiente 024-C.2; verificado de forma independiente en 024-C.4 y aceptado por el responsable en 024-C.5.
- **Requisitos relacionados:**
  - Requisitos funcionales y no funcionales: RF-29, RF-30, RF-31, RF-34, RF-35, RF-36, RF-41; RNF-16, RNF-17, RNF-18, RNF-19, RNF-22.
  - Reglas y aceptación: RB-16, RB-18, RB-19, RB-21; PA-16, PA-17, PA-19, PA-22, PA-24.
  - Decisiones D-17, D-18 y D-19; reglas de admisión PA′-1 a PA′-13 del protocolo MNE-05 (§8); contadores CNT-01 a CNT-15 del diccionario MNE-06 (§8); observación OF-03 del cierre de MNE-08.
- **Relación con otros ADR:**
  - **Sustituye parcialmente ADR-0001**, solo en el número de bases de datos (§2.1 y anexo B). La sustitución, propuesta en la revisión 2, fue aprobada en 024-C.5. El texto aceptado de ADR-0001 no se modifica.
  - Aplica ADR-0020 (provisional) al retiro científico mediante un diario propio (§8).
  - Respeta ADR-0003, ADR-0007, ADR-0008, ADR-0010, ADR-0012, ADR-0013, ADR-0014, ADR-0017 y ADR-0018. No modifica ninguno.

## Contexto

La ERS v0.8 (§1, tabla de dominios) separa dos dominios:

- **Dominio A:** expedientes y evidencias.
- **Dominio B:** investigación científica con respuestas sin identificación directa.

Los dos dominios «no comparten tablas, roles ni respaldos operativos y no se enlazan por identificador» (ERS §1). RF-35 y RNF-18 exigen almacenamiento, esquema, roles, respaldos y bitácora propios, con RLS o una separación de base equivalente activa antes de R1. PA-19 exige pruebas negativas de separación. La ERS §1 («Identificabilidad») reconoce que el código de retiro, si se aprueba, permite reencontrar una respuesta, por lo que el corpus puede constituir un tratamiento seudonimizado.

Antecedentes:

- **D-18** (024-B.6): el responsable decidió una **base de datos separada**, con roles y respaldos propios, que este ADR concreta.
- **D-17:** el canal A (formulario propio) es el principal y el canal C (archivo) se usa para la validación sintética.
- **MNE-05 a MNE-08** están cerrados para R0/S0. MNE-08 dejó en `research/mnemosyne/` un motor de reglas de referencia, aislado, sin persistencia ni dependencias, con instrumento `SYN-INSTR-S0-v0.2`, algoritmos de huella `SYN-FP-1` y `SYN-FP-2` y 167 pruebas. **RF-42 sigue parcial, PA-16 sin acreditar y el instrumento sin congelar para R1.**
- El cierre de MNE-08 trasladó a HER-04, HER-05 y HER-06 el almacenamiento, los contadores y la regla de parada, y a MNE-11 el retiro sintético, que requiere HER-04.

Situación de la arquitectura vigente (verificada en el repositorio en HEAD `e891409`):

- ADR-0001 fija una API de un solo proceso y **una** base de datos PostgreSQL.
- El respaldo del dominio A (`scripts/lifecycle.py`, ADR-0020) es un **volcado lógico** (`pg_dump --format=custom`) de la base `themis_<modo>` ejecutado con el superusuario `postgres`. No copia el volumen. Por tanto, una segunda base dentro del mismo clúster **no** entraría en ese volcado.
- El registro de eliminación del dominio A vive **fuera** de PostgreSQL, en el volumen `lifecycle-data`, como exige ADR-0020 («registro separado del respaldo de PostgreSQL … disponible al restaurar una copia antigua»).
- `apps/api/tests` **no** contiene todavía una prueba de arquitectura de importaciones ni una prueba general de patrones prohibidos en los registros; solo hay comprobaciones puntuales (por ejemplo, en `test_identity.py`). TEST-PLAN deja la herramienta como «`import-linter` o prueba propia (decisión en ATLAS)». La única prueba de aislamiento existente es la de `research/mnemosyne/`.

Una base científica dentro del clúster del dominio A compartiría el superusuario, los roles globales, `pg_hba.conf`, el WAL, el volumen y la operación del clúster. Eso contradice la separación de roles y respaldos de RF-35 aunque el volcado lógico actual sea por base.

## Alcance de este ADR frente a la implementación de HER-04

Este ADR es una **decisión de diseño**. No es la implementación. La implementación de HER-04 requiere autorización expresa posterior, y su alcance se fija en esa autorización.

| Elemento | Origen en la planificación vigente | Tratamiento |
|---|---|---|
| Clúster, base, esquemas, roles, bitácora y respaldos propios | HER-04 (ATHENA v0.8, planificación; RF-35, RNF-18) | Dentro del alcance planificado |
| Contadores, admisión atómica y regla de parada (PA′-2) | Traslado autorizado en el cierre de MNE-08 a HER-04, HER-05 y HER-06 | Dentro del alcance trasladado: la base de datos y sus funciones en HER-04; la importación en HER-05; el formulario en HER-06 |
| Versionado inmutable de instrumento, diccionario, catálogo, consentimiento y algoritmos en la base | La planificación asigna el modelo de instrumento a HER-06 (RF-29) | **Ampliación A-1:** requiere autorización expresa para incluirlo en HER-04 |
| Diario de retiro independiente, compuerta de restauración y reaplicación | El retiro corresponde a MNE-11, que requiere HER-04 | **Ampliación A-2:** HER-04 solo crearía la infraestructura del diario y la compuerta de restauración; la operación de retiro y los códigos siguen en MNE-11. Requiere autorización expresa |
| Importación (HER-05), formulario propio (HER-06), retiro (MNE-11), análisis e instantáneas (MNE-09), reidentificación (MNE-10) | Incrementos separados | Fuera de HER-04; este ADR solo fija sus restricciones de almacenamiento |

## Decisión

### 1. Principios

1. **Separación física:** clúster PostgreSQL propio. **Separación lógica:** esquemas, roles y bitácora propios. **Separación operativa:** respaldos, migraciones, credenciales y diario de retiro propios.
2. **Sin enlaces:** ninguna clave, identificador, tabla, función, extensión, volumen ni conexión común entre los dominios.
3. **Minimización por diseño:** el esquema no tiene columnas para identidades, contactos, empleadores, IP, agente de usuario ni marcas de tiempo de las respuestas.
4. **Integridad en la base de datos:** la inmutabilidad de versiones, la admisión atómica y los contadores se garantizan con restricciones, disparadores y funciones de la base. La validación de los **valores** de cada variable la hace el dominio en Python; la base valida la estructura (§6.1). Esa división se declara y se prueba.
5. **Solo con el stack existente:** PostgreSQL 17 con la misma imagen fijada por ADR-0018, Python, FastAPI, SQLAlchemy Core, psycopg y Alembic ya declarados. **Ninguna dependencia ni extensión nueva.** Se usan las funciones nativas `sha256()`, `gen_random_uuid()` y `clock_timestamp()`. Las pruebas de arquitectura serán pruebas propias, sin `import-linter`.

### 2. Base de datos, proceso y entornos

#### 2.1 Clúster independiente

Se añade un servicio de base de datos `research-db`:

- Misma imagen fijada de PostgreSQL 17.
- Volumen propio (`research-db-data`).
- Superusuario y credenciales propios, distintos de los del dominio A.
- Base `themis_research_<modo>`.
- Red interna propia (`research-backend`, `internal: true`), sin puertos en el anfitrión. Solo `api` y los servicios locales de operación científica se conectan a ella; `web` no.

La sustitución parcial de ADR-0001 se presenta para aprobación en el anexo B.

#### 2.2 Proceso de aplicación (DH4-02: solo R0 sintético y local)

La API sigue siendo **un único proceso**, conforme a ADR-0001, con dos motores de conexión independientes:

- **Motor del dominio A:** sin cambios.
- **Motor del dominio B:** solo lo construye `themis.research.storage`, con las credenciales de `research_app` leídas de variables `RESEARCH_DB_*`. Nunca se expone a `dike`, `hermes` ni `apollo`.

Reglas para las credenciales:

- El contenedor `api` solo recibe las credenciales de `research_app`.
- Las credenciales de `research_migrator`, `research_operator`, `research_approver`, `research_backup` y `research_analyst` solo existen en los servicios locales de operación de un solo uso. Nunca en `api` ni en `web`.
- `web` no recibe ninguna variable `RESEARCH_*`.

**Riesgo residual declarado:** si el proceso de la API se ve comprometido, quedan expuestas las credenciales de `research_app` y las del dominio A. Cualquier código del proceso puede leer el entorno, y las pruebas de importación no lo impiden. Además, el middleware, el manejo de errores y la configuración de registros de `themis.core` son comunes. Se acepta **solo** en R0, con datos sintéticos y en local. Antes de R1, y antes de cualquier exposición fuera de la máquina local (D-29), se decidirá si se mantiene o se sustituye por un proceso científico separado. Ese cambio necesitará su propio ADR.

#### 2.3 Entornos (DH4-05)

- En R0, el almacenamiento científico solo se crea en **perfiles de prueba desechables** (imágenes `:test`, como `scripts/test-dike.ps1`).
- Incorporarlo a DEV o DEMO requiere autorización expresa y seguirá el patrón de `scripts/lifecycle.py` con un procedimiento propio del dominio B.
- Nunca se usará `alembic upgrade` directo sobre DEV/DEMO ni `down -v`.

#### 2.4 Separación de entornos sintéticos y reales

- Toda base `themis_research_<modo>` de R0 es exclusivamente sintética (`dataset_kind = 'synthetic'`, §4) y lo seguirá siendo siempre.
- Un futuro almacenamiento con datos reales, si se autoriza tras la Puerta B-R, será **otra base en otro clúster**, con su propia restricción `dataset_kind = 'real'`. No se cambiará la restricción de una base sintética existente.
- Las filas sintéticas y reales nunca coexisten en la misma base (RL-11, ADR-0010). Ninguna instantánea real puede contener filas `SYN`.
- Ese diseño queda **condicionado** a la Puerta B-R y a un ADR o migración autorizados. Este ADR no lo implementa.

### 3. Ubicación del código (DH4-06: `themis.research`)

| Ruta | Contenido | Reglas de dependencia | Incremento |
|---|---|---|---|
| `apps/api/src/themis/research/domain/` | Motor de reglas e instrumento, portado de `research/mnemosyne` | Solo biblioteca estándar, como ADR-0008 para APOLLO | HER-04 (sujeto a A-1) |
| `apps/api/src/themis/research/storage/` | Motor de conexión B, repositorios con SQLAlchemy Core y llamadas a funciones de la base | Importa `domain`; nunca `themis.dike`, `themis.hermes`, `themis.apollo` ni el acceso a datos o la autenticación de `themis.core` | HER-04 |
| `apps/api/src/themis/research/admission/` | Servicio de admisión sobre `storage` | Igual que `storage` | HER-06 |
| `apps/api/src/themis/research/intake/` | Importación de archivos de investigación | Igual. **No** vive en `themis.hermes`, que pertenece al dominio A | HER-05 |
| `apps/api/src/themis/research/withdrawal/` | Retiro sintético | Igual | MNE-11 |
| `apps/api/src/themis/research/lifecycle/` | Diario de retiro, respaldo y compuerta de restauración del dominio B | Igual; nunca importa `themis.dike.lifecycle` | HER-04 (sujeto a A-2) |
| `apps/api/research_migrations/` | Entorno Alembic propio, con su propia tabla de versión | Sin referencias a `apps/api/migrations/` | HER-04 |

Reglas complementarias:

- **Recíproco:** ningún paquete del dominio A importa `themis.research`.
- **Utilidades comunes:** `themis.research` solo puede usar de `themis.core` las utilidades sin estado ni acceso a datos (configuración tipada, `problems.py` para RFC 9457 y saneamiento de registros). La lista exacta la fija la prueba de arquitectura.
- **Pruebas de arquitectura nuevas:** se crean en HER-04 como pruebas propias (análisis de importaciones con `ast`), sin dependencias nuevas. Mientras no existan, AC-03 no puede darse por cumplido.
- **`research/mnemosyne/` se conserva intacto** como línea base cerrada y oráculo de MNE-08 (manifiesto `adaa3e9c…48d5`). La portabilidad se acepta solo si:
  - el dominio portado valida exactamente las 433 filas del lote de referencia (semilla `20261216`, `276e217c…aa49`);
  - rechaza las mismas variantes mutadas, con la misma regla;
  - reproduce las huellas `c8c487dd…a6f8` (`SYN-FP-2`) y `242b40ed…377c` (`SYN-FP-1`).

### 4. Estructura del almacenamiento

Esquemas de `themis_research_<modo>`. El propietario de los objetos es el rol `research_owner` (NOLOGIN). Las tablas son ilustrativas; el diseño detallado se hará con la migración autorizada.

| Esquema | Tablas | Contenido | Incremento |
|---|---|---|---|
| `instrument` | `fingerprint_algorithms`, `dictionary_versions`, `catalog_versions`, `instrument_versions`, `retired_codes` | Instrumento, diccionario, catálogo territorial y algoritmos versionados (RF-29, RF-30) | HER-04 (A-1) |
| `consent` | `consent_texts` | Textos de información y consentimiento versionados. Sin registro individual en R0 (DH4-04) | HER-04 (A-1) |
| `admission` | `campaigns`, `campaign_versions`, `campaign_transitions`, `counters`, `submission_keys` | Campaña, versiones admitidas, transiciones, contadores CNT por versión y huellas de K02 (PA′-1 a PA′-13) | HER-04 |
| `corpus` | `responses` | Respuestas codificadas y estados de calidad Q01/Q02 | HER-04 |
| `withdrawal` | Reservado; en MNE-11: `codes`, `applied_entries` | Huella del código de retiro; secuencias del diario ya aplicadas, sin K01 | MNE-11 |
| `snapshot` | Reservado | Conjuntos congelados con manifiesto y huella (RF-41) | MNE-09 |
| `aggregate` | Reservado | Tablas con supresión aplicada | MNE-09, MNE-10 |
| `audit` | `events` | Bitácora propia del dominio B | HER-04 |
| `ops` | Versión de Alembic, anclas de huellas y metadatos | Solo para `research_migrator` | HER-04 |

**Restricciones transversales:**

- Toda tabla de datos tiene `dataset_kind text NOT NULL CHECK (dataset_kind = 'synthetic')`, conforme a ADR-0010.
- Los identificadores generados para datos sintéticos llevan el prefijo `SYN`.
- Véase §2.4 sobre los datos reales.

### 5. Versionado inmutable y reproducibilidad

#### 5.1 Objetos versionados

Todos los objetos metodológicos siguen el mismo ciclo de vida y las mismas reglas:

| Tabla | Objeto | Huella |
|---|---|---|
| `fingerprint_algorithms` | Algoritmo de huella (`SYN-FP-1`, `SYN-FP-2`, …): definición de la carga canónica y campos incluidos | Sin ciclo de vida: **solo inserción**; nunca se modifica ni se elimina; uno nuevo recibe un código nuevo |
| `dictionary_versions` | Versión del diccionario de variables | `canonical_payload bytea` y `fingerprint` |
| `catalog_versions` | Versión del catálogo territorial | Igual |
| `consent_texts` | Versión del texto de información y consentimiento | Igual |
| `instrument_versions` | Versión del instrumento: `version_code`, `approval_scope`, algoritmo, carga canónica, huella y referencias a diccionario, catálogo y consentimientos admitidos | Igual |
| `retired_codes` | `(variable, code, retired_in_version)` | **Solo inserción** |

#### 5.2 Huella verificada por la propia base

- `CHECK (fingerprint = encode(sha256(canonical_payload), 'hex'))` en todas las tablas con carga canónica.
- La carga la produce el algoritmo declarado, que debe existir en `fingerprint_algorithms`.
- Hay una prueba de equivalencia con el oráculo de MNE-08.

#### 5.3 Inmutabilidad

1. **Estados:** `draft → approved → retired`, sin otras transiciones. Las transiciones se hacen solo con las funciones `approve_*()` y `retire_*()`, que quedan auditadas.
2. **Después de la aprobación, todas las columnas son inmutables**, salvo la transición `approved → retired` y su fecha y rol de retiro. Eso incluye:
   - la carga, la huella, el algoritmo y el código de versión;
   - `approval_scope`;
   - las referencias a diccionario, catálogo, consentimientos y algoritmo;
   - las fechas y los roles de aprobación.
3. **`DELETE` rechazado sin excepción** en todas las tablas de §5.1, incluidas las versiones en borrador. Un borrador descartado pasa a `retired` sin aprobarse.
4. **Integridad referencial:**
   - Una versión de instrumento solo puede aprobarse si su diccionario, su catálogo, sus consentimientos y su algoritmo ya están aprobados o registrados.
   - Las claves foráneas usan `ON DELETE RESTRICT ON UPDATE RESTRICT`.
5. **Ningún rol de conexión** tiene `UPDATE` ni `DELETE` directo sobre estas tablas.
6. **Anclaje externo de las huellas:**
   - Las huellas de las versiones aprobadas se anotan en el manifiesto versionado del repositorio y en la bitácora.
   - Un *schema-gate* del dominio B recalcula y coteja esas huellas antes de abrir el servicio; si difieren, no se abre.
   - **Riesgo residual:** `research_migrator` (como miembro de `research_owner`) y el superusuario del clúster pueden desactivar disparadores. El anclaje externo detecta esa alteración, pero no la impide.

#### 5.4 Alcance de la aprobación `synthetic_r0` (B-3)

- `approval_scope = 'synthetic_r0'` sirve para **demostrar con datos sintéticos** los mecanismos técnicos que exige PA-16: versionado, inmutabilidad de la versión aprobada y codificación diferenciada de los estados.
- **No acredita PA-16.** La acreditación es un acto documental del responsable, que requiere la implementación de HER-04, los criterios AC-05, AC-06, AC-08 y AC-20 a AC-22, la verificación independiente y las partes de RF-42 y RB-18 que están fuera de HER-04.
- **No congela el instrumento para R1, no autoriza R1 y no constituye aprobación metodológica** del responsable. El estado `approved` de la base es una aprobación técnica dentro de una base sintética de prueba.
- Restricción: `CHECK (approval_scope <> 'synthetic_r0' OR version_code LIKE 'SYN-%')`.
- `approval_scope = 'r1'` está bloqueado por restricción. Solo podrá habilitarse con una migración autorizada tras la Puerta B-R, en la base real de §2.4, y con las decisiones de congelamiento aplicables (PP-14, CP-12, D-25).

#### 5.5 Conservación histórica (MNE-08, OF-03)

- Las versiones registradas, incluidas las retiradas, nunca se borran y siguen siendo verificables con su algoritmo.
- `approve_instrument_version()` rechaza cualquier versión cuya carga reutilice un código de `retired_codes` (por ejemplo, `receives` y `not_receives` de V14_01 tras HARM-02).
- Toda versión nueva se añade; ninguna se edita.

#### 5.6 Vínculo con las respuestas

- Cada respuesta referencia una versión de instrumento y una de consentimiento mediante clave foránea con `ON DELETE RESTRICT`.
- La admisión rechaza respuestas a versiones `draft` o `retired`, o no admitidas por la campaña (RL-03).

### 6. Respuestas y estados científicos (DH4-07: JSONB validado por versión)

`corpus.responses` contiene:

| Campo | Contenido |
|---|---|
| `response_id` | K01: aleatorio, `gen_random_uuid()`; nunca secuencial ni exportado |
| `instrument_version` | Versión del instrumento (M01a) |
| `consent_text_version` | Versión del consentimiento (M01b) |
| `answers jsonb` | Códigos y estados por variable |
| `quality_flags` | Q01 y Q02, con referencia a la regla del protocolo |
| `dataset_kind` | `synthetic` |

Reglas:

1. **Validación en dos capas:**
   - **Dominio (Python):** aplica el motor de reglas de la versión (RL-01, RL-03, RL-04, RL-05 y RL-06), incluidos los códigos permitidos de cada variable.
   - **Base:** exige que `answers` sea un objeto cuyas claves pertenezcan a las variables de esa versión, mediante una función ligada a `canonical_payload`. **La base no valida los valores**; una llamada directa a la función con valores inválidos solo la impide el permiso de §9 y la validación del dominio. Se reevalúa antes de R1.
   - NS, NA, PNR, OM, AB y SE se almacenan como códigos de estado distintos de los valores (RB-18). No hay columnas imputadas.
2. **Sin marcas de tiempo en el corpus.** M02 está excluida (MNE-06), así que las respuestas no tienen `created_at` ni equivalentes.
3. **Derivaciones no persistidas:** E1–E4, CD-1 a CD-5 y demás se calculan sobre instantáneas y no se guardan como respuesta.
4. **Exclusiones de calidad:** se marcan con motivo y regla versionada (RF-34) y nunca borran la fila.

#### 6.1 Configuración del clúster y rastros temporales

Configuración prescrita:

- `track_commit_timestamp = off`;
- `log_statement = 'none'`, `log_min_duration_statement = -1`, `log_min_error_statement = panic`;
- `log_parameter_max_length = 0`, `log_parameter_max_length_on_error = 0`;
- `log_lock_waits = off`, `log_connections` y `log_disconnections` sin datos de red del participante (el cliente es siempre `api`);
- `archive_mode = off`; ninguna extensión (en particular, ninguna de estadísticas de sentencias).
- Los mensajes de error de las funciones nunca incluyen valores, claves ni códigos.

**Rastros temporales residuales que se declaran:**

- Los registros de confirmación del WAL llevan marca de tiempo aunque `track_commit_timestamp = off`.
- `xmin` y el orden físico de las filas revelan el orden de inserción.

Mitigaciones:

- Los respaldos son **solo** lógicos. Nunca se copian el volumen ni el WAL.
- Las instantáneas (MNE-09) y cualquier exportación se ordenan por una clave independiente de la inserción (por ejemplo, una huella de K01 con sal propia de la instantánea), nunca por `ctid`, `xmin` ni orden de inserción, y no incluyen K01.

### 7. Admisión atómica y contadores (B-4)

#### 7.1 Campañas y máquina de estados

`admission.campaigns` contiene la fecha de apertura y la de vencimiento (calculadas en `America/Guayaquil` según PA′-1 y almacenadas en UTC), la capacidad `L = 500`, la meta informativa de 300 (PA′-8), el estado y el motivo de cierre. `admission.campaign_versions` registra las versiones de instrumento y consentimiento admitidas, solo por inserción.

| Estado | Admite envíos | Transiciones permitidas |
|---|---|---|
| `draft` | No | → `open` (operador con autorización registrada del aprobador) |
| `open` | Sí | → `paused` (operador; motivo `pause` PA′-9 o `immediate_stop` PA′-10); → `closed` |
| `paused` | No | → `open` (exige un aprobador distinto del operador; si el motivo fue `immediate_stop`, exige además la referencia a una versión corregida y a la desviación registrada); → `closed` |
| `closed` | No | **Ninguna.** Estado terminal (PA′-12) |

Reglas:

- Motivos de cierre: `limit` (automático al alcanzar `C_g = 500`), `deadline` (el primer evento evaluado tras el vencimiento) y `early_termination` (PA′-12, operador con aprobador y motivo registrado).
- La configuración (fechas, capacidad y versiones) es inmutable al salir de `draft`. La única excepción es añadir, en `paused` y con aprobador, una versión corregida tras PA′-10, y dejar de admitir la defectuosa. Nada se borra.
- El plazo sigue corriendo durante la pausa (PA′-9). No hay reapertura automática ni reposición (PA′-12).
- PA′-11 (pausa por proporción anómala de marcas antiabuso o duplicados) se dispara por decisión del operador con el umbral de CP-17 (PP-10, pendiente). La base no lo automatiza.
- **PA′-13** (ninguna decisión de parar, prolongar o reabrir se basa en los resultados) no puede imponerse técnicamente: se garantiza porque las funciones de campaña no reciben ni consultan respuestas ni agregados, y porque el motivo de cada transición queda auditado.

#### 7.2 Contadores

- `admission.counters (campaign, instrument_version, code, value)`, con `CHECK (value >= 0)`, conforme a MNE-06 §8 («por versión del instrumento (M01a)»).
- `C_g` de la campaña es la suma de CNT-06 de sus versiones. Es la única magnitud de parada (protocolo §8).
- No hay `UPDATE` directo; solo las funciones de §7.3 a §7.6 modifican contadores.
- CNT-14 y CNT-15 no son contadores persistentes: se calculan sobre la instantánea (MNE-09).
- **Casilla de versión no reconocida:** si un envío declara una versión que no pertenece a la campaña, el rechazo cuenta en CNT-09 con `instrument_version = NULL`. Es el mismo contador CNT-09 con una casilla de versión residual, no un contador nuevo. Queda sujeto a confirmación (PROP-CNT-02).

#### 7.3 `admission.admit(...)`

Firma ilustrativa: `admit(campaign, k02_digest, consent_affirmed, consent_version, instrument_version, answers)`. Es `SECURITY DEFINER`, con `search_path` fijo y nombres con esquema, y se ejecuta en **una transacción**:

1. `SELECT … FOR UPDATE` sobre la campaña. Esto serializa las admisiones simultáneas y define el orden inequívoco de PA′-2.
2. `t := clock_timestamp()` **después** de obtener el bloqueo (no `now()`, que es la hora de inicio de la transacción).
3. Se evalúan los resultados en el **orden de precedencia** de la matriz §7.4. El primero que aplica decide.
4. **Un rechazo nunca usa una excepción:** devuelve un código de resultado, confirma solo el incremento del contador que corresponda (y el cambio de estado, si lo hay) y no guarda nada sustantivo.
5. **La huella de K02 solo se inserta si la admisión tiene éxito.** El duplicado se detecta con una consulta bajo el bloqueo de la campaña, con una restricción `UNIQUE` como defensa. Así, un envío rechazado por validación puede reenviarse con la misma K02 sin contarse como duplicado.
6. Un **error interno** revierte toda la transacción: no se guarda nada ni se incrementa ningún contador. El cliente puede reintentar con la misma K02.
7. La función no registra K01 en la bitácora ni lo devuelve. Devuelve solo el código de resultado.

#### 7.4 Matriz de resultados, contadores, persistencia y reglas de parada

| Orden | Resultado | Condición | Contador | Se guarda | Cambio de estado | Regla |
|---|---|---|---|---|---|---|
| 1 | `closed_limit` | `status = closed`, motivo `limit` | CNT-11 +1 | Nada | — | PA′-3, E-03, E-09 |
| 1 | `closed_deadline` | `status = closed`, motivo `deadline` | CNT-12 +1 | Nada | — | PA′-4, E-09 |
| 1 | `closed_early` | `status = closed`, motivo `early_termination` | Ninguno (PROP-CNT-01) | Nada | — | PA′-12 |
| 2 | `deadline` | `status ∈ {open, paused}` y `t >` vencimiento | CNT-12 +1 | Nada | → `closed` (`deadline`) | PA′-1, PA′-4, E-04 |
| 3 | `not_open` | `status = draft` o `t <` apertura | Ninguno (PROP-CNT-01) | Nada | — | PA′-1 |
| 4 | `paused` | `status = paused` | Ninguno (PROP-CNT-01) | Nada | — | PA′-9, PA′-10, E-08 |
| 5 | `limit` | `status = open` y `C_g >= 500` (defensa; no debería ocurrir por el cierre automático) | CNT-11 +1 | Nada | → `closed` (`limit`) | PA′-3 |
| 6 | `duplicate` | La huella de K02 ya existe | CNT-07 +1 | Nada | — | PA′-6, E-06, DD-32 |
| 7 | `consent_missing` | `consent_affirmed` no es verdadero o la versión de consentimiento no está admitida (RL-01) | Ninguno (PROP-CNT-01) | Nada | — | RF-31, RL-01 |
| 8 | `invalid` | Versión no admitida, en borrador o retirada (RL-03), o claves ajenas a la versión (RL-04) | CNT-09 +1 en la versión declarada (o en la casilla `NULL`, §7.2) | Nada | — | RL-03, RL-04 |
| 9 | `admitted` | Ninguno de los anteriores | CNT-06 +1 en la versión | Respuesta y huella de K02 | → `closed` (`limit`) si `C_g` llega a 500 | PA′-2, E-01, E-02 |

Notas:

- Los rechazos por validación del dominio (RL-04 sobre los valores) se registran con `admission.reject_invalid(campaign, instrument_version)`, que aplica las filas 1 a 5 con el mismo bloqueo y la misma precedencia y, si la campaña admite envíos, incrementa CNT-09. Así, un envío inválido con la campaña cerrada se cuenta en CNT-11 o CNT-12, igual que uno válido. Un envío inválido no deja huella de K02; si se reenvía, vuelve a contar en CNT-09.
- **Rechazos sin contador (PROP-CNT-01):** MNE-06 §8 no define contadores para los envíos con la campaña sin abrir, en pausa o parada, cerrada por terminación anticipada, ni para los envíos sin consentimiento afirmado. Este ADR **no crea contadores**: esos envíos se rechazan sin guardar nada y sin contarse. Se propone al responsable de MNE-06 valorar si deben contarse, mediante una revisión metodológica aparte.
- En el canal A, el formulario no se sirve si la campaña no admite envíos; los casos sin contador deberían ser excepcionales.

#### 7.5 Otros contadores

| Contador | Función | Condiciones |
|---|---|---|
| CNT-01, CNT-01c, CNT-02, CNT-03, CNT-04, CNT-05 | `admission.record_event(campaign, instrument_version, code[, channel])`, sin parámetros identificativos | Solo con la campaña `open`. Solo admite esos códigos. CNT-01 solo si puede contarse sin identificar; si no, «no disponible» |
| CNT-08 | Función de marcado de duplicados posteriores al guardado (limpieza) | No borra la fila ni cambia CNT-06 (PA′-7). La marca la hace HER-05 o MNE-09 |
| CNT-10 | Función de retiro (MNE-11) | No cambia CNT-06 (PA′-7, E-05) |
| CNT-13 | `admission.admit_batch()` (HER-05) | Ver §7.6 |
| CNT-14, CNT-15 | No se persisten; se calculan sobre la instantánea | MNE-09 |

#### 7.6 Lotes del canal C (HER-05)

- `admission.admit_batch()` aplica las filas 1 a 5 de la matriz con el mismo bloqueo.
- Si las filas únicas exceden `500 − C_g`, rechaza el lote completo, incrementa CNT-13 y no guarda nada (PA′-5, E-10, DD-34).
- Las claves K03 viven solo en el manifiesto de importación (RL-07). La idempotencia de la reimportación (PA-18) exige conservar la huella del lote; su diseño corresponde a HER-05.
- **Unidad del rechazo de un lote por cierre (PROP-CNT-03):** CNT-11 y CNT-12 cuentan envíos, no lotes. Hasta que el responsable de MNE-06 lo resuelva, un lote rechazado por cierre no incrementa contadores.

#### 7.7 Invariante

Mientras no existan purgas por conservación (D-24) ni eliminaciones posteriores al congelamiento (variante de D-19), se cumple, por campaña:

`Σ CNT-06 = filas almacenadas + CNT-10`

Si D-24 o D-19 introducen otras eliminaciones, el invariante se reformulará con la magnitud que esas decisiones definan. Este ADR no la anticipa.

#### 7.8 K02

- Se guarda solo su huella SHA-256, en `admission.submission_keys`, **sin vínculo con `response_id`**. Como la huella y la respuesta se insertan en la misma transacción, su orden físico es correlativo (riesgo residual, §6.1).
- Quién genera K02 (servidor o cliente) y el tratamiento de una K02 reutilizada de forma maliciosa se deciden en HER-06.
- Su conservación depende de D-24.

### 8. Retiro: diario independiente y restauración (B-1)

El retiro **no** se implementa en HER-04. Este apartado fija el diseño al que deberán ajustarse HER-04 (infraestructura del diario, si se autoriza A-2) y MNE-11 (operación de retiro), conforme a ADR-0020.

#### 8.1 Código de retiro (MNE-11)

- Al admitir, se genera un código aleatorio de al menos 128 bits con `secrets`, que se entrega una sola vez. Solo se almacena `sha256(code)` en `withdrawal.codes (code_digest, response_id)`. Es el único vínculo seudónimo, que la ERS §1 ya reconoce.
- Como el código se genera en Python, la extensión de `admit()` en MNE-11 recibirá su huella como parámetro y devolverá la confirmación para entregar el código. Hasta MNE-11, `admit()` no genera códigos.
- La protección frente a la enumeración de códigos (entropía y límites de intentos sin identificar personas) se define en HER-06 o MNE-11.

#### 8.2 Diario de retiro del dominio B

- **Ubicación:** volumen propio (`research-lifecycle-data`), distinto de `research-db-data` y del `lifecycle-data` del dominio A. Nunca se monta en `db`, `research-db` ni en los servicios del dominio A. Nunca forma parte del volcado de PostgreSQL.
- **Contenido de cada entrada:**
  - número de secuencia;
  - huella de la entrada anterior (cadena verificable);
  - identidad del entorno y del modo;
  - tipo de entrada;
  - `sha256(response_id)`, nunca K01 en claro;
  - estado (`intent`, `applied`).
- **Sin fecha por entrada.** La expiración de las entradas se controla por secuencia (§8.4). La granularidad de una fecha, si D-24 la exigiera, es la decisión DH4-08.

#### 8.3 Operación de retiro (MNE-11)

1. Registrar la **intención** en el diario y sincronizarla en disco **antes** de borrar.
2. Desde ese momento, la respuesta queda bloqueada para cualquier lectura, instantánea o exportación.
3. En una transacción de la base: eliminar la respuesta, su código y sus derivados no agregados; incrementar CNT-10 sin modificar `C_g`; registrar la secuencia aplicada en `withdrawal.applied_entries`, sin K01.
4. Marcar la entrada como `applied` en el diario.
5. Si falla el paso 3 o el 4, la entrada queda como retiro pendiente. Se reconcilia de forma idempotente antes de volver a servir. Si el diario no puede verificarse, se falla cerrado.

Después del congelamiento no se reescriben los agregados publicados (RB-21). Lo que ocurre con las instantáneas ya congeladas depende de D-19 y de las variantes de OV-07-09. El diseño admite las dos variantes, porque la reaplicación del diario se hace también al reconstruir una instantánea.

#### 8.4 Respaldo y restauración controlada (HER-04, sujeto a A-2)

- **Respaldo:** volcado lógico de `themis_research_<modo>` con `research_backup`, más un manifiesto con la huella del volcado, la identidad del entorno, la secuencia del diario y la huella de su última entrada en el momento del volcado.
- **Restauración:** siempre en aislamiento, sin servir. Pasos:
  1. verificar la integridad del volcado contra el manifiesto;
  2. verificar la continuidad del diario, su cadena de huellas y la identidad del entorno, y que la secuencia del manifiesto exista en el diario;
  3. reaplicar de forma idempotente **todas** las entradas del diario, en particular las posteriores a la secuencia del manifiesto;
  4. comprobar que ninguna `sha256(response_id)` del diario corresponde a una respuesta presente;
  5. auditar y solo entonces reabrir.
- Si falta el diario, si su cadena se rompe o si el entorno no coincide, **no se reabre**.
- **Expiración de entradas:** una entrada solo puede eliminarse cuando el inventario comprobado de respaldos demuestra que ningún respaldo con secuencia anterior sigue existiendo. El plazo depende de D-24 y RNF-19.
- En HER-04, la compuerta se prueba con un diario vacío y con entradas sintéticas inyectadas por la prueba. La prueba de extremo a extremo con retiros reales del flujo corresponde a MNE-11.

#### 8.5 Condiciones

- En R0, el retiro se implementa solo con códigos sintéticos y con la autorización de MNE-11, que **requiere este ADR aceptado y el almacenamiento implementado**.
- D-19, la revisión jurídica y la Puerta B-R condicionan la habilitación real.

### 9. Roles, permisos, bitácora y respaldos

**Roles del clúster científico.** Ninguno existe en el clúster del dominio A, y viceversa.

| Rol | Inicio de sesión | Permisos | Dónde están sus credenciales |
|---|---|---|---|
| `research_owner` | No | Propietario de los objetos | — |
| `research_migrator` | Sí | DDL mediante Alembic; nada en tiempo de ejecución | Servicio local de migración |
| `research_app` | Sí | `EXECUTE` solo sobre `admit`, `reject_invalid`, `record_event` y, cuando se autoricen, las funciones de HER-05 y MNE-11; `SELECT` sobre las versiones aprobadas. **Sin** privilegios directos sobre `corpus`, `withdrawal`, `admission` ni `audit` | `api` |
| `research_operator` | Sí | Funciones de operación: proponer versiones, abrir, pausar, parar y cerrar campañas, congelar y purgar | Servicio local de operación |
| `research_approver` | Sí | Funciones de aprobación: aprobar versiones, autorizar la apertura, la reanudación y la terminación anticipada | Servicio local de operación, con credenciales distintas |
| `research_analyst` | Sí | `SELECT` solo sobre instantáneas congeladas (RNF-17). Lo activa MNE-09 | Servicio local de análisis |
| `research_backup` | Sí | `pg_read_all_data`, solo para el volcado lógico | Servicio local de respaldo |

Reglas comunes:

- Sin `BYPASSRLS`. `REVOKE ALL … FROM PUBLIC` en la base y los esquemas.
- `REVOKE EXECUTE ON ALL FUNCTIONS … FROM PUBLIC` y `ALTER DEFAULT PRIVILEGES … REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC`, porque PostgreSQL concede `EXECUTE` a `PUBLIC` por defecto.
- Las funciones `SECURITY DEFINER` fijan `search_path = pg_catalog` y usan nombres con esquema.
- `CONNECT` solo para los roles listados.

**Separación de operador y aprobador (DH4-01).**

- En R0 no hay rutas web de administración científica. Las operaciones se ejecutan con **comandos locales**.
- Operador y aprobador son roles de base de datos **distintos**, con credenciales distintas. Las funciones que exigen aprobación comprueban que el rol aprobador no sea el que inició la operación.
- La bitácora registra `session_user`, no un identificador pasado como parámetro.
- No se usan las cuentas, sesiones ni el rol `researcher` del dominio A.
- En R0, con un único investigador, esto **simula** CP-12 y B-07; **no los acredita**. La designación del aprobador independiente depende de D-26.

**RLS (DH4-03).**

- En R0, la separación del clúster se toma como la «separación de base equivalente» de RNF-18, **solo para R0**.
- HER-04 no crea políticas RLS.
- El diseño definitivo de RLS se difiere a una revisión específica antes de R1. Debe ser compatible con el volcado de `research_backup` sin `BYPASSRLS` y con las funciones `SECURITY DEFINER`.

**Bitácora (`audit.events`):**

- Contenido: acción, resultado, `session_user`, campaña o versión afectada y metadatos de una lista blanca por acción.
- **Nunca** contiene K01, K02, códigos de retiro, respuestas, valores ni datos de red.
- La admisión individual **no** genera eventos por respuesta: solo modifica contadores, para no crear un registro temporal de las respuestas.
- La escritura y su evento se confirman juntos (SECURITY §7).

**Registros de la aplicación:**

- Las rutas científicas no registran cuerpos ni parámetros, ni IP o agente de usuario en el registro científico.
- Los códigos y claves viajan solo en el cuerpo, nunca en la URL.
- HER-04 crea una prueba **nueva** de patrones prohibidos (K01, K02, códigos de retiro y valores) sobre los registros de la aplicación, del clúster y la bitácora generados por la batería de pruebas.

**Respaldos:**

- Procedimiento, volumen (`research-backup`) y diario propios (§8.4).
- Nunca se combinan con los respaldos del dominio A.
- La retención y la purga verificable dependen de D-24 y RNF-19.
- El cifrado en reposo y la prueba de recuperación son condición de la Puerta B-R. Los respaldos locales sintéticos no acreditan ese control.

### 10. Minimización y prevención de vínculos entre dominios

- **Sin columnas para:** nombres, documentos, contactos, empleadores, RUC, establecimientos, ubicaciones precisas, texto libre, IP, agente de usuario, huella de dispositivo ni marcas de tiempo de las respuestas (RNF-16, RNF-22). Una prueba del esquema recorre `information_schema` contra una lista cerrada de columnas permitidas.
- **Selector inactivo:** RF-43 a RF-46 siguen inactivos y el esquema no reserva V18 ni V19. Su incorporación requiere HER-07, HER-10, D-41 y una migración autorizada.
- **Sin vínculo técnico:**
  - Extensiones permitidas: ninguna (en particular, ni `dblink` ni `postgres_fdw`), verificado sobre `pg_extension`.
  - Sin servidores remotos (`pg_foreign_server` vacío), sin publicaciones ni suscripciones lógicas, sin identificadores copiados del dominio A.
  - Los UUID se generan de forma independiente en cada dominio.
  - Ningún volumen se comparte entre dominios.
- **Sin rutas de conversión:**
  - Ningún endpoint, función ni módulo del dominio A acepta identificadores científicos.
  - Ninguna función científica produce evidencia, hallazgos ni infracciones (RB-16).
  - El contrato OpenAPI agrupa las rutas científicas en una etiqueta propia y una prueba verifica que no comparten esquemas de datos con el dominio A (ADR-0012).
- **Futuro formulario propio (HER-06), condiciones que este ADR solo enuncia:**
  - el proxy de la web reenvía las rutas científicas sin `Cookie` ni `Authorization` del dominio A;
  - no hay cuenta ni rastreadores;
  - las páginas del instrumento no cargan recursos de terceros (RNF-22, PA-24);
  - el consentimiento se afirma explícitamente antes del envío (DH4-04);
  - la protección contra abuso no identifica personas (PA-24, CP-17).

## Criterios de aceptación verificables

Los criterios marcados **[cond.]** dependen de una autorización o decisión pendiente. No se declaran cumplidos hasta que esa condición exista.

### Separación entre dominios

| ID | Requisito | Criterio |
|---|---|---|
| AC-01 | RF-35, RNF-18 | Existe un clúster `research-db` con volumen, superusuario, credenciales y red propios. El clúster del dominio A no contiene esquemas ni roles `research_*`, y viceversa. Ningún volumen se comparte. |
| AC-02 | RF-35, PA-19 | `themis_app` y `themis_migrator` no pueden autenticarse en `research-db`; `research_*` no puede autenticarse en `db`. |
| AC-03 | RF-35, PA-19 | Las pruebas de arquitectura **nuevas** confirman que ningún módulo de `dike`, `hermes` ni `apollo` importa `themis.research`, y que `themis.research` solo importa lo permitido de `core`. |
| AC-10 | RF-35, PA-19 | No hay extensiones, servidores remotos, publicaciones ni suscripciones; ninguna ruta o función convierte respuestas en evidencia. |

### Permisos y responsabilidades

| ID | Requisito | Criterio |
|---|---|---|
| AC-04 | RNF-18 | `research_app` no tiene privilegios directos de tabla sobre `corpus`, `withdrawal`, `admission` ni `audit` (consulta a `information_schema.role_table_grants`); no existen `BYPASSRLS` ni privilegios de `PUBLIC`, incluido `EXECUTE` sobre funciones. |
| AC-15 | CP-12 (simulado), B-07 (simulado) | Cada rol solo puede ejecutar sus funciones (matriz rol × función). Una aprobación, apertura, reanudación o terminación anticipada sin un rol aprobador distinto del operador se rechaza. La bitácora registra `session_user`. **No acredita CP-12 ni B-07.** |
| AC-16 | Seguridad | Todas las funciones `SECURITY DEFINER` tienen `search_path` fijo y no se ven afectadas por objetos creados en otro esquema. |

### Credenciales y registros

| ID | Requisito | Criterio |
|---|---|---|
| AC-12 | Bitácora | La bitácora científica no contiene K01, K02, códigos ni valores; las acciones privilegiadas quedan registradas en la misma transacción. |
| AC-17 | §2.2 | El entorno de `api` solo contiene las credenciales de `research_app`; `web` no contiene ninguna variable `RESEARCH_*`; las demás credenciales solo están en los servicios locales de operación. |
| AC-18 | RNF-22, §6.1 | La configuración de registro del clúster es la prescrita; la prueba nueva de patrones prohibidos no encuentra K01, K02, códigos ni valores en los registros de la aplicación, del clúster ni en la bitácora. |

### Inmutabilidad y reproducibilidad

| ID | Requisito | Criterio |
|---|---|---|
| AC-05 | RF-29, PA-16 (mecanismo) | Una versión aprobada (`synthetic_r0`) no admite `UPDATE` de ninguna columna salvo la transición a `retired`, ni `DELETE`; la base rechaza una huella que no coincide; se reproducen las huellas `SYN-FP-1` y `SYN-FP-2` del oráculo. |
| AC-06 | PA-16 (mecanismo), OF-03 | Una versión que reutiliza un código retirado no se aprueba; las versiones retiradas se conservan y siguen siendo verificables con su algoritmo. |
| AC-08 | RB-18, PA-16 (mecanismo) | Los estados NS, NA, PNR, OM, AB y SE se conservan como códigos distintos; la base rechaza claves de variables ajenas a la versión. |
| AC-14 | Equivalencia | El dominio portado reproduce los resultados del oráculo de MNE-08 sobre el lote de referencia. |
| AC-20 | RF-30, PA-16 (mecanismo) | Diccionarios, catálogos, consentimientos y algoritmos aprobados o registrados son inmutables; un instrumento no se aprueba con referencias en borrador. |
| AC-21 | RF-41 | El *schema-gate* del dominio B detecta una huella aprobada alterada respecto del manifiesto del repositorio y no abre el servicio. |
| AC-22 | B-3 | `approval_scope = 'synthetic_r0'` con un código de versión sin prefijo `SYN` se rechaza; el acta de cierre de HER-04 declara que PA-16 queda sin acreditar mientras no lo declare el responsable, que el instrumento no está congelado para R1 y que R1 no está autorizado. |

### Admisión, campañas y contadores

| ID | Requisito | Criterio |
|---|---|---|
| AC-07 | PA′-2 a PA′-7 | Con envíos concurrentes sintéticos se admiten exactamente `500 − C_g` y el resto incrementa CNT-11; un K02 repetido incrementa CNT-07 sin guardar; un lote que excede la capacidad se rechaza completo [cond.: HER-05]; se cumple el invariante de §7.7. |
| AC-19 | PA′-1, PA′-4, PA′-9, PA′-10, PA′-12 | La máquina de estados de §7.1 se cumple: `closed` es terminal; la configuración es inmutable fuera de `draft`; la pausa no detiene el plazo; el vencimiento se evalúa con la hora posterior al bloqueo. |
| AC-23 | MNE-06 §8 | Cada fila de la matriz §7.4 produce exactamente el contador, la persistencia y el cambio de estado indicados; los contadores se guardan por campaña y versión; ningún código de contador distinto de CNT-01, CNT-01c y CNT-02 a CNT-13 existe en el esquema. |
| AC-24 | PA′-6 | Un rechazo por validación no deja huella de K02 y su contador persiste; un error interno no deja ni respuesta, ni huella, ni incremento. |

### Minimización y exportación

| ID | Requisito | Criterio |
|---|---|---|
| AC-09 | RNF-16, RNF-22, PA-24 | La lista cerrada de columnas se cumple y no hay columnas de tiempo en `corpus`; `track_commit_timestamp` y `archive_mode` están desactivados. |
| AC-25 | §6.1 [cond.: MNE-09] | Las instantáneas y exportaciones se ordenan por una clave independiente de la inserción y no contienen K01; ninguna consulta de exportación usa `ctid` ni `xmin`. |

### Restauración y retiro

| ID | Requisito | Criterio |
|---|---|---|
| AC-11 | RNF-18, ADR-0020 [cond.: A-2] | El volcado del dominio B se restaura en aislamiento; la compuerta verifica el manifiesto y la continuidad del diario y reaplica sus entradas antes de reabrir; ningún respaldo del dominio A contiene datos científicos, y viceversa. |
| AC-26 | RB-21, ADR-0020 [cond.: A-2 para la compuerta; MNE-11 para el extremo a extremo] | Restaurar un volcado anterior a un retiro no hace reaparecer la respuesta retirada; sin diario, con la cadena rota o con otro entorno, no se reabre. |

### Entornos

| ID | Requisito | Criterio |
|---|---|---|
| AC-13 | ADR-0010, RL-11 | Una fila con `dataset_kind <> 'synthetic'` o con `approval_scope = 'r1'` se rechaza. |
| AC-27 | §2.3, §2.4 | El almacenamiento científico solo existe en perfiles de prueba desechables; ninguna base sintética admite filas reales. La base real futura **[cond.: Puerta B-R]** no se crea en HER-04. |

## Pruebas negativas previstas

**Separación entre dominios**

1. Conexión con `themis_app` o `themis_migrator` a `research-db`: debe fallar la autenticación. Lo mismo en sentido inverso con roles `research_*` sobre `db`.
2. `CREATE EXTENSION dblink` o `postgres_fdw` con los roles de conexión: debe rechazarse, y la auditoría del esquema debe detectarlo.
3. Importación de `themis.research` desde el dominio A, o de módulos prohibidos desde `themis.research`: debe hacer fallar la prueba de arquitectura nueva.

**Permisos y responsabilidades**

4. `SELECT`, `INSERT`, `UPDATE` y `DELETE` directos de `research_app` sobre `corpus.responses`, `admission.*` y `audit.events`: deben rechazarse.
5. `research_app` llamando a funciones de operador o de aprobación; `research_analyst` llamando a `admit()`; `research_backup` intentando escribir: deben rechazarse.
6. Aprobación, apertura, reanudación o terminación anticipada ejecutada solo por el operador, o con el mismo rol como operador y aprobador: debe rechazarse.
7. Creación, con un rol de conexión, de un objeto homónimo en otro esquema para secuestrar el `search_path` de una función `SECURITY DEFINER`: no debe tener efecto.
8. Llamada a cualquier función por un rol sin concesión expresa (`PUBLIC`): debe rechazarse.

**Credenciales y registros**

9. Presencia de credenciales distintas de `research_app` en el entorno de `api`, o de cualquier `RESEARCH_*` en `web`: debe hacer fallar la prueba.
10. Búsqueda de K01, K02, códigos de retiro o valores en los registros de la aplicación, del clúster y la bitácora generados por la batería de pruebas, incluidos los errores provocados: no debe aparecer ninguno.

**Inmutabilidad y reproducibilidad**

11. Sobre una versión `approved` de instrumento: `UPDATE` de cualquier columna (carga, huella, algoritmo, referencias, `approval_scope`, fechas) salvo la transición a `retired`, y `DELETE` de cualquier versión: deben rechazarse.
12. `UPDATE` o `DELETE` de diccionarios, catálogos o consentimientos aprobados, o de cualquier algoritmo de huella: deben rechazarse.
13. Aprobación de un instrumento que referencia un diccionario, catálogo o consentimiento en borrador: debe rechazarse.
14. Inserción con una huella que no coincide con la carga, o con un algoritmo no registrado: debe rechazarse.
15. Aprobación de una versión que reutiliza `receives` o `not_receives`: debe rechazarse.
16. `synthetic_r0` con `version_code` sin prefijo `SYN`, o `approval_scope = 'r1'`: deben rechazarse.
17. Huella aprobada alterada (con el disparador desactivado por el migrador en la prueba): el *schema-gate* debe impedir la apertura.

**Admisión, campañas y contadores**

18. Respuesta a una versión `draft`, `retired` o no admitida por la campaña: rechazo con CNT-09 (RL-03). Respuesta sin consentimiento afirmado o con una versión de consentimiento no admitida: rechazo sin contador (RL-01).
19. Admisión con la campaña sin abrir, en pausa o parada, cerrada por terminación anticipada, cerrada por límite o vencida, o con `C_g = 500`: se rechaza sin guardar y solo se incrementa el contador que indica la matriz §7.4.
20. Envío posterior al vencimiento cuya transacción empezó antes del vencimiento pero obtuvo el bloqueo después: debe rechazarse con CNT-12.
21. Transición `closed → open`, `closed → paused` o cambio de fechas, capacidad o versiones fuera de `draft` (salvo la excepción de §7.1): debe rechazarse.
22. K02 repetido, también en envíos simultáneos: se guarda una sola fila y se incrementa CNT-07.
23. Envío rechazado por validación y reenviado corregido con la misma K02: el reenvío no se cuenta como duplicado.
24. Error interno forzado durante la admisión: no queda respuesta, ni huella de K02, ni incremento de contador.
25. Intento de reducir `C_g`, de modificar un contador fuera de las funciones o de crear un código de contador distinto de CNT-01, CNT-01c y CNT-02 a CNT-13: debe rechazarse.
26. Lote que excede la capacidad restante: no se guarda ninguna fila e incrementa CNT-13 **[cond.: HER-05]**.

**Minimización**

27. Columna no permitida, claves de `answers` ajenas a la versión o `dataset_kind = 'real'`: deben rechazarse.

**Restauración y retiro**

28. Restauración sin diario, con la cadena de huellas rota o con un diario de otro entorno: debe impedirse la reapertura **[cond.: A-2]**.
29. Restauración de un volcado anterior a una entrada sintética del diario: la respuesta afectada no debe reaparecer **[cond.: A-2; extremo a extremo en MNE-11]**.
30. Retiro con un código inexistente o ya usado: no debe permitir distinguir la existencia de otros códigos ni modificar contadores indebidamente **[cond.: MNE-11]**.

## Alternativas consideradas

- **Esquema `research` dentro de la base del dominio A.** Comparte base, clúster, superusuario, roles y volcado lógico. Contradice D-18 y RF-35. **Rechazada.**
- **Base separada dentro del mismo clúster.** El volcado lógico actual es por base, así que no mezclaría los respaldos lógicos. Pero comparte el superusuario, los roles globales, `pg_hba.conf`, el WAL, el volumen y la operación del clúster (arranque, actualizaciones, *schema-gate*). **Rechazada** frente a un clúster propio, que no añade tecnología.
- **Proceso de API científico separado desde R0.** Más aislamiento de credenciales, pero contradice el proceso único de ADR-0001 y su coste no se justifica con datos sintéticos. **Diferida** a DH4-02, antes de R1.
- **Base gestionada externa** (la arquitectura de despliegue candidata). No está aprobada; supondría un tercero encargado del tratamiento y transferencia de datos (ERS §5). **Fuera de alcance**; requeriría D-29 y su propio ADR.
- **Tablas tipadas por versión del instrumento** o una **tabla larga** (respuesta, variable, código). Obligarían a DDL por versión o complicarían la inmutabilidad y las consultas. **Rechazadas** frente a `jsonb` validado por versión (DH4-07).
- **Lápidas dentro de la base científica.** Una restauración de un volcado anterior al retiro restauraría también una tabla de lápidas sin ese retiro. Contradice ADR-0020. **Rechazadas** frente al diario independiente (§8).
- **SQLite o almacenamiento en archivos.** Divergen de PostgreSQL (RLS, funciones, concurrencia), como ya justificó ADR-0003. **Rechazados.**

## Consecuencias

**Positivas:**

- Separación verificable por construcción: los roles de un dominio no existen en el otro y ningún volumen se comparte.
- Integridad científica (inmutabilidad, admisión atómica y contadores) garantizada por la base y anclada fuera de ella.
- Retiro resistente a la restauración de respaldos antiguos, alineado con ADR-0020.
- Sin dependencias nuevas.
- Compatible con el formulario propio (HER-06), la importación (HER-05), el retiro (MNE-11) y el análisis (MNE-09).

**Negativas:**

- Un segundo clúster, con su gestión de versiones, migraciones, respaldos y diario.
- Dos motores en un mismo proceso, con disciplina de límites que hay que crear y verificar con pruebas nuevas.
- Se amplían el *schema-gate*, los scripts de ciclo de vida y los servicios locales de operación.

**Riesgos residuales:**

- Credenciales de ambos dominios en el mismo proceso (§2.2), solo aceptado en R0.
- Vínculo seudónimo entre el código de retiro y la respuesta.
- Orden físico de las filas, `xmin` y marcas de confirmación del WAL (§6.1).
- Migrador y superusuario capaces de desactivar disparadores; detección por anclaje externo (§5.3).
- Validación de valores solo en el dominio (§6).
- Reidentificación por combinación de variables (PA-23, fuera de HER-04).

## Decisiones del responsable

### Incorporadas como decisiones de diseño (autorizadas en 024-C.3; rigen al aceptarse el ADR)

| ID | Decisión incorporada |
|---|---|
| DH4-01 | Operador y aprobador independientes en R0, como roles de base distintos y comandos locales; sin cuentas ni rol `researcher` del dominio A. Simula CP-12 y B-07; no los acredita. |
| DH4-02 | Proceso compartido exclusivamente en R0 sintético y local. Decisión definitiva antes de R1 o de cualquier exposición (D-29). |
| DH4-03 | Diseño definitivo de RLS diferido a una revisión específica previa a R1. En R0, la separación del clúster como equivalencia de RNF-18, solo para R0. |
| DH4-04 | Consentimiento explícito simulado en R0 (afirmación en el envío, M01b y CNT-02/CNT-03), sin registro individual. **No acredita RF-31 ni PA-17.** |
| DH4-05 | Solo perfiles de prueba desechables en R0. |
| DH4-06 | Paquete `themis.research`. |
| DH4-07 | `jsonb` validado por versión. |

### Pendientes

| ID | Decisión | Estado |
|---|---|---|
| DH4-08 | Si el diario necesita alguna fecha y con qué granularidad | Pendiente de D-24. El diseño de §8 funciona sin fecha |
| ADR-0001 | Sustitución parcial (anexo B) | **Aprobada en 024-C.5** (se conserva en esta tabla como antecedente) |
| A-1 | Incluir en HER-04 el versionado de instrumento, diccionario, catálogo, consentimiento y algoritmos | Requiere autorización expresa |
| A-2 | Incluir en HER-04 la infraestructura del diario de retiro y la compuerta de restauración | Requiere autorización expresa |
| PROP-CNT-01 | Si deben contarse los rechazos sin contador de la matriz §7.4 | Propuesta al responsable de MNE-06; mientras tanto, no se cuentan |
| PROP-CNT-02 | Casilla `instrument_version = NULL` para CNT-09 con versión no reconocida | Propuesta; diseño provisional |
| PROP-CNT-03 | Unidad del rechazo de un lote por cierre | Propuesta; HER-05 |

Siguen abiertas y no las resuelve este ADR: D-19, D-24, D-25, D-26, D-29, CP-12, CP-17 y PP-10.

## Condiciones para implementar

1. Verificación independiente de esta revisión 2 por quien no la haya redactado.
2. Aceptación expresa de este ADR y, aparte, de la sustitución parcial de ADR-0001 (anexo B).
3. Autorización expresa de la implementación de HER-04 que enumere su alcance, incluida o excluida cada ampliación A-1 y A-2. HER-05, HER-06 y MNE-11 requieren autorizaciones propias.
4. Solo datos sintéticos, en perfiles de prueba desechables y en local. Sin servicios externos ni despliegues; sin migrar DEV/DEMO sin autorización.
5. Sin dependencias nuevas. Si alguna resultara imprescindible, requerirá aprobación y registro previos.
6. Crear las pruebas de arquitectura y de patrones prohibidos como pruebas propias.
7. Actualizar en el mismo cambio de implementación: `DATA-MODEL.md`, `SECURITY.md`, `TEST-PLAN.md`, `TRACEABILITY-MATRIX.md`, `BACKLOG.md`, `ATLAS-ENVIRONMENTS.md` y `AGENTS.md` §6.
8. Aprobar los criterios no condicionados y las pruebas negativas aplicables al alcance autorizado, y hacer una verificación independiente antes del cierre. Los criterios **[cond.]** se aplazan explícitamente al incremento que los habilite.
9. `research/mnemosyne/` y los documentos cerrados de MNE-05 a MNE-08 se conservan sin cambios.
10. El acta de cierre de HER-04 no declara PA-16, RF-31, PA-17, CP-12 ni B-07 acreditados, ni el instrumento congelado para R1, ni R1 autorizado.
11. Las Puertas B y B-R siguen cerradas.

## Validación pendiente

- ~~Verificación independiente de la revisión 2 y aprobación del responsable.~~ Atendidas en 024-C.4 y 024-C.5 (anexo C).
- Condiciones pendientes de implementación V-01 a V-07 y demás pendientes del anexo C.
- Revisión jurídica (calificación de datos seudonimizados, consentimiento, retiro y conservación) antes de R1. No bloquea la implementación sintética en R0.

## Anexo A. Registro de la remediación 024-C.3

### A.1 Bloqueantes del dictamen 024-C.2

| ID | Defecto | Corrección | Sección |
|---|---|---|---|
| B-1 | Lápidas dentro de la base respaldada; contradicción con ADR-0020; reaparición de respuestas retiradas | Diario independiente con cadena verificable, intención antes del borrado, fallo cerrado, compuerta de restauración y reaplicación; huella de K01; sin fechas; pruebas contra la reaparición | §8, AC-11, AC-26, pruebas 28 y 29 |
| B-2 | Inmutabilidad limitada a cuatro columnas del instrumento | Todas las columnas tras la aprobación; diccionario, catálogo, consentimiento y algoritmos; referencias aprobadas; anclaje externo | §5.1 a §5.3, AC-05, AC-20, AC-21, pruebas 11 a 13 y 17 |
| B-3 | «`synthetic_r0` permite acreditar PA-16» | Demuestra mecanismos; no acredita PA-16, no congela para R1, no es aprobación metodológica; `CHECK` de prefijo `SYN` | §5.4, AC-22, condición 10, prueba 16 |
| B-4 | Transacción «todo o nada» frente a rechazos contados; CNT-09 ausente; CNT-12 mal usado; contador de pausa inventado; contadores por campaña y no por M01a | Rechazos por código de resultado; K02 solo en el éxito; matriz con precedencia; CNT-09 con `reject_invalid`; CNT-11/CNT-12 por motivo de cierre; sin contadores nuevos (PROP-CNT-01 a 03); contadores por versión; invariante condicionado | §7, AC-07, AC-19, AC-23, AC-24, pruebas 18 a 26 |

### A.2 Observaciones del dictamen 024-C.2

| ID | Observación | Tratamiento | Estado |
|---|---|---|---|
| O-01 | Premisa inexacta: el respaldo de A no copia el volumen | Contexto y alternativa corregidos con `pg_dump` por base y la justificación real del clúster propio | Atendida |
| O-02 | Referencias a ERS §1.1 | Corregidas a ERS §1 | Atendida |
| O-03 | Pruebas de arquitectura y de patrones prohibidos citadas como existentes | Declaradas inexistentes; se crearán como pruebas propias; AC-03 y AC-18 dependen de ellas | Atendida |
| O-04 | Riesgo del proceso compartido más allá de las credenciales | Riesgo ampliado (entorno, middleware y registros comunes); credenciales solo de `research_app` en `api`; nada en `web`; decisión antes de R1 o de exponer | Atendida (§2.2, AC-17, prueba 9) |
| O-05 | Rastros temporales: WAL, `xmin`, registros de errores | Configuración ampliada, solo respaldos lógicos, exportación sin orden físico, riesgo declarado | Atendida (§6.1, AC-09, AC-18, AC-25) |
| O-06 | Plazo con `now()`; `closed` no terminal; PA′-10 y PA′-12 | `clock_timestamp()` tras el bloqueo; máquina de estados; parada inmediata; PA′-11 y PA′-13 explicados | Atendida (§7.1, §7.3, AC-19, pruebas 20 y 21) |
| O-07 | CP-12 por identificador declarado; aprobación de versiones por el operador | Roles distintos `research_operator` y `research_approver`; `session_user`; aprobación de versiones por el aprobador; simulación sin acreditación | Atendida (§9, AC-15, prueba 6) |
| O-08 | RLS por campaña incoherente; incompatibilidad con el volcado | DH4-03: sin RLS en HER-04; diseño antes de R1 compatible con respaldos | Atendida y condicionada |
| O-09 | Endurecimiento de `SECURITY DEFINER`; migrador puede desactivar disparadores | `REVOKE EXECUTE` a `PUBLIC`, privilegios por defecto, `search_path`; anclaje externo y *schema-gate*; riesgo declarado | Atendida (§5.3, §9, AC-16, AC-21, pruebas 7, 8 y 17) |
| O-10 | La base no valida los valores | Declarado; reevaluación antes de R1 | Atendida (§1, principio 4; §6) |
| O-11 | Consentimiento sin afirmación explícita | `consent_affirmed` en `admit()`; RF-31 y PA-17 no acreditados | Atendida (§7.3, §7.4, DH4-04) |
| O-12 | Código de retiro: generación y firma de `admit()` | Generación en Python; extensión de `admit()` en MNE-11; sin códigos antes de MNE-11 | Atendida (§8.1) |
| O-13 | Invariante incompatible con purgas o con la variante de D-19 | Invariante condicionado | Atendida (§7.7) |
| O-14 | Paso a datos reales cambiando el `CHECK` en la misma base | Base real en otro clúster; sin coexistencia | Atendida y condicionada (§2.4, AC-27) |
| O-15 | Ampliación del alcance de HER-04 | Tabla de alcance; ampliaciones A-1 y A-2 sujetas a autorización | Atendida (Alcance) |
| O-16 | Idempotencia de la reimportación con K03 solo en el manifiesto | Huella del lote necesaria; trasladado a HER-05 | Condicionada a HER-05 (§7.6) |

### A.3 Historial

| Revisión | Origen | Resumen |
|---|---|---|
| 1 | PROMPT 024-C.1 | Redacción inicial, SHA-256 `02db583c…df31` |
| — | PROMPT 024-C.2 | Dictamen independiente: favorable con enmiendas previas; B-1 a B-4 y 16 observaciones |
| 2 | PROMPT 024-C.3 | Remediación, SHA-256 `d01aa35f…2d5`. Estado **Propuesto** |
| — | PROMPT 024-C.4 | Verificación independiente: favorable con observaciones no bloqueantes V-01 a V-07 |
| 2 (aceptada) | PROMPT 024-C.5 | Aceptación exclusivamente para R0/S0. Solo cambian el estado, las anotaciones de aceptación y el anexo C; el diseño de la revisión 2 no se modifica. La huella de la versión aceptada consta en el [acta de aceptación](../HERMES-ADR-0021-ACCEPTANCE.md) |

## Anexo B. Sustitución parcial de ADR-0001 propuesta para aprobación posterior

**Aprobada por el responsable en 024-C.5.** El texto aceptado de ADR-0001 **no se modifica**. La sustitución se registra así:

- **Decisión sustituida en ADR-0001:** «Dos procesos desplegables: `apps/web` (Next.js) y `apps/api` (FastAPI), más una base de datos PostgreSQL.»
- **Texto propuesto:** «Dos procesos desplegables: `apps/web` (Next.js) y `apps/api` (FastAPI), más **una base de datos PostgreSQL por dominio, cada una en su propio clúster**: la del dominio A y la del dominio B de investigación (ADR-0021).»
- **Se mantiene de ADR-0001:** API de un único proceso (con la reserva de DH4-02 antes de R1); paquetes con límites verificados por pruebas; sin microservicios, colas, Redis, GPU ni bases vectoriales.
- **Registro:** en el índice `docs/adr/README.md` se anotará, junto a ADR-0001, «sustituido parcialmente por ADR-0021 (número de bases de datos)». El archivo de ADR-0001 no se edita.

## Anexo C. Aceptación 024-C.5

### C.1 Actos del responsable (024-C.5)

El responsable aceptó el dictamen independiente 024-C.4 y autorizó:

1. ADR-0021, **exclusivamente para R0/S0**.
2. La sustitución parcial de ADR-0001 conforme al anexo B.
3. Las decisiones DH4-01 a DH4-07, con sus restricciones.
4. El registro de DH4-08 como pendiente de D-24.

**Esta aceptación no autoriza la implementación.** El dictamen 024-C.4 distingue cuatro actos, que siguen siendo independientes:

| Acto | Estado |
|---|---|
| Aceptación arquitectónica (R0/S0) | **Concedida** en 024-C.5 |
| Autorización de implementación de HER-04 | **No concedida**. Requiere un acto expreso que decida A-1 y A-2 y resuelva PROP-CNT-02 |
| Cumplimiento funcional | **No acreditado**. AC-01 a AC-27 no se declaran satisfechos; PA-16 sin acreditar; RF-42 parcial; RF-31, PA-17, CP-12 y B-07 sin acreditar |
| Investigación real | **No autorizada**. Instrumento no congelado para R1; Puertas B y B-R cerradas |

### C.2 Dictamen 024-C.4 (resumen)

Verificación independiente de la revisión 2, en solo lectura y sin delegación. Informe emitido en la sesión 024-C.4 y no versionado; aquí se registra su resultado.

- **Integridad:** HEAD `e8914094a68fb9808fde55db7665c62e20dcf09e`; SHA-256 de la revisión evaluada `d01aa35f0667f889eb14415cf09283f96d69fce13e88f7e05722307d84fec2d5`; manifiesto MNE-08 20/20 (`adaa3e9c…48d5`); manifiesto MNE-07 7/7 (`87b3167b…8aebe`); documentos protegidos sin cambios respecto de HEAD; huellas del oráculo citadas en §3 localizadas en sus fuentes.
- **Bloqueantes B-1 a B-4:** resueltos.
- **Observaciones O-01 a O-16:** tratamiento respaldado en el texto; O-08, O-14 y O-16, correctamente condicionadas.
- **AC-01 a AC-27 y pruebas negativas 1 a 30:** completos y con trazabilidad suficiente, con los vacíos de V-05.
- **A-1 y A-2:** ampliaciones explícitas y legítimas. Si se excluye A-1, HER-04 no puede satisfacer AC-05, AC-06, AC-20 ni AC-22.
- **PROP-CNT-01 a PROP-CNT-03:** diferibles sin bloquear la aceptación arquitectónica (C.4).
- **DH4-01 a DH4-08:** coherentes entre sí y con el cuerpo del ADR.
- **Anexo B:** el texto citado coincide literalmente con ADR-0001 y el mecanismo respeta AGENTS.md §4.3.
- **Resultado:** favorable, con observaciones no bloqueantes V-01 a V-07.

### C.3 Condiciones pendientes de implementación (V-01 a V-07)

Se registran como **condiciones** que deberá atender la autorización de implementación de HER-04, o un ADR posterior cuando cambien una decisión. **No modifican el diseño de la revisión 2.**

| ID | Observación | Condición |
|---|---|---|
| V-01 | El instante de corte del plazo (`clock_timestamp()` tras el bloqueo, `t >` 23:59:59 del día 56) anticipa la precisión que el protocolo §8 reserva a PP-03 | Tratarlo como provisional hasta la ratificación de PP-03; la autorización de HER-04 debe declararlo así |
| V-02 | La precedencia de `duplicate` sobre `consent_missing` e `invalid` (§7.4) fija la atribución de contadores | Incluirla en la revisión metodológica de PROP-CNT-01 |
| V-03 | `research_app` puede inflar CNT-01 a CNT-05 y CNT-09 mediante `record_event` y `reject_invalid`; no puede alterar `C_g` | Declararlo como riesgo residual en la implementación |
| V-04 | `research_app` no dispone de una función de consulta del estado de la campaña, necesaria para no servir el formulario (§7.4) | Resolver en HER-06 |
| V-05 | Vacíos de trazabilidad: sin prueba explícita para `reject_invalid` con campaña cerrada ni para `record_event` fuera de `open`; la prueba de separación de OpenAPI (§10) sin criterio; la prueba 30 sin criterio (MNE-11) | Incorporarlos a AC-10, AC-23 y a las pruebas 18 y 19 en la autorización de HER-04; la prueba 30 se traza en MNE-11 |
| V-06 | La omisión de la fecha en el diario (DH4-08) es una adaptación de ADR-0020, cuya purga por días queda supeditada a D-24 | Declararla expresamente como adaptación en la implementación y resolverla con D-24 |
| V-07 | La condición 7 no incluye el SAD ni el manifiesto de anclajes de §5.3 | Incluirlos en la actualización documental de la implementación |

### C.4 Otras condiciones pendientes

| Elemento | Condición |
|---|---|
| A-1 y A-2 | Requieren autorización explícita de implementación |
| PROP-CNT-02 | Resolver **antes de implementar** HER-04 |
| PROP-CNT-01 | Resolver antes del **cierre técnico** de HER-04 y, en todo caso, antes de HER-06 |
| PROP-CNT-03 | Resolver antes de HER-05 |
| PP-03 y DH4-08 | Mantienen sus decisiones pendientes |
| AC-01 a AC-27 | No se declaran satisfechos |
| PA-16 / RF-42 | PA-16 sin acreditar; RF-42 parcial |
| HER-05, HER-06, MNE-11 | No autorizados |
| Puertas B y B-R | Cerradas |

Las resoluciones de PROP-CNT-01 a PROP-CNT-03 requieren una revisión metodológica nueva de MNE-06; los documentos cerrados de MNE-05 a MNE-08 no se editan.

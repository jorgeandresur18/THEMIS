# HER-04 · integración local en CASA (024-C.12)

**Alcance:** R0/S0, solo datos SINTÉTICOS, perfil científico desechable local. Base: `work/her-04-r0` en `cbe2674e002303cab07307c81485f69b5fd633f3`, manifiesto de 46 archivos verificado (SHA-256 `a3fedee6…610ab`). DEV y DEMO no se arrancaron ni modificaron. **HER-04 no está cerrado:** este registro precede a la verificación independiente y al cierre formal. PA-16 sigue sin acreditar, RF-42 sigue parcial, el instrumento no está congelado para R1 y las Puertas B y B-R siguen cerradas.

## Entorno

| Elemento | Valor |
|---|---|
| Docker | Engine 29.10.1 (Docker Desktop local) |
| PostgreSQL | 17.12, imagen `postgres:17-alpine@sha256:69bacad2…cd67` (fijada, `pull_policy: never`) |
| Python | 3.12.0 (`apps/api/.venv`) y 3.13.18 (imagen `themis-api:test`); SQLAlchemy 2.1.10, psycopg 3.3.10, Alembic 1.20.1 |
| Calidad | Ruff 0.17.7 y mypy 2.4.1 (`strict`), los ya declarados; sin dependencias nuevas |
| Red | `research-db`: red interna, sin puertos publicados. Destinos de restauración: `network_mode: none` |
| Secretos | 14 contraseñas desechables y distintas (origen y restauración), fuera del repositorio |

## Defectos encontrados y corregidos

| ID | Defecto | Efecto | Corrección |
|---|---|---|---|
| D-01 | `provision_inventory` registraba los códigos retirados antes de registrar `SYN-INSTR-S0-v0.2`, la versión a la que se vinculan | El aprovisionamiento fallaba siempre en PostgreSQL | Los códigos se registran después del borrador vigente y antes de aprobarlo, de modo que la aprobación comprueba la no reutilización (`storage/provision.py`). Se verificó la reanudación sobre el estado parcial y la idempotencia |
| D-02 | El volcado contiene `ALTER DEFAULT PRIVILEGES FOR ROLE research_migrator`, que `pg_restore --role=research_owner` no puede aplicar | Ninguna restauración real podía completarse; el destino quedaba vacío (transacción única) | Solo se excluyen las entradas `DEFAULT ACL` de la lista TOC, que `init-research.sh` ya establece de forma idéntica en cada clúster. Todas las demás concesiones se restauran (sin `--no-acl`). Tras restaurar se exige que los privilegios por defecto de `research_owner` y `research_migrator` sigan sin conceder EXECUTE a PUBLIC (`lifecycle/pg_archive.py`, 2 pruebas unitarias nuevas) |
| D-03 | Las violaciones de restricción escribían `DETAIL: Failing row contains (…)` o `Key (…)=(…)` en el registro del clúster | Exposición de filas, huellas o claves en el registro (§6.1, AC-18, AC22-03, prueba 10) | `log_error_verbosity=terse` en `research-db` y en el destino de restauración. Complementa la lista de §6.1 sin contradecirla. Escáner `scripts/research/scan_logs.py` |
| D-04 | `mypy --strict` fallaba en `lifecycle/restore.py:42` (`hashlib.file_digest` con `BinaryIO`) | Incumplía la configuración vigente | Anotación precisa `BufferedReader`, sin cambio de comportamiento |
| D-05 | 14 archivos de HER-04 sin formato de Ruff y 10 avisos E501/I001 heredados del WIP | Incumplía la configuración vigente | `ruff format` y ordenación de importaciones, solo en archivos de HER-04; sin cambio semántico |

Ajustes de procedimiento: `compose.integration.yaml` incorpora el perfil `integration-extended`. `research-gate` y `research-storage-ready` pertenecen a ambos perfiles, de modo que la cadena `gate → storage-ready` también precede a las pruebas complementarias.

## Resultados

| Verificación | Resultado |
|---|---|
| MNE-08 (regresión) | **167/167** en 3.12.0 y 3.13.18; Ruff y mypy estricto sin errores |
| HER-04 unitarias | **26/26** (24 previas y 2 de regresión de D-02) en 3.12.0 y 3.13.18 |
| `apps/api` completa (venv) | 41 aprobadas y 40 omitidas, que requieren la base del dominio A, no arrancada |
| Ruff / mypy `apps/api` | `ruff check .`, `ruff format --check .` y `mypy src tests` sin errores (77 archivos), en el venv y en la imagen |
| Equivalencia del puerto (AC-14) | 433 filas, 8 mutaciones, 2 huellas y 1 alteración detectada, en 3.12 y 3.13 |
| Migración independiente | `r0001_scientific_storage` en `ops.alembic_version`; esquemas propiedad de `research_owner`; reejecución sin cambios |
| Aprovisionamiento | 2 algoritmos, 6 versiones (v0.1 aprobada y retirada) y 2 códigos retirados; operador y aprobador distintos; idempotente (sin eventos nuevos en la segunda ejecución) |
| Compuerta de arranque | Falla cerrada sobre la base vacía y ante **12/12** alteraciones: anclaje, carga coherente, reactivación de v0.1, retiro de v0.2, consentimiento, códigos retirados de más o de menos, versión desconocida, anclaje ausente, revisión, manifiesto externo y cadena `gate → storage-ready` |
| Integración de TRABAJO (`check_postgres.py`) | **5/5**, ejecutada mediante la cadena declarada |
| Integración complementaria (`check_postgres_extended.py`) | **53/53**: admisión, plazo, límite, estados, segregación, atomicidad, matriz de privilegios, SYN-C3-01 a SYN-C3-24, N22-01 a N22-04, esquema y aislamiento |
| Respaldo y restauración (A-2) | Volcado con `research_backup` y manifiesto con límite del diario. Restauración en un destino sin red: paridad de revisión, versiones, anclajes, campañas, claves, bitácora, funciones y ACL. La respuesta retirada después del respaldo **no reaparece**, CNT-10 = 1 y `C_g` no cambia. Constancia en `ops.restore_verification` |
| Negativas de restauración | **11/11** se detienen antes de tocar el destino: cabeza custodiada, entorno, volcado corrupto o ausente, diario truncado, alterado o revertido, y manifiesto alterado |
| Fallos inyectados | **4/4** sin constancia de éxito ni acceso: reaplicación fallida, respuesta persistente, diario modificado durante la restauración y repetición sobre un destino ya restaurado |
| Registros | `scan_logs.py` sin patrones prohibidos en origen ni destino tras la corrección D-03 (antes: 8 códigos SYN, 3 huellas y 11 líneas DETAIL) |
| Reproducibilidad | Tres rondas completas desde cero; la última con el código final: mismas huellas de versiones, anclajes, ACL y funciones |

## Estado de los criterios (ADR-0021 con las sustituciones de ADR-0022)

**Leyenda:** ✓ verificado localmente en R0/S0 · ◐ parcial · ⧗ condicionado a otro incremento o decisión. Ninguna marca acredita PA-16, CP-12 ni B-07.

| Criterio | Estado | Evidencia o pendiente |
|---|---|---|
| AC-01 | ✓ (024-C.13) | Clúster, volumen, red, superusuario y credenciales propios. Frente a un clúster desechable del dominio A (`themis-dike-test-*`, revisión `0011_temporal_attribution`): sin roles `research_*` ni esquemas científicos en A, sin roles `themis_*`/`postgres` ni esquema `atlas` en B, sin volúmenes ni redes compartidos |
| AC-02 | ✓ (024-C.13) | Con las contraseñas reales de cada perfil desechable, y controles positivos previos: `themis_app` y `themis_migrator` fallan la autenticación en `research-db`; `research_app`, `research_migrator` y `research_backup` la fallan en el `db` del dominio A. Además, cada clúster es inalcanzable desde la red del otro |
| AC-03 | ✓ | `test_research_architecture.py` |
| AC-04, AC-15, AC-16 | ✓ | Matriz rol × función y tabla exacta; PUBLIC sin EXECUTE; sin atributos de clúster; segregación operador/aprobador; `search_path` fijo; sin objetos homónimos. Reanudación tras pausa ordinaria y tras parada inmediata con corrección aprobada hacia un segundo instrumento sintético de prueba, en un proyecto desechable propio (024-C.13) |
| AC-05, AC-06, AC-20, AC-21, AC-13 | ✓ | Inmutabilidad (también para el propietario), huellas, algoritmo registrado, referencias en borrador, códigos retirados, compuerta, `synthetic_r0` y `dataset_kind` |
| AC-07 | ✓ / ⧗ | `500 − C_g` con concurrencia mixta, duplicados e invariante §7.7. El lote queda condicionado a HER-05 |
| AC-08 | ✓ | Claves ajenas a la versión rechazadas en la base; estados distintos por el puerto (AC-14) |
| AC-09 | ✓ | Lista cerrada de columnas, sin columnas de tiempo en `corpus`, `track_commit_timestamp` y `archive_mode` desactivados |
| AC-10 | ✓ técnico / ⧗ aceptación de la precisión | Solo `plpgsql`; sin servidores remotos, publicaciones ni suscripciones; `dblink` y `postgres_fdw` rechazados a todos los roles. **Compuerta reforzada (024-C.13)** ante cualquier otra extensión: T13 a T15. Precisión P-AC10-01 a 03 pendiente de aceptación: [precisión AC-10](HERMES-AC-10-PLPGSQL-PRECISION.md) |
| AC-11 | ✓ [A-2] (024-C.13; disposición de volúmenes en 024-C.15) | Restauración aislada desde `research-backup` con el diario de `research-lifecycle-data`, manifiesto, continuidad del diario y reaplicación antes de la constancia. El volcado del dominio A (formato y rol de `scripts/lifecycle.py`, sobre el clúster desechable migrado y sin datos) no contiene objetos ni códigos científicos. El volcado científico no contiene objetos del dominio A y sí sus 7 734 líneas de datos sintéticos (control) |
| AC-12, AC-18 | ✓ / ◐ ⧗ HER-06 | Bitácora sin K01, K02 ni valores; acciones en la misma transacción. Registros de los clústeres de origen, restauración y reanudación limpios (D-03). **AC-18 sigue parcial:** no hay registros de aplicación porque el proceso `api` no integra el almacenamiento hasta HER-06 |
| AC-14, AC-19, AC-24, AC-27 | ✓ (AC-19: R-AC19-01 corregido en 024-C.16.1, pendiente de verificación independiente) | Puerto; máquina de estados, pausa sin detener el plazo y hora posterior al bloqueo; atomicidad ante errores internos; solo perfiles desechables |
| AC-17 | ⧗ HER-06 | El proceso `api` todavía no consume el almacenamiento científico; no hay entorno `api` ni `web` que comprobar |
| AC-22 | ◐ | Prefijo `SYN` y `r1` rechazados. Las declaraciones corresponden al acta de cierre, todavía no emitida |
| AC-23 (AC22-01, AC22-05) | ✓ | Matriz §3 por ambas vías y dominio de códigos (CNT-06 residual, CNT-14 y CNT-18 rechazados) |
| AC22-02, -03, -04, -06, -08 | ✓ | Atribución AV-01 a AV-08, minimización (base y registros), invariancia I-02, preservación y no incremento |
| AC22-07, AC22-09, AC-25 | ⧗ | MNE-09 y HER-05 |
| AC-26 | ✓ [A-2] / ⧗ | La compuerta y la no reaparición se verificaron; el retiro extremo a extremo queda para MNE-11 |
| N22-01 a N22-04 | ✓ | `reject_invalid` en campañas cerradas, `record_event` fuera de `open`, valores declarados ausentes y concurrencia mixta cerca de 500 |
| V-05 | ✓ / ⧗ HER-06 | Casos de `reject_invalid` y `record_event` cubiertos. La prueba de separación OpenAPI queda para HER-06, porque no hay rutas científicas |
| Pruebas negativas 1–29 | ✓ salvo 9 (⧗ HER-06) y 26 (⧗ HER-05) | 1: `check_domain_separation.ps1`. 21: `closed → paused`, `closed → open`, terminación y corrección sobre una campaña cerrada por cada motivo, y reconfiguración (024-C.13). Resto: `check_postgres*.py`, `check_gate.ps1`, negativas y fallos de restauración |
| Prueba 30 | ⧗ | MNE-11 |

## AC-10: precisión documental propuesta sobre `plpgsql`

> **024-C.13:** el refuerzo descrito al final de esta sección se implementó por autorización del responsable. La redacción vigente para aceptación y sus limitaciones están en la [precisión AC-10](HERMES-AC-10-PLPGSQL-PRECISION.md). Esta sección conserva el análisis de 024-C.12.

**Hechos comprobados en PostgreSQL 17.12, imagen fijada:**

- `pg_extension` contiene solo `plpgsql 1.0`, en `pg_catalog`, con OID de arranque y propiedad del superusuario de arranque. Lo crea `initdb` en `template1` y, por tanto, existe en toda base nueva (`postgres`, `template1` y `themis_research_test`).
- Ninguna migración ni rol ejecuta `CREATE EXTENSION`. Las funciones usan los lenguajes `plpgsql` y `sql`.
- Existen 59 extensiones disponibles **sin instalar** en la imagen. `dblink` y `postgres_fdw` se rechazan a los seis roles de conexión, incluido el propietario mediante el migrador.
- **Riesgo residual:** `research_owner`, al que pertenece `research_migrator`, es propietario de la base y tiene `CREATE` sobre ella. Por eso podría instalar extensiones *trusted* (por ejemplo, `pgcrypto`) en una migración futura. Ningún control en ejecución lo impide hoy; solo lo detectan la prueba de integración y la revisión.

**Redacción propuesta (para decisión del responsable; ADR-0021 no se ha modificado):**

> En AC-10 y en §6.1/§10, «ninguna extensión» significa que `pg_extension` contiene exclusivamente `plpgsql`, el lenguaje procedimental incorporado que `initdb` instala en `template1` en toda instalación de PostgreSQL 17. Ninguna migración, rol ni procedimiento ejecuta `CREATE EXTENSION`. La verificación exige `pg_extension = {plpgsql}`, `pg_foreign_server`, `pg_foreign_data_wrapper`, `pg_publication` y `pg_subscription` vacíos, y el rechazo de `dblink` y `postgres_fdw` para todos los roles de conexión.

**Opción de refuerzo, no implementada:** que la compuerta de arranque falle si `pg_extension` difiere de `{plpgsql}`. Cerraría el riesgo residual en tiempo de ejecución. Requiere autorización, porque amplía la semántica de la compuerta.

## Comprobaciones complementarias (024-C.13)

Base: el mismo árbol de trabajo, con el manifiesto 49/49 (`551a9e92…ffdf`) verificado antes de empezar. Sin dependencias nuevas, sin cambios en DEV, DEMO ni `main`, y sin cambios en el SQL de la migración, en los instrumentos cerrados (S0 v0.1 y v0.2) ni en `HERMES-RESEARCH-ANCHORS.json`.

| Cambio | Archivo |
|---|---|
| Compuerta de arranque: `verify_extensions` (AC-10) | `storage/version_gate.py`, `tests/test_research_version_gate.py` |
| Batería de alteraciones de la compuerta, ahora versionada, con T13 a T15 | `scripts/research/check_gate.ps1` |
| Separación de dominios A/B (AC-01, AC-02 y respaldos de AC-11) con un proyecto desechable del dominio A, que se elimina con sus volúmenes al terminar | `scripts/research/check_domain_separation.ps1` |
| `closed` terminal para los tres motivos; reanudación tras pausa ordinaria | `scripts/research/check_postgres_extended.py` |
| Reanudación tras parada inmediata y corrección hacia `SYN-INSTR-x-resume`, instrumento sintético de prueba, en un proyecto propio (`integration-resumption`) | `scripts/research/check_postgres_resumption.py`, `compose.integration.yaml` |

| Verificación | Resultado |
|---|---|
| Unitarias HER-04 | **28/28** (26 previas y 2 de AC-10) en 3.12.0 y 3.13.18 |
| `apps/api` completa | 43 aprobadas y 40 omitidas (requieren la base del dominio A) |
| MNE-08 y puerto (AC-14) | 167/167; 433 filas, 8 mutaciones y 2 huellas |
| Ruff y mypy estricto | Sin errores en `apps/api` y `scripts/research` (78 archivos fuente), en el venv y en la imagen |
| Migración y aprovisionamiento desde cero, dos veces cada uno | Correctos e idempotentes |
| `check_postgres.py` / `check_postgres_extended.py` | **5/5** / **55/55** |
| `check_gate.ps1` | **15/15**: T01 a T15, más la apertura final |
| `check_domain_separation.ps1` | **18/18** |
| `check_postgres_resumption.py` | **1/1**: estado, corrección, transiciones, contadores, respuestas y no alteración de los instrumentos cerrados. Después, la compuerta de ese proyecto **se niega a abrir**, como corresponde: la versión aprobada de prueba no está en el inventario anclado |
| Respaldo y restauración | La respuesta retirada no reaparece, CNT-10 = 1 y la paridad se mantiene en las 15 métricas. El código de respaldo y restauración no cambió en 024-C.13; las 11 negativas y los 4 fallos de 024-C.12 siguen vigentes |
| `scan_logs.py` | Sin patrones prohibidos en los clústeres de origen, restauración y reanudación |
| Documentos protegidos | ADR, ERS, actas, documentos MNEMOSYNE, anclajes, `AGENTS.md`, SAD, `research/` y SQL de la migración sin cambios respecto de `cbe2674`. Los tres borradores locales conservan sus huellas |

### Criterios condicionados a otros incrementos

| Incremento | Criterios y pruebas |
|---|---|
| HER-05 | AC-07 (lote), AC22-09, prueba 26 y casilla de versión de CNT-13 |
| HER-06 | AC-17, la parte de AC-18 relativa a registros de aplicación, prueba 9 y prueba de separación OpenAPI (V-05) |
| MNE-09 | AC-25 y AC22-07 (T-14) |
| MNE-11 | Retiro extremo a extremo (AC-26), prueba 30 y tratamiento de la huella de K02 de respuestas retiradas |

### Bloqueantes para el cierre de HER-04 dentro de su alcance

No queda **ningún bloqueante técnico** conocido: todos los criterios no condicionados están verificados en local. El cierre depende de:

1. **La verificación independiente** de este estado, que es el siguiente paso.
2. **La aceptación expresa de la [precisión AC-10](HERMES-AC-10-PLPGSQL-PRECISION.md)** (P-AC10-01 a P-AC10-03).
3. **La confirmación del responsable** de que AC-17, la parte de AC-18 relativa a la aplicación, la prueba 9 y la separación OpenAPI se trasladan a HER-06. ADR-0021 las enuncia sin condición, pero no existe proceso `api` científico que verificar.
4. **El acta de cierre**, que debe incluir las declaraciones de AC-22: PA-16 sin acreditar, instrumento no congelado para R1 y R1 no autorizado.

## Corrección de los bloqueantes del dictamen 024-C.14 (024-C.15)

Base: el mismo árbol de trabajo, con el manifiesto 54/54 (`70cf204d…9a93`) verificado antes de empezar. Sin dependencias nuevas, sin cambios en DEV, DEMO ni `main`, y sin cambios en el SQL de la migración, en S0 v0.1/v0.2 ni en `HERMES-RESEARCH-ANCHORS.json`.

### Bloqueante A-2: disposición de volúmenes de ADR-0021 §8.2, §8.4 y §9

**Defecto.** El diario, el volcado y el manifiesto se escribían en rutas arbitrarias del equipo anfitrión: los volúmenes `research-lifecycle-data` y `research-backup` no existían.

**Corrección.**

| Pieza | Comportamiento |
|---|---|
| `scripts/research/compose.archive.yaml` | Volúmenes **externos con nombre fijo**, `themis-research-lifecycle-data` y `themis-research-backup`, con etiquetas `themis.domain=research` y `themis.purpose`. Los manejan tres servicios auxiliares de una sola ejecución con la imagen PostgreSQL fijada, raíz de solo lectura, `cap_drop: ALL` y `no-new-privileges`: `research-lifecycle` (sin red; único que monta el diario), `research-backup-store` (sin red) y `research-backup-client` (solo `research-backend`, con `research_backup`) |
| `lifecycle/pg_archive.py` | `initialize_evidence` crea los volúmenes y el diario vacío y se niega si ya existen. `write_logical_backup` comprueba la identidad, vuelca en el volumen y publica el manifiesto (sin sobrescribir) solo si el diario no cambió; si cambió, elimina el volcado. `VolumeEvidence` relee volcado y diario desde sus volúmenes en cada paso. `append_test_intent` es la inyección sintética que prevé §8.4 |
| `lifecycle/restore.py` | `restore_from_evidence` usa la misma secuencia que `restore_isolated`, que se conserva para las rutas locales, con la evidencia leída de su custodia. Antes de registrar el éxito vuelve a verificar volcado y diario |
| `scripts/research/archive.py` | Subcomandos `init`, `backup`, `inject-test-intent` y `restore --backup --journal-head --target-project`. No acepta rutas; el destino debe ser otro proyecto |

Un defecto adicional apareció en la primera ejecución: `restore_dump` pasaba el volcado en memoria como `stdin`, lo que exige un descriptor de archivo. Ahora lo envía como bytes y tiene una aserción unitaria de regresión.

**Evidencia (`scripts/research/check_archive.ps1`, 36/36; la cifra de 35 era un error de recuento, corregido en 024-C.16.1):**

| Grupo | Comprobaciones |
|---|---|
| E01–E03 · disposición y separación | Volúmenes creados una vez y nunca reinicializados; diario vacío; ninguno montado en `research-db` ni retenido por contenedores; distintos de `research-db-data` y de los volúmenes del dominio A |
| E04–E05 · respaldo | Volcado y manifiesto solo en `research-backup`; manifiesto ligado al entorno y al límite del diario; huella igual al volcado almacenado. Intención sintética posterior, con su cabeza en custodia independiente; el diario no forma parte del volcado |
| E06 · persistencia independiente | `down -v` del perfil elimina `research-db` y `research-db-data`; diario, volcado y manifiesto quedan byte a byte iguales |
| F01–F14 · fallo cerrado | Se detienen sin tocar el destino: cabeza custodiada distinta, respaldo desconocido o nombre malformado, entorno distinto, volcado corrupto o perdido, manifiesto perdido o alterado, diario perdido, truncado, alterado o revertido, y **pérdida del volumen del diario completo**. La evidencia queda intacta tras las pruebas |
| E07–E10 · restauración desde la disposición aprobada, con el origen ya destruido | Restauración correcta; la respuesta retirada **no reaparece** (CNT-10 = 1, `C_g` intacto); paridad con el origen destruido en contadores, versiones, anclajes, claves, campañas y bitácora; constancia ligada al volcado y a la cabeza custodiada; destino sin red, cerrado a la aplicación y sin volúmenes de evidencia; no se restaura dos veces; registro sin patrones prohibidos |

El retiro extremo a extremo sigue fuera de HER-04 (MNE-11).

### Bloqueante AC-19: admisión validada por la versión aprobada y anclada

**Defecto.** `submit()` solo validaba S0 v0.2 (`INSTRUMENT_VERSION` e `ITEM_BY_VAR` fijos). Tras una corrección hacia otra versión aprobada, ninguna respuesta podía admitirse por el adaptador.

**Corrección.**

- `storage/versions.py` · `AnchoredVersions` resuelve la versión en `instrument.approved_versions`, que `research_app` puede leer. Solo la acepta si está aprobada en ese momento, es un instrumento, figura en los anclajes con los que arrancó el proceso y su carga almacenada reproduce la huella anclada y se recodifica de forma canónica (`domain/instrument.instrument_from_payload`). Una versión en borrador, retirada, desconocida, no anclada o alterada no se resuelve y llega a la base sin respuestas, donde la matriz decide.
- `submit(..., versions=...)` valida contra los ítems de esa versión (`validate_record(items=...)`). Por omisión, `validate_record` conserva el comportamiento de S0 v0.2, como confirman las 433 filas de equivalencia con el oráculo.
- **Instrumento de prueba.** `SYN-INSTR-x-resume` es S0 v0.2 más el código `hybrid_site` en V17. Se define en `scripts/research/fixtures/syn-test-instrument.json` y se ancla por separado en `syn-test-anchors.json` (`cffb2ff6…2849`). `load_inventory_manifest` solo admite esta extensión con ambos archivos, en el espacio `SYN-INSTR-x-`, sin solaparse con el inventario científico y con referencias aprobadas. La compuerta sigue exigiendo coincidencia exacta y `provision` se niega a registrarlo.

**Evidencia (`check_postgres_resumption.py`, proyecto propio):**

1. **Antes del reinicio**, con el proceso anclado solo al inventario científico:
   - admisión de S0 v0.2 por `submit()`;
   - parada inmediata;
   - corrección: el operador no puede hacerla y no se admite un reemplazo en borrador;
   - aprobación de la reanudación por un rol distinto y reanudación;
   - la versión nueva, aprobada pero no anclada para el proceso, se rechaza por `submit()` (CNT-09), sin respuestas almacenadas.
2. **Reinicio:** la compuerta solo con los anclajes científicos **se niega**; con los anclajes científicos y los de prueba **abre**; `storage-ready` correcto.
3. **Después del reinicio:**
   - `submit()` admite la versión nueva con `hybrid_site` y con respuestas ordinarias;
   - rechaza un código no listado (vía `reject_invalid`) y un duplicado;
   - rechaza S0 v0.2 (anclada pero ya no elegible), S0 v0.1 retirada, la versión en borrador, una versión desconocida y una versión aprobada fuera de todo anclaje;
   - los contadores y las respuestas coinciden exactamente;
   - S0 v0.1/v0.2 quedan intactos;
   - al final, la compuerta con anclajes de prueba **se niega** por la versión aprobada sin anclar.

Unitarias nuevas: `test_research_versions.py` (7 pruebas) y casos añadidos en `test_research_submissions.py` y `test_research_pg_archive.py`.

### Resultados de 024-C.15

| Verificación | Resultado |
|---|---|
| Unitarias HER-04 | **42/42** con 23 subcasos, en 3.12.0 y 3.13.18 |
| `apps/api` completa | 57 aprobadas y 40 omitidas (requieren la base del dominio A), en 3.12 y 3.13 |
| MNE-08 y puerto (AC-14) | 167/167; 433 filas, 8 mutaciones y 2 huellas |
| Ruff y mypy estricto | Sin errores en `apps/api` y `scripts/research` (80 archivos fuente), en el venv y en la imagen |
| Integración (PostgreSQL 17.12) | `check_postgres.py` 5/5; `check_postgres_extended.py` 55/55; `check_gate.ps1` 15/15; `check_domain_separation.ps1` 18/18; `check_archive.ps1` 36/36 (35 en el original; corregido en 024-C.16.1); `check_postgres_resumption.py` 2/2 fases con las tres compuertas esperadas |
| `scan_logs.py` | Sin patrones prohibidos en origen, restauración y reanudación |

## Remediación de R-AC19-01 del dictamen 024-C.16 (024-C.16.1)

**Base:**
- El mismo árbol de trabajo: HEAD `cbe2674`, con el manifiesto 60/60 (`05c341cd…2b62`) verificado antes de empezar.
- Sin dependencias nuevas y sin cambios en DEV, DEMO, `main`, el SQL de la migración, S0 v0.1/v0.2, `HERMES-RESEARCH-ANCHORS.json`, los fixtures de prueba ni `research/mnemosyne`.
- El responsable aceptó el resultado de A-2 para R0/S0, sin declarar cerrado HER-04.
- **La sesión que verificó en 024-C.16 es la misma que implementa esta remediación.** Su verificación independiente corresponde a otra sesión.

**Hallazgo.**
- En la ruta por versión, V13 se validaba con la lista fija de S0 v0.2 (`rules.py`). Un código eliminado por la versión anclada se admitía y uno añadido se rechazaba.
- La base solo comprueba las claves de `answers`, así que no había segunda línea de defensa.

**Decisiones del responsable.**
- Corregir V13 con los códigos y las restricciones de la versión.
- No desarrollar un motor general de reglas.
- Rechazar explícitamente las versiones con reglas que el validador no pueda representar.

**Corrección.**

| Pieza | Comportamiento |
|---|---|
| `domain/rules.py` · `_check_value` | V13 admite exactamente los códigos de la versión validada. `none` es exclusivo solo si esa versión lo lista; los estados siempre son exclusivos y los códigos repetidos se rechazan. Con S0 v0.2 el resultado no cambia, porque el conjunto de códigos es el mismo |
| `domain/rules.py` · `require_supported_items` | Rechaza (`UnsupportedInstrument`) una versión que falte alguna de las variables de presentación o salto (V17, V02, V16, V06a, V06b, V06c y V13) o que haga alguna de estas cosas: <ul><li>marcar como territorial una variable distinta de V02 y V16, o quitar esa marca a V02 o V16;</li><li>marcar como de selección múltiple una variable distinta de V13, o quitársela a V13;</li><li>dar el estado `SE` a una variable que no sea destino de salto, o quitárselo a un destino de salto;</li><li>cambiar los códigos especiales de V02 o asignar códigos a V16;</li><li>eliminar los códigos que usan las reglas (`fixed_site`, `itinerant` y `no_fixed_site` en V17; `yes` en V06a);</li><li>repetir códigos, usar un estado reservado como código o reutilizar un código retirado.</li></ul>Los cambios de códigos y estados ordinarios, y las variables ordinarias añadidas o eliminadas, sí son representables. **Convención:** en V13, todo código añadido es acumulable; el único exclusivo es `none`, porque la carga canónica no puede declarar otra exclusividad |
| `validate_record(items=…)` | Con ítems de una versión no representable, rechaza la fila (RL-03) sin recurrir a S0 v0.2. Sin `items`, conserva la ruta histórica (oráculo de MNE-08) |
| `storage/versions.py` | El resolvedor no resuelve una versión no representable: llega a la base sin respuestas y cuenta en CNT-09 |
| `lifecycle/inventory_manifest.py` | Cualquier versión activa no representable del inventario anclado (científico o de prueba) se rechaza al cargarlo, y la compuerta de arranque no abre |

**Verificación (024-C.16.1).**

| Verificación | Resultado |
|---|---|
| `test_research_version_rules.py` | **9/9** con 70 subcasos:<ul><li>Versión que elimina un código de V13: el código no se admite.</li><li>Versión que añade un código: se admite, también combinado, y se rechaza con `none` o con un estado.</li><li>Versión sin `none`: `none` no se admite.</li><li>Equivalencia de la ruta por versión con S0 v0.2 en 13 valores de V13.</li><li>Ocho estructuras representables aceptadas y 16 no representables rechazadas en el validador, el resolvedor, `submit()` y el inventario de arranque.</li></ul> |
| Mutaciones | Se detectan cuatro: la lista fija de V13, y la ausencia del rechazo en el validador, en el resolvedor y en el inventario |
| AC-19 en PostgreSQL 17.12 (proyecto desechable `themis-research-c162-resume`) | **11/11:** <ul><li>migración y aprovisionamiento;</li><li>`BeforeRestart`;</li><li>compuerta con anclajes científicos (se niega), con anclajes de prueba (abre) y `storage-ready`;</li><li>`AfterRestart`;</li><li>`VersionRules`: eliminado → CNT-09, conservado → admitido, añadido con otro → admitido, añadido con `none` → CNT-09, versión no representable → CNT-09 sin validar; las respuestas almacenadas coinciden;</li><li>las dos compuertas finales se niegan.</li></ul>Registros sin patrones prohibidos. En una primera ronda (`c161`), una expectativa de la prueba asignaba por error los rechazos por valor a CNT-07. El estado observado ya era correcto; se corrigió la expectativa y se repitió la prueba en un proyecto nuevo |
| Regresión HER-04 | **51/51** con 93 subcasos (`-k research`). `apps/api` completa: 66 aprobadas y 40 omitidas (requieren la base del dominio A). En 3.12.0 y 3.13.18 |
| MNE-08 y puerto (AC-14) | 167/167; 433 filas, 8 mutaciones, 2 huellas y 1 alteración detectada, en 3.12 y 3.13 |
| Ruff y mypy estricto | `ruff check`, `ruff format --check` (`apps/api` y `scripts/research`) y `mypy src tests` (81 archivos) sin errores. `check_postgres_resumption.py`, sin errores con mypy |
| A-2 | No se repitió la batería (acreditada en 024-C.16). El código de respaldo y restauración no cambió |

**Observación sobre mypy.** La cifra «80 archivos fuente» de 024-C.15 corresponde a `mypy src tests`. `mypy` sobre `scripts/research` no estaba limpio antes de esta remediación: `check_postgres_extended.py`, que este incremento no modifica, tiene 4 errores de tipos. En `check_postgres_resumption.py` se corrigió el único error, en `responses()`.

### Observaciones O-1 a O-4 del dictamen 024-C.16

| ID | Observación | Tratamiento |
|---|---|---|
| O-1 | Los nombres de los volúmenes de evidencia están fijados: `pg_archive.py` (`LIFECYCLE_VOLUME`, `BACKUP_VOLUME`) y `compose.archive.yaml`. También lo están el origen (`themis-research-test`) y los destinos (`a2`, `a2-neg`) de `check_archive.ps1`, y la reproducción usa `-ResetEvidence`. Por eso A-2 no puede reproducirse por segunda vez en el mismo equipo sin destruir la evidencia anterior, y hay una sola evidencia por instalación de Docker. La reproducción de AC-19 de este registro usa además el proyecto `themis-research-resume`, que ya existe como evidencia | **Mejora posterior, no implementada:** parametrizar los nombres (volúmenes, origen y destinos) con un valor por omisión igual al actual y prohibir el reinicio sobre evidencia ajena. Debe hacerse antes de HER-06 o MNE-11. Hasta entonces, toda reproducción usa nombres propios sin colisión (024-C.16 usó un arnés externo). Los volúmenes existentes no se borran, reinicializan ni modifican |
| O-2 | `check_archive.ps1` emite 36 comprobaciones, no 35 | Corregido en este registro y en `BACKLOG.md` |
| O-3 | `down -v` sin perfiles activos deja detenidos los contenedores auxiliares de `gate` y `storage-ready` | Cosmético: sin volúmenes ni red propia. Sin cambio |
| O-4 | F13 borra y recrea el volumen del diario a partir de una copia temporal. Por eso el volumen `themis-research-lifecycle-data` de 024-C.15 tiene una fecha de creación posterior a la del respaldo | Es lo que el diseño de la prueba prevé. Si F13 se interrumpe, la copia queda en el volumen temporal. Sin cambio |

## Limitaciones y observaciones

- Verificación local en un único equipo, con Docker Desktop y sin CI. No sustituye la verificación independiente.
- Las pruebas complementarias usan el superusuario de arranque **solo como accesorio**: adelantar un plazo, retener un bloqueo e inyectar un fallo. El servicio que las ejecuta recibe esa credencial exclusivamente en el perfil `integration-extended`.
- Durante la restauración, `pg_restore` copia el volcado a un directorio temporal del contenedor de destino, sin red, y lo elimina al terminar.
- Tras reaplicar un retiro, la huella de K02 de la respuesta retirada se conserva en `admission.submission_keys`. Es coherente con la prevención de duplicados, pero el tratamiento extremo a extremo corresponde a MNE-11.
- `ops.restore_verification` se crea al registrar la constancia y no forma parte de la migración. Solo existe en destinos restaurados.
- Se conservan detenidos, sin red y como evidencia, los destinos de restauración de las rondas. El destino `themis-research-restore-a` documenta el fallo D-02. No hay ningún respaldo del dominio A ni datos reales.

## Reproducción

Desde la raíz, con las variables `RESEARCH_DB_*_PASSWORD` y `RESEARCH_RESTORE_*_PASSWORD` desechables y distintas:

```powershell
$files = @('-f', 'scripts/research/compose.yaml', '-f', 'scripts/research/compose.integration.yaml')
docker compose @files up -d --wait research-db
docker compose @files run --rm --no-deps research-migrate
docker compose @files run --rm --no-deps research-provision
docker compose @files --profile integration run --rm research-integration
docker compose @files --profile integration-extended run --rm --no-deps research-integration-extended
docker logs themis-research-test-research-db-1 2>&1 | python -B scripts/research/scan_logs.py
powershell -NoProfile -File scripts/research/check_gate.ps1
powershell -NoProfile -File scripts/research/check_domain_separation.ps1

# A-2 (destructive for the disposable profile: ends with `down -v` of themis-research-test)
powershell -NoProfile -File scripts/research/check_archive.ps1 -ResetEvidence

# AC-19 in a separate disposable project
$env:COMPOSE_PROJECT_NAME = 'themis-research-resume'
docker compose @files up -d --wait research-db
docker compose @files run --rm --no-deps research-migrate
docker compose @files run --rm --no-deps research-provision
docker compose @files --profile integration-resumption run --rm research-integration-resumption
docker compose @files --profile integration-resumption run --rm --no-deps research-gate             # must fail
docker compose @files --profile integration-resumption run --rm --no-deps research-gate-test-anchors
docker compose @files --profile integration-resumption run --rm --no-deps research-storage-ready
docker compose @files --profile integration-resumption run --rm --no-deps research-integration-resumption `
  python /research/check_postgres_resumption.py AfterRestart
docker compose @files --profile integration-resumption run --rm --no-deps research-integration-resumption `
  python /research/check_postgres_resumption.py VersionRules                   # 024-C.16.1
Remove-Item Env:COMPOSE_PROJECT_NAME
```

Respaldo y restauración manuales (024-C.15), con `PYTHONPATH=apps/api/src` y `RESEARCH_ARCHIVE_MODE=synthetic_test`:

```powershell
python -B scripts/research/archive.py --environment SYN-CASA-HER04 init
python -B scripts/research/archive.py --environment SYN-CASA-HER04 backup          # prints the backup name
python -B scripts/research/archive.py --environment SYN-CASA-HER04 restore `
  --backup $name --journal-head $custodyHead --target-project themis-research-restore-x
```

El respaldo y la restauración siguen la sección 3 del [procedimiento de continuación](HERMES-HER-04-LOCAL-CONTINUATION.md). Cada destino nuevo puede aislarse con su propio `COMPOSE_PROJECT_NAME`. `check_postgres_extended.py` exige un clúster sin campañas `SYN-CAMP-x-*` previas.

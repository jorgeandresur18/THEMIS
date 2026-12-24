# THEMIS — Etapa E2 de preparación de R1: registro (024-F.1)

**Estado:** E2-a y la parte autorizada de E2-b están **implementados para R0/S0** en la rama `work/r1-preparation-e0`, sin integrar en `main`. **Sin cierre técnico.**

- [ADR-0027](adr/0027-envio-y-retiro-robustos-con-minimizacion.md) sigue *Propuesto* hasta completar la verificación y la aceptación definitiva.
- Los parámetros de PP-10 están autorizados solo provisionalmente, para pruebas sintéticas.
- Solo datos sintéticos. R1 no está habilitado, DEV y DEMO no se tocaron, y las Puertas B y B-R siguen cerradas.
- **024-F.24 y 024-F.25:** revisión independiente y sus correcciones en el [registro de correcciones](R1-PREPARATION-E2-REVIEW-CORRECTIONS.md), que prevalece sobre este registro en lo que modifica.

## 1. Autorización y alcance

El responsable autorizó en 024-F.1 E2, tras E1 ([propuestas](R1-PREPARATION-E1.md)):

| Punto | Alcance | Resultado |
|---|---|---|
| 1 | Commit y push de E1 | `004b7bf`, publicado en `work/r1-preparation-e0` |
| 2 | Implementar ADR-0027 solo en R0/S0, que sigue *Propuesto* | §2 |
| 3 | PP-10 provisional para pruebas sintéticas; las anomalías generan revisión, nunca exclusiones automáticas | §2.4 |
| 4 | E2-a: robustez, recuperación del código, consulta de estado, minimización, `r0005`, pruebas AC27 y P10 | §2 y §3 |
| 5 | E2-b: disparadores contra TRUNCATE. La independencia del verificador (LIM-M10-5) queda para un incremento posterior, **obligatorio antes de R1** | §2.1; LIM-M10-5 pendiente |
| 6 | Documentos de D-26, CP-12 y D-25, sin declarar realizadas las revisiones | [D-26](R1-D26-LEGAL-REVIEW-REQUEST.md), [CP-12](R1-CP12-OPERATOR-APPROVER-SEPARATION.md), [D-25](R1-D25-ETHICS-REVIEW-PATHWAY.md) |
| 7 | Propuesta de instrumento sin cantón, conservando las versiones anteriores, sin congelar | [Propuesta](MNEMOSYNE-R1-INSTRUMENT-NO-CANTON-PROPOSAL.md) |
| 8 | `check_form.ps1` y el recorrido de navegador en CASA si faltan imágenes | Pendiente para CASA (§4) |

## 2. Cambios

### 2.1 Base de datos: migración `r0005_robust_submission`

Detalle en [DATA-MODEL](DATA-MODEL.md).

- **Sin tablas, columnas ni contadores nuevos.**
- **Sustituye dos funciones de r0004, sin editarla** (corregido en 024-F.25, RV-09: la redacción anterior decía «tres»):
  - `admission.evaluate`, que devuelve `duplicate_coded` si el código derivado sigue registrado;
  - `withdrawal.request`, sin bloqueo global.
- **Añade dos funciones:**
  - `admission.submission_status`, solo para `research_app`, que no cuenta ni escribe;
  - `withdrawal.failure_windows`, solo para `research_operator`.
- **Disparadores `no_truncate`** en las 13 tablas inmutables (RR-M11-8).
- Falla cerrada:
  - si la cabeza no es exactamente `r0004_withdrawal`;
  - si hay extensiones no autorizadas;
  - si las funciones nuevas ya existen;
  - si falta algún disparador.
- La revisión de cabecera pasa a `r0005_robust_submission`: `SCHEMA_REVISION`, la compuerta y los respaldos.
- `snapshot.freeze` no cambia, así que el formato de las instantáneas sigue siendo `r0004_withdrawal`.

### 2.2 API

| Archivo | Cambio |
|---|---|
| `research/domain/withdrawal_codes.py` | `derived_code(clave, K02)`: los primeros 128 bits de HMAC-SHA256 con la etiqueta `SYN-RET-v1|`, en el mismo formato y con el mismo grupo de control. El canal C sigue con códigos aleatorios |
| `research/storage/submissions.py` | `submit_with_code(codes=...)` deriva el código y traduce `duplicate_coded` a `duplicate` con el código. `submit()` sigue con un código aleatorio |
| `research/storage/postgres.py` | `submission_status`; `throttled` deja de ser un resultado válido del retiro |
| `research/admission/service.py` | `FormService(code_key=...)` y `status(K02)`. `withdraw` responde siempre `received` o `malformed`. Limitador por defecto de PP-10: 8 concurrentes, 10/s, ráfaga de 30 |
| `research/admission/settings.py` | `RESEARCH_FORM_CODE_SECRET`, con 64 hexadecimales y obligatorio con el formulario. Es la única excepción a la regla de AC-17; cualquier otro secreto `RESEARCH_*` sigue desactivando el formulario |
| `research/admission/routes.py` | `POST /v1/research/s0/submissions/status`; recuentos agregados por resultado |
| `research/admission/telemetry.py` | Ventanas por hora (UTC) y por día (America/Guayaquil) con lista cerrada de recuentos. Emisión en el límite, también a cero; las ventanas abiertas se marcan `partial` al apagar; aviso de hueco tras más de 48 ventanas |
| `research/admission/review.py` | U1 a U8 de PP-10. Solo `review` o `pause_proposed`, nunca exclusiones ni acciones sobre datos |
| `core/main.py` | Sin línea por petición en `/v1/research/*`; tarea de ventanas solo con el formulario configurado |
| `packages/contracts/openapi.json` | Ruta y esquemas nuevos; `throttled` retirado. `api-types.ts` no se regenera (precedente de HER-06 y MNE-11) |

### 2.3 Web

| Archivo | Cambio |
|---|---|
| `pending-submission.ts` (nuevo) | El único módulo con `sessionStorage`. Guarda exactamente `{k02, version, expires}` durante 30 minutos; valida la forma y la versión, y borra cualquier otra cosa |
| `research-service.ts` | `status(K02)`; el código llega también con `duplicate`; un `throttled` heredado se trata como incierto |
| `form.tsx` | Guarda la clave al confirmar y la borra con un resultado definitivo o al empezar de nuevo. Vista «Envío anterior sin confirmar», con «Comprobar mi envío anterior» y «Empezar de nuevo» |
| `announcement.ts`, `instrument.ts` | Anuncios de las fases nuevas, sin el código ni marcadores. Textos propios del prototipo y el marcador `[advertencia aprobada sobre dispositivos compartidos]`, pendiente de revisión jurídica y ética |
| `withdrawal-form.tsx` | Sin el estado `throttled` |

### 2.4 Guiones de verificación

- `check_withdrawal.py` (PostgreSQL 17):
  - código recuperable y consulta de estado (AC27-07, AC27-11);
  - sin K02 ni código en claro (AC27-08);
  - TRUNCATE rechazado en las 13 tablas (RR-M11-8);
  - 1 000 códigos desconocidos sin bloqueo (AC27-04), que sustituye la prueba del bloqueo horario de r0004;
  - privilegios de las funciones nuevas.
- `check_form_http.py`: `duplicate` con el mismo código y consulta de estado.
- `check_form.ps1` y `compose.form.yaml`:
  - secreto de derivación;
  - AC-17 con el secreto (AC27-09);
  - ninguna línea por petición en el registro de la API (AC27-01).
- `check_gate.ps1`: cabeza `r0005`, con la r0004 anterior rechazada (T10d).
- `check_history.ps1`: ruta `-E1Revision r0004_withdrawal`, con el marcador `robust`.
- `check_batches.py` y `check_snapshots.py`: identidad con la cabeza `r0005`.

## 3. Verificación ejecutada en TRABAJO

Todo con datos sintéticos, desde una copia de trabajo en C: (Docker no monta H:), con la imagen `themis-api:test` (Python 3.13.18, ruff 0.17.7, mypy 2.4.1) y la imagen fijada `postgres:17-alpine@sha256:69bacad2…`. Una sola prueba pesada cada vez; cada proyecto desechable es nuevo y se elimina al terminar. DEV, DEMO, el dominio A y los volúmenes de evidencias anteriores no se tocaron.

| Verificación | Resultado |
|---|---|
| Pytest afectado: `test_research_form`, `_robust_submission` (nueva), `_architecture`, `_submissions`, `_withdrawal`, `_pg_archive`, `_restore_inputs` y `_version_gate` | **105 aprobadas**, 11 subpruebas. Incluye `test_contract_file_is_current` con el contrato regenerado |
| Ruff (`check` y `format --check`) sobre los archivos tocados | Sin errores |
| Mypy estricto (`--follow-imports=silent`), 27 archivos | Sin errores |
| Pruebas web Node: `research-service`, `research-prototype`, `research-csp` y `coverage` | **56 aprobadas** |
| `check_withdrawal.py` en PostgreSQL 17 (proyecto `themis-research-e2w-4037623e`), migración completa hasta `r0005` | **13 pruebas: 12 OK y 1 omitida**, `test_08`, la auditoría pesada que solo se activa a propósito. 170 s |
| Regresión: `check_postgres.py`, `check_postgres_extended.py` y `check_gate.ps1` | 5, 55 y 18 aprobadas (§3.1) |

### 3.1 Regresión en PostgreSQL 17

| Batería | Proyecto desechable | Resultado |
|---|---|---|
| `check_postgres.py` (integración) | `themis-research-e2r-dba049e9` | **5 aprobadas** |
| `check_postgres_extended.py`, primera ejecución | `themis-research-e2r-dba049e9` | 54 de 55: `test_function_execute_matrix` no esperaba las dos concesiones nuevas de r0005, que son las previstas (`admission.submission_status` a `research_app` y `withdrawal.failure_windows` a `research_operator`). Se añadieron a la matriz esperada; no cambió el código |
| `check_postgres_extended.py`, repetición | `themis-research-e2x-bb185148` | **55 aprobadas** |
| `check_gate.ps1` | `themis-research-e2r-dba049e9` | **18 manipulaciones rechazadas** (T01 a T15, con T10d para la cabeza r0004); compuerta final 0; `failures=0` |

Los dos proyectos se eliminaron con `down -v`, y se comprobó que no quedaban contenedores, volúmenes ni redes suyos.

## 4. Criterios de aceptación

### 4.1 AC27

| ID | Estado | Evidencia |
|---|---|---|
| AC27-01 | Aplicación verificada | `test_application_logs_carry_no_keys_codes_or_values`; en CASA, `check_form.ps1` (AC27-01 sobre el registro real) |
| AC27-02 | Verificado con reloj simulado | `test_windows_count_exactly_and_emit_only_at_boundaries`, `test_run_emits_after_each_boundary_with_a_simulated_clock` |
| AC27-03 | Unidades verificadas | Patrones prohibidos en las ventanas; `scan_logs.py` sobre el registro real en CASA |
| AC27-04 | **Verificado en PostgreSQL 17** | `test_99_unknown_codes_never_lock_out_a_valid_one` |
| AC27-05 | Verificado | Servicio, contrato y web |
| AC27-06 | Verificado | `test_derived_code_is_stable_canonical_and_keyed` |
| AC27-07 | **Verificado en PostgreSQL 17** | `test_02` y `test_04` de `check_withdrawal.py` |
| AC27-08 | **Verificado en PostgreSQL 17** | `test_02`: ni la K02 ni el código aparecen en ninguna tabla |
| AC27-09 | Aplicación verificada | Ajustes y `repr`; en CASA, `check_form.ps1` sobre los contenedores |
| AC27-10 | Unidades verificadas | `research-service.test.mjs`; **recorrido en Edge pendiente (CASA)** |
| AC27-11 | **Verificado en PostgreSQL 17** | `test_02` (sin cambios en contadores); en CASA, `check_form_http.py` |
| AC27-12 | Aplicación verificada | `test_status_route_has_the_submission_protections` |
| AC27-13 | Parcial | Canal C y retiro verificados en `check_withdrawal.py`. `check_batches.py`, `check_snapshots.py` y `check_analysis.py` no se repitieron: solo cambió la identidad de la cabeza |
| AC27-14 | Parcial | Migración verificada en perfiles desechables en TRABAJO. Pendiente: ruta histórica r0004 → r0005 con respaldo y restauración (`check_history.ps1`, CASA) |

### 4.2 Pruebas de PP-10

| ID | Estado |
|---|---|
| P10-01 | Verificado (`test_limiter_defaults_are_the_pp10_proposal`; 429 antes de la base en la ruta de estado) |
| P10-02 | Verificado en E0.3 (sin cambios) |
| P10-03 y P10-04 | Verificados con reloj simulado |
| P10-05 | Verificado: U1 a U8 se disparan justo por encima de su valor |
| P10-06 | **Pendiente**: comparar bloques entre instantáneas (SA-04) requiere un incremento de análisis propio; no se amplió el motor matemático |
| P10-07 | Verificado por diseño: el evaluador no tiene ninguna acción sobre datos (`test_signals_are_counts_and_never_actions_on_data`) |
| P10-08 | Verificado sobre las ventanas |
| P10-09 | **Verificado en PostgreSQL 17** (equivale a AC27-04) |
| P10-10 | **Pendiente de D-24** |

## 5. Pendientes y condiciones de cierre

**024-F.21 y 024-F.22:** los cinco pendientes siguientes están ejecutados en CASA y el defecto E2-H01 está corregido. Detalle en la [verificación en CASA](R1-PREPARATION-E2-CASA-VERIFICATION.md), que prevalece sobre esta sección en lo relativo a esos pendientes.

**Pendientes para CASA principal** (texto original), porque faltan `themis-web:test` y su imagen base, y Python con dependencias en el anfitrión:

1. `check_form.ps1` completo, con `check_form_http.py`, AC-17, AC-18 y AC27-01 sobre los contenedores reales.
2. Recorrido integral en Edge con la API real:
   - envío admitido;
   - recarga durante un resultado incierto y «Comprobar mi envío anterior»;
   - reintento con el mismo código;
   - retiro;
   - sin violaciones de CSP.
3. `check_history.ps1 -E1Commit 004b7bf -E1Revision r0004_withdrawal`: migración con datos, respaldo y restauración.
4. `check_archive.ps1` con la cabeza `r0005`.
5. Lint, comprobación de tipos y compilación de la web, que no se ejecutaron en TRABAJO por no haber `node_modules`.

**Condiciones de cierre técnico de E2** (no satisfechas):

- los pendientes 1 a 5 aprobados;
- verificación independiente focalizada del diseño y del código de E2;
- aceptación definitiva de ADR-0027 por el responsable;
- ratificación de PP-10 más allá de las pruebas sintéticas.

**Sigue abierto antes de R1:**

- LIM-M10-5 (independencia del verificador), en un incremento posterior obligatorio;
- P10-06 y P10-10;
- RR-M11-1, RR-M11-4, RR-M11-6 y RR-M11-7;
- D-24, D-25 y D-26, y CP-12 de la Puerta B-R;
- revisión jurídica y ética de los textos nuevos (dispositivo compartido; el código que vuelve a mostrarse);
- PP-14 y la propuesta de instrumento sin cantón;
- el congelamiento del instrumento;
- la evaluación de PA-16.

**Siguiente incremento previsto por el responsable:** HER-07, diseño del directorio unificado de empleadores y evaluación de fuentes oficiales autorizadas. No está autorizado por este registro.

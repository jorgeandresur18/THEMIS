# THEMIS: Especificación de la API REST v1

**Revisión:** 0.1 | **Fecha:** 13 de diciembre de 2026 | **Fase:** ATHENA | **Estado:** borrador para revisión  
**Base documental vigente:** [ERS v0.7](THEMIS-ERS-v0.7.md) §6 y §13; ADR-0002, 0004, 0006, 0007, 0012, 0014.

**PROMPT 019:** la activación de la ERS no altera este contrato, sus rutas, tipos ni OpenAPI. El contrato privado de evidencias y la exposición de indicadores D2 requieren autorización posterior y deben incorporar [OBS-01 y OBS-02](ATHENA-ERS-v0.7-APPROVAL.md#2-observaciones-obligatorias-para-el-contrato-ejecutable).
Este documento es el contrato de diseño. En ATLAS/DIKE el contrato ejecutable será el OpenAPI generado por FastAPI y versionado en `packages/contracts/openapi.json`. Cualquier divergencia se resuelve actualizando ambos en el mismo cambio.

---

## 1. Convenciones generales

| Aspecto | Convención |
|---|---|
| Prefijo | `/v1`. En el navegador se accede como `/api/v1` mediante el proxy de Next.js (mismo origen) |
| Formato | JSON UTF-8; nombres `snake_case` |
| Identificadores | UUID en cadena |
| Dinero | **Cadena decimal** con dos decimales, p. ej. `"190.00"`; moneda implícita USD, campo `currency: "USD"` en recursos monetarios |
| Fechas | `YYYY-MM-DD`; marcas de tiempo ISO 8601 UTC con `Z` |
| Desconocido | `null` (nunca `0` ni `""`) |
| Paginación | `?page=1&page_size=20` (máx. 50). Respuesta `{items, total, page, page_size}` |
| Errores | `application/problem+json` (RFC 9457): `type`, `title`, `status`, `detail`, `instance`, `request_id`. En identidad la validación devuelve `422` genérico para evitar reflejar valores o claves de credenciales. |
| Autenticación | Cookie de sesión `HttpOnly`, `SameSite=Lax`, `Secure` fuera de localhost |
| CSRF | Login y aceptación de invitación: `Origin` exacto autorizado y JSON, sin token de sesión previo. Mutaciones autenticadas: mismo `Origin` más `X-CSRF-Token` vinculado a la sesión (SECURITY §3). Demo pública de cálculo sin escritura ni cookies de sesión en la operación: mismo `Origin` y JSON. |
| Recursos ajenos | `404 Not Found` (indistinguible de inexistente) |
| Rol insuficiente en rutas administrativas | `403 Forbidden` |
| Sin sesión en ruta privada | `401 Unauthorized` |
| Correlación | Cabecera de respuesta `X-Request-ID` |
| Caché | Rutas privadas: `Cache-Control: no-store` |

**Códigos de problema comunes:** `unauthenticated`, `forbidden`, `not_found`, `validation_error`, `conflict`, `rate_limited`, `csrf_failed`, `synthetic_only`, `source_not_licensed`, `separation_of_duties`, `immutable_resource`.

**Columna Acceso:** `pub` público; `auth` cualquier sesión; `own` propietario del caso; `role:x` rol requerido; `demo` solo en modo demo o con datos sintéticos.

## 2. Salud
| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| GET | `/v1/health` | pub local | `200 {"status":"ok"}` si la API conecta a su BD y ejecuta `SELECT 1`; `503 application/problem+json` si no está disponible. Sin detalles de infraestructura. `Cache-Control: no-store`. Web reenvía la respuesta sana sin interpretar su esquema; ATL-12 difiere tipos generados hasta un cliente que lo consuma. |

## 3. Autenticación (RF-01; ADR-0004)
| Método | Ruta | Acceso | Cuerpo / respuesta |
|---|---|---|---|
| POST | `/v1/auth/invitations/accept` | pub | `{token}` → `201 {user}`. Identidad y credencial de prueba preasignadas por el emisor; consumir token y crear cuenta atómicamente. |
| POST | `/v1/auth/login` | pub | `{email, password}` → `204` + cookies. Fallo: `401` genérico. Límite de intentos: `429` |
| POST | `/v1/auth/logout` | auth | `204`; revoca la sesión |
| GET | `/v1/auth/me` | auth | `{id, email, roles[]}` |
| DELETE | `/v1/auth/me` | auth + origen + CSRF | JSON `{"confirm":"DELETE"}`. `204` al confirmar la baja de cuenta y la revocación; las sesiones anteriores reciben `401`. Marca también los expedientes propios. |

La creación de invitaciones **no tiene endpoint**: usar `python -m themis.dike.identity.cli invite --role worker --number 1` con el contenedor local de migración. Se emite un token de un solo uso y una credencial generada para la identidad preasignada. Cookies `themis_<perfil>_session` y `themis_<perfil>_csrf` permiten operar dev/demo en el mismo host sin sobrescribirse.

**Matriz ejecutable de DIK-01** (resto de rutas del documento: diseño futuro):

| Método y ruta | Control |
|---|---|
| `GET /v1/health` | Público local |
| `POST /v1/auth/invitations/accept` | Origen exacto + JSON + invitación vigente, no consumida |
| `POST /v1/auth/login` | Origen exacto + JSON + credencial del catálogo, cuota atómica |
| `GET /v1/auth/me` | Sesión activa; devuelve únicamente su propia identidad |
| `POST /v1/auth/logout` | Sesión activa + origen exacto + CSRF vinculado a la sesión |
| `GET /v1/admin/audit-events` | Sesión activa y rol `auditor` comprobado en el servidor |

## 4. Directorio (RF-03, RF-04)
| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| GET | `/v1/companies` | Público local | Sin término, lista el catálogo paginado; para buscar, usar `tax_id` (`SYN` exacto) o `q` (3–100 caracteres tras normalizar, subcadena literal), nunca ambos. Filtros combinables: `sector_code` (`manufacturing`, `commerce`, `services`), `province` (`Azuay`, `Guayas`, `Pichincha`), `tax_status` (`active`, `inactive`, `unknown` para nulo). `page`, `page_size`; orden por nombre normalizado e ID. |
| GET | `/v1/companies/{company_id}` | Público local | Ficha por UUID; `404` si no existe, `422` en FastAPI para UUID mal formado. |

Antes de su primera publicación, cada sociedad muestra la procedencia base `SYN-DIRECTORY` / `1.0.0`, con fecha ficticia `2026-12-13`. Una importación confirmada actualiza la versión y la fecha de referencia de las filas válidas. La fecha del intento se consulta en el historial administrativo. Un estado nulo se presenta como «Desconocido». Lista sin coincidencias: `200 {items: [], total: 0, page, page_size}`. Si la página excede el rango, `items` queda vacío y `total` conserva el número de coincidencias. No se admite RUC en 0.1.

**Respuesta de ficha**
```json
{
  "id": "00000000-0000-4000-8000-000000000001",
  "tax_id_kind": "synthetic",
  "tax_id": "SYN0000000001",
  "legal_name": "EMPRESA SINTÉTICA 0000000001 S.A.",
  "tax_status": "active",
  "sector_code": "manufacturing",
  "province": "Azuay",
  "is_synthetic": true,
  "provenance": {"source_code": "SYN-DIRECTORY", "source_version": "1.0.0", "source_updated_at": "2026-12-13"}
}
```
La paginación limita cada respuesta; no hay exportación masiva.

## 5. HERMES: administración de fuentes e importaciones (RF-02, RF-13)
| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| GET | `/v1/admin/sources` | role:data_admin | Lista de fuentes |
| POST | `/v1/admin/sources` | role:data_admin + origen + CSRF | `{code}` del manifiesto local. `200` con la fuente, también si ya existe. El servidor fija nombre, estado, procedencia y versiones con sus huellas SHA-256. |
| POST | `/v1/admin/imports` | role:data_admin + origen + CSRF | `multipart/form-data`: `file` (CSV ≤ 20 MiB), `source_id`, `source_version`, `dry_run` (`true` o `false`). `201 {import}`; `200 {import}` si la confirmación repite versión y hash ya aceptados. |
| GET | `/v1/admin/imports` | role:data_admin | Paginado |
| GET | `/v1/admin/imports/{import_id}` | role:data_admin | Resumen: estado y conteos |
| GET | `/v1/admin/imports/{import_id}/errors` | role:data_admin | `{items: [{row_number, field, error_code}]}`, sin valores |

**CSV UTF-8, esquema cerrado:** `tax_id_kind, tax_id, legal_name, taxpayer_type, tax_status, sector_code, province, source_updated_at`. Cabecera inválida, columnas extra, formato ilegible o exceso de tamaño rechazan el archivo; no se registran valores rechazados. Si la estructura es válida, se validan filas contra el manifiesto y se rechazan todas las ocurrencias de IDs repetidos dentro del CSV. La simulación registra conteos y errores sin modificar empresas. La confirmación revalida, escribe filas válidas y metadatos atómicamente y aplica la versión/idempotencia de DATA-MODEL §4.2; una importación sin filas válidas no se confirma. Una fuente indisponible deja vigente la última importación con aviso.

El catálogo local limita cada CSV a 1.000 registros. El nombre y la provincia deben coincidir tras recortar y aplicar NFC; los códigos se normalizan por caja. El número de fila identifica el registro CSV lógico (cabecera = 1, archivo completo = 0). Si una solicitud se rechaza con un intento registrado (`409` o `422`), `Location` identifica el resumen y permite consultar `/errors`. Tamaño excesivo: `413`; medio no admitido: `415`; manifiesto cuya huella no coincide: `503`. En la web, `/workspace/imports` muestra fuentes, previsualización, confirmación y resultados. Para consumidores API, `dry_run=false` es la confirmación explícita.

## 6. Expedientes (RF-05 a RF-09, RF-12)

### 6.1 Caso
| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| POST | `/v1/cases` | role:worker | `{company_id?, declared_modality?, start_date?, end_date?}` de opciones de prueba; el servidor fija propietario y `dataset_kind`. Campos extra se rechazan sin reflejar sus valores. |
| GET | `/v1/cases` | role:worker + own | Lista paginada (`page`, `page_size`, orden por creación descendente y UUID). |
| GET | `/v1/cases/{case_id}` | role:worker + own | Ficha de datos básicos; los componentes de §6.2–6.3 quedan para sus actividades. |
| PATCH | `/v1/cases/{case_id}` | role:worker + own + origen + CSRF | Rectificación parcial de los mismos campos del alta. Omitir conserva; `null` quita una sociedad o fecha; `unknown` limpia la modalidad. |
| DELETE | `/v1/cases/{case_id}` | role:worker + own + origen + CSRF | JSON `{"confirm":"DELETE"}`. `204` después del registro independiente y la transacción de borrado lógico. Ajeno, inexistente o ya borrado: `404`. |

El alta requiere origen y CSRF, devuelve `201` y permite un expediente incompleto. Los campos de salida incluyen `dataset_kind=synthetic`, fechas de creación/actualización UTC, procedencia `SYN-CASEWORK` 1.0.0 (`declared`) y estado derivado: `recorded` si hay sociedad, inicio y modalidad conocida; `incomplete` en los demás casos. El fin es opcional. No hay transiciones editables ni evaluación. Las fechas seleccionables son los primeros días de los cuatro trimestres de 2024 y 2025. `422` para datos fuera del catálogo u orden temporal inválido, `401` sin sesión, `403` sin rol `worker` o por CSRF inválido y `404` indistinguible para casos ajenos, eliminados o inexistentes.

La eliminación no promete que todas las copias hayan expirado. Si falla la persistencia de la intención o se requiere reconciliación, se devuelve `503`; no se confirma el éxito anticipadamente. Véase [el procedimiento local](DATA-LIFECYCLE.md).

### 6.2 Componentes del caso
Para cada colección `C ∈ {work-periods, affiliation-periods, obligations, payments}`:

| Método | Ruta | Acceso |
|---|---|---|
| POST | `/v1/cases/{case_id}/C` | own |
| GET | `/v1/cases/{case_id}/C` | own |
| PATCH | `/v1/cases/{case_id}/C/{item_id}` | own |
| DELETE | `/v1/cases/{case_id}/C/{item_id}` | own (excepto `payments`, que se anulan) |

**Obligación:** `{concept, period_start?, period_end?, amount: "500.00", currency: "USD", due_date?}`.  
**Abono:** `{amount: "150.00", currency: "USD", paid_on?}`.  
**Períodos:** `{start_date?, end_date?}`; afiliación admite `declared_origin` de catálogo. El servidor impone `declared` en todos los aportes. Importes y fechas válidos en el conjunto sintético; no se aceptan precisiones monetarias superiores a dos decimales.

**PROMPT 013:** `work-periods` y `affiliation-periods` implementan las cuatro operaciones de la tabla con rol `worker`, propiedad y, en mutaciones, origen y CSRF. `POST` devuelve `201`; `PATCH`, `200`; `DELETE`, `204`. `GET` devuelve `{items, date_min, date_max}` con revisiones vigentes y los límites del dominio sintético diario `[2024-01-01, 2025-12-31]` (días civiles inclusivos; PROMPT 023-B, [A-03](DIKE-REMEDIATION-023B.md#1-a-03--dominio-temporal-común)). Hasta PROMPT 023-B devolvía `{items, dates}` con inicios de trimestre. En `PATCH`, omitir conserva el dato; `null` indica fecha u origen desconocido. Si se conocen ambas fechas, inicio ≤ fin. El único origen distinto de `null` es `SYN-SELF-REPORT`. La respuesta incluye UUID, revisión, creación y última actualización (UTC), catálogo `SYN-CASEWORK-PERIODS` y verificación `declared`. El retiro quita el período de la vista vigente y conserva su historial. La ficha compara esas listas con un corte inclusivo elegido por el usuario; no crea una evaluación de §7.

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| POST | `/v1/cases/{case_id}/payments/{payment_id}/void` | own | `{reason: "duplicate" \| "entry_error"}` → `200`; conserva historial |
| PUT | `/v1/cases/{case_id}/payments/{payment_id}/allocations` | own | Reemplazo atómico: `[{obligation_id, amount}]`. `404` para obligación fuera del caso o inexistente; `422` para importes inválidos o IDs repetidos; `409` si el estado actual (abono anulado o total disponible) impide la operación. |

**PROMPT 012:** disponibles las colecciones `obligations` y `payments` y sus operaciones de la tabla. Se exige `worker`, propiedad y, para las mutaciones, origen y CSRF. El alta devuelve `201`, las rectificaciones y la anulación `200`, y el borrado de una obligación sin asignaciones `204`. Una obligación con asignaciones, incluidas las de abonos anulados, devuelve `409`. Eliminar una obligación es una rectificación del expediente activo; la garantía de restauración de DIK-12 se aplica a una baja del expediente o de la cuenta.

`GET obligations` devuelve `{items, options}`; `options` contiene las fechas y los importes de `SYN-CASEWORK-FINANCE` v1.0.0. `GET payments` devuelve `{items}`. Los abonos incluyen sus asignaciones, `allocated_amount` y `unallocated_credit` en cadenas USD; en un abono anulado se conserva la asignación y el crédito se devuelve como `null`. `PUT .../allocations` devuelve el abono actualizado; `[]` retira las asignaciones del abono activo. Se admite rectificar `paid_on` a `null`; si se reduce el importe por debajo de lo asignado se devuelve `409`. Las respuestas incluyen revisión, fechas de registro y verificación `declared`. Estas operaciones describen registros vigentes declarados; no calculan saldos, atraso ni conciliación histórica.

### 6.3 Cuestionario (RF-09)
| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| GET | `/v1/questionnaires/current` | pub | Versión activa con preguntas |
| GET | `/v1/cases/{case_id}/questionnaire` | own | Respuestas y versión |
| PUT | `/v1/cases/{case_id}/questionnaire` | own | `{questionnaire_version, answers: [{question_code, answer}]}` |

## 7. Evaluación e informe (RF-10, RF-11; ADR-0006)
| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| POST | `/v1/cases/{case_id}/evaluate` | own | `{as_of: "2026-12-13"}` (obligatorio) → `201 {evaluation}` |
| GET | `/v1/cases/{case_id}/evaluations` | own | Lista de evaluaciones (sin instantánea) |
| GET | `/v1/cases/{case_id}/evaluations/{evaluation_id}` | own | Evaluación completa |
| GET | `/v1/cases/{case_id}/report?evaluation_id=…` | own | `text/html; charset=utf-8`, `Content-Disposition: attachment`. Sin `evaluation_id` usa la última; si no hay ninguna, `409 conflict` |

**Evaluación (resumen)**
```json
{
  "id": "…", "case_id": "…", "as_of": "2026-12-13",
  "engine_version": "0.1.0", "input_sha256": "hex…",
  "ruleset_manifest": {"PAY-001": {"version": "0.1.0", "maturity": "experimental", "logic_sha256": "hex…"}},
  "dimensions": {
    "D1_PAYMENTS":   {"findings": [ { "rule": "PAY-001", "rule_version": "0.1.0", "status": "possible_discrepancy",
                                      "maturity": "experimental", "explanation": "…", "inputs_used": {"obligation_id": "…", "amount": "500.00", "allocated": "310.00", "balance": "190.00"},
                                      "legal_basis": null, "missing_data": [], "limitations": ["Regla experimental sin validación jurídica."] } ] },
    "D2_AFFILIATION": {"findings": []},
    "D3_PATRONAL":    {"findings": []},
    "D4_CONTRACT":    {"findings": []}
  },
  "notices": ["Las dimensiones son independientes y no se combinan.", "Los resultados son indicios, no determinaciones jurídicas."]
}
```
No existe ningún campo de puntuación global (RB-13). D1 informa `pending`, `overpayment`, `unassigned_credit`, importes de fecha desconocida, estado de atraso al corte y atraso histórico por separado (DATA-MODEL §4.3). D3 en caso privado se indica no evaluada; es un escenario de demo independiente. El informe histórico se entrega congelado, no cambia tras rectificar, publicar reglas o evaluar APOLLO más tarde. `evaluation_id` debe pertenecer al caso en la ruta; la última evaluación se determina en orden estable por creación e ID.

## 8. Reglas (RF-14; ADR-0005)
| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| GET | `/v1/rules` | auth | Reglas con su versión activa (metadatos públicos: código, título, dimensión, madurez, fuente) |
| GET | `/v1/rules/{code}/versions` | role:legal_reviewer, rules_admin | Todas las versiones |
| GET | `/v1/rules/{code}/versions/{version}` | role:legal_reviewer, rules_admin | Detalle con revisiones |
| POST | `/v1/rules/{code}/versions/{version}/reviews` | role:legal_reviewer | `{decision, manifest_sha256, observation_code?}`; en 0.1 solo códigos sintéticos, no validación jurídica real. |
| POST | `/v1/rules/{code}/versions/{version}/activate` | role:rules_admin | `{maturity, manifest_sha256}`. No permite editar vigencia. En 0.1 solo `experimental`; la transición normativa futura exige aprobación vigente de otra persona sobre ese manifiesto (ADR-0005). |
| POST | `/v1/rules/{code}/versions/{version}/retire` | role:rules_admin | Retira; no afecta evaluaciones históricas |

Las versiones nuevas **no se crean por API**: se registran como `draft` con el comando de sincronización del catálogo de código (`python -m themis.dike.rules.sync rule <CODE> <VERSION>`, login `themis_rules` y sesión humana `rules_admin`; [PROMPT 023-B](DIKE-REMEDIATION-023B.md#3-a-02--catálogo-verificable-de-reglas-adr-0005)). Las rutas de esta sección siguen sin implementarse.

## 9. Mora patronal demo (RF-23, RF-24)
| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| GET | `/v1/demo/patronal` | demo, pub | Lista de certificados sintéticos |
| GET | `/v1/demo/patronal/{certificate_id}/analysis?as_of=…` | demo, pub | `{certificate, status, status_label, limitations[], separate_from_affiliation: true}` |

Ejemplo de limitaciones: «Un certificado sin mora registrada no prueba que toda la plantilla esté afiliada», «El capital no representa necesariamente la deuda total con accesorios», «Documento desactualizado respecto de la fecha de corte».

Registro mediante la siembra local auditada del manifiesto, sin endpoint de carga. `as_of` es obligatorio. Sin documento evaluable al corte (emisión posterior, fecha de corte documental posterior, fechas incoherentes, falta de vigencia/emisión/alcance o verificación) → `unknown`; si cumple esas condiciones y `as_of > valid_until` → `outdated`; con vigencia y capital ausente → `unknown`; con capital 0 → `no_arrears_recorded`; con capital positivo → `arrears_capital`. En todo caso el capital, si existe, corresponde al corte documental, no al saldo actual.

## 10. APOLLO experimental (RF-17; ADR-0008/0019)
| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| GET | `/v1/demo/apollo/scenarios` | demo, pub | Escenarios sintéticos |
| GET | `/v1/demo/apollo/scenarios/{scenario_id}` | demo, pub | Proposición, criterios, evidencias |
| POST | `/v1/demo/apollo/scenarios/{scenario_id}/assess` | demo, pub | `{methods: ["apollo.nc","apollo.wm","baseline.kleene3","baseline.fuzzy"]}` → comparación sin persistir; entradas, fecha de corte y parámetros fijos del escenario versionado. |
| POST | `/v1/cases/{case_id}/experimental-assessment` | own | `{finding_id, method: "apollo.nc"}`; caso `real` ⇒ `422 synthetic_only` |

**Resultado de método**
```json
{
  "method": "apollo.nc", "method_version": "0.2.0-exp",
  "rubric": {"code": "AFF-COVERAGE", "version": "0.1.0", "sha256": "hex…"},
  "t": "0.8000", "i": "1.0000", "f": "0.8000",
  "contradiction": {"intensity": "0.8000", "peak": "0.8000", "balance": "1.0000"},
  "epistemic_label": "conflict", "abstains": true,
  "flags": {"conflict": true, "insufficient": true, "ambiguous": true, "weak": false},
  "criteria": [{"code": "k1", "weight": "1.0000", "t": "0.8000", "i": "1.0000", "f": "0.8000", "evidence": ["e1", "e2"], "flags": ["internal_inconsistency"]}],
  "params": {"tau_i": "0.50", "tau_k": "0.50", "tau_min": "0.30", "combine": "max"},
  "notices": ["Resultado experimental no validado.", "T, I y F no son probabilidades.", "No constituye determinación jurídica."]
}
```

Las salidas son variantes discriminadas por método: WM/NC incluyen tripleta, intensidad/equilibrio y banderas; B0 incluye pesos por voto y B1 incluye `membership` y `certainty`. No se fabrican tripletas para B0/B1. El adaptador solo usa la instantánea del hallazgo perteneciente al caso, no entradas libres. El alcance canónico y los valores sin redondear se rigen por RESEARCH-METHODOLOGY §4.

## 11. Auditoría (RF-13)
| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| GET | `/v1/admin/audit-events` | role:auditor | Filtros: `action`, `from`, `to`, `actor_id`; paginado |

## 12. Inventario de autorización

La prueba `authz-matrix` (TEST-PLAN §3.5) recorre el inventario de rutas de FastAPI y falla si alguna ruta no está clasificada en esta tabla.

| Clase | Rutas |
|---|---|
| pub | health, auth/login, auth/invitations/accept, companies, questionnaires/current, demo/* |
| auth | POST auth/logout, GET/DELETE auth/me, GET rules |
| role:worker | POST cases; GET cases lista únicamente propios |
| own + worker | GET/PATCH/DELETE del caso y métodos de cada recurso hijo expresamente enumerados en §§6, 7 y 10; comprobar caso visible y pertenencia del hijo a ese caso |
| role | GET/POST admin/sources, POST/GET admin/imports y GET detalle/errores: `data_admin`; GET admin/audit-events: `auditor`; GET versiones: `legal_reviewer` o `rules_admin`; POST reviews: `legal_reviewer`; POST activate/retire: `rules_admin` |
| anonymous+origin | POST research/s0/opening, research/s0/events, research/s0/submissions (§14) |

## 14. Canal A del formulario científico (HER-06, solo R0/S0)

Dominio B (ADR-0021 §3, §10). Etiqueta OpenAPI propia `research`; sus esquemas (`Research*`) no se comparten con el dominio A, salvo el sobre `Problem` (RFC 9457). Anónimo: sin cuenta, cookie, sesión ni rastreador; el proxy web no reenvía `Cookie` ni `Set-Cookie`. Exige `Origin` propio y `application/json`; cuerpo máximo de 16 KiB; respuestas `no-store`. Solo se habilita con `RESEARCH_FORM_MODE=synthetic_test` y la credencial de `research_app` (si el proceso tiene cualquier otra credencial científica, se desactiva: prueba 9). Sin datos reales.

| Método | Ruta | Cuerpo | Respuesta |
|---|---|---|---|
| POST | `/v1/research/s0/opening` | `{}` | `{status: open, instrument_version, consent_version}` o `{status: unavailable}`. Cuenta CNT-01 y CNT-01c (`CH-01`) solo si la campaña admite. |
| POST | `/v1/research/s0/events` | `{event}`: `consent_accepted`, `consent_declined`, `ended_by_f1`, `ended_by_f2` | `{recorded}`; cuenta CNT-02 a CNT-05 |
| POST | `/v1/research/s0/submissions` | `{submission_key, consent_affirmed, consent_version, instrument_version, answers}` | `{result}` con el código de la matriz de admisión (`admitted`, `duplicate`, `invalid`, `consent_missing`, `not_open`, `paused`, `limit`, `deadline`, `closed_*`) |

`submission_key` es la K02 (`SYN-K02-` y 32 hexadecimales) generada por el navegador y repetida solo al reintentar el mismo envío; se guarda únicamente su SHA-256. Errores: 403 origen, 413 tamaño, 415 formato, 422 sobre inválido (no llega a la base), 429 capacidad global (`Retry-After`), 503 almacenamiento no disponible. El cliente trata 429/503 como resultado incierto y reintenta con la misma K02.

**MNE-11 (024-E.9, [ADR-0026](adr/0026-retiro-sintetico-con-codigo.md) *Propuesto*; solo R0/S0):**

| Método | Ruta | Cuerpo | Respuesta |
|---|---|---|---|
| POST | `/v1/research/s0/submissions` | (sin cambios) | `{result, withdrawal_code}`: el código de retiro (`SYN-RET-…`) solo cuando este envío guardó la respuesta (`admitted`); en cualquier otro caso, `null` |
| POST | `/v1/research/s0/withdrawals` | `{code}` (máx. 128 caracteres; se ignoran mayúsculas, espacios y guiones) | `{result}`: `received` (exista o no el código, ya pedido o ya aplicado), `malformed` (forma o grupo de control erróneos, decidido sin consultar la base) o `throttled` (límite global de solicitudes fallidas por hora) |

Mismas protecciones que el envío (origen, formato, tamaño, capacidad global, `no-store`). El código solo viaja en el cuerpo; nunca en la URL ni en registros. La solicitud no depende del estado de la campaña: el retiro se aplica con el comando local del operador antes del siguiente congelamiento.

**024-F.1 E2 ([ADR-0027](adr/0027-envio-y-retiro-robustos-con-minimizacion.md) *Propuesto*; solo R0/S0; rama `work/r1-preparation-e0`, sin integrar en `main`):**

| Método | Ruta | Cuerpo | Respuesta |
|---|---|---|---|
| POST | `/v1/research/s0/submissions` | (sin cambios) | `{result, withdrawal_code}`: el código llega con `admitted` y también con `duplicate` mientras siga registrado. Es el mismo código, derivado de la misma K02. Si la respuesta ya se retiró y se aplicó, `duplicate` llega con `null` |
| POST | `/v1/research/s0/submissions/status` | `{submission_key}` (la K02, mismo patrón) | `{result, withdrawal_code}`: `stored`, con el código si sigue registrado, o `not_stored`. No cuenta ni guarda nada |
| POST | `/v1/research/s0/withdrawals` | (sin cambios) | `{result}`: `received` o `malformed`. Desaparece `throttled`: ya no hay bloqueo global |

- La consulta de estado tiene las mismas protecciones que el envío. Una K02 mal formada se rechaza con 422 sin consultar la base. No depende del estado de la campaña: también responde con la campaña pausada o cerrada, sin habilitar admisiones (024-F.25, RV-03).
- `not_stored` describe el instante de la consulta y **no prueba** que un envío en curso no vaya a guardarse. La web conserva la misma K02 para el nuevo intento mientras siga vigente, de modo que una admisión tardía produce `duplicate` con el mismo código (024-F.25, RV-02).
- Las rutas `/v1/research/*` **no escriben ninguna línea de registro por petición**. Se cuentan en memoria y se emiten como líneas agregadas `research_window`, en el límite de cada ventana y aunque todo esté a cero (D27-01, D27-05). **Desde 024-F.25 (RV-01):** la ventana horaria (UTC) solo cuenta los rechazos 403, 413, 415 y 422. El total de peticiones, 429, 503, los demás 4xx y 5xx, `storage_error`, las solicitudes de retiro y las consultas de estado pasan a la ventana diaria (America/Guayaquil), junto con los resultados.
- El proceso `api` necesita además `RESEARCH_FORM_CODE_SECRET`, de 64 hexadecimales, para derivar los códigos. Es obligatorio: sin él, el formulario no se construye (024-F.25, RV-07). La web no recibe ninguna variable `RESEARCH_*`.
- `apps/web/lib/api-types.ts` no se regenera, igual que en HER-06 y MNE-11. El formulario usa tipos propios.

**HER-10b (024-F.15, variante S1 sintética; solo R0/S0, [registro](HERMES-HER-10B-RECORD.md)):** sin rutas nuevas (AC28-42).

| Método | Ruta | Cuerpo | Respuesta |
|---|---|---|---|
| POST | `/v1/research/s0/opening` | (sin cambios) | Añade `selector`: `{code, fingerprint}` de la instantánea que fija la campaña cuando el proceso sirve `SYN-INSTR-S1-v0.1` (`RESEARCH_FORM_INSTRUMENT`); en S0, `null`. En S1, si la campaña no tiene instantánea registrada, responde `unavailable` y no cuenta nada |
| POST | `/v1/research/s0/submissions` | `answers` con V18, P18, V20 y PAR, solo en S1 | Solo se admiten las combinaciones de RL-04 (i). Un campo de más, un identificador o un nombre se rechazan (`invalid`, AC28-23 y AC28-24). Solo se validan respuestas de la versión que sirve el proceso y, en S1, con la instantánea fijada. Si no, el envío llega a la base sin respuestas y no se guarda nada (R10B-01) |

La instantánea es un archivo estático de `web` (`/research-selector/<code>.json`) y no pasa por esta API. El navegador la pide sin cookies ni referer, comprueba su SHA-256 con la huella de la apertura y busca solo en memoria.

**029 ([ADR-0031](adr/0031-referencia-empresarial-y-catalogo-dpa.md) *Propuesto*; solo R0/S0; rama `work/her-11-sri`, sin integrar en `main`):** sin rutas nuevas. Cambio del contrato:

| Método | Ruta | Cuerpo | Respuesta |
|---|---|---|---|
| POST | `/v1/research/s0/opening` | (sin cambios) | `instrument_version` puede ser también `SYN-INSTR-S1-v0.2`, con su `selector` |
| POST | `/v1/research/s0/submissions` | Campo opcional nuevo `organisation`: 13 dígitos (RUC), **fuera de `answers`** | Sin cambios de forma |

- `organisation` solo se admite con `SYN-INSTR-S1-v0.2`, una campaña que fija una instantánea H11 y la ruta «seleccionada» (`P18 = derived`), y en ese caso es obligatorio.
- El RUC debe pertenecer a la instantánea fijada (archivo de custodia con el SHA-256 de la campaña) y tener tercer dígito 6 o 9 (sociedad pública o privada). Si no cumple, o aparece con otra ruta, el envío es `invalid` (CNT-09). Un valor mal formado se rechaza con 422 sin consultar la base.
- La API **no guarda, no registra y no devuelve** el RUC. Deriva `ORG-` y 32 hexadecimales con HMAC-SHA-256 y la clave independiente `RESEARCH_FORM_ORG_KEY`, y lo guarda en `corpus.responses.organisation_ref`, fuera de las respuestas.
- Con S1 v0.2, el proceso `api` necesita además `RESEARCH_FORM_ORG_KEY` (64 hexadecimales) y `RESEARCH_FORM_CATALOG_DIR` (carpeta de custodia en solo lectura, con el catálogo DPA 2026 y la instantánea H11). Sin ellos, el formulario no arranca. La web sigue sin variables `RESEARCH_*`.

**030 ([ADR-0032](adr/0032-instrumento-s1-v03-rc1.md) *Propuesto*; solo R0/S0; rama `work/her-11-sri`, sin integrar en `main`):** sin rutas ni campos nuevos; el OpenAPI generado no cambia.
- `opening` puede devolver `instrument_version = SYN-INSTR-S1-v0.3`. Esa versión conserva el campo `organisation` y las condiciones de S1 v0.2, con las mismas variables de entorno.
- 035: también `SYN-INSTR-S1-v0.4`, igual que S1 v0.3 salvo el código `uninvoiced_services` en V04. El contrato no cambia.
- `answers` de S1 v0.3 lleva además V21, V06a_P y V14_02 a V14_04 (véase DATA-MODEL). Una combinación incoherente de V05, V06a y V06a_P es `invalid` por RL-04 (j).
- La web sirve aparte `GET /research-catalog/SYN-CAT-CIUO08.json` y `GET /research-catalog/SYN-MAP-DPA2026.json` desde la carpeta de custodia: solo con `THEMIS_H11_ACT`, solo esos dos nombres y solo si la huella coincide. En cualquier otro caso responde 404. No pasa por esta API.
- `packages/contracts/openapi.json` y `apps/web/lib/api-types.ts` se regeneraron.

**024-F.28 (reconciliación de E2 y HER-10b; rama `work/r1-reconciliation`, sin integrar en `main`; solo R0/S0; [registro](R1-RECONCILIATION-RECORD.md)):** sin rutas nuevas. Las dos ampliaciones se suman: en S1 valen también el código de retiro derivado, `duplicate` con código, la consulta de estado y la ausencia de registro por petición de E2. El proceso `api` recibe `RESEARCH_FORM_CODE_SECRET` y `RESEARCH_FORM_INSTRUMENT` (AC-17 con cinco nombres `RESEARCH_*`). La clave pendiente guarda la versión realmente enviada, y al abrir la página se aceptan las claves de S0 y de S1, también con la campaña pausada (SC-03). El contrato `packages/contracts/openapi.json` y `apps/web/lib/api-types.ts` se regeneraron una sola vez desde la aplicación (SC-09).

## 15. Panel privado de investigación (053, ADR-0035, propuesto; proceso propio)

No forma parte del contrato OpenAPI ni del proceso `api`. Lo sirve `python -m themis.admin` en `127.0.0.1:13270` del servidor, y se usa solo por un túnel SSH: Caddy y la web pública responden 404 a `/admin`.

| Método y ruta | Uso |
|---|---|
| `GET /admin/acceso`, `POST /admin/acceso` | Acceso con una cuenta `research_admin` del dominio A. El formulario es `application/x-www-form-urlencoded` y exige `Origin` del panel |
| `GET /admin` | Panel con agregados. Sin sesión, 303 al acceso; con una cuenta sin el rol, 403 y la sesión se cierra |
| `POST /admin/exportar` | CSV de agregados con supresión de las celdas menores de 10. Exige el token CSRF de la sesión; responde con la cabecera `X-SHA256` y queda auditado |
| `POST /admin/salir` | Cierra la sesión (token CSRF) |
| `GET /admin/estilo.css` | Hoja de estilo (CSP `default-src 'none'; style-src 'self'`) |

Cookies `themis_admin_session` y `themis_admin_csrf`: `HttpOnly`, `SameSite=Strict` y `Path=/admin`. Respuestas `no-store`.

## 13. Rutas excluidas (por diseño)
No existen: exportación de microdatos científicos por la web (053: solo agregados en el panel privado), búsquedas masivas o exportación del directorio, consulta de afiliación individual, rankings, listas, publicación de expedientes, endpoints de captura remota ni conectores institucionales.

# ADR-0027: Envío y retiro robustos con minimización de registros (R-H6-1, R-H6-3, RR-M11-2, RR-M11-3)

- **Estado:** **Aceptado exclusivamente para R0/S0** (024-F.27, 2026-12-24, [acta de cierre de E2](../R1-PREPARATION-E2-CLOSURE.md)), tras la verificación final 024-F.26 ([dictamen](../R1-PREPARATION-E2-FINAL-VERIFICATION.md)), aceptada con sus limitaciones de independencia. Incluye D-R2. PP-10 sigue provisional. No autoriza R1, datos reales, la integración en `main` ni la reconciliación con HER-10b. Historial: **Propuesto** (024-F.1, etapa E1). **Implementado solo para R0/S0 en E2** (024-F.1, rama `work/r1-preparation-e0`, sin integrar en `main`), con autorización expresa del responsable y sin aceptación ([§ Implementación](#implementación-en-r0s0-024-f1-e2)). Revisado de forma independiente en 024-F.24 y corregido en 024-F.25 (RV-01, RV-02, RV-03, RV-07 y RV-09); sigue *Propuesto*. No autoriza R1, datos reales, migraciones de DEV o DEMO, tres o más publicaciones por campaña ni el selector de empleador.
- **Ámbito:** R0/S0 y datos sintéticos. Diseñado para que pueda verificarse antes de R1, sin dar por resuelto ningún requisito jurídico o ético. Puertas B y B-R cerradas.
- **Fecha:** 2026-12-23.
- **Decisores:** Ing. Jorge Andrés Urgilés (responsable). Redactado con asistencia de IA.
- **Requisitos relacionados:** RF-32, RF-36; RNF-16, RNF-17, RNF-19, RNF-22, RNF-23; RB-21; PA-19, PA-22, PA-24; CP-06, CP-08, CP-17; PP-10; D-19, D-24; riesgos R-H6-1, R-H6-3, RR-M11-2 y RR-M11-3 ([RISK-REGISTER](../RISK-REGISTER.md), [cierre de MNE-11](../MNEMOSYNE-MNE-11-CLOSURE.md)).
- **Relación con otros ADR y decisiones:** si se acepta, **sustituye parcialmente**, sin editar su texto:
  - a [ADR-0026](0026-retiro-sintetico-con-codigo.md) D11-02 (código generado al azar en cada intento, sin código en `duplicate`, sin almacenamiento del navegador) y D11-04 (límite global de 100 fallos por hora que bloquea toda solicitud);
  - a las decisiones aceptadas de HER-06 D6-04 (la K02 solo vive en memoria) y D6-08 (registro de cada petición con ruta, estado y duración), registradas en el [registro de HER-06](../HERMES-HER-06-IMPLEMENTATION.md);
  - a [ADR-0021](0021-almacenamiento-cientifico-independiente.md) AC-17 solo en el contenido del entorno de `api`, que suma un secreto del perfil científico (D27-03). La separación con la web se conserva: la web sigue sin variables `RESEARCH_*`.

  Respeta ADR-0008, ADR-0010 (prefijo `SYN`), ADR-0013, ADR-0022, ADR-0023 (el canal C no cambia), ADR-0024 y ADR-0025, y el límite de dos publicaciones por campaña (D11-10). Sin dependencias nuevas: solo biblioteca estándar (`hmac`, `hashlib`, `secrets`, `asyncio`) y API del navegador (`sessionStorage`).

## Contexto

El cierre de HER-06 y el de MNE-11 dejaron cuatro riesgos de resolución obligatoria antes de R1:

- **R-H6-1:** si la página se recarga durante un resultado incierto, la K02 se pierde. Si la base ya admitió el envío, la persona vuelve a responder con otra K02 y crea una segunda fila, que infla C_g (RL-07 no deduplica por contenido).
- **R-H6-3:** el middleware de la API registra cada petición con su marca de tiempo exacta. El controlador de registros de Docker añade otra marca a cada línea. Es un rastro temporal correlacionable con el orden físico de las respuestas (ADR-0021 §6.1) que ADR-0021 no declara.
- **RR-M11-2:** con 100 códigos desconocidos en una hora, `withdrawal.request` responde `throttled` a **toda** solicitud. Como los códigos tienen 128 bits, el límite no protege el secreto y permite que un tercero bloquee los retiros de todos durante una hora.
- **RR-M11-3:** el código se genera al azar en cada intento y solo se devuelve con `admitted`. Si la primera confirmación se pierde, el reintento recibe `duplicate` sin código y la persona pierde el retiro.

Las preferencias preliminares del responsable para E1 son: formulario propio con HTTPS (D-29) y retiro con código (D-19), condicionado a la revisión jurídica y ética.

## Decisión

### D27-01. Sin registro por petición en las rutas científicas (R-H6-3)

- El middleware `request_context` **no emite línea alguna** por petición cuya ruta empiece por `/v1/research/`. Se conservan las cabeceras `X-Request-ID` y `Cache-Control`. El resto de rutas no cambia.
- Lo que se necesita para la seguridad se cuenta en memoria del proceso y se publica en **ventanas agregadas** (D27-05), nunca por evento.
- Los errores de almacenamiento de esas rutas también se cuentan (`storage_error`) en lugar de registrarse uno a uno. Los fallos de arranque, de la compuerta y de configuración, que no dependen de un participante, se siguen registrando de inmediato y saneados.
- Condición para el despliegue (D-29, E6): el proxy inverso no registra accesos a `/research*`, a `/api/v1/research/*` ni a `/research-selector/*`. Su registro de errores no incluye rutas con parámetros ni cuerpos y tiene una retención acotada (PP-10, D-24).
- **Extensión D-R2 (024-F.26B, incorporada en 024-F.26 antes de la aceptación).** El responsable extiende las garantías de privacidad de esta condición a `/research-selector/*`, la descarga estática de la instantánea del selector de HER-10b (rama `work/her-07-design`). Esa descarga no pasa por la API ni por sus ventanas agregadas, así que solo la protege la configuración del proxy inverso. Rige desde la reconciliación de E2 con HER-10b; en la rama de E2 no existe esa ruta. La misma regla figura en la retención de PP-10 ([R1-PREPARATION-E1 §3.3](../R1-PREPARATION-E1.md#33-registros-y-retención-sujeta-a-d-24)).

### D27-02. Retiro sin bloqueo global (RR-M11-2)

- `withdrawal.request(huella)` **deja de devolver `throttled`**. Ante un código bien formado responde siempre `received`, exista o no, ya esté solicitado o ya esté aplicado.
- El cubo horario `withdrawal.failed_attempts` se conserva como **señal agregada**, sin IP, dispositivo, código ni persona. Ya no bloquea: alimenta el umbral de revisión de PP-10 (D27-05).
- La protección de capacidad sigue siendo el limitador global del proceso. Responde 429 con `Retry-After` **antes** de tocar la base, y el cliente reintenta (E0.3). Ese límite afecta por igual a envíos y retiros, así que no permite seleccionar los retiros.
- La API deja de declarar `throttled` en su contrato. La web trata como `uncertain` un `throttled` heredado.
- **Migración nueva** (`r0005`, en E2) que sustituye la función sin editar `r0004`.

### D27-03. Código de retiro derivado de la K02 (RR-M11-3)

- Canal A: el cuerpo del código son los primeros 128 bits de `HMAC-SHA256(K_ret, "SYN-RET-v1|" + K02)`, con el grupo de control y el formato de ADR-0026 D11-01. **Un reintento con la misma K02 obtiene el mismo código.**
- **`K_ret`:** secreto de 256 bits del perfil científico, generado como los demás secretos desechables en `.verify/`. Solo lo recibe el proceso `api`; nunca la web, la base, los registros ni los respaldos. Si se pierde o se rota, solo se pierde la recuperación de los envíos en curso: los códigos ya emitidos siguen valiendo, porque la base guarda su huella.
- **Lo que no se guarda:** la base sigue guardando solo `sha256(K02)` y `sha256(código)`. Con `K_ret` y un volcado de la base no se obtiene ningún código, porque haría falta la K02 en claro, que nunca se almacena en el servidor.
- **`duplicate` con código:** si la K02 ya está registrada, `admission.admit` comprueba, sin vincular K02 con `response_id`, si la huella del código derivado existe en `withdrawal.codes`. Solo en ese caso la API devuelve el código, con el resultado `duplicate`. Si la respuesta ya se retiró y se aplicó, no hay código que devolver. Cambio de función en `r0005`.
- **Canal C:** sin cambios. Los códigos siguen siendo aleatorios y se entregan en el archivo `--codes-out` (ADR-0026 D11-03).
- **Riesgo declarado:** quien obtenga la K02 obtiene el código, igual que quien obtiene el código. La K02 tiene 128 bits, no se muestra y solo vive en la pestaña (D27-04).

### D27-04. K02 pendiente en la pestaña y consulta de estado (R-H6-1)

- Al confirmar el envío, la web guarda en `sessionStorage` (por pestaña, se borra al cerrarla) **solo** `{ K02, versión del instrumento, caducidad }`, con una caducidad de 30 minutos. **Nunca** guarda respuestas, el código de retiro ni ningún otro dato.
- La entrada se borra al conocerse un resultado definitivo (`admitted`, `duplicate` o rechazo comprobado), al salir sin enviar y al caducar.
- Si al cargar `/research` hay una K02 pendiente y vigente, la página ofrece **«Comprobar mi envío anterior»** antes de empezar de nuevo.
- La comprobación usa una ruta nueva, `POST /v1/research/s0/submissions/status` (same-origin, anónima, mismas protecciones), con la K02 en el cuerpo. Responde:
  - `stored`, con el código derivado si su huella existe (D27-03);
  - `not_stored` si no hay ninguna admisión con esa K02.

  No toca contadores ni consentimientos. La función de base para `research_app` consulta `admission.submission_keys` por huella, sin vínculo con `response_id`.
- Con `not_stored`, la página explica que no se encontró el envío anterior y que puede comprobarlo de nuevo o responder de nuevo. No reconstruye las respuestas, que no se guardaron en el navegador.
- **`not_stored` no es definitivo (024-F.25, RV-02).** Describe el instante de la consulta: un envío que aún no había llegado al bloqueo de la campaña puede guardarse después. Por eso la clave pendiente **no se borra** con `not_stored` ni al empezar de nuevo. El nuevo intento reutiliza la misma K02 mientras siga vigente, sin prolongar su caducidad. Si el envío anterior se guardó entretanto, el nuevo recibe `duplicate` con el mismo código y no se crea una segunda respuesta. La clave solo se descarta con un resultado definitivo (`admitted`, `duplicate`, `stored` o rechazo comprobado) o al caducar.
- **Campaña pausada o cerrada (024-F.25, RV-03).** La comprobación se ofrece aunque la apertura indique que la campaña no admite respuestas, porque ni la ruta de estado ni la función de base dependen de ese estado. En ese caso la página no permite responder de nuevo, y la base sigue rechazando cualquier admisión.
- **Riesgo residual declarado:** en un dispositivo compartido, otra persona que use la misma pestaña dentro de los 30 minutos podría consultar el envío y ver el código. Se mitiga con el borrado al resultado definitivo, la caducidad y el aislamiento por pestaña. La información al participante debe advertirlo (revisión jurídica y ética).
- El duplicado por contenido, cuando la persona responde de nuevo sin comprobar, **sigue siendo posible**. Se declara como residual y se vigila con el umbral de duplicados de PP-10.

### D27-05. Eventos de seguridad conservados (minimización)

Se conservan solo como recuentos agregados en ventanas de tiempo fijas:

| Ventana | Recuentos | Para qué |
|---|---|---|
| **Hora UTC** | Solo los rechazos 403, 413, 415 y 422, que una visita normal del formulario no produce | Abuso automatizado (U7; CP-17, PP-10) |
| **Día (America/Guayaquil)** | Peticiones científicas; 429 y 503; otros 4xx y 5xx; `storage_error`; solicitudes de retiro recibidas; consultas de estado; consentimientos aceptados; envíos `admitted`, `duplicate`, `invalid` y demás rechazos; consultas `stored` y `not_stored` | Capacidad, disponibilidad, revisión y parada (U1, U3 a U6 y U8; CP-06, CP-17, PA′-11). La granularidad diaria evita fechar cada respuesta |

- **Corrección 024-F.25 (RV-01 de la revisión 024-F.24).** En la redacción inicial, la ventana horaria también contaba el total de peticiones, 429, 503, los errores de servidor, los retiros y las consultas de estado. Con poco tráfico, el total horario menos los retiros y las consultas dejaba las aperturas, los eventos y los envíos de cada hora. Junto con la línea diaria y el orden físico, eso fechaba cada admisión a la hora. Todo recuento que pueda producir una visita normal pasa a la ventana diaria; U1 y U8 se evalúan por día.
- Los retiros con código desconocido **no** pasan por las líneas de la API, porque la API no sabe si un código existe. La señal es `withdrawal.failed_attempts` en la base. El operador la lee con `withdrawal.failure_windows()` (umbral U2). La base purga las horas anteriores al día previo **cuando registra un fallo nuevo**, así que sin fallos nuevos pueden quedar recuentos agregados más antiguos (RV-05, sin datos personales; la retención la fija D-24).

- Una tarea de fondo emite la línea de cada ventana **en su límite y aunque todos los recuentos sean cero**. Así ni la existencia ni el momento de una línea revelan actividad.
- Las líneas solo contienen la ventana, los nombres de los recuentos y sus valores. Nunca llevan K01, K02, códigos, huellas, respuestas, IP, agente de usuario ni identificadores de petición.
- La retención de estas líneas la fija D-24. La propuesta de PP-10 es 30 días.
- Los contadores CNT de la base no cambian: siguen siendo acumulados y sin tiempo (ADR-0022).

### D27-06. Fuera de alcance

Canal C, esquema de respuestas, instantáneas, análisis, divulgación, dos publicaciones (D11-10), tres o más publicaciones (RR-M11-6), RR-M11-1, RR-M11-4, RR-M11-7, la retención definitiva (D-24) y el texto de consentimiento. La migración `r0005` puede incluir además los disparadores `BEFORE TRUNCATE` de RR-M11-8 si el responsable lo autoriza en E2; esa parte no es objeto de este ADR.

## Alternativas consideradas

| Alternativa | Motivo para no elegirla |
|---|---|
| Mantener el aviso de no recargar | No resuelve R-H6-1 ni RR-M11-3 |
| Guardar el registro completo con las respuestas en `sessionStorage` y reenviarlo tras recargar | Deja respuestas sustantivas en el navegador (dispositivos compartidos, RNF-16). La consulta de estado consigue lo esencial sin guardarlas |
| Guardar el código de retiro en el navegador | El código es la credencial del retiro; persistirlo amplía su exposición. Derivarlo de la K02 evita guardarlo |
| Generar el código en el navegador | Igual de recuperable, pero pone su generación y su formato bajo el control del cliente, y la base no podría distinguirlo de un código elegido a propósito |
| Deduplicar por contenido | Exige comparar respuestas, crea un identificador de facto y está excluido por RL-07 |
| Prueba de trabajo para los retiros | Sin terceros, pero perjudica a móviles modestos y a la accesibilidad, y el secreto ya tiene 128 bits |
| Límite por IP en la aplicación | Introduce un dato de red en el proceso científico (ADR-0021 §9). Si hiciera falta, se aplicaría en memoria en el proxy inverso, sin registro, como decisión de D-29 y PP-10 |
| Degradar la marca de tiempo de cada línea | El controlador de Docker conserva la hora exacta de cada línea. Solo la agregación con emisión fija evita el rastro |
| Recuperar el código por identidad | Contradice la recopilación sin identificación directa |

## Consecuencias

- **Positivas:** desaparece la denegación de servicio selectiva de los retiros. Quien pierde la confirmación recupera el código. La recarga no lleva a crear duplicados si la persona comprueba su envío. Desaparece el rastro temporal por petición, y se conservan las señales de seguridad que necesitan CP-06 y CP-17.
- **Costes:** una migración nueva (`r0005`) con tres funciones sustituidas o nuevas (`withdrawal.request`, la comprobación de `admission.admit` en `duplicate` y la consulta de estado), una ruta nueva en el contrato OpenAPI, un secreto más del perfil científico, una tarea de fondo en la API y cambios en la web y en las pruebas. La prueba de AC-17 que prohíbe `sessionStorage` en el formulario se sustituye por otra más precisa: solo la clave pendiente, solo en un módulo y nunca respuestas ni códigos.
- **Riesgos declarados:** el dispositivo compartido durante 30 minutos (D27-04); el duplicado por contenido si no se comprueba el envío; la granularidad diaria de las admisiones en las líneas agregadas, cuya combinación con el orden físico (ADR-0021 §6.1) debe valorar la revisión jurídica; la exposición de `K_ret` si se compromete el proceso `api`, que se suma al riesgo ya declarado en ADR-0021 §2.2.

## Criterios de aceptación (AC27)

| ID | Criterio verificable |
|---|---|
| AC27-01 | Ninguna petición a `/v1/research/*` produce una línea de registro propia; un barrido de los registros de una batería sintética solo encuentra líneas de ventana, de arranque o de configuración |
| AC27-02 | Las líneas de ventana se emiten en el límite de cada hora y de cada día, también con todos los recuentos en cero, y solo contienen claves de una lista cerrada |
| AC27-03 | El barrido de patrones prohibidos (`scan_logs.py`) no encuentra K01, K02, códigos, huellas, valores, IP ni agente de usuario |
| AC27-04 | Tras 1 000 solicitudes con códigos desconocidos en una hora, una solicitud con un código válido responde `received` y el retiro se aplica; `failed_attempts` registra 1 000 y la ventana horaria lo publica |
| AC27-05 | `withdrawal.request` no devuelve `throttled` en ningún caso; la web trata un `throttled` heredado como incierto |
| AC27-06 | Para la misma K02 y la misma `K_ret`, el código es idéntico; con otra K02 o con otra clave es distinto; el código derivado pasa `canonical_code` |
| AC27-07 | Un reintento tras perder la confirmación (`duplicate`) devuelve el mismo código que habría devuelto `admitted`; si la respuesta se retiró y se aplicó, `duplicate` no lleva código |
| AC27-08 | Con `K_ret` y un volcado completo de la base no se obtiene ningún código: la base no contiene la K02 en claro (prueba del esquema y del volcado) |
| AC27-09 | `K_ret` solo está en el entorno de `api`; la web no tiene variables `RESEARCH_*`; `K_ret` no aparece en registros, volcados ni respaldos |
| AC27-10 | `sessionStorage` solo contiene la clave pendiente `{K02, versión, caducidad}` entre la confirmación y el resultado definitivo; nunca respuestas ni códigos; se borra al resultado definitivo, al salir y al caducar (prueba de la web y recorrido en el navegador) |
| AC27-11 | Tras recargar durante un resultado incierto, «Comprobar mi envío anterior» devuelve `stored` con el código si la base lo admitió y `not_stored` si no; ninguna de las dos respuestas modifica contadores |
| AC27-12 | La consulta de estado tiene las mismas protecciones que el envío (origen, tipo, tamaño y limitador) y una K02 mal formada se rechaza sin consultar la base. Una K02 inexistente solo puede descubrirse si se conoce, porque tiene 128 bits; por eso no se exige igualar tiempos |
| AC27-13 | El canal C, las instantáneas, el análisis y el límite de dos publicaciones no cambian (huellas de `check_analysis.py` y `check_batches.py` sin cambios) |
| AC27-14 | La migración `r0005` se aplica y se verifica solo en perfiles científicos desechables (PostgreSQL 17.12, CASA); DEV y DEMO no se tocan |
| AC27-15 | (024-F.25, RV-02) Una consulta de estado concurrente con una admisión en curso nunca da otro código, y el nuevo intento con la misma K02 nunca crea una segunda respuesta: si la admisión ya espera el bloqueo de la campaña, la consulta la ve; si la consulta responde antes `not_stored`, el nuevo intento recibe `duplicate` con el mismo código (`check_withdrawal.py` `test_12`). La web conserva la K02 tras `not_stored` y la reutiliza mientras siga vigente |
| AC27-16 | (024-F.25, RV-03) Con la campaña pausada o cerrada, una clave pendiente puede comprobarse, y la página no ofrece responder de nuevo |
| AC27-17 | (024-F.25, RV-01) Ninguna ventana horaria cambia por una visita normal (apertura, eventos, envío, consulta y retiro); solo cuenta 403, 413, 415 y 422 |

## Implementación en R0/S0 (024-F.1 E2)

Autorizada expresamente por el responsable solo para R0/S0. El ADR sigue *Propuesto* hasta completar la verificación y la aceptación definitiva. Detalle, pruebas y pendientes en el [registro de E2](../R1-PREPARATION-E2-RECORD.md).

| Decisión | Implementación |
|---|---|
| D27-01 | `core/main.py`: las rutas `/v1/research/*` no se registran. `themis.research.admission.telemetry` lleva los recuentos y los emite en una tarea de fondo, solo con el formulario configurado. Al apagar el proceso emite las ventanas abiertas marcadas `partial` |
| D27-02 | `withdrawal.request` sustituida en `r0005`; `throttled` sale del contrato. Nueva función `withdrawal.failure_windows()` para el operador |
| D27-03 | `domain/withdrawal_codes.derived_code` (HMAC-SHA256 con la etiqueta `SYN-RET-v1|`). `admission.evaluate` sustituida: `duplicate_coded`. Secreto `RESEARCH_FORM_CODE_SECRET`, admitido por `credential_violations` como única excepción a la credencial de `research_app` |
| D27-04 | `apps/web/app/research-prototype/pending-submission.ts`, el único módulo con `sessionStorage`. Ruta `POST /v1/research/s0/submissions/status` y función `admission.submission_status` |
| D27-05 | Ventanas por hora y por día con lista cerrada de recuentos. `themis.research.admission.review` evalúa U1 a U8 y solo produce `review` o `pause_proposed`, nunca exclusiones |
| E2-b | Disparadores `no_truncate` en `r0005` (RR-M11-8) |

**Ajustes respecto a la redacción de E1**, hechos antes de aceptar el ADR:

- `throttled` sale del contrato en lugar de conservarse por compatibilidad.
- Los retiros con código desconocido se leen en la base (U2), no en las líneas de la API.
- Se añaden a las ventanas los consentimientos aceptados (U4) y el total de peticiones (U1).
- `snapshot.freeze` no se sustituye.

**Sin cambiar:** canal C, instantáneas, análisis, divulgación y el límite de dos publicaciones.

**Correcciones tras la revisión independiente 024-F.24** (024-F.25, solo R0/S0; detalle en el [registro de correcciones](../R1-PREPARATION-E2-REVIEW-CORRECTIONS.md)):

| Hallazgo | Corrección |
|---|---|
| RV-01 | `telemetry.py`: la ventana horaria solo cuenta 403, 413, 415 y 422; lo demás es diario. `review.py`: U1 y U8 por día; la pausa de U1 se propone si se repite al día siguiente |
| RV-02 | `pending-submission.ts` (`claimKey`) y `form.tsx`: la K02 pendiente se conserva tras `not_stored` y al empezar de nuevo, y el nuevo intento la reutiliza sin prolongar su caducidad. Prueba de concurrencia `test_12` de `check_withdrawal.py` |
| RV-03 | `openingPhase` y `form.tsx`: la comprobación se ofrece con la campaña pausada o cerrada, sin permitir responder |
| RV-07 | `FormService` exige `code_key`; sin él no se construye (no hay clave de proceso de reserva) |

## Validación pendiente

- Verificación independiente del diseño y del código: hecha en 024-F.24 (dictamen favorable con observaciones, aceptado como revisión técnica para R0/S0 con limitaciones de independencia). Las correcciones de 024-F.25 están **verificadas en CPU-A (024-F.26)**: PostgreSQL 17 (`test_12`), API, web y Edge. AC27-13 está completo y AC27-15 a AC27-17 están verificados ([dictamen final](../R1-PREPARATION-E2-FINAL-VERIFICATION.md)). D-R2 está incorporada (D27-01).
- ~~Aceptación definitiva del responsable~~: **hecha en 024-F.27, solo para R0/S0** ([acta de cierre de E2](../R1-PREPARATION-E2-CLOSURE.md)). Lo que sigue en esta lista continúa pendiente antes de R1.
- Revisión jurídica y ética de la advertencia de dispositivo compartido, de la granularidad diaria de las líneas agregadas y del retiro con código (D-19). No se presume admisible ninguna variante.
- Retención de las líneas agregadas y del registro de errores del proxy inverso (D-24, PP-10).
- Parámetros de PP-10 ([propuesta](../R1-PREPARATION-E1.md#3-propuesta-de-parámetros-de-pp-10)).

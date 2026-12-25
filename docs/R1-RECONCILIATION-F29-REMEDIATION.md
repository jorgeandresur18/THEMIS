# THEMIS — Remediación acotada de la auditoría integral 024-F.29 (024-F.30)

**Estado:** corregidos **F29-A01, F29-A02, F29-A03 y F29-M03**, exclusivamente para R0/S0, en la rama `work/r1-reconciliation`, sobre `520c22b`, **sin integrar en `main`**. Se añadieron las pruebas de comportamiento T-F29-01 a T-F29-06. Solo datos sintéticos. Sin migraciones, esquema, contrato, dependencias, DEV ni DEMO. HER-11 y R1 no se inician. Puertas B y B-R cerradas.

**Origen:** dictamen independiente 024-F.29, «FAVORABLE CON CORRECCIONES OBLIGATORIAS, exclusivamente para R0/S0» (25-12-2026). Lo entregó el responsable en la conversación y no está versionado en el repositorio. Esta remediación lo cita solo en lo que corrige. El alcance lo fija 024-F.30.

## 1. Correcciones

| Hallazgo | Problema (024-F.29) | Corrección mínima | Archivos |
|---|---|---|---|
| **F29-A01** (alto) | `admission.evaluate` aplica el cierre, la pausa o el vencimiento antes de reconocer una K02 ya admitida. Si la confirmación se pierde y la campaña se cierra (la admisión 500 la cierra) o se pausa, el reintento recibe `closed_*`, `paused` o `deadline`. La web lo trataba como rechazo definitivo y borraba la K02: la respuesta quedaba guardada y la persona perdía su código | Solo en el cliente, sin tocar la precedencia ni los contadores aprobados. Ante un rechazo por el estado de la campaña (`closed_limit`, `closed_deadline`, `closed_early`, `deadline`, `paused`, `limit`), el servicio consulta el estado de esa K02 (`submissions/status`), que no depende de la campaña. `stored` da la misma respuesta, como `duplicate`, con su código si sigue registrado. Cualquier otra respuesta (`not_stored`, un fallo o ninguna) da `uncertain`, y la K02 se conserva sin prolongar su caducidad (corrección de 024-F.32, §6). `invalid`, `consent_missing` y `not_open` se deciden antes de mirar la K02 y siguen siendo rechazos directos | `research-service.ts` |
| **F29-A02** (alto) | La caducidad de 30 minutos solo se comprobaba al leer la entrada. La copia de la K02 en memoria (`pendingKey` y el registro fijado) seguía usándose después, y la salida voluntaria tras recuperar un envío no borraba la clave | La vigencia se centraliza en `pending-submission.ts` con tres funciones puras. `revalidate` devuelve `keep`, `forget` o `expired` y borra la entrada caducada. `untilExpiry` da lo que falta para la caducidad. `releaseOnEnding` borra la clave en una terminación voluntaria. El formulario revalida en cuatro momentos: justo antes de consultar el estado y de reintentar, con un temporizador hasta la caducidad y al volver a la pestaña (`visibilitychange` y `focus`), porque los temporizadores pueden suspenderse. Si la clave caduca mientras se esperaba su resultado, se descartan la K02 y el envío fijado, y se muestra la fase nueva `expired`. Si caduca mientras se responde, solo se olvida. No aceptar, un filtro o «Salir sin enviar» borran la clave pendiente | `pending-submission.ts`, `form.tsx`, `announcement.ts`, `instrument.ts` (texto `pendingExpired`) |
| **F29-A03** (alto) | `assess()` (PA-23) no aplicaba `require_derivable()` y evaluaba instantáneas S1 sin V18, P18, V20 ni PAR | `assess()` aplica la misma comprobación que `build_tables` (`require_derivable(instrument_items(snapshot))`) y detiene S1 con `AnalysisError`. La salida de S0 no cambia | `analysis/reidentification.py` |
| **F29-M03** (medio) | La apertura web trataba como S0 cualquier versión distinta de S1 e ignoraba el consentimiento | `open()` exige `consent_version = SYN-CONSENT-S0-v0.1` e `instrument_version` igual a S0 v0.2 o a S1 v0.1 (S1, además, con su instantánea). Cualquier otra apertura es `unavailable` (fallo cerrado) | `research-service.ts` |

**Textos.** `MESSAGES.pendingExpired` y el anuncio de `expired` son textos propios del prototipo, sin revisión jurídica ni ética, igual que los demás textos de recuperación de ADR-0027.

## 2. Pruebas T-F29-01 a T-F29-06

Prueban el comportamiento con un `fetch` simulado y un almacenamiento en memoria, no el texto del código.

| Prueba | Archivo | Qué acredita |
|---|---|---|
| T-F29-01 | `apps/web/tests/research-service.test.mjs` | Confirmación perdida de la admisión 500. La secuencia es 503, `closed_limit` en el reintento y `stored` con código en la consulta. Resultado: `admitted`, `duplicate`, con el mismo código. La K02 consultada es la del envío, y la clave sigue pendiente mientras el resultado es incierto |
| T-F29-02 | ídem | Pausa, vencimiento, `closed_deadline`, `closed_early` y `limit`. `stored` recupera la respuesta; `not_stored`, un fallo o la falta de conexión dan `uncertain` (024-F.32). Los tres rechazos previos a la K02 no consultan el estado |
| T-F29-03 | ídem | Caducidad sin recargar. Un milisegundo antes, `keep`, y el temporizador apunta a la caducidad. A los 30 minutos, `expired`, con la entrada borrada; respondiendo, `forget`. Otra K02 en la pestaña no rehabilita la de memoria |
| T-F29-04 | ídem | Recuperación pendiente, «Empezar de nuevo» con la misma K02 y después «Salir sin enviar» o no aceptar: la clave se borra. Mientras se responde, se conserva |
| T-F29-05 | `apps/api/tests/test_research_analysis.py` | Una instantánea S1 válida (`validate`) se rechaza en `assess()` («variante S1»). La misma instantánea en S0 se sigue evaluando |
| T-F29-06 | `apps/web/tests/research-service.test.mjs` | Una apertura con instrumento desconocido o ausente, o con consentimiento desconocido o ausente (también en S1 con instantánea), es `unavailable`. S0 conocido, `open` |

Se ajustaron dos pruebas anteriores al nuevo contrato del cliente:
- la matriz de resultados del envío: los rechazos por campaña llevan ahora la consulta de estado;
- las aperturas simuladas: ahora declaran sus versiones (`research-service.test.mjs` y `research-selector.test.mjs`).

## 3. Ejecución

Solo las pruebas afectadas y sus comprobaciones estáticas, una vez. Se usaron las imágenes `themis-api:test` y `themis-web:test`, sin red y con el árbol en solo lectura. Node 24.18.1 en el anfitrión.

| Comprobación | Resultado |
|---|---|
| `node --test` de `research-service`, `research-selector`, `research-csp` y `research-prototype` (oráculos incluidos, con Python en el anfitrión) | **78 de 78** |
| ESLint y `tsc` (`npm run lint`, `npm run typecheck`) | Sin errores |
| pytest `test_research_analysis.py` y `test_research_s1.py` | **49 aprobadas** y 35 subpruebas aprobadas (17 min 18 s) |
| Ruff `check` y `format --check`, y mypy `--strict`, sobre los archivos Python modificados | Sin hallazgos |
| `git diff --check` | Conforme |

**Huellas científicas de referencia.** El motor de análisis (`report.py`, `tables.py` y `disclosure.py`), el inventario y las migraciones no cambian. `assess()` solo añade una comprobación previa que S0 supera, así que su salida no varía. Se conservan las huellas de D-R1 de 024-F.28: instantánea `a40c722a…b84b37`, JSON `f6560c9c…d4e778f` y Markdown `23db18d2…98d7e7`. No se repitió `check_analysis.py`: no cambia nada de lo que verifica.

**No se repitieron** las baterías pesadas (PostgreSQL, Edge, respaldo y restauración, carga). A01 se corrige en el cliente sin tocar la base, y A02 y M03 son lógica del navegador. Antes de integrar conviene una sola pasada de `check_form.ps1` S0 y S1 con Edge sobre la cabecera candidata (prioridad 4 de 024-F.29).

## 4. Residuales de esta remediación

| ID | Residual |
|---|---|
| R-F30-1 | Si el navegador bloquea `sessionStorage`, no hay entrada que caduque. La página conserva la K02 en memoria solo para el reintento de RL-07, como antes de ADR-0027, y no hay recuperación tras recargar |
| R-F30-2 | Si la entrada no pudo guardarse por falta de espacio, la revalidación la trata como caducada y descarta el reintento: falla de forma cerrada, y la persona puede empezar de nuevo |
| R-F30-3 | **Resuelto en 024-F.32** (§6). En 3a47e8c, con la campaña pausada, `not_stored` se daba como rechazo y se borraba la K02, aunque el intento original aún podía guardarse al reanudarse la campaña |

## 5. M01 a M05: ¿indispensables para integrar en `main`?

Criterio: es indispensable lo que, en el alcance R0/S0 vigente, permite perder o corromper una respuesta admitida, o produce una evidencia científica engañosa. Lo que solo refuerza verificaciones o invariantes cuyo fallo ya es cerrado queda como deuda documentada para 024-F.31, con resolución obligatoria antes de R1.

| Hallazgo | Decisión | Motivo |
|---|---|---|
| F29-M01. Fijación del selector no vinculada al instrumento (R10B-07) | **Deuda documentada** (024-F.31, antes de R1) | El servicio S1 falla de forma cerrada sin instantánea (`_pinned`), y S0 ignora cualquier fijación. Una configuración incoherente deja el formulario no disponible, pero no admite respuestas erróneas. La invariante en la base exige una migración nueva y autorización expresa |
| F29-M02. Canal C admite S1 sin política de selector | **Deuda documentada** (024-F.31, antes de usar S1 por C) | Es un comando local, solo en perfiles científicos desechables y con datos sintéticos. S1 no se analiza, no se publica y, desde A03, tampoco se evalúa en PA-23, así que no se genera evidencia. Falta la decisión de política, que no es una corrección técnica |
| F29-M03. Apertura con versiones desconocidas | **Corregido** en 024-F.30 | — |
| F29-M04. Comprobación de los 14 disparadores solo por recuento | **Deuda documentada** (024-F.31, antes de R1) | r0006 crea los 14 disparadores y falla de forma cerrada si no hay 14. `check_withdrawal.py test_11` intenta un TRUNCATE en cada una de las 14 tablas y comprueba el rechazo. Falta que la compuerta verifique tabla, función y estado; es un refuerzo de la verificación |
| F29-M05. Paridad de restauración del selector solo por recuento, y REC-02 limitado a `selector` | **Deuda documentada** (024-F.31, antes de R1) | Afecta al guion de verificación `check_history.ps1`, no al código del producto: lo que falta es la comparación exacta (código, formato y huella por campaña) y el aprovisionamiento según la revisión de destino. Si falta el aprovisionamiento, la compuerta falla de forma cerrada (R-REC-1). Debe resolverse antes de aceptar respaldo y restauración para R1 |

**Conclusión:** ninguno de M01, M02, M04 ni M05 es indispensable para integrar en `main` en R0/S0. Los cuatro siguen abiertos y son de resolución obligatoria antes de R1 (prioridad 1 de 024-F.29). Los demás hallazgos de 024-F.29 (M06 a M08, B01 a B05 y O01 a O04) no forman parte de este alcance y siguen abiertos sin cambios.

## 6. 024-F.32: corrección final de F29-A01

**Hallazgo (Astra, sobre `3a47e8c`).** En la recuperación automática tras un rechazo por el estado de la campaña, una consulta `not_stored` se convertía en `rejected`. La web daba el resultado por definitivo y borraba la K02. Si el intento original seguía en curso y se guardaba después, al reanudarse la campaña, la respuesta quedaba sin su código, y un nuevo envío habría tenido otra K02. Eso contradice ADR-0027 (RV-02): `not_stored` no prueba que un envío en curso no vaya a guardarse. Era el único bloqueante para integrar en `main`.

**Corrección** (`research-service.ts`, solo el cliente). En ese recorrido solo `stored` confirma la admisión anterior. `not_stored`, igual que un fallo o la falta de conexión, deja el resultado `uncertain`. El formulario conserva la clave pendiente con un resultado incierto (`deliver`) y la ofrece en «Reintentar el mismo envío». `claimKey` la reutiliza sin prolongar su caducidad. La revalidación de F29-A02 y el límite de 30 minutos no cambian.

**Pruebas.**
- La matriz de resultados del envío y T-F29-02 esperan ahora `uncertain` con `not_stored`.
- Nueva regresión «024-F.32: pause, not_stored, resumption and late admission keep a single response»:
  - el primer intento pierde su confirmación (503);
  - con la campaña pausada, el reintento recibe `paused` y la consulta, `not_stored`; el resultado sigue incierto, y la entrada pendiente es la misma, byte a byte, con la misma caducidad;
  - tras la reanudación, el siguiente reintento con la misma K02 recibe `duplicate` con el código;
  - en toda la secuencia hay una única K02.

**Ejecución** (una vez, solo lo afectado). `node --test` de `research-service.test.mjs` y `research-selector.test.mjs`: **47 de 47**. ESLint y `tsc`: sin errores (imagen `themis-web:test`, sin red). Sin cambios en PostgreSQL, migraciones, contrato, dependencias ni arquitectura. No se corrigió ningún otro hallazgo.

**Verificación posterior:** la limita el responsable al escenario que Astra reprodujo en S0 y S1.

## 7. No autoriza

La integración en `main`, HER-11, R1, datos reales, DEV ni DEMO. La integración requiere la verificación independiente de esta cabecera y la decisión expresa del responsable.

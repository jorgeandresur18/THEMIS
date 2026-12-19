# THEMIS — Registro de implementación de HER-06 (canal A, solo R0/S0)

**PROMPT HER-06 · 2026-12-19 · CASA · rama `work/her-06-r0`.** HER-06 está **implementado y verificado localmente, sin cierre técnico**. El cierre requiere el dictamen independiente y la decisión expresa del responsable. Base: [ADR-0021](adr/0021-almacenamiento-cientifico-independiente.md) §2.2, §3, §7, §9 y §10, con las sustituciones de [ADR-0022](adr/0022-armonizacion-contadores-admision.md); traslados del [acta de HER-04](HERMES-HER-04-CLOSURE.md) (AC-17, AC-18 en su parte de aplicación, prueba 9 y separación OpenAPI); especificación antiabuso OV-07-12 ([MNE-07 §2](MNEMOSYNE-MNE-07-OBSERVATIONS-COMPLIANCE.md)); [prototipo 024-D.8](HERMES-HER-06-FORM-PROTOTYPE.md).

**Declaraciones (AC-22):** PA-16 sigue sin acreditar; el instrumento no está congelado para R1; R1 y la recopilación de datos reales no están autorizados; Puertas B y B-R cerradas; RF-42 parcial. Solo datos SINTÉTICOS (`SYN`) en perfiles desechables. No hay migraciones, esquemas de base de datos ni dependencias nuevas, ni cambios en DEV o DEMO. No se inician MNE-09 ni MNE-11.

## 1. Alcance

| Parte | Contenido |
|---|---|
| Integración del prototipo | Fusión `ef06d63` de `6db8e38` sin conflictos. La demostración `/research-prototype` conserva el servicio simulado. |
| API (`themis.research.admission`) | `settings.py`: activación solo con `RESEARCH_FORM_MODE=synthetic_test` y guarda de credenciales (prueba 9). `service.py`: apertura (V-04), eventos, envío por `storage.submissions.submit()` y limitador global. `routes.py`: tres rutas con etiqueta `research` (detalle en [API-SPEC §14](API-SPEC.md#14-canal-a-del-formulario-científico-her-06-solo-r0s0)). `wiring.py`: construcción con el motor de `research_app`. `core/main.py` es la única raíz de composición que importa estos módulos (prueba de arquitectura). |
| Web | `/research` usa el mismo formulario 8-bit en modo `live`. `research-service.ts` es el único módulo con red: `fetch` same-origin, `credentials: "omit"`, sin almacenamiento del navegador. El proxy admite solo las tres rutas, no reenvía `Cookie` ni devuelve `Set-Cookie` y limita el cuerpo a 16 KiB. |
| Contrato | `packages/contracts/openapi.json` regenerado; prueba de vigencia del contrato. |
| Arnés E2E | `scripts/research/check_form.ps1` (`Up`, `Finish`, `Down`), `check_form_http.py`, `open_form_campaign.py`, `compose.form.yaml` y perfil `form` en `compose.integration.yaml`. |

## 2. Decisiones de implementación pendientes de aceptación

No modifican ADR aceptados ni el instrumento. Se someten a la revisión independiente; si alguna requiere un ADR, se redactará como *Propuesto*.

| Id | Decisión |
|---|---|
| D6-01 | **V-04 sin consulta de estado:** el formulario se sirve solo si `record_event(campaña, versión, 'CNT-01')` devuelve `recorded`. Con la campaña no abierta devuelve `not_open` sin contar. Tampoco se sirve si la versión no está anclada. |
| D6-02 | **Desglose por canal:** cada apertura contada suma también `CNT-01c` con el canal `CH-01` (canal A web). |
| D6-03 | **Eventos:** aceptación → CNT-02, rechazo → CNT-03, fin por F1 → CNT-04, fin por F2 → CNT-05. Un fallo al contar no interrumpe a la persona ni se reintenta. |
| D6-04 | **K02:** `SYN-K02-` + 128 bits aleatorios del navegador (`crypto.getRandomValues`), fijada al confirmar. Solo vive en memoria de la página y se repite solo al reintentar el mismo envío. El servidor guarda únicamente su SHA-256. |
| D6-05 | **Clasificación del resultado en el cliente:** `admitted`/`duplicate` → recibido; los códigos de la matriz que confirman que no se guardó, y 4xx (el sobre no llegó a la base) → «no guardado»; 429, 5xx, red o respuesta ilegible → «incierto», con reintento con la misma K02. |
| D6-06 | **Antiabuso global (OV-07-12), parámetros provisionales:** 4 operaciones concurrentes y un cubo de 10/s con ráfaga de 30, por proceso, sin ningún identificador de participante; `Origin` propio obligatorio; 16 KiB. Sin CAPTCHA, cookies ni huella. Los valores definitivos dependen de CP-17, PP-10 y D-24. |
| D6-07 | **Proceso compartido (DH4-02, solo R0):** la API única recibe solo `RESEARCH_DB_APP_PASSWORD`, la campaña y el modo. La web no tiene ninguna variable `RESEARCH_*` ni está en la red científica. |
| D6-08 | **Registros (AC-18):** las rutas no registran cuerpos, parámetros, IP ni agente de usuario. Solo queda el registro de petición existente (ruta, estado y duración). Los errores de almacenamiento se sanean. |

## 3. Evidencia

| Verificación | Resultado |
|---|---|
| API: `pytest` (incluye `test_research_form.py`: AC-17/prueba 9, servicio, rutas, AC-18 de aplicación, separación OpenAPI y vigencia del contrato), Ruff, formato y mypy estricto | 128 aprobadas, 40 omitidas (requieren PostgreSQL); sin errores |
| Web: `node --test` (prototipo 25 y servicio real 8), ESLint, `tsc` | 33/33; sin errores. `next build` correcto dentro de la imagen derivada, sin red |
| E2E HTTP por el proxy web con PostgreSQL 17.12 (`check_form.ps1 -Phase Up`) | 22/22: apertura, eventos, admitido, duplicado por K02, inválidos, consentimiento ausente, origen ajeno, método, tamaño y ruta no permitida. **Caída de `research-db`:** 503 incierto; tras reiniciar, el reintento con la misma K02 es admitido una vez y el segundo reintento es duplicado |
| Recorrido en Microsoft Edge headless (CDP) | 10/10: consentimiento, F1, F2, guía, todas las preguntas habilitadas, revisión, confirmación y «Envío recibido»; envío anticipado; rechazo, fin por F1 y por F2; sin cookies ni almacenamiento; 320 px sin desbordamiento; sin peticiones a terceros. Capturas fuera del repositorio |
| `check_form.ps1 -Phase Finish` | 12/12. Contadores coherentes con lo ejecutado: CNT-01 = CNT-01c/CH-01 = 7, CNT-02 = 5, CNT-03/04/05 = 2, 4 filas admitidas, solo resúmenes K02 de 32 bytes. Con la campaña pausada: «no disponible» y `paused`. AC-17 y prueba 9 (la API rechaza el formulario con credenciales de migrador, operador o administrador). AC-18 sin patrones prohibidos en los registros de `api`, `web` y `research-db` |
| Inventario O-1 antes y después (`inventory_evidence.ps1` y dominio A) | Sin diferencias: 131 recursos científicos previos y los volúmenes DEV/DEMO coinciden con la línea base de HER-05. Sin restos de `her06` tras `Down` |

Reproducción: `& .\scripts\research\check_form.ps1 -Phase Up`; formulario en `http://127.0.0.1:13250/research`; luego `-Phase Finish` y `-Phase Down`. Las imágenes `themis-*:testher06` se derivan de `themis-*:test` (mismos lockfiles) copiando solo el código.

## 4. Limitaciones y pendientes

- **Sin cierre:** falta la verificación independiente; los criterios trasladados se consideran acreditados solo en la evidencia local de este registro.
- **Accesibilidad (CP-15, RNF-21):** la revisión manual con teclado y lector de pantalla sigue pendiente; solo se comprobó el ancho de 320 px.
- **Texto:** el consentimiento conserva sus marcadores pendientes (sin aprobación jurídica ni ética). El mensaje de rechazo es general, y la variante de retiro B se muestra con D-19 pendiente.
- **Antiabuso:** los parámetros de D6-06 son provisionales. El búfer operativo de 7 días y su purga (D-24, CP-17) no se implementaron.
- **K02 y recarga:** si la página se recarga durante un resultado incierto, la K02 se pierde y un nuevo intento puede generar otra fila (RL-07 no deduplica por contenido).
- **CNT-01 por carga de página:** cada recarga de la hoja de información cuenta una apertura. Hay que confirmar si esa semántica es la aceptada.
- **Apertura durante una caída:** se muestra «no disponible», sin reintento automático.
- MNE-09, MNE-11, R1, datos reales y despliegue siguen sin autorizar.

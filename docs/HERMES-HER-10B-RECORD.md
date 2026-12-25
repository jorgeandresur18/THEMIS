# HERMES HER-10b - Selector local sintético de la organización empleadora (variante S1): registro

**Estado:** **implementado con datos exclusivamente sintéticos, sin cierre técnico.** Rama `work/her-07-design`, sin integrar en `main`. Lo autorizó el responsable en 024-F.15, tras cerrar HER-10a ([acta](HERMES-HER-10A-CLOSURE.md)).

**Límites:**

- Solo datos sintéticos y perfiles desechables. Sin R1, datos reales, fuentes reales ni conexiones externas.
- Sin DEV ni DEMO: `r0005_campaign_selector` solo se aplicó en perfiles científicos desechables.
- Sin dependencias nuevas.
- **S1 es solo admisión:** el análisis y la publicación rechazan S1, así que no hay T-16 ni divulgación de V18 o V20 (§2).
- Las categorías de V18 son provisionales y no tienen revisión jurídica (OV-06-12). Los textos del ítem no tienen validación cognitiva (CP-10).
- S1 no congela el instrumento de R1. Puertas B y B-R cerradas.

## 1. Decisiones aplicadas

| Decisión | Contenido | Alcance |
|---|---|---|
| **D-35 y D-36** | El selector se incluye en una variante S1 sintética, como un ítem final opcional (Q16), con todas las rutas del diseño §6.1 | R0/S0, solo con datos sintéticos (024-F.15) |
| **D-41: opción L, provisional** | Descarga completa y común de la instantánea al mostrar el ítem y búsqueda local. Queda sujeta a la medición con el volumen real y con dispositivos modestos (§7) | R0/S0, provisional |
| **D28-07** | Derivación en el dispositivo. La respuesta solo lleva V18, P18, V20 y PAR. El servidor valida su coherencia (RL-04 (i)) | R0/S0 |
| **D28-08** | La campaña fija exactamente una instantánea (código, formato y huella), sin guardar su contenido (`r0005_campaign_selector`) | R0/S0 |
| **Variante S1** | `SYN-INSTR-S1-v0.1`, con el diccionario `SYN-DICT-S1-v0.1`. Son los ítems de S0 v0.2 más Q16, con el mismo consentimiento (`SYN-CONSENT-S0-v0.1`) y el mismo catálogo (`SYN-CAT-v1`). Huellas ancladas en `docs/HERMES-RESEARCH-ANCHORS.json`: instrumento `3897c913…a2b`, diccionario `8b44ebfc…cd1` | R0/S0; no congela R1 |
| **Categorías de V18** | Las del diseño §3.1 (PRIV, PUB, EPS, NFL, INT, PNAT, OTR, más NS y PNR), aprobadas como **provisionales** por el responsable | R0/S0; revisión jurídica pendiente (OV-06-12) |
| **V20 en grupos de V03** | La actividad registrada se guarda con los grupos `act_g01` a `act_g12` de la tabla V03-G, no con la sección CIIU. El dispositivo pasa de la sección de la instantánea al grupo | R0/S0 |
| **Organización no encontrada o no identificada** | La pregunta opcional del tipo declarado ofrece las categorías de V18 más «Prefiero no responder». La persona particular tiene su propia ruta. V20 queda en NS | R0/S0 |
| **S1 solo admisión** | `require_derivable` rechaza S1: no hay análisis ni publicación de S1. Así AC28-28 se cumple sin publicar nada | R0/S0 |
| **Sin «organización provisional»** | La ruta de escribir el nombre no existe. El nombre de la organización nunca entra en la respuesta | R0/S0 |

El texto de ADR-0028 no se modifica (AGENTS.md §4.3).

## 2. Resolución documental de OV-06-12 a OV-06-14

Resueltas para la variante S1 sintética, solo para R0/S0, en el diccionario `SYN-DICT-S1-v0.1`. Este diccionario se genera a partir de los ítems y está anclado. **Ninguna se declara cerrada para R1.**

| Variable | Valores | Definición | Procedencia |
|---|---|---|---|
| **V18**, naturaleza jurídica | `SYN-V18-PRIV`, `-PUB`, `-EPS`, `-NFL`, `-OTR` (derivables de la fuente); `SYN-V18-INT` y `SYN-V18-PNAT` (solo declarables); estados NS, PNR, OM y AB | Grupo amplio de naturaleza jurídica de la organización empleadora. Hospital, universidad o institución educativa son actividad, no naturaleza: la toma de su fuente (AC28-17) | P18 |
| **P18** | `derived`, `declared` o `unknown` | De dónde sale V18: de la entrada confirmada de la instantánea, de la declaración de la persona o de ninguna | — |
| **V20**, actividad registrada | `act_g01` a `act_g12` (tabla V03-G); estados NS, PNR, OM y AB | Actividad registrada **de la entidad**, derivada de la instantánea. Es distinta de V03, que es la actividad declarada del lugar de trabajo. **Nunca se declara ni se copia de V03** (OV-06-14) | PAR |
| **PAR** | `derived` o `unknown` | De dónde sale V20. No existe `declared` | — |

- **OV-06-12.** V18 tiene categorías provisionales con revisión jurídica pendiente. La correspondencia con la instantánea es la identidad: el diccionario S1 adopta los códigos `SYN-V18-*` que asigna HERMES (registro de HER-08 §8.3). **V19 no se usa.** OV-06-14 la sustituye por procedencias individuales (P18 y PAR).
- **OV-06-13.** El catálogo del selector es solo sintético: identificadores `SYN` más 10 dígitos y nombres «SINTÉTICA». Tiene versión y huella: `SYN-UED-SEL-1.0.0`, `df3bf826…f5f`.
- **OV-06-14.** La actividad declarada (V03) y la registrada (V20) son variables distintas, cada una con su procedencia individual. RL-04 (i) impide que V20 tenga valor sin `PAR = derived`.

**Regla RL-04 (i)** (`rules._check_employer`):

1. Si P18 es `derived`, V18 es derivable.
2. Si P18 es `declared`, V18 es una categoría.
3. Si P18 es `unknown`, V18 es un estado.
4. V20 tiene valor (no es un estado) si y solo si PAR es `derived`.
5. Si PAR es `derived`, P18 también lo es.
6. Si V20 es OM o AB, V18 es igual. Si V18 es AB, V20 también. Si V18 es OM, V20 es OM (pregunta en blanco) o NS (organización no encontrada o no identificada, con el tipo sin marcar; R10B-09).
7. Si V20 es PNR, V18 también es PNR.

Además, `require_supported_items` exige las cuatro variables de S1 exactamente como las define Q16, o ninguna.

**Regla de agregación:** ninguna. S1 no se analiza ni se publica (§1). Antes de analizar S1 hay que definir T-16 y el control de divulgación de V18 y V20, con autorización expresa.

## 3. Rutas del ítem (diseño §6.1)

| Ruta | V18 | P18 | V20 | PAR |
|---|---|---|---|---|
| Organización confirmada | grupo de la entrada | `derived` | grupo de la sección, o NS si no tiene | `derived`, o `unknown` |
| Persona particular | `SYN-V18-PNAT` | `declared` | NS | `unknown` |
| No la encuentro / prefiero no identificarla, con un tipo declarado | el tipo | `declared` | NS | `unknown` |
| La misma ruta, tipo «No sé» | NS | `unknown` | NS | `unknown` |
| La misma ruta, tipo «prefiero no responder» | PNR | `unknown` | NS | `unknown` |
| La misma ruta, tipo sin marcar (omisión) | OM | `unknown` | NS | `unknown` |
| No sé quién es mi empleador | NS | `unknown` | NS | `unknown` |
| Prefiero no responder | PNR | `unknown` | PNR | `unknown` |
| Ítem presentado y en blanco | OM | `unknown` | OM | `unknown` |
| Ítem no alcanzado | AB | `unknown` | AB | `unknown` |

**Estados según el diccionario vigente (R10B-09, 024-F.17).** En V18, NS solo se registra si la persona eligió «No sé» (la ruta «No sé quién es mi empleador» o la opción «No sé» del tipo), y PNR, si eligió «Prefiero no responder». La omisión expresa es OM:

- en todo el ítem, al «Dejar en blanco» o al continuar sin responder;
- en el tipo, al dejarlo sin marcar.

V20 nunca se pregunta: su NS significa «no derivada», es decir, sin entrada confirmada con actividad. La pregunta sigue siendo opcional, y una búsqueda o una entrada sin confirmar nunca se registra como selección.

**Confirmación (R10B-04, 024-F.17).** Los resultados de la búsqueda muestran el nombre, solo en el dispositivo y durante la selección. La confirmación muestra **solo** las categorías que se enviarán: el tipo de organización y la actividad registrada. Añade que el nombre y el identificador no se envían, y que hasta confirmar no se registra nada. Ya no hay desviación del diseño §6.1. La entrada candidata solo vive en la memoria del componente y se descarta al confirmar o al salir del ítem (AC28-21). Los textos no hacen afirmaciones absolutas de privacidad (OV-07-17).

## 4. Implementación

| Elemento | Contenido |
|---|---|
| `themis/research/domain/instrument.py` | Constantes e ítems de S1 (`S1_ITEMS`, `V18_CODES`, `S1_PINNED_FINGERPRINT`) |
| `themis/research/domain/inventory.py` | Diccionario e instrumento S1 en el inventario anclado (10 artefactos) |
| `themis/research/domain/rules.py` | RL-04 (i), estructura de S1 en `require_supported_items` y rechazo de S1 en `require_derivable` |
| `themis/research/admission/` | `RESEARCH_FORM_INSTRUMENT` (S0 v0.2 por omisión, o S1). En S1, `open()` falla de forma cerrada sin instantánea fijada y guarda la fijación una vez encontrada. `served()` devuelve el instrumento, el consentimiento y la fijación. La apertura añade `selector` |
| `themis/research/storage/postgres.py` | `selector_pin(campaña)` |
| `research_migrations/versions/r0005_campaign_selector` | §5 |
| `apps/web/app/research-prototype/employer.ts` | `UED-NORM-3` literal, tablas de V18 y V20, rutas, descarga con comprobación de la huella, interpretación con fallo cerrado, búsqueda local y textos de resultado |
| `employer-selector.tsx` | El ítem Q16: carga la instantánea al mostrarse, ofrece búsqueda (reutiliza `Combobox`), confirmación, las cinco rutas y el tipo declarado opcional |
| `choice.tsx` | Tarjeta de opción extraída de `form.tsx`, compartida por el formulario y el selector |
| `flow.ts` | Variante, paso `Q16` después del último ítem habilitado y antes de la revisión, `answerEmployer` y fila con solo las cuatro variables |
| `form.tsx`, `research-service.ts` | La apertura fija la variante y la instantánea. Q16 cuenta como una pregunta más y tiene su fila en la revisión |
| `research-prototype/page.tsx` | Demostración `?variante=S1` con la instantánea publicada |
| `apps/web/public/research-selector/SYN-UED-SEL-1.0.0.json` | Instantánea sintética publicada (191 entradas, 50 136 bytes; `-text` en `.gitattributes`). La reproduce `test_hermes_ued_her10a` con la semilla del archivo |
| `scripts/research/` | `open_form_campaign.py` registra la instantánea (solo bytes, sin importar HERMES). `check_form.ps1` acepta `-Variant S1 -Tag`. `check_form_http.py` añade la fase `s1`. `scan_logs.py` busca identificadores UED y nombres sintéticos. `check_form_prototype.py` valida filas S1. Cabecera r0005 en `check_gate.ps1`, `check_batches.py`, `check_snapshots.py` y `check_withdrawal.*` |

## 5. Esquema `r0005_campaign_selector`

Ver [DATA-MODEL](DATA-MODEL.md):

- **`admission.campaign_selectors`.** Tabla inmutable con una fila por campaña: código, formato (`UED-SEL v1`; un formato desconocido no se registra, AC28-40) y huella.
- **`register_selector`.** Solo la ejecuta el operador, con la campaña en borrador.
- **`selector_pin`.** La lee `research_app`.
- **`register_version`.** Admite además `P18` y `PAR`.

La migración no tiene bajada. El contrato OpenAPI no tiene rutas nuevas: solo añade el campo `selector` de la apertura ([API-SPEC](API-SPEC.md)). Los tipos de `apps/web/lib/api-types.ts` se regeneraron. Ya estaban desfasados desde HER-06 y no incluían las rutas de investigación; ningún módulo web los usa para ellas.

## 6. Pruebas y resultados

| Ejecución | Resultado |
|---|---|
| Ruff (`check` y `format --check`) y mypy estricto en `apps/api`, más los scripts modificados | Sin errores |
| `pytest tests/ -k "research or hermes_ued"` en `themis-api:testher09`, sin red | 266 aprobadas y 1 fallo (expectativa antigua de la apertura cerrada, sin `selector`). Corregido y repetido: `test_research_form.py`, `test_research_s1.py` y `test_research_versions.py` dan **42 aprobadas**; arquitectura, inventario, compuerta y HER-10a, **18 aprobadas** |
| `node --test` de `research-selector`, `research-prototype` y `research-service` (Node 24) | **48 de 48**, incluidos los dos oráculos con el validador del backend (filas S0 aleatorias, y cada ruta y cada una de las 191 entradas en S1) |
| ESLint y `tsc` de `apps/web` | Sin errores |
| `check_form.ps1 -Variant S1 -Tag testher10b` (PostgreSQL 17, proxy web) | Fases `Up` y `Finish` con **`failures=0`**: apertura con la fijación, archivo estático con los bytes fijados y sin cookie, 6 rutas admitidas y 8 combinaciones o campos rechazados, caída de la base y reintento con la misma K02, campaña en pausa, AC-17, prueba 9 y AC-18 en `api`, `web` y el clúster |
| Sondas de la base en el mismo perfil | 8 de 8 filas S1 con las cuatro variables y ninguna clave ajena. Ningún valor con forma de identificador UED ni de nombre sintético. La fijación no se puede modificar ni borrar. `register_selector` rechaza una campaña que no está en borrador, un formato desconocido, un código no sintético, una segunda fijación y el rol `research_app`, que tampoco puede leer la tabla |
| `check_form.ps1 -Variant S0 -Tag testher10b` (regresión) | `failures=0` en `Up` y `Finish` |
| Primera ejecución S1 | Detuvo el aprovisionamiento: `register_version` de r0001 solo admitía variables `V…`. Se corrigió en r0005 (§5) y se repitió desde un perfil nuevo |

**No ejecutado en esta sesión:** las baterías `check_gate.ps1`, `check_batches.py`, `check_snapshots.py` y `check_withdrawal.*`, en las que solo cambió la revisión de cabecera esperada; tampoco el recorrido en un navegador real. El recorrido lo hace el responsable:

1. Ejecutar `scripts/research/check_form.ps1 -Phase Up -Variant S1 -Tag testher10b` y abrir `http://127.0.0.1:13250/research` en Edge. Para ver solo la interfaz, sin base, basta con `/research-prototype?variante=S1` en el servidor de desarrollo de `web`.
2. Con el teclado solamente, llegar a la última pregunta («¿En qué empresa, institución u organización trabaja o trabajó?»). Buscar «sintética», «asociación» o un identificador completo; recorrer los resultados con las flechas, confirmar y rechazar, y probar cada una de las otras rutas y el tipo declarado.
3. En el panel de red: una sola petición `GET /research-selector/SYN-UED-SEL-1.0.0.json` sin cookies ni `Referer` al mostrar el ítem. Ninguna petición mientras se escribe. El cuerpo del envío (`submissions`) solo lleva V18, P18, V20 y PAR. En Aplicación, nada en el almacenamiento local ni de sesión ni en IndexedDB, y ningún *service worker*.
4. Repetir con un ancho de 320 px y con el zoom al 200 %.
5. Terminar con `-Phase Finish` y `-Phase Down`.

## 7. Rendimiento (D-41, DU-02)

Medición en Node 24, en un equipo de escritorio, con el código real de `employer.ts`. Las entradas de 50 000 y 100 000 se obtuvieron replicando la instantánea publicada con identificadores distintos. **No es una medición en navegador ni en un dispositivo modesto.**

| Entradas | Tamaño | SHA-256 | Interpretación | Búsqueda (mediana / máxima) | Memoria |
|---|---|---|---|---|---|
| 191 (publicada) | 0,05 MB (5,2 kB con gzip) | 1,7 ms | 0,7 ms | 0,1 / 1,6 ms | 10 MiB |
| 50 000 | 13,6 MB | 32 ms | 115 ms | 6 / 47 ms | 75 MiB |
| 100 000 | 27,2 MB | 63 ms | 113 ms | 18 / 101 ms | 105 MiB |

`web` sirve la instantánea con gzip (`Content-Encoding: gzip`) y sin `Set-Cookie`. La búsqueda se ejecuta en cada pulsación, sin diferimiento. Con 100 000 entradas en un dispositivo modesto, podría tardar varias décimas de segundo. Por eso la opción L sigue siendo **provisional**, y DU-02 y D-41 se deciden con el volumen real.

## 8. Estado de los criterios

| AC | Estado (solo R0/S0, sintético) |
|---|---|
| AC28-14 | **Verificado**: una sola fijación inmutable por campaña; la respuesta no lleva versión, identificador ni nombre de la instantánea |
| AC28-15 | **Verificado**: cada ruta termina en códigos y permite enviar (Node y PostgreSQL) |
| AC28-16 | **Verificado** en el componente: toda elección, también la coincidencia única por identificador, pide confirmación. Pendiente de confirmar en el recorrido |
| AC28-17 | **Verificado**: V18 y V20 salen de la entrada, nunca del nombre |
| AC28-18 | **Verificado**: sin credenciales, sin referer y sin K02, por una ruta estática distinta de la de envío (Node y HTTP) |
| AC28-19 | Implementado (carga al mostrar el ítem). **Pendiente del recorrido** |
| AC28-20 | Implementado (`autocomplete="off"`, `spellcheck="false"`, sin `name` ni formulario con nombre, sin *service worker*). **Pendiente del recorrido** |
| AC28-21 | **Verificado** en Node (la fila solo tiene las cuatro variables) y en el código (nada en almacenamiento). **Pendiente del recorrido** para la memoria del componente |
| AC28-22 | **Verificado** en el perfil desechable (`scan_logs.py` con los patrones nuevos) |
| AC28-23 y AC28-24 | **Verificados**: 1 056 combinaciones, campos de identificador o nombre y Modalidad 2 rechazados |
| AC28-25 | **Verificado**: ante cualquier fallo, todas las demás rutas siguen disponibles y no se envía nada |
| AC28-26 | **Verificado**: la apertura lee la instantánea como bytes, sin importar HERMES |
| AC28-27 | No aplica (opción L) |
| AC28-28 | **Cumplido por rechazo**: S1 no se analiza ni se publica |
| AC28-40 | **Verificado** en la apertura: un formato desconocido no se registra y la campaña no abre |
| AC28-42 | **Verificado**: ninguna ruta nueva; solo el campo `selector` de la apertura |
| AC28-06 | Verificado en Node. **Pendiente del recorrido** en Edge |

## 9. Riesgos y limitaciones

1. **R-H10-2** ([registro de riesgos](RISK-REGISTER.md)): observación local de la búsqueda, rendimiento en dispositivos modestos, categorías de V18 sin revisión jurídica y textos sin validación cognitiva. La confirmación ya no muestra el nombre (R10B-04).
2. **Integridad, no autenticidad** (R-H10-1): la huella fijada no es una firma.
3. **La caché de descarga es por página.** Si la instantánea falla, hay que recargar la página para volver a intentarlo. Mientras tanto se ofrecen las demás rutas.
4. **S1 no tiene análisis.** Hace falta definir T-16 y el control de divulgación de V18 y V20 antes de analizar S1.
5. **Las baterías con la cabecera r0005**: ejecutadas en 024-F.17 (§11).
6. `/research` sigue sin política de seguridad de contenido (CSP), igual que en HER-06. No se cambia aquí.

## 10. Condiciones de cierre técnico

1. Revisión independiente de HER-10b (024-F.16): hecha y aceptada por el responsable. Correcciones de 024-F.17 aplicadas (§11).
2. Recorrido en el navegador real del responsable (§6), con el resultado anotado.
3. Acta de cierre.
4. Sin migraciones en DEV ni DEMO. Integrar en `main` requiere una autorización aparte y, antes, la reconciliación de §11.3.

## 11. Revisión independiente 024-F.16 y correcciones 024-F.17

El dictamen fue **FAVORABLE CON OBSERVACIONES** y el responsable lo aceptó en 024-F.17.

### 11.1 Hallazgos

| ID | Clase | Resolución |
|---|---|---|
| R10B-01 | Bloqueante | **Corregido.** `FormService.submit` solo valida respuestas de la versión que sirve el proceso y, en S1, solo si la campaña tiene su instantánea fijada. En cualquier otro caso, el envío llega a la base sin respuestas, que aplica la matriz de admisión (`invalid` o la precedencia de la campaña), y no se guarda nada. Prueba: `test_submissions_validate_only_the_served_version_with_its_snapshot` |
| R10B-02 | Bloqueante | **Ejecutadas**, una sola vez y en secuencia (§11.2) |
| R10B-03 | Bloqueante | **Corregido.** En el buscador del selector, Intro elige la opción activa o no hace nada: nunca envía la pregunta. Las listas de S0 conservan su comportamiento. La decisión está en la función pura `enterAction` (`search.ts`), con su prueba |
| R10B-04 | Decisión | **Resuelto** según el responsable: la confirmación solo muestra las categorías que se enviarán; el nombre solo se ve durante la selección (§3) |
| R10B-05 | Diferible | **Corregido.** Tras confirmar, el foco pasa al aviso de la organización confirmada |
| R10B-06 | Diferible | **Pendiente para la reconciliación.** Falta la protección contra `TRUNCATE` de `admission.campaign_selectors` (§11.3) |
| R10B-07 | Diferible | **Pendiente para la auditoría integral.** `register_selector` no comprueba que la campaña sea S1 |
| R10B-08 | Diferible | **Corregido en 024-F.19** (auditoría de usabilidad, UX-02-b): el identificador admite espacios, guiones y puntos; un identificador parcial sigue sin coincidir |
| R10B-09 | Decisión | **Resuelto** según el responsable: la pregunta sigue siendo opcional y una búsqueda sin confirmar nunca se registra. La omisión expresa (OM) se distingue de las respuestas declaradas (NS, PNR), conforme al diccionario vigente (§3). Se añaden «No sé» al tipo declarado y el tipo sin marcar como OM, y RL-04 (i) admite V18 = OM con V20 = NS (§2). Los códigos y los estados del instrumento no cambian, y las huellas tampoco. Pruebas: el oráculo de `test_research_s1.py` (78 combinaciones admitidas de 1 056), `research-selector.test.mjs` y la fase `s1` de `check_form_http.py` |
| R10B-10 | Diferible | **Pendiente para la auditoría integral.** Trazar RL-04 (i) en la ERS siguiente, y alinear `SYN-V18-OTR` (derivable en la correspondencia de HER-08, solo declarada en el diseño §3.1) |

**R10-07 (HER-10a).** Resuelta por decisión del responsable. El [acta de HER-08](HERMES-HER-08-CLOSURE.md) vuelve al contenido exacto que aceptó (`a95d6b2`). La actualización de la normalización queda documentada en el [registro de HER-10a §1](HERMES-HER-10A-RECORD.md#1-decisiones-aplicadas). El acta de HER-10a, también aceptada, no se modifica.

### 11.2 Baterías de R10B-02

Ejecutadas una sola vez y en secuencia: `check_withdrawal.ps1 -Regression -Prefix themis-research-h10b`, en proyectos desechables nuevos con la cabecera r0005.

| Batería | Resultado |
|---|---|
| `check_gate.ps1` | **`failures=0`**: 18 alteraciones rechazadas y restauradas, incluida T10d (cabecera anterior r0004) |
| `check_batches.py` (`research-integration-batches`) | **24 de 24** |
| `check_snapshots.py` (`research-integration-snapshots`) | **11 de 11** (548 s) |
| `check_archive.ps1` y `research-integration` | `failures=0`; **5 de 5** |
| Servicio de retiro real (`prepare-service`, `research-withdraw` ×3, `verify-service`) | **OK** |
| `check_withdrawal.py` | **Falló en la preparación (0 pruebas)**: el script seguía esperando `r0004_withdrawal` |
| `check_postgres_extended.py` (`research-integration-extended`) | **53 de 55**: sus inventarios cerrados no incluían `register_selector`, `selector_pin` ni las columnas de `campaign_selectors` |

**Los dos fallos eran del arnés, no del esquema:**

1. **`check_withdrawal.py`.** El registro de 024-F.15 afirmaba, por error, que su cabecera ya era r0005. El reemplazo automático no se aplicó: un arreglo de un solo par quedó aplanado y sustituyó un espacio por otro espacio. Se corrigió la cabecera esperada.
2. **`check_postgres_extended.py`.** Los dos inventarios cerrados (privilegios de ejecución, AC-09) se ampliaron solo con los objetos de r0005: la fijación la registra únicamente `research_operator` y solo la lee `research_app`, y la tabla contiene código, formato y huella, nunca contenido.

**Repetición, justificada técnicamente y limitada a las dos baterías que fallaron:**

- `check_withdrawal.ps1` sin `-Regression`: batería con **12 pruebas aprobadas (1 omitida, la pesada)** y servicio real **OK**, con **`failures: 0`**.
- `check_postgres_extended.py` en un proyecto nuevo: **55 de 55**.

### 11.3 Reconciliación con `work/r1-preparation-e0` (aceptada provisionalmente, sin ejecutar)

Las dos ramas crean una r0005 sobre `r0004_withdrawal`: `r0005_robust_submission` y `r0005_campaign_selector`. No comparten ningún objeto SQL, pero las dos fijan `SCHEMA_REVISION`, la cabecera de los scripts, la lista AC-17 y partes de la admisión, el formulario y el contrato.

Estrategia aceptada provisionalmente por el responsable en 024-F.17:

1. **Historia lineal**, sin revisión de fusión de Alembic.
2. **`r0005_robust_submission` primero.** HER-10b pasa a `r0006_campaign_selector`:
   - su revisión anterior y su condición previa son r0005;
   - `SCHEMA_REVISION` es r0006;
   - se añade la protección contra `TRUNCATE` de `campaign_selectors`, con su propia comprobación (R10B-06);
   - en los scripts: la cabecera nueva, la prueba de cabecera anterior r0005 en `check_gate.ps1` y el paso r0005→r0006 en `check_history.ps1`.
3. **Código:**
   - la lista AC-17 tiene cinco nombres (`RESEARCH_DB_APP_PASSWORD`, `RESEARCH_FORM_CAMPAIGN`, `RESEARCH_FORM_CODE_SECRET`, `RESEARCH_FORM_INSTRUMENT` y `RESEARCH_FORM_MODE`);
   - `submit` combina los códigos derivados de la K02 con la comprobación de R10B-01;
   - el contrato y los tipos se regeneran una sola vez.
4. **Dónde:** en una rama nueva desde `main`, tras aceptar las dos ramas. Hay que repetir las baterías de compuerta, lotes, instantáneas, retiro y formulario S0 y S1.

No se ejecuta todavía.

## 12. Recorrido del responsable y auditoría de usabilidad (024-F.18)

El responsable recorrió el formulario S1 con PostgreSQL en Edge y el envío se admitió. `check_form.ps1 -Phase Finish` sobre ese entorno dio `failures=0`. Sus observaciones y la auditoría de las preguntas están en [MNEMOSYNE-S1-USABILITY-AUDIT.md](MNEMOSYNE-S1-USABILITY-AUDIT.md), que es una propuesta y no cambia instrumentos, categorías ni huellas.

- **UX-01, corregido (presentación):** la lista del combobox tapaba los botones de navegación. Ahora ocupa su lugar en el flujo de la página.
- **UX-02, verificado:** descarga, huella (también con fallo cerrado ante alteración) y búsqueda local, en Edge real.
- **UX-05, abierto:** la hoja de información de S0, que S1 reutiliza, no describe Q16. Hace falta una hoja propia de S1 antes de usarla con personas.

Las observaciones funcionales pendientes (UX-02-a, UX-05 y las decisiones de la auditoría §8) **impiden el cierre técnico de HER-10b** hasta que el responsable las resuelva.

**024-F.19.** Están aplicadas, solo en la presentación y la búsqueda:

- la corrección del desplegable (UX-01);
- el aviso del límite de 20 resultados (UX-02-a);
- los ejemplos de búsqueda, que solo aparecen con una instantánea `SYN-` (UX-02-c);
- el identificador con separadores (UX-02-b, R10B-08).

Hay 3 pruebas nuevas en `research-selector.test.mjs` y la sonda de Edge se repitió (auditoría §7 y §9). Se redactaron dos propuestas sin aplicar: la [hoja de información de S1](MNEMOSYNE-CONSENT-S1-v0.1-PROPOSAL.md) y la [redacción P-v0.1](MNEMOSYNE-S1-WORDING-PROPOSAL-v0.1.md). La verificación CIIU de los términos de actividad quedó aplazada por el responsable.

Para cerrar HER-10b todavía falta:

- **UX-05**: S1 no se ofrece a personas hasta aprobar su hoja de información;
- el acta de cierre.

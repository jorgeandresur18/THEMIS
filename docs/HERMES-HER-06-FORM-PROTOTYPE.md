# THEMIS — Prototipo aislado del formulario científico S0 (PROMPT 024-D.8)

**Estado:** prototipo aislado de demostración, solo local y sintético, en la rama `work/her-06-form-prototype` (creada desde `main` en `54473a3`). **No inicia HER-06**, que sigue sin autorizar, ni lo cierra parcialmente. No modifica `main` ni `work/her-05-r0`. Puertas B y B-R cerradas.

**Motivo del aislamiento.** El [BACKLOG](BACKLOG.md) registra HER-06 como no autorizado. Además, HER-06 debe acreditar los traslados de HER-04 (AC-17, AC-18 en su parte de aplicación, la prueba 9 y la separación OpenAPI). PROMPT 024-D.8 dispone que, si el inicio formal está condicionado, se desarrolle únicamente un prototipo aislado. Por eso este incremento:

- no toca el backend, la base del dominio B, el contrato OpenAPI ni `packages/contracts/`;
- no añade rutas de API ni dependencias.

## 1. Alcance implementado

| Componente | Archivo | Contenido |
|---|---|---|
| Modelo del instrumento | `apps/web/app/research-prototype/instrument.ts` | S0 v0.2: códigos y estados de los 17 ítems, que coinciden con `themis.research.domain.instrument`. Textos visibles del [cuestionario S0](MNEMOSYNE-QUESTIONNAIRE-S0-v0.1.md) §§1–5, con los códigos `included`/`not_included` de HARM-02 ([complemento v0.2](MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md)). Hoja de información y mensajes del [consentimiento S0](MNEMOSYNE-CONSENT-S0-v0.1.md) §§1–2, con los marcadores pendientes sin resolver. |
| Catálogo | `catalog.ts` | SYN-CAT-v1 ficticio, idéntico al del backend. Incluye la búsqueda auxiliar de cantón; ni la consulta ni el alias se envían. |
| Recorrido | `flow.ts` | Funciones puras. Cubren C1, F1 y F2 con sus terminaciones, la guía del trabajo de referencia, los saltos del §6 y las invalidaciones al volver atrás. También la revisión, el envío anticipado, la confirmación explícita (PP-11) y la clasificación SE/OM/AB por la rama vigente, igual que `research/mnemosyne/mnemosyne_synth/flow.py`. |
| Servicio simulado | `mock-service.ts` | Funciona en memoria, sin red ni almacenamiento del navegador. Quien hace la demostración elige el resultado: admitido, rechazo comprobado o resultado incierto. Un reintento con la misma K02 se reconoce como el mismo envío (RL-07). K01 se asigna al admitir. |
| Interfaz | `form.tsx`, `page.tsx`, `prototype.module.css` | Ruta `/research-prototype`, enlazada desde el inicio, con un aviso permanente de demostración sintética. Ofrece radios o casillas con etiqueta, `fieldset`/`legend` por pregunta, foco en el encabezado al cambiar de paso y errores en texto con `role="alert"`. Las opciones NS, PNR y NA tienen la misma presentación que las demás. Botones de 2,75 rem y diseño apilado en móvil, sin cronómetro. Incluye «Dejar en blanco», «Terminar y enviar lo respondido» y «Salir sin enviar» con su confirmación. |
| Cabeceras | `apps/web/next.config.ts` | Para `/research-prototype`: `no-store`, `noindex` y `Permissions-Policy` sin cámara, micrófono ni geolocalización. |
| Pruebas | `apps/web/tests/research-prototype.test.mjs` | 19 pruebas (§3). |
| Oráculo | `scripts/research/check_form_prototype.py` | Valida con `themis.research.domain.rules.validate_record` las filas generadas por el prototipo. Solo usa la biblioteca estándar. |

**No se duplica el validador.** El cliente aplica únicamente lo que el recorrido necesita para mostrar u omitir preguntas: la condición de presentación del diccionario §4.1, igual que el modelo de referencia. No aplica RL-01, RL-03 ni RL-04, y el servicio simulado no valida. La admisión de las filas se comprueba en las pruebas con el validador del backend (§3), que sigue siendo la única regla de admisión.

## 2. Decisiones de diseño del prototipo

| Decisión | Motivo | Revisión necesaria |
|---|---|---|
| Se muestra la variante B de retiro, marcada como demostración | D-19 sigue pendiente. La variante A requiere el código de retiro (K04, MNE-11), que no está autorizado. | D-19 |
| K02 se genera en el cliente al confirmar (`SYN-K02-` + 128 bits aleatorios) y se conserva en los reintentos | Cuestionario §6 y RL-07 | Definir en HER-06 si la emite el servidor |
| Texto posterior a «Salir sin enviar» («Salió sin enviar. No se guardó ninguna respuesta.») | El consentimiento §2 no fija ese texto. Es propio del prototipo y está marcado en el código. | Revisión del texto |
| No se vuelve a C1, F1 ni F2 tras superarlos | El §6 ofrece volver dentro del bloque sustantivo, no a los filtros | Confirmar en CP-10 |
| Q2 y Q3 se presentan como lista de opciones | Con SYN-CAT-v1 son pocas unidades. Con el catálogo completo habrá que valorar una lista desplegable o un buscador. | CP-15 |
| Recordatorios de período: solo los tres fragmentos citados en el §3 («En ese trabajo…», «En esos 12 meses…», «Desde que empezó…») | No inventar redacción | Revisión cognitiva |

## 3. Pruebas ejecutadas (TRABAJO, 18-12-2026, Node 24.24.0)

`node --test tests/coverage.test.mjs tests/research-prototype.test.mjs` (desde `apps/web`): **23 aprobadas, 0 fallidas y 1 omitida**. Las 5 primeras son las de cobertura existentes y las otras 19 son nuevas.

- La huella SYN-FP-2 calculada en el cliente coincide con la anclada (`c8c487dd…eda6f8`). Las versiones coinciden con `instrument.py` y no se reutilizan códigos retirados.
- C1, F1 y F2: no se avanza sin elegir, y el rechazo, No, NS o PNR terminan el recorrido. Salir o no confirmar impide construir una fila.
- Saltos: Q1 = PNR lleva a Q4 y deja Q2 y Q3 en SE. Q3 solo se presenta con lugar fijo y provincia regular. Q11b y Q11c dependen de Q11a.
- Invalidaciones: `multi_province` al cambiar Q1; Q3 al cambiar Q1 o Q2; Q11b y Q11c al cambiar Q11a. Si vuelven a habilitarse sin presentarse de nuevo, quedan en AB.
- OM frente a AB; exclusividad de Q14; NA solo en Q13 y Q15.01; Q1 sin NS; búsqueda de cantón limitada a la provincia.
- Servicio simulado: un rechazo no guarda y un reintento con la misma K02 no duplica.
- Los archivos del prototipo no contienen `fetch`, almacenamiento del navegador, cookies, `userAgent`, `sendBeacon`, URL externas ni scripts.
- 400 recorridos aleatorios con semilla `20261218`: columnas exactas y solo códigos o estados del instrumento.
- **Omitida:** el oráculo del validador del backend con esos 400 recorridos, porque TRABAJO no tiene Python 3.12. Debe ejecutarse en CASA (§4).

**No ejecutado en TRABAJO.** `npm run lint`, `npm run typecheck` y `npm run build` no se ejecutaron: la copia no tiene `node_modules`, e instalar las dependencias fijadas requiere red externa (AGENTS §10). Tampoco hay Docker. Deben ejecutarse en CASA.

### 3.1 Verificación completada (PROMPT 024-D.8.1, TRABAJO, 18-12-2026)

Autorizada expresamente por el responsable. Python 3.13.17 del entorno local `%LOCALAPPDATA%\THEMIS\venv-py313`, Node 24.24.0, npm 11.21.3.

| Comprobación | Resultado |
|---|---|
| `node --test tests/coverage.test.mjs tests/research-prototype.test.mjs` con `THEMIS_PYTHON` | **24 aprobadas, 0 fallidas, 0 omitidas.** El oráculo valida los 400 recorridos con `validate_record`: `{"checked": 400, "rejected": 0}` |
| Control negativo del oráculo | Una fila manipulada a mano, con el código retirado `receives` en V14_01, se rechaza con `RL-04 (a)` (primera regla incumplida) y salida 1. El oráculo no aprueba en vacío. |
| `npm ci --no-audit --no-fund` | 168 paquetes del archivo de bloqueo; sin dependencias nuevas y sin cambios en `package.json` ni `package-lock.json` |
| `npm run lint` | Sin errores ni advertencias |
| `npm run typecheck` (`next typegen` y `tsc --noEmit`) | Sin errores; `allowImportingTsExtensions` es aceptado |
| `npm run build` (Next.js 16.5.1, Turbopack) | Correcto. `/research-prototype` se genera como página estática |
| Humo con `next start` en `127.0.0.1` | HTTP 200 con `Cache-Control: no-store`, `X-Robots-Tag: noindex, nofollow`, `Permissions-Policy` restrictiva, `X-Frame-Options: DENY` y `Referrer-Policy: no-referrer`. Aviso de demostración presente y ninguna URL externa en el HTML |

Las verificaciones no encontraron defectos, así que no hubo correcciones de código. **Sigue pendiente** la verificación manual del paso 6 del §4 (teclado, lector de pantalla, 320 px y panel de red del navegador). No se ejecutó la imagen Docker (`test-dike.ps1 -Build`) porque TRABAJO no tiene Docker.

## 4. Instrucciones de integración para CASA

1. Obtener la rama. Si se publicó en el remoto: `git fetch origin` y `git switch work/her-06-form-prototype`. Si se trasladó como paquete: `git fetch <ruta>\her-06-form-prototype.bundle work/her-06-form-prototype:work/her-06-form-prototype` y luego `git switch work/her-06-form-prototype`. No mezclar con `work/her-05-r0`.
2. Instalar las dependencias fijadas, sin añadir ninguna: `npm ci --no-audit --no-fund` en `apps/web`.
3. Ejecutar `npm run lint` y `npm run typecheck` en `apps/web`. El `tsconfig.json` añade `allowImportingTsExtensions`, que hace falta para que Node ejecute los módulos `.ts` en las pruebas. Si `typecheck` lo rechaza, corregirlo antes de continuar.
4. Ejecutar las pruebas con el oráculo desde `apps/web`: `$env:THEMIS_PYTHON = "python"` y después `node --test tests/coverage.test.mjs tests/research-prototype.test.mjs`. Resultado esperado: 24 aprobadas, sin omitidas. El oráculo debe informar `{"checked": 400, "rejected": 0}`.
5. Ejecutar `npm run build` o reconstruir la imagen web de pruebas (`& .\scripts\test-dike.ps1 -Build`), sin migraciones en DEV ni DEMO.
6. Abrir `http://127.0.0.1:<puerto>/research-prototype` y hacer la verificación manual:
   - recorrido completo solo con teclado y foco visible en cada paso;
   - lectura con un lector de pantalla;
   - vista móvil de 320 px;
   - ausencia de peticiones de red en las herramientas del navegador al responder y enviar;
   - estados admitido, rechazado e incierto, con reintento.
7. **Orden de integración.** No integrar en `main` antes del cierre de HER-05. Después, rebasar sobre `main`. HER-05 no toca `apps/web` y solo añade una comprobación O-B a `validate_record`, compatible con el oráculo porque no usa `items`, así que no se prevén conflictos. Actualizar entonces `BACKLOG.md` y `TRACEABILITY-MATRIX.md`; en esta rama no se tocan, para evitar conflictos con `work/her-05-r0`.

## 5. Pendiente para HER-06 (requiere autorización expresa)

- Ruta de API del dominio B y separación OpenAPI. También AC-17, AC-18 (aplicación) y la prueba 9 trasladados de HER-04.
- Comprobación de la vigencia de C1 al admitir (RL-01) en el servidor, y contadores agregados por versión (MNE-06 §8, S0 v0.3).
- Protección contra envíos automatizados sin IP persistente, sin CAPTCHA ni servicios de terceros (OV-07-12, CP-17).
- Parametrización de los recursos de evidencia (O-1) antes de HER-06.
- Verificación de accesibilidad CP-15 y RNF-21 con personas (fuera de R0) y la revisión cognitiva CP-10.

## 6. Rediseño UX/UI (18-12-2026)

Rediseño visual de `/research-prototype` y de la pantalla de inicio, solicitado por el responsable. Afecta solo a la presentación: no cambian preguntas, opciones, códigos, saltos, estados ni la fila enviada, y no hay dependencias nuevas.

| Componente | Archivo | Contenido |
|---|---|---|
| Búsqueda local | `search.ts` | Normalización sin mayúsculas, tildes ni signos. Filtro por todas las palabras de la consulta, con orden por tipo de coincidencia. Términos equivalentes para los 12 grupos de V03. |
| Combobox | `combobox.tsx` | Patrón WAI-ARIA de combobox con lista. Teclado: flechas, Inicio, Fin, Intro, Escape y Tab. La consulta vive solo en el componente: no se guarda ni se envía. |
| Presentación | `presentation.ts` | Etapas, bloques temáticos, títulos de la hoja de información y reparto de opciones entre combobox y tarjetas. |
| Interfaz | `form.tsx`, `page.tsx`, `prototype.module.css` | Aviso de demostración fijo en la parte superior. Etapas visibles, barra de progreso y tarjetas de selección con indicador ✓ además del color. Hoja de información por secciones, con los marcadores pendientes resaltados. Revisión por bloques, panel de demostración lateral y enlace para saltar al cuestionario. Diseño adaptable a 40 y 60 rem, con soporte de movimiento reducido y colores forzados. |
| Inicio | `app/page.tsx`, `app/home.module.css` | Misma estética. Conserva los textos que comprueba `scripts/check-local.py` («THEMIS» y «Solo datos sintéticos.»). |

**Decisiones:**

| Decisión | Motivo | Revisión necesaria |
|---|---|---|
| Combobox en Q2 (provincias), Q3 (cantones, con los alias de cabecera como términos) y Q4 (grupos de actividad) | Listas largas con el catálogo real. Las opciones especiales, NA, NS y PNR siguen como tarjetas siempre visibles. Una prueba garantiza que el reparto no añade, quita ni reordena opciones. | CP-15 |
| Términos equivalentes de V03 derivados de las secciones CIIU de cada grupo, sin palabras ambiguas entre grupos | Ayuda a encontrar la opción. No clasifica a nadie ni se envía. | **Revisión metodológica pendiente** |
| No se añade «Otra actividad» | El instrumento vigente no la define (`act_g12` incluye «otros servicios»). Añadirla exigiría un código nuevo. | — |
| Títulos de etapa, de bloque y de secciones de la hoja de información | Son textos de interfaz que no sustituyen ni resumen la hoja | CP-10 |
| Las ayudas siguen visibles, sin plegar | El cuestionario las define como visibles. Plegarlas podría alterar la medición. | CP-10 |

**Redacción.** Las preguntas cuya redacción podría simplificarse están en [propuestas de simplificación](MNEMOSYNE-S0-WORDING-SIMPLIFICATION-PROPOSALS.md), sin aplicar al instrumento ni al prototipo.

**Verificación (TRABAJO):**
- `node --test` con `THEMIS_PYTHON`: **30/30**. Las 6 pruebas nuevas cubren la búsqueda, los términos equivalentes, el reparto de opciones, los alias de cantón y la presentación. El oráculo sigue dando 400 filas y 0 rechazos.
- `npm run lint`, `npm run typecheck` y `npm run build` correctos.
- Humo en `127.0.0.1`: inicio y prototipo responden con HTTP 200, sin URL externas.
- Pendiente: la verificación manual con teclado, lector de pantalla y 320 px.

**Trazabilidad provisional:** RF-31, RF-32 (prototipo R0), RNF-21, RNF-22, PA-17 y PA-24, solo en la parte que el cliente controla. **No acredita PA-16, PA-17, PA-24, CP-05, CP-15 ni CP-17.** Ninguna respuesta es real. No hay persistencia ni exposición a internet.

# THEMIS — Preparación del piloto (026)

**Estado:** piloto técnico **listo para demostración local**, en la rama `work/her-11-sri`, sin integrar en `main`. **No habilita R1** ni la participación de personas reales. El catálogo H11 no se publica: solo se sirve en `127.0.0.1`. Puertas B y B-R cerradas; PA-16 sin acreditar; instrumento no congelado.

Base: [plan de R1](R1-PREPARATION-PLAN.md), actas de [E2](R1-PREPARATION-E2-CLOSURE.md) y de la [consolidación](R1-CONSOLIDATION-CLOSURE.md), [redacción P-v0.1](MNEMOSYNE-S1-WORDING-PROPOSAL-v0.1.md), [hoja de información S1](MNEMOSYNE-CONSENT-S1-v0.1-PROPOSAL.md) y [directorio nacional](HERMES-HER-11-H11-RUNBOOK.md) §5 ter.

## 1. Qué se puede demostrar hoy

**URL local:** `http://127.0.0.1:3000/research-prototype?variante=H11`, con la topología aislada del [procedimiento](HERMES-HER-11-H11-RUNBOOK.md) §3.7.

Recorrido completo:
1. Hoja de información por capas.
2. Requisitos.
3. Guía para elegir un trabajo.
4. Las preguntas, con la redacción simplificada.
5. La organización, buscada entre 576 201 empresas reales sin personas naturales.
6. La revisión, la confirmación y el código de retiro, en simulación.

Las respuestas no se guardan. `?variante=S1` muestra lo mismo con el listado sintético.

## 2. Cambios de 026

| # | Petición | Qué se hizo | Qué queda |
|---|---|---|---|
| 1 | Simplificar el cuestionario | Se aplicó la redacción **P-v0.1** al formulario compartido por `/research` y el prototipo (`instrument.ts`, `form.tsx`): <br>- una introducción única sustituye a la ayuda repetida en las 17 pantallas;<br>- «Más ayuda» plegable;<br>- siguen visibles las ayudas que fijan límites (Q4: lugar y no oficio; Q13, HARM-01; Q15.01, HARM-02);<br>- guía en 4 pasos.<br>**Sin cambios** en los códigos, estados, saltos, períodos ni huellas SYN-FP-2 | CP-10 (prueba cognitiva y tiempo real); revisión metodológica, jurídica y laboral (P-v0.1 §6). El texto mostrado es `P-v0.1` y no tiene huella (§4, B-6) |
| 2 | Ampliar actividades y ocupaciones | **Nada añadido.** Los ejemplos y términos de Q4 deben verificarse contra la CIIU 4.1 V2 del INEC (`ciiu 4.1 v2.xlsx`, SHA-256 `F5E6C7DD…582C`), que el responsable aportó en MNE-06 en una carpeta local fuera del repositorio cuya ruta no consta. La ocupación no está en el instrumento: la [auditoría de usabilidad](MNEMOSYNE-S1-USABILITY-AUDIT.md) no la recomienda, porque añade carga y riesgo de reidentificación | Decisiones B-7 y B-8 |
| 3 | Integrar el buscador nacional | Ya está integrado como Q16 de la variante S1: búsqueda en el dispositivo y envío solo del tipo y la actividad registrada. Se simplificaron los textos y las rutas («No la encuentro en la lista», «Prefiero no decir cuál es») sin cambiar sus códigos | Publicar el catálogo y usar S1 en R1 son decisiones (B-2) |
| 4 | Experiencia móvil | La descarga del catálogo empieza al superar los requisitos y no al llegar a Q16. Es una sola descarga, igual para todas las personas que llegan a la guía, busquen o no (AC28-19) | Brotli y formato compacto (§5) |
| 5 | Pendientes indispensables de R1 | Identificados en el §4. Resuelto el único técnico que no depende de decisiones: **R-E2-4** (un error inesperado en una ruta científica deja una línea con traza). Ahora se cuenta como `http_5xx_other`, sin línea ni hora | El resto depende de decisiones o revisiones externas |
| 6 | Consentimiento y retiro | El formulario muestra la **hoja por capas** de la propuesta S1: resumen visible y siete secciones desplegables con «Abrir todos». Conserva todos los marcadores pendientes (D-19, D-24, D-26, revisión jurídica). El contenido de S1 solo aparece con el ítem de organización. Retiro: §6 | Aprobación jurídica y ética; los marcadores |
| 7 | Alojamiento | Propuesta en el §7 | Decisión B-1 (D-29) |
| 8 | Verificación focalizada | §3 | — |

## 3. Verificación focalizada (una sola)

- **Web:**
  - 94 pruebas de Node aprobadas en los 7 archivos de `apps/web/tests`, con la prueba nueva de la hoja por capas;
  - `npm run lint` y `npm run typecheck`, correctos.
- **API:** prueba nueva de R-E2-4. Falla sin la corrección y pasa con ella. Ruff y mypy estricto, sin errores.
- **Edge, recorrido completo** sobre el catálogo nacional, con la topología aislada:
  - consentimiento, requisitos, guía, todas las preguntas habilitadas, Q16, búsqueda por razón social, nombre comercial y RUC, y confirmación;
  - 16 peticiones, 0 a otros orígenes, 1 descarga del catálogo y sin almacenamiento ni cookies.

| | Escritorio | Móvil emulado (390×844, CPU 4 veces más lenta) |
|---|---|---|
| Catálogo: descarga, huella y análisis desde la guía | 5,6 s | 11,0 s |
| Espera restante al llegar a Q16 (el script responde en segundos; una persona tarda minutos) | 1,7 s | 6,9 s, y en uso real cerca de 0 |
| Transferencia (gzip) | 29,1 MB | 29,1 MB |
| Latencia de búsqueda | 51 a 96 ms | 360 a 621 ms |
| Montículo JS | 210 MB | 212 MB |
| Desbordamiento horizontal | No | No |

Capturas revisadas **solo con la variante sintética S1**: la hoja de información, la guía y Q13. Las capturas con datos reales se borraron sin abrirlas.

## 4. Mínimo pendiente para abrir el piloto a personas reales (R1)

Agrupado por quién lo resuelve. Nada de esto puede resolverlo un agente.

**A. Revisiones externas (camino crítico):**
- A-1 Ética (D-25): comité aplicable o revisión independiente documentada. El mecanismo está pendiente de verificación.
- A-2 Jurídica (D-26, D-24, CP-18):
  - responsable del tratamiento y canal de derechos;
  - base de licitud;
  - plazos de conservación y purga;
  - evaluación de impacto;
  - validar la hoja por capas y la frase «no se envían a THEMIS»;
  - transferencia internacional si el servidor está fuera de Ecuador (§7).
- A-3 Fase cognitiva (CP-10):
  - con P-v0.1 y la hoja por capas, sin almacenar respuestas;
  - mide el tiempo real, la comprensión de «actividad registrada» frente a Q4, y si las ayudas plegadas cambian las respuestas;
  - prueba con un lector de pantalla (R-H6-4).

**B. Decisiones del responsable** (se pueden tomar juntas):
- B-1 **D-29, alojamiento:** la recomendación está en el §7.
- B-2 **¿R1 con S0 o con S1?**
  - El [plan de R1](R1-PREPARATION-PLAN.md) §6 deja S1 y el selector para después de R1.
  - Usar S1 exige publicar el catálogo nacional para cada participante (28,6 MB) y resolver F29-M01, M04 y M05, V-04 y V-06 a V-14, UX-05 y la atribución definitiva.
  - **Recomendación (KISS):** R1 con S0, y S1 en una segunda ronda.
- B-3 D-19 real (retiro con código, variante A) y D-26: aprobador CP-12 por escrito, sin función operativa.
- B-4 PP-10 definitivo, P10-06 y P10-10; PP-14; valor del SBU de R1 (D-28); tamaño (preliminar: 400 válidas, máximo 500) y cantón (preliminar: excluirlo).
- B-5 R-E2-6: si es aceptable la granularidad diaria de los recuentos.
- B-6 Versionado del texto visible:
  - al congelar, se registra una versión de R1 (sin el prefijo `SYN`) para el instrumento y el consentimiento, con la huella del texto mostrado (M01b);
  - hoy el formulario muestra P-v0.1 bajo los códigos sintéticos `SYN-INSTR-*` y `SYN-CONSENT-S0-v0.1`, válido solo para la demostración.
- B-7 Ruta del archivo CIIU 4.1 V2. Con ella se verifican los ejemplos y términos de Q4.
- B-8 Ocupación: se recomienda no añadirla en R1 (auditoría de usabilidad).

**C. Trabajo técnico, una vez tomadas las decisiones** (pequeño y reutilizando lo existente):
- C-1 R-E2-1: comando de operador para `evaluate`, con constancia para CP-12.
- C-2 R-E2-2: purga por tiempo de `failed_attempts` (D-24).
- C-3 R-E2-3: documentar que la K02 es por campaña.
- C-4 R-E2-5: buscar `SYN-K02-` y `SYN-RET-` en un volcado.
- C-5 LIM-M10-5.
- C-6 Congelamiento con el aprobador CP-12. PA-16-F y PA-23 sobre la versión congelada.
- C-7 MNE-12:
  - purga según D-24 (DH4-08);
  - cuentas nominales y auditoría (B-07);
  - ensayo de incidentes;
  - despliegue según D-29 con CP-05, CP-17 y PA-24 verificados en el canal real.
- C-8 Si se elige S1: F29-M01, M04 y M05.
- C-9 Preregistro (CP-04) y autorización de R1 (CP-09).

## 5. Mejoras no esenciales (al backlog)

- **Brotli precomprimido:** 19,2 MB frente a 28,5 MB con gzip, medido sobre el catálogo nacional.
  - Solo sirve si el catálogo se publica, y como archivo estático en el proxy (por ejemplo, `precompressed br` de Caddy).
  - Probado y descartado en la ruta de Next.js: elimina la cabecera `Content-Encoding` de las respuestas de ruta.
- **Formato compacto `UED-SEL v2`**, sin las formas normalizadas: 10,9 MB con Brotli. Exige un formato nuevo y normalizar en el dispositivo.
- **Búsqueda en un Web Worker**, para que un teléfono lento no se bloquee de 0,4 a 0,6 s por búsqueda.
- **Caché del catálogo por huella** (`immutable`) si se publica. Hoy es `no-store`.
- **Avisar en la hoja de información del consumo de datos** (unos 29 MB) si R1 usa S1.
- **Prueba en un teléfono físico de gama baja** (memoria).

## 6. Procedimiento de retiro (variante A, ya implementado para R0/S0)

**Para la persona:**
1. Al aceptarse el envío, recibe un código aleatorio y la indicación de guardarlo en privado. Si recarga la página con un envío pendiente, el código se recupera con la misma K02 (ADR-0027).
2. Para retirar la respuesta, abre `/research/retiro`, pega el código y envía.
3. La página no revela si el código existe.
4. Plazo y canal: [canal aprobado] hasta [congelamiento], pendientes de D-26 y D-24.

**Para el operador:**
1. El servicio de un solo uso `research-withdraw` (MNE-11, D11-04):
   - registra la intención en el diario;
   - borra la respuesta y sus datos no agrupados;
   - marca la solicitud `applied`.
2. Es idempotente y falla cerrado.
3. El congelamiento se niega mientras haya retiros pendientes.
4. El aprobador CP-12 revisa el diario; no aprueba caso por caso ([separación](R1-CP12-OPERATOR-APPROVER-SEPARATION.md)).

**Pendiente antes de R1:**
- RR-M11-1: copias no agregadas de respuestas retiradas en instantáneas anteriores (revisión jurídica y regla de conservación);
- RR-M11-4: canal, plazo y tratamiento de los respaldos, hoy marcadores del consentimiento (aprobación jurídica y ética);
- C-2 y C-4;
- textos de los marcadores.

## 7. Alojamiento más sencillo y económico (propuesta para D-29)

**Recomendación: un solo servidor virtual pequeño** con la misma composición Docker que ya se usa en local, sin servicios gestionados ni arquitectura nueva:
- `web` (Next.js);
- `api` (FastAPI);
- el clúster PostgreSQL científico separado;
- Caddy como proxy con HTTPS automático (Let's Encrypt).

El dominio A (DIKE) no se despliega.

| Opción | Costo de referencia | A favor | En contra |
|---|---|---|---|
| **VPS de 2 vCPU y 4 GB** (referencia: Hetzner CX23) | 5,99 € al mes sin IVA, IPv4 incluida (página oficial, consultada el 25-12-2026) | El más barato; 20 TB de tráfico; mismo `docker compose` | Centros de datos en la UE, lo que supone una transferencia internacional (A-2). Existencias limitadas en esa gama |
| VPS en Ecuador | Pendiente de verificación | Evita la transferencia internacional | Precio y operación por verificar |
| PaaS gestionado (varios servicios y una base gestionada) | Mayor, por cada servicio | Menos operación | Más piezas y terceros encargados; no reutiliza la composición |

**Condiciones mínimas:**
- solo HTTPS;
- cortafuegos con los puertos 80 y 443 y SSH con clave;
- sin registros de acceso del proxy en las rutas científicas (coherente con R-H6-3);
- respaldo cifrado diario con purga según D-24;
- secreto de derivación del perfil fuera del repositorio;
- el catálogo H11 **no** se despliega salvo decisión B-2.

**Costo estimado del piloto:** unos 6 a 8 € al mes con el IVA que corresponda, más el dominio. Ninguno de estos importes está contratado: contratar exige autorización expresa (AGENTS.md §4.7 y §10).

# THEMIS — Última preparación técnica del piloto (027)

**Estado:** rama `work/her-11-sri`, sin integrar en `main`, **solo para R0/S0**.
- R1 y la recopilación de respuestas reales siguen **sin habilitar**.
- El catálogo H11 no se publica.
- Puertas B y B-R cerradas; PA-16 sin acreditar; instrumento no congelado.

Continúa la [preparación de 026](PILOT-026-READINESS.md), cuyo §4 sigue siendo la lista del mínimo pendiente. Este documento la actualiza y no la repite.

## 1. Qué se hizo

| # | Petición | Resultado | Pruebas |
|---|---|---|---|
| 1 | Purga y procedimiento mínimo de operador | Migración `r0007_operator_purge` (§2) y comando `research-operate` con tres acciones:<br>- `review` aplica U1 a U8 y deja constancia para CP-12 (R-E2-1);<br>- `purge-failures` aplica la purga por tiempo (R-E2-2);<br>- `close-withdrawals` cierra el plazo de retiro de una campaña (D-24) | `check_withdrawal.ps1` en PostgreSQL 17, con la prueba nueva `test_13` y el servicio real (§5) |
| 2 | Versión de los textos | Todos los textos visibles del cuestionario quedan en `instrument.ts`. Se movieron los tres de Q16 y los textos de ejemplo de Q2 a Q4, que estaban dentro de los componentes. `text-version.ts` registra la versión **P-v0.1** con su huella SHA-256 `02c3210b3e3ca92091066452050266066acddb027f3590a7b301b3b22ae109c5`. Una prueba falla si cambia cualquier texto sin una versión nueva | 95 pruebas de Node |
| 3 | CIIU 4.1 V2 del INEC | **Pendiente del archivo.** Por AGENTS.md §4.6, el agente no lo descarga: el responsable lo descarga a mano. `scripts/research/ciiu_check.py` (solo biblioteca estándar) comprueba el tamaño y la huella de MNE-06 y se detiene si difieren. Luego informa en qué grupos V03 aparece cada término de búsqueda de Q4. Con ese informe se amplían los términos (B-7) | Probado con un libro sintético |
| 4 | Despliegue en un VPS económico | `deploy/pilot-demo/`: `compose.yaml`, `Caddyfile` y `README.md` (§6) | Web comprobado en local; Caddy sin ejecutar (§5) |
| 5 | Selector empresarial | Se mantiene en la demostración local H11. Requisitos mínimos para una campaña real: §3 | — |
| 6 | Decisiones B-1 a B-8 | §4, con una recomendación concreta para cada una | — |
| 7 | Documentos para las revisiones | §7: índice por revisión de los documentos existentes, sin copiarlos | — |
| 8 | Demostración sintética desplegable | La del punto 4: solo el prototipo, con el envío simulado en la página, sin API ni bases y sin H11 | Igual que el punto 4 |

## 2. Purga y procedimiento de operador

**Migración `r0007_operator_purge`:**
- Contenido: dos funciones `SECURITY DEFINER`, solo para `research_operator`, y una acción de auditoría (`close_withdrawals`).
- Sin tablas, columnas ni roles nuevos.
- Se ejecuta solo en perfiles desechables, **nunca en DEV ni DEMO**.
- No cambia el inventario anclado. La prueba usó proyectos nuevos migrados hasta r0007; **no se probó** la actualización de un clúster r0006 existente.

| Función | Qué borra | Condición | Resuelve |
|---|---|---|---|
| `withdrawal.purge_failed_attempts()` | Recuentos horarios de códigos desconocidos con más de un día | Ninguna. Es la misma ventana que ya aplicaba `withdrawal.request`, ahora sin esperar a un fallo nuevo. Son agregados, sin IP, dispositivo ni código | R-E2-2 |
| `withdrawal.close_campaign(c)` | Las huellas de los códigos de retiro de la campaña `c` | La campaña está cerrada y no queda ningún retiro solicitado sin aplicar. No toca las respuestas, los contadores ni las instantáneas. Es idempotente. Después, un código de esa campaña recibe la misma respuesta «recibida» y cuenta como desconocido (U2) | Propuesta técnica de D-24: huellas de retiro hasta el cierre del plazo |

**Procedimiento mínimo del operador** (perfil científico; `docker compose … -f compose.archive.yaml --profile operate run --rm research-operate …`):

| Frecuencia | Acción | Constancia |
|---|---|---|
| Diaria, durante la campaña | `docker compose logs api \| … research-operate review` | La salida (fecha, SHA-256 de la entrada, ventanas leídas y señales) se guarda en el registro de operación. El aprobador CP-12 la revisa. Una señal `pause_proposed` se trata según PP-10: la pausa la aplica el operador y la confirma el aprobador. Nada excluye datos de forma automática |
| Diaria | `research-operate purge-failures` | Número de ventanas purgadas |
| Cuando haya solicitudes | `research-withdraw` (MNE-11) | Recuentos; el diario es la constancia |
| Al vencer el plazo de retiro (D-24) | `research-operate close-withdrawals --campaign … --confirm-term-expired` | Número de huellas eliminadas; evento `close_withdrawals` en la auditoría |
| Al vencer el plazo de conservación (D-24) | Exportar los resultados agregados aprobados y destruir el clúster científico, el diario y los respaldos (`docker compose down -v` y borrado de los volúmenes externos) | Acta con la fecha y la lista de volúmenes destruidos |

**Queda fuera, por depender de D-24:**
- **Purga de las líneas agregadas a los 30 días (P10-10):** en el VPS se resuelve con la rotación de los registros de Docker o del sistema, que se configura al desplegar R1.
- **Purga selectiva de microdatos y respaldos antes del final:** por KISS, la propuesta es una destrucción única al terminar el plazo, no purgas parciales.

## 3. Requisitos mínimos para incorporar el selector a una campaña real

El selector solo existe en S1. El [plan de R1](R1-PREPARATION-PLAN.md) §6 lo deja para después de R1.

**1. Decisiones:**
- publicar el catálogo nacional, unos 29 MB, para cada participante (D-32 a D-41);
- la atribución definitiva de la fuente (L-1);
- su versión anclada a la campaña.

**2. Técnico, ya identificado:**
- F29-M01: fijación del selector y su instrumento (R10B-07);
- F29-M04 y M05: los disparadores y la paridad de restauración;
- V-04, V-10, V-11 (obligatorio con datos reales), V-12 a V-14;
- V-06 a V-09 solo si se usan entregas P2 o P3.

**3. Instrumento:**
- la hoja de información de S1 aprobada (UX-05), con el aviso de consumo de datos (PIL-05);
- CP-10 con S1;
- la verificación CIIU de las actividades registradas.

**4. Entrega:**
- el catálogo como archivo estático precomprimido con Brotli, servido por el proxy (PIL-01) y con caché por huella (PIL-04);
- la búsqueda en un Web Worker (PIL-03);
- una prueba en un teléfono de gama baja (PIL-06).

Ninguno de estos requisitos bloquea R1 con S0.

## 4. Decisiones B-1 a B-8 (para tomarlas juntas)

| # | Decisión | Recomendación | Motivo |
|---|---|---|---|
| B-1 | Alojamiento (D-29) | **Demostración:** un VPS de 2 vCPU y 4 GB (referencia: Hetzner CX23, 5,99 € al mes sin IVA). **R1:** el mismo tipo de servidor, con la ubicación que acepte la revisión jurídica | La demostración no trata datos personales, así que no hay transferencia. Para R1, la ubicación en la UE frente a Ecuador la decide A-2 (transferencia internacional; adecuación según la LOPDP pendiente de verificación) |
| B-2 | R1 con S0 o con S1 | **S0** | Evita publicar el catálogo y los requisitos del §3. S1 iría en una segunda ronda |
| B-3 | Retiro real y aprobador | **D-19: variante A** (código), ya implementada. **Plazo:** hasta el cierre de la campaña más [N] días, fijado por A-2, tras el cual se ejecuta `close-withdrawals`. **CP-12:** una persona nombrada por escrito, sin función operativa ni acceso a microdatos (por ejemplo, un tutor o un coinvestigador) | Reutiliza MNE-11 y r0007; la separación ya está documentada |
| B-4 | Parámetros del estudio | **PP-10:** adoptar como definitivos los umbrales U1 a U8 actuales. **P10-06:** la pausa congela una instantánea, como propone E1. **P10-10:** 30 días. **PP-14:** ratificar la regla jerárquica (recomendación del plan). **D-28:** el SBU vigente en el año de R1, según la publicación oficial (pendiente de verificación). **Tamaño:** 400 válidas, con tope de 500 (el tope ya lo aplica la base). **Cantón:** excluirlo ([propuesta](MNEMOSYNE-R1-INSTRUMENT-NO-CANTON-PROPOSAL.md)) | Son los valores que ya implementa y prueba el código; excluir el cantón reduce el riesgo de reidentificación |
| B-5 | Granularidad diaria (R-E2-6) | **Aceptarla**, con el reinicio de la API documentado como residual | Sin líneas por petición ni marcas de tiempo; un reinicio solo parte un recuento |
| B-6 | Versión de los textos | **Aceptar el registro P-v0.1** (§1, punto 2). Cada cambio tras CP-10 crea P-v0.2 con su huella. Al congelar, se registran las versiones de R1 sin el prefijo SYN, con la huella del texto final | Ya implementado y probado |
| B-7 | CIIU 4.1 V2 | **Descargar el archivo a mano** y ejecutar `ciiu_check.py`. Añadir solo los términos que aparezcan en un único grupo; los ambiguos no se añaden | Evita que la ayuda de búsqueda sugiera un grupo equivocado |
| B-8 | Ocupación | **No añadirla en R1** | Más carga y más riesgo de reidentificación ([auditoría de usabilidad](MNEMOSYNE-S1-USABILITY-AUDIT.md)) |

## 5. Verificación (solo pruebas afectadas)

**Web:**
- 95 pruebas de Node aprobadas, con la prueba nueva de la huella del texto y la de la CSP ampliada;
- `npm run lint`, `npm run typecheck` y `next build`, correctos.

**API y scripts (Python):**
- Ruff y mypy estricto, sin errores en `src` y `tests`;
- mypy estricto en `operate.py` y `ciiu_check.py`;
- los dos avisos de Ruff de `check_withdrawal.py` (E501 en la línea 4 e I001) ya existían en HEAD.

**PostgreSQL 17** (`check_withdrawal.ps1`, en proyectos desechables nuevos, eliminados después): **0 fallos.**
- Batería: 15 pruebas, 14 aprobadas y 1 omitida (la pesada). Incluye `test_13`:
  - purga de los recuentos;
  - cierre del plazo, con los rechazos (campaña abierta y retiro pendiente) y la idempotencia;
  - la misma respuesta tras el cierre;
  - auditoría y privilegios.
- Servicio real `research-withdraw`.
- Comando real `research-operate`:
  - `review` con líneas sintéticas: U3 `pause_proposed` y U7 `review`, como se esperaba;
  - `purge-failures`;
  - rechazo de `close-withdrawals` en una campaña abierta.

**Demostración sintética.** El web se ejecutó sin variables H11 y con el `Host` reescrito como lo hace Caddy, en una red aislada; 9 de 9 comprobaciones:
- S1 con el listado sintético y la CSP con nonce en los 13 scripts;
- `?variante=H11` cae en S0;
- la ruta H11 da 404;
- un `Host` sin reescribir y un `Origin` ajeno dan 403.

El `Caddyfile` no se ejecutó, porque descargar la imagen de Caddy es una operación de red externa: se valida en el primer despliegue (`README` §3).

**CSP del prototipo.** `/research-prototype` no tenía política de seguridad de contenidos, porque solo se servía en el bucle local. Como la demostración será pública, ahora recibe la misma política que el canal A (`lib/research-csp.ts`). La página ya es dinámica, así que Next.js aplica el nonce.

**H11 local, reiniciado con el código final.** Recorrido en Edge con salida redactada, que solo da recuentos:
- catálogo listo 1,6 s después de llegar a Q16 (5,5 s desde la guía);
- búsquedas de 92 a 106 ms;
- confirmación correcta;
- 16 peticiones, 0 a otros orígenes y 1 descarga del catálogo;
- sin almacenamiento ni cookies, y sin infracciones de la CSP. Solo aparece el 404 de `favicon.ico`, que ya existía.
- El contenedor no tiene ruta por defecto, es decir, no tiene salida a la red. La captura se borró sin abrirla.
## 6. Demostración desplegable

[`deploy/pilot-demo/README.md`](../deploy/pilot-demo/README.md): una sola orden (`docker compose up -d --build --wait`) con el dominio en `THEMIS_DEMO_DOMAIN`.

**Costo:** el del VPS, más el dominio.

**No se ha contratado ni desplegado nada.** Hacerlo requiere la decisión B-1 y una autorización expresa.

## 7. Documentos para las revisiones (índice, sin duplicar)

**Ética (A-1, D-25):**
- [Vía de revisión ética](R1-D25-ETHICS-REVIEW-PATHWAY.md)
- [Protocolo de investigación](MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md)
- [Hoja de información S0](MNEMOSYNE-CONSENT-S0-v0.1.md) y [hoja S1 por capas](MNEMOSYNE-CONSENT-S1-v0.1-PROPOSAL.md)
- [Retiro](PILOT-026-READINESS.md#6-procedimiento-de-retiro-variante-a-ya-implementado-para-r0s0)
- [Separación de operador y aprobador](R1-CP12-OPERATOR-APPROVER-SEPARATION.md)

Preguntas que debe responder:
- si el riesgo de reidentificación está bien explicado;
- si el retiro es suficiente;
- cuál es el mecanismo de revisión aplicable.

**Jurídica (A-2: D-26, D-24, CP-18):**
- [Solicitud de revisión jurídica](R1-D26-LEGAL-REVIEW-REQUEST.md)
- [Gobierno de datos](DATA-GOVERNANCE.md) y [seguridad](SECURITY.md)
- §2 de este documento: los plazos que la purga deja parametrizados
- §4, B-1: la ubicación del servidor

Preguntas que debe responder:
- responsable del tratamiento y canal de derechos;
- base de licitud;
- plazos de retiro, conservación y respaldos;
- transferencia internacional;
- texto de los marcadores.

**Metodológica (A-3, CP-10):**
- [Cuestionario S0](MNEMOSYNE-QUESTIONNAIRE-S0-v0.1.md), [redacción P-v0.1](MNEMOSYNE-S1-WORDING-PROPOSAL-v0.1.md) y [diccionario](MNEMOSYNE-DATA-DICTIONARY-v0.1.md)
- [Protocolo cognitivo](MNEMOSYNE-MNE-07-COGNITIVE-PROTOCOL.md)
- [Borrador de preregistro](MNEMOSYNE-PREREGISTRATION-DRAFT-v0.1.md)
- [Propuesta sin cantón](MNEMOSYNE-R1-INSTRUMENT-NO-CANTON-PROPOSAL.md)
- La demostración desplegable, para la prueba cognitiva

Preguntas que debe responder:
- comprensión y tiempo reales;
- efecto de las ayudas plegadas;
- Q4 frente a la actividad registrada;
- ratificación de PP-14.

# THEMIS 048: expediente único para abrir R1

**Estado (28-12-2026):** preparado por el agente para el responsable.
- **Nada se ha enviado, solicitado ni obtenido.** El agente no firma ni aprueba nada, y R1 sigue cerrado.
- Las referencias normativas están **pendientes de verificación**: por eso se preguntan a quien puede responderlas.
- Lo que va entre ‹› lo completa o decide el responsable.

**Sustituye**, como paquete de envío, a [R1-EXTERNAL-VALIDATIONS-042](R1-EXTERNAL-VALIDATIONS-042.md), que se conserva como fundamento (clasificación de §2 y preguntas completas). **Prevalece** sobre [R1-RESOLUTION-042 §7](R1-RESOLUTION-042.md) en la clasificación de pendientes (§6).

## 1. Auditoría de identificación y reidentificación

### 1.1 Qué se comprobó y cómo

Lectura del código vigente (`d62ee14` y siguientes) y **comprobación en el servidor** (28-12-2026, ensayo en el bucle local y respuestas ficticias `SYN`), con la batería S1 existente: 40 comprobaciones conformes y 12 respuestas, algunas con la organización seleccionada.

| Requisito | Resultado | Evidencia |
|---|---|---|
| Sin nombres, cédula, teléfono ni correo | **Cumple.** S1 v0.4 solo tiene ítems de respuesta cerrada (códigos). No hay ningún campo de texto libre que se envíe | `apps/api/src/themis/research/domain/instrument.py` (ítems y códigos admitidos); la API rechaza cualquier valor fuera de la lista |
| Sin texto libre con nombres o documentos | **Cumple.** Lo que se escribe en las búsquedas (organización, ocupación, lugar) se queda en el navegador; solo se envía el código elegido | Hoja P-v0.8 y `form.tsx`; la búsqueda funciona en el dispositivo |
| Sin cuentas personales | **Cumple.** No hay registro ni inicio de sesión en `/research` | Perfil público: `/access` y `/workspace` responden 404 |
| Sin publicidad, rastreadores ni identificadores persistentes | **Cumple.** Sin cookies ni scripts, fuentes o conexiones de terceros (CSP `default-src 'self'`). Solo `sessionStorage` de la pestaña, con la clave del envío pendiente, durante 30 minutos | `lib/research-csp.ts`; `pending-submission.ts` |
| Sin IP asociada a las respuestas | **Cumple.** La tabla de respuestas no tiene IP, agente de usuario ni **marca de tiempo**; su identificador es aleatorio. Uvicorn arranca con `access_log=False` y `proxy_headers=False`; Caddy no escribe registro de acceso y quita `X-Forwarded-For`. Los recuentos técnicos son diarios y agregados | `corpus.responses` (r0001); `core/main.py`; `Caddyfile`; `admission/telemetry.py`. En el servidor: **0 líneas con IP** en todo el journal del ensayo, incluidas conexiones TLS cortadas a propósito |
| Respaldos | **Cumple (R-E2-5 cerrada para el piloto).** El volcado cifrado, descifrado solo en memoria: 0 RUC enviados, 0 claves K02, 0 códigos de retiro, 0 claves del entorno y 1 referencia `ORG-` (la de la respuesta con organización, como corresponde) | Barrido en el servidor, 28-12-2026 |
| RUC no guardado ni registrado | **Cumple.** 0 apariciones en el volcado y en el journal | Ídem |
| Retiro sin identidad civil | **Cumple.** Código aleatorio; la base solo guarda su `sha256`. El retiro y la recuperación con el diario están probados en el servidor (046) | [Registro §6](AZURE-PILOT-SERVER-043-045.md) |
| Configuración de Azure en la máquina | Sin extensiones de Azure instaladas; solo el agente básico (`walinuxagent`). **Por comprobar en el portal:** que no haya registros de flujo de red activos (*Network Watcher → Registros de flujo*) | Servidor |

### 1.2 Hallazgos de 048, corregidos y verificados

1. **Copia en claro en el journal (`backup.sh`).** Con el controlador `journald`, Docker copia en el journal la salida de cada `docker run`, aunque se lea por una tubería. Afectaba a tres contenedores desechables cuya salida contiene datos:
   - el diario de retiro;
   - la fila de perfil del volcado;
   - los `sha256(K01)` de las respuestas retiradas.

   Ninguno contiene respuestas ni datos personales, pero su copia en claro anulaba el cifrado del respaldo para ese contenido. **Corrección** (`5db999d`): `--log-driver none` en esos contenedores. Verificado con respaldo, `restore-check` y una recuperación con retiro: 0 líneas del diario, 0 resúmenes, 0 `COPY`, 0 `ORG-`, 0 K02 y 0 códigos en el journal. El volcado de la base ya usaba `docker exec`, que no se copia.
2. **Segunda copia de los registros más allá de 30 días.** Ubuntu reenvía el journal a rsyslog. `/var/log/syslog` guardaba todas las líneas de los contenedores con rotación semanal de cuatro copias (hasta unas 5 semanas), fuera del límite de 30 días (P10-10). **Corrección** (`d046d17`):
   - `ForwardToSyslog=no` en `journald-themis-30d.conf` y en `cloud-init.yaml`;
   - `up.sh` se niega a arrancar sin esa línea, y `check` la muestra;
   - aplicada en el servidor: una marca de prueba llega al journal y ya no a `/var/log/syslog`.

   La copia anterior contiene solo datos sintéticos de los ensayos y desaparece con la rotación.
3. **Artefacto de la propia auditoría.** El barrido de 048 descifró el volcado sintético en contenedores sin `--log-driver none`, así que el journal conserva hasta 30 días unas 22 000 líneas de ese volcado. Son **datos sintéticos**, sin valor fuera del ensayo, y el piloto real empezará con volúmenes nuevos.

### 1.3 Calificación correcta de los datos

| Concepto | ¿Se cumple? | Explicación |
|---|---|---|
| Ausencia de identificadores directos | **Sí** | No se pide ni se guarda nombre, cédula, contacto, IP ni cuenta |
| Confidencialidad | **Sí, por diseño** | Base científica separada; solo el responsable accede a los microdatos; respaldos cifrados; secretos sin conexión |
| Seudonimización | **De la organización, no de la persona** | `ORG-` es un HMAC del RUC: un seudónimo de la **organización**. Quien tenga la clave puede saber a qué organización corresponde. La persona no tiene seudónimo: su respuesta no se enlaza con nada fuera de la base |
| Anonimización efectiva | **No se puede afirmar** | Las respuestas combinan cuasiidentificadores (§1.4). Quien conozca a la persona podría reconocerla. Hay que tratarlas como **datos personales potencialmente reidentificables** mientras V-02 no diga otra cosa. La hoja ya lo dice: «No podemos garantizar el anonimato» |

### 1.4 Riesgo de reidentificación y mitigación

**Cuasiidentificadores de S1 v0.4:**
- organización (`ORG-`, solo si la persona la confirma), su tipo (V18) y su actividad (V20);
- provincia (V02) y cantón (V16) del lugar de trabajo, ambos opcionales;
- grupo de ocupación CIUO de dos dígitos (V21, 43 grupos, opcional);
- actividad (V03), tipo de acuerdo (V04), duración (V07), horas (V08), rango de pago (V09) y tipo de lugar (V17).

**No hay variables demográficas** (edad, sexo, etnia, nivel educativo): eso reduce el riesgo, y no se recomienda añadirlas sin una necesidad metodológica.

**Adversario principal:** quien emplea a la persona, que conoce a su personal. Puede reconocer una respuesta **si se publica algo** con pocos casos de su organización, o si obtiene los microdatos y la clave.

| Riesgo | Momento | Mitigación vigente | Residual |
|---|---|---|---|
| Publicación de una celda pequeña (organización × cantón × ocupación) | Publicación | No hay publicación sin control de divulgación. Umbral provisional de 10 con supresión complementaria (R-13). Nada por debajo de la provincia en R1 (R-09). Registro de publicaciones, con dos como máximo por campaña (D11-10) | Criterios por organización pendientes (§5) |
| Acceso a microdatos más la clave | Custodia | Clave fuera de la web, de la base y de los respaldos; sin conexión (R-14). Ninguna cuenta de análisis lee `ORG-` | Una orden de autoridad o un compromiso del responsable. Consulta jurídica, pregunta 2 |
| Orden de inserción de las filas | Custodia o exportación | La tabla no guarda la hora. El volcado conserva el orden físico | Bajo. Las exportaciones de análisis usan instantáneas congeladas (MNE-09/10). Desordenar las filas en cualquier exportación de microdatos (§5, regla 7) |
| Metadatos de red | Visita | Sin IP en la aplicación, ni en los registros, ni en los respaldos. Ninguna analítica | El proveedor de red ve conexiones, no respuestas. Se informa en la hoja (alojamiento) |

**Combinaciones identificativas:** el cantón y la ocupación ya son opcionales y agrupados (CIUO de dos dígitos). **No hace falta modificar el instrumento.** La reducción se aplica en la publicación (§5), no en la recogida, lo que conserva el valor científico sin aumentar el riesgo mientras no se publique.

## 2. Estado de preparación

| Elemento | Estado comprobado el 28-12-2026 |
|---|---|
| Acta H11-PUB-042 | Versión final; **sin firmar**. Ninguna evidencia de firma |
| `H11-CAMP-045` | Fijado en el servidor y en el repositorio |
| Dominio y HTTPS | `themis.jorgeandres.dev` resuelve al servidor. Certificado **aún no emitido**: falta abrir el 80 y el 443 (después de la firma) |
| Servidor | Ubuntu al día; Docker con journald a 30 días y ahora sin copia en syslog; solo escucha el 22; sin contenedores, volúmenes ni secretos; custodia en solo lectura con huellas correctas |
| Campaña sintética (RC1) | Ensayada dos veces en el servidor: despliegue, envío, recuperación por clave, retiro, respaldo, `restore-check` y recuperación completa |
| Perfil real (R1) | Implementado y verificado en 041 (`real_check`). **Se niega a arrancar**, por construcción, hasta que existan las versiones congeladas |
| Instrumento y consentimiento | S1 v0.4 y P-v0.8: **no congelados**. La hoja tiene marcadores (§4) |
| Secretos | Ninguno generado aún para el piloto. Se guardan sin conexión tras `up` |
| Respaldo y restauración | Disponibles y probados en el servidor, con la corrección de 048 |
| Retiro | Disponible: `/research/retiro` y `up.sh withdraw`; probado en el servidor |
| Repositorio | Rama `work/her-11-sri`, local; **sin push** |

## 3. Solicitudes externas definitivas

**Versión definitiva para el envío (28-12-2026).** Incorpora las decisiones del responsable:
- criterios de inclusión vigentes (D-8, aceptada);
- plazos de retiro y conservación provisionales, sujetos a la revisión jurídica (D-4).

**Sin enviar.** Las envía el responsable desde el correo del estudio (D-2). Las cartas (§3.3 y §3.4) van en el cuerpo del mensaje y, además, como PDF firmado (`E0` y `J0`). Solo quedan por completar el destinatario y el correo, entre ‹›.

### 3.1 Adjuntos de cada solicitud

Se generan desde el repositorio, sin redactar textos nuevos (§3.5). Los nombres son exactos.

| Archivo | Contenido | Fuente | Ética | Jurídica |
|---|---|---|---|---|
| `E0-solicitud-etica.pdf` | Carta de §3.3 | Este expediente | **Sí** | — |
| `J0-consulta-juridica.pdf` | Carta de §3.4 | Este expediente | — | **Sí** |
| `A1-resumen-del-estudio.pdf` | Resumen de §3.2 | Este expediente | **Sí** | **Sí** |
| `A2-cuestionario-S1-v0.4.pdf` | Texto exacto que ve la persona: requisitos, guía, preguntas, opciones, ayudas, saltos, ítem de organización y mensajes | `instrument.ts` y `employer.ts`, con la huella P-v0.8 comprobada | **Sí** | **Sí** |
| `A3-hoja-de-informacion-propuesta-v1.0.pdf` | Hoja P-v0.8 con los textos propuestos de §4 resaltados | `instrument.ts` y §4 | **Sí** | **Sí** |
| `A4-proteccion-de-datos-y-riesgos.pdf` | Qué se recoge y qué no, calificación de los datos y riesgo de reidentificación | §1.1, §1.3 y §1.4 | **Sí** | **Sí** |
| `A5-politica-de-publicacion.pdf` | Criterios de publicación agregada | §5 | **Sí** | **Sí** (pregunta 6) |
| `A6-catalogo-SRI-acta-de-publicacion.pdf` | Origen, licencia, cambios y flujo del catálogo de organizaciones. **Versión final, pendiente de firma** | [H11-PUBLICATION-ACT-042](H11-PUBLICATION-ACT-042.md) | — | **Sí** (pregunta 4) |
| `A7-protocolo-metodologico.pdf` | Protocolo v0.1 y complemento S1-R1 (borrador) | [Protocolo](MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md) y [complemento](MNEMOSYNE-PREREGISTRATION-S1-R1-ADDENDUM-DRAFT.md) | **Sí** | — |
| `A8-guia-prueba-de-comprension.pdf` | Diseño de la prueba previa CP-10 | [Guía CP-10](CP-10-GUIDE-042.md) | **Sí** (pregunta 3) | — |

**En total:** la solicitud ética lleva `E0`, `A1` a `A5`, `A7` y `A8` (8 archivos), y la jurídica, `J0` y `A1` a `A6` (7 archivos).

El diccionario de datos no se adjunta: es un documento interno de S0, y `A2` ya contiene todos los códigos que se guardan. Si el comité pide el protocolo en su propio formulario, `A1` y `A7` son la fuente.

### 3.2 Resumen de la investigación (adjunto `A1`)

> **THEMIS: estudio sobre condiciones de trabajo en Ecuador.** Iniciativa independiente de investigación del Ing. Jorge Andrés Urgilés, sin financiación ni afiliación institucional. No es un sistema oficial del Gobierno, del IESS ni de ninguna universidad.
>
> **Objetivos.**
> 1. Describir lo que declaran las personas que trabajaron en Ecuador para otra parte en los últimos 12 meses sobre un solo trabajo: forma de contratación, horario, tiempo, afiliación al IESS, pagos, vacaciones, décimos y utilidades. Es un estudio descriptivo y exploratorio con muestra voluntaria (meta de 400 respuestas válidas, máximo 500); no estima prevalencias de la población.
> 2. A futuro, y solo con una validación metodológica, ética, jurídica y de privacidad, publicar indicadores agregados por organización en un observatorio público, junto con información oficial de las organizaciones. Ninguno se publica en esta fase.
>
> **Participación.** Cuestionario web sin identificadores directos, para personas de 18 años o más que en los últimos 12 meses trabajaron en Ecuador para otra persona, empresa, institución u organización a cambio de un pago acordado. Dura unos 5 a 7 minutos (estimación provisional; se medirá en la prueba previa de comprensión). Características:
> - sin nombre, cédula, correo, teléfono ni cuenta;
> - respuestas en categorías, sin montos exactos y sin texto libre;
> - sin cookies ni rastreadores;
> - cualquier pregunta se puede saltar.
>
> **Organización empleadora (opcional).** La persona puede buscarla en una lista pública de sociedades del SRI que se descarga en su dispositivo. Si confirma una, se envía su RUC, y el servidor lo transforma de inmediato en un código seudónimo de la organización con una clave secreta, sin guardar el RUC. Puede responder sin identificar a su empleador.
>
> **Retiro y conservación (propuesta sujeta a la revisión jurídica).** Al enviar, la persona recibe un código aleatorio para pedir el borrado sin dar su identidad, hasta 30 días después del cierre de la recopilación. Las respuestas se conservan hasta 5 años después de la primera publicación de resultados, para su verificación científica, y después se eliminan.
>
> **Prueba previa de comprensión.** Antes de abrir, de 8 a 12 personas adultas revisan el cuestionario con casos ficticios, sin aportar ni guardar experiencias reales.
>
> **Alojamiento.** Servidor de Microsoft Azure en Estados Unidos (región North Central US), administrado solo por el responsable. Base científica separada; respaldos cifrados; registros técnicos sin IP, conservados 30 días.
>
> **Riesgos.** Una persona que conozca la situación de quien responde podría reconocerla al combinar datos, y eso podría causar temor a represalias. La hoja lo advierte y no garantiza el anonimato. No se publica ningún resultado individual ni con grupos pequeños.

### 3.3 Solicitud de determinación ética (definitiva)

**Destinatario:** ‹un comité de ética de investigación en seres humanos que acepte protocolos de investigadores externos›.
- No se presupone que haga falta pertenecer a una institución: se pregunta en el punto 2.
- La normativa de los CEISH y su alcance para estudios sociales no clínicos están **pendientes de verificación**.

**Adjuntos:** `E0`, `A1`, `A2`, `A3`, `A4`, `A5`, `A7` y `A8` (§3.1).

> **Asunto:** Solicitud de determinación ética (exención o revisión expedita) de un estudio social por cuestionario web
>
> Estimados miembros del Comité:
>
> Soy el Ing. Jorge Andrés Urgilés, investigador independiente. Les presento un estudio descriptivo sobre condiciones de trabajo en Ecuador, mediante un cuestionario web voluntario para personas adultas. Es una iniciativa personal, sin financiación ni afiliación institucional, y no es un sistema oficial del Gobierno, del IESS ni de ninguna universidad.
>
> Adjunto:
> - A1, el resumen del estudio;
> - A2, el cuestionario completo, con el texto exacto que ve la persona;
> - A3, la hoja de información propuesta, con los textos pendientes de su revisión y de la revisión jurídica resaltados;
> - A4, la protección de datos y los riesgos de reidentificación;
> - A5, la política de publicación agregada;
> - A7, el protocolo metodológico;
> - A8, la guía de la prueba previa de comprensión.
>
> El estudio no es clínico, no tiene intervención y no recoge datos de salud ni identificadores directos. Trata sobre la relación laboral de quienes participan, que podrían temer represalias. Por eso:
> - no se recoge ningún identificador directo, aunque no se garantiza el anonimato;
> - la organización empleadora es opcional;
> - se puede pedir el retiro con un código;
> - no se publica ningún resultado individual ni con grupos pequeños.
>
> Les solicito que determinen:
> 1. si el estudio está exento de revisión o puede tramitarse por revisión expedita, y en ese caso que emitan la constancia;
> 2. si requiere revisión completa: si su Comité puede hacerla para un investigador sin afiliación institucional, con qué documentos, plazos y costos;
> 3. si la prueba previa de comprensión del cuestionario (de 8 a 12 personas adultas, con casos ficticios y sin guardar experiencias reales) requiere una aprobación propia;
> 4. qué cambios piden, si alguno, en la hoja de información (A3) o en el cuestionario (A2).
>
> No iniciaré la recopilación ni la prueba previa hasta conocer su determinación.
>
> Atentamente,
> Jorge Andrés Urgilés
> ‹correo del estudio›

### 3.4 Consulta jurídica breve (definitiva)

**Destinatario:** ‹profesional o consultorio jurídico con experiencia en protección de datos en Ecuador›.
- Con un presupuesto de USD 0, pueden consultarse servicios jurídicos gratuitos. Su existencia y su alcance están **pendientes de verificación**.
- La consulta no exige ninguna afiliación.

**Adjuntos:** `J0` y `A1` a `A6` (§3.1).

> **Asunto:** Consulta breve sobre protección de datos en un estudio por cuestionario web
>
> Estimado/a ‹nombre›:
>
> Le solicito una respuesta escrita a seis preguntas sobre un estudio independiente de investigación laboral. Es una iniciativa personal, sin financiación ni afiliación institucional, y no es un sistema oficial del Gobierno, del IESS ni de ninguna universidad. Le agradeceré que me indique antes sus honorarios, si los hay.
>
> Adjunto:
> - A1, el resumen del estudio;
> - A2, el cuestionario completo;
> - A3, la hoja de información propuesta, con los textos que dependen de su respuesta resaltados;
> - A4, el flujo y la protección de los datos;
> - A5, los criterios de publicación agregada;
> - A6, el origen, la licencia y los cambios del catálogo de organizaciones.
>
> 1. **Respuestas sin identificadores directos.** Las respuestas en categorías, sin nombre, contacto ni IP, ¿son datos personales según la Ley Orgánica de Protección de Datos Personales? ¿Basta el consentimiento informado de la hoja como base de licitud? ¿Debe constar algo más en la hoja, o hay que hacer algún registro o notificación?
> 2. **Identificación indirecta por la organización.** Se guarda un código seudónimo de la organización (HMAC del RUC con una clave secreta), separado de las respuestas. ¿Qué obligaciones añade? ¿Cómo debe custodiarse la clave ante una eventual solicitud de terceros?
> 3. **Alojamiento en Azure, en Estados Unidos.** ¿Qué exige esa transferencia internacional? ¿Es suficiente el contrato estándar de Microsoft como encargado? ¿Qué debe informarse?
> 4. **Catálogo de organizaciones.** ¿Es lícito entregar a cada navegador el catálogo de sociedades del SRI publicado como datos abiertos (CC BY 4.0), con la atribución y los cambios descritos en A6, aunque alguna razón social contenga el nombre de una persona?
> 5. **Conservación y retiro.** Propuesta provisional:
>    - retiro hasta 30 días después del cierre de la recopilación;
>    - respuestas conservadas hasta 5 años después de la primera publicación de resultados, para su verificación científica, y después eliminadas;
>    - respaldos cifrados, hasta 30 días después de borrar los datos;
>    - registros técnicos sin IP, 30 días.
>
>    ¿Son adecuados? ¿Qué debe decir la hoja sobre los respaldos posteriores a un retiro? (El sistema vuelve a borrar la respuesta si se restaura una copia anterior.)
> 6. **Publicación agregada.** ¿Qué límites jurídicos tiene publicar indicadores agregados por organización (empresas o entidades públicas) a partir de declaraciones voluntarias, presentados como declaraciones y no como infracciones comprobadas, con los criterios de A5?
>
> El responsable del tratamiento sería yo, a título personal, con un correo exclusivo del estudio como canal de derechos. No abriré la recopilación hasta tener su respuesta a las preguntas 1, 2, 3 y 5. La 4 condiciona la publicación del catálogo con datos reales, y la 6, solo la publicación futura.
>
> Atentamente,
> Jorge Andrés Urgilés
> ‹correo del estudio›

### 3.5 Generación de los adjuntos

**Dónde están.** Los generó el agente el 28-12-2026 en `C:\Users\Jorge\AppData\Local\Temp\opencode\themis-048-adjuntos\`, fuera del repositorio, sin texto redactado aparte:
- **`E0`, `J0`, `A1`, `A4` y `A5`:** apartados de este expediente.
- **`A6`, `A7` y `A8`:** los documentos citados en §3.1, sin cambios.
- **`A2` y `A3`:** leídos de `instrument.ts` y `employer.ts`. El generador se detiene si la huella del texto visible no es la registrada para P-v0.8 (`e04c9577…a406`). En `A3`, el generador falla si queda algún marcador sin propuesta.

**Si el expediente cambia,** hay que regenerar los adjuntos antes de enviarlos. Las huellas de los PDF cambian en cada generación, porque llevan la fecha de creación. Las de la tabla identifican lo que se envíe.

| Archivo | SHA-256 |
|---|---|
| `E0-solicitud-etica.pdf` | `93ba9db9e9ac0a600f348e84c4f67c3605011a467bb985c7b3ce3137c88a8aef` |
| `J0-consulta-juridica.pdf` | `d3d844f1e541427a7bcc7fce0eb586c78dff71b453ececc040983422c67d57c6` |
| `A1-resumen-del-estudio.pdf` | `5e473b49e89d76e330ca5151b3c685c0da4924f5966bb9318e38402aa62898b8` |
| `A2-cuestionario-S1-v0.4.pdf` | `02d3aa35d9ef67bcdd177d0fafc820603daf535c9baa7fffaecdef46bde2428d` |
| `A3-hoja-de-informacion-propuesta-v1.0.pdf` | `0144427ebabe4d42fd0ed40e81355e73260b3c3eb60fa23f1873e64b8d312ffd` |
| `A4-proteccion-de-datos-y-riesgos.pdf` | `eba8e710a12469c97ab8e3b4345b841a1cae122f3bf28871cd66094b44c13640` |
| `A5-politica-de-publicacion.pdf` | `0e8fda3d90fd982cc1d5d1b60257e61b7edb98a8d2187f94cb4153a568999ae1` |
| `A6-catalogo-SRI-acta-de-publicacion.pdf` | `f6dbdb7ec5be0c8fb162bbd24e4059117f137940d757b0ff1fc35fc89e1d93b2` |
| `A7-protocolo-metodologico.pdf` | `47c2ecd43df1b45488e26ecc91ce465aca084c9aa2706b2ae725b37a516da0c8` |
| `A8-guia-prueba-de-comprension.pdf` | `e9f766618327e4a2af38923fa63df4cad572b00fa6c34a7ba88c7346300db9e4` |

## 4. Consentimiento: propuesta v1.0 para revisión

**Base:** la hoja P-v0.8 de `apps/web/app/research-prototype/instrument.ts` (`CONSENT_SUMMARY`, `CONSENT_SECTIONS` y `MESSAGES`). Ya cumple casi todo lo que pide 048:
- responsable;
- finalidad científica;
- carácter voluntario;
- uso futuro en indicadores por organización (P-v0.6);
- qué se envía y qué no;
- riesgos;
- límites del retiro;
- sin promesa de anonimato.

**No se modifica en esta entrega:** cambiarla altera la huella P-v0.8 y debe hacerse en el incremento de congelamiento (B-4), como `THM-CONSENT-S1-v1.0`, una vez revisada.

### 4.1 Marcadores y texto propuesto

Son propuestas del agente. Las decide el responsable, y las de las filas 3 a 6 las confirma la consulta jurídica (§3.4).

| # | Marcador actual | Texto propuesto |
|---|---|---|
| 1 | `[tiempo medido en CP-10; objetivo provisional: de 5 a 7]` | La mediana medida en CP-10, redondeada |
| 2 | `[persona o función autorizada, D-26]` | «el investigador responsable (Ing. Jorge Andrés Urgilés)» |
| 3 | `[responsable del tratamiento, medio de contacto y canal de ejercicio de derechos — D-26]` | «El Ing. Jorge Andrés Urgilés, investigador independiente, a título personal. Contacto y ejercicio de derechos: ‹correo del estudio›.» |
| 4 | `[base de licitud, lugar y modalidad de almacenamiento, destinatarios o encargados, transferencias si aplican y derechos — revisión jurídica]` | «Con su consentimiento. Los datos viajan cifrados y se guardan en un servidor de Microsoft Azure en Estados Unidos que administra solo el responsable; Microsoft solo presta la infraestructura. Las copias de seguridad se guardan cifradas. No se ceden a terceros. Puede ejercer sus derechos en ‹correo del estudio›; como las respuestas no llevan su nombre, para borrarlas se usa el código de retiro.» |
| 5 | `[plazo o criterio para respuestas y respaldos, eliminación, y plazo de registros técnicos si corresponden — D-24/CP-08/CP-17]` | «Las respuestas, hasta 5 años después de la primera publicación de resultados, y después se eliminan. Las copias de seguridad cifradas, hasta 30 días más. Los registros técnicos del servidor no contienen su dirección IP ni sus respuestas y se borran a los 30 días.» |
| 6 | `[fecha o criterio de congelamiento]`, `[fecha o criterio preciso de congelamiento del conjunto y forma de consultarlo]` y `[límite anunciado]` | «hasta 30 días después del cierre de la recopilación, el ‹fecha›, que se indica en la página de retiro» |
| 7 | `[canal aprobado]` | Para el retiro: «la página https://themis.jorgeandres.dev/research/retiro». En «Si tiene preguntas sobre sus derechos, consulte [canal aprobado]»: «escriba a ‹correo del estudio›» |
| 8 | `[tratamiento aprobado para respaldos]` | «si alguna vez hubiera que restaurar una copia de seguridad anterior, su respuesta se vuelve a borrar antes de reabrir el servicio» (ya implementado y probado: C-08) |
| 9 | `se aplica [límite y vía de atención aprobados]` | «ya no es posible retirarla del conjunto congelado (puede escribir a ‹correo del estudio›)» |
| 10 | `[contacto aprobado]` | «‹correo del estudio›» |
| 11 | `[Motivo general aprobado, sin copiar respuestas ni datos técnicos]` | «Puede deberse a un problema temporal o a que el estudio ya no recibe respuestas. Puede intentarlo más tarde.» |
| 12 | `[fuente del listado aprobada]` | Ya se sustituye automáticamente con H11, pero hoy produce «Son datos de el Catastro RUC…». Corrección propuesta: «Son datos del Catastro RUC del Servicio de Rentas Internas (SRI), publicado como datos abiertos» |
| 13 | `[advertencia aprobada sobre dispositivos compartidos]` | «cierre esta pestaña al terminar: mientras siga abierta, otra persona que use el dispositivo podría comprobar si su envío quedó guardado» |

Los plazos de las filas 5 y 6 son los que el responsable mantiene provisionalmente, sujetos a la revisión jurídica (D-4).

### 4.2 Una precisión que falta

**Carácter no oficial**, en «Qué es.»: «No es un sistema oficial del Gobierno, del IESS ni de ninguna universidad.» Hoy solo lo dicen la portada y el pie.

**Corrección de la propuesta inicial de 048.** Se retira la sustitución de «indicadores y clasificaciones de organizaciones» por «indicadores agregados por organización»:
- informar a las personas de ese uso futuro es una decisión del responsable (033, texto P-v0.6), y AGENTS.md §4.8 la recoge;
- quitarlo ocultaría a quien participa una finalidad prevista;
- lo que no está autorizado es implementar o publicar una clasificación, no anunciarla en la hoja.

El texto vigente se conserva.

**Redundancias:** se repiten tres veces la explicación de la organización (resumen, detalle y «Más ayuda») y dos veces el riesgo de reconocimiento. Es el diseño por capas aprobado (026): cada capa se lee sola. **No se recomienda quitar nada.** Esas repeticiones son las que protegen la comprensión.

### 4.3 Criterios de inclusión

Son los vigentes:
- **F1:** 18 años o más;
- **F2:** en los últimos 12 meses trabajó en Ecuador para otra persona, empresa, institución u organización a cambio de un pago acordado.

Incluyen el sector público, el trabajo en hogares, las pasantías pagadas y el trabajo por cuenta propia con una parte principal. «Personas que trabajen o hayan trabajado en Ecuador», sin límite temporal, **cambiaría el instrumento** y la comparabilidad del período de referencia. **El responsable acepta conservar F1 y F2 (D-8, 28-12-2026).**

## 5. Criterios de publicación del observatorio (propuesta; solo bloquea la publicación)

Separación vigente:
- la base científica es privada;
- el observatorio público solo recibe salidas aprobadas, nunca microdatos ni referencias `ORG-`.

**Propuesta de reglas, proporcionales al riesgo.** Ninguna se presenta como garantía de anonimato:
1. **Unidad mínima.** Organización (o grupo de organizaciones) × indicador × período completo de una campaña. Nunca por persona, por día ni por semana.
2. **Tamaño.** No se publica un indicador por organización con menos de **10** respuestas válidas. Es el umbral vigente (R-13, `k = 10`), tratado como mínimo y no como garantía.
3. **Homogeneidad.** Si el 100 % o el 0 % de las respuestas coincide en un indicador sensible (afiliación, pagos), se publica solo un intervalo («80 % o más») y se revisa caso a caso. Un resultado unánime revela la respuesta de cada participante a quien sabe que participó.
4. **Sin cruces finos.** Por organización solo se publican indicadores marginales: nunca cruzados con el cantón, la ocupación ni otra variable.
5. **Incertidumbre y sesgo.** Cada indicador se publica con su tamaño de muestra, el período, un intervalo de confianza y el aviso de muestra voluntaria y autoseleccionada. Nunca se presenta como una tasa de la organización ni como una infracción comprobada: son **declaraciones de personas participantes**.
6. **Publicaciones sucesivas.** Se audita la diferencia entre publicaciones (motor de MNE-10, dos publicaciones como máximo por campaña). Una organización que pasa de 9 a 10 respuestas no se publica si la diferencia revela una respuesta.
7. **Microdatos.** No se publican. Cualquier exportación interna se hace con las filas desordenadas y sin `ORG-`, salvo para el análisis por organización autorizado.
8. **Cobertura de fuentes.** El observatorio indica qué fuente oficial describe cada organización (hoy, solo sociedades del SRI) y su fecha, y que las entidades públicas u otras formas pueden faltar.
9. **Validación previa.** La primera publicación por organización exige una validación metodológica y de privacidad (PIL-13) y la respuesta a la pregunta 6 de la consulta jurídica.

Las clasificaciones (ranking), los modelos neutrosóficos y el diseño del observatorio **no bloquean la recopilación**, porque la hoja informa del uso futuro y no se publica nada.

## 6. Pendientes clasificados

### 6.1 Bloquean la recopilación

| # | Pendiente | Naturaleza | Acción mínima | Quién |
|---|---|---|---|---|
| R-1 | Firmar el acta H11-PUB-042, abrir el 80 y el 443 y comprobar RC1 en público | Control interno y técnico | Firma más dos reglas del NSG; el agente despliega y comprueba | Responsable y agente |
| R-2 | Correo exclusivo del estudio | Jurídica (canal de derechos) | Crear un buzón gratuito con verificación en dos pasos | Responsable |
| R-3 | Determinación ética (V-01) | Ética | Enviar §3.3 | Responsable |
| R-4 | Consulta jurídica (V-02), preguntas 1, 2, 3 y 5 | Jurídica | Enviar §3.4 | Responsable |
| R-5 | Fase cognitiva CP-10, con la revisión metodológica unida (V-04 en V-05) | Metodológica | 8 a 12 personas con escenarios ficticios ([guía](CP-10-GUIDE-042.md)), después de R-3 si el comité lo exige | Responsable; el agente prepara el entorno |
| R-6 | Congelar las versiones reales y la hoja v1.0 (B-4) | Metodológica y técnica | Un incremento: C-01, C-02, C-05 y C-06, más CP-17 y PA-24 en `real_check` | Agente, con autorización |
| R-7 | Segunda persona aprobadora y cuentas nominales (D-2, C-07) | Control interno (ADR-0033 D33-07, impuesto por la base) | Designarla. El agente crea las cuentas y la regla de `sudo` | Responsable y agente |
| R-8 | Prerregistro depositado (D-6) | Metodológica | Depositar el complemento con la huella congelada, en un registro gratuito | Responsable |
| R-9 | Custodia sin conexión de `RESEARCH_FORM_ORG_KEY`, `RESEARCH_FORM_CODE_SECRET` y `backup.pass` del perfil real | Control interno (protección) | Copiarlos sin conexión tras el `up` real | Responsable |
| R-10 | Acta R1 única | Autorización del responsable | Un documento con versión, prerregistro, región, plazos, aprobador, canal y custodia | Responsable |

### 6.2 Bloquean solo la publicación de resultados

- criterios por organización (§5; PIL-13, PA-23);
- independencia del verificador (LIM-M10-5);
- licencias del INEC (V-03);
- pregunta 6 de la consulta jurídica;
- clasificaciones, modelos neutrosóficos y diseño del observatorio (grupo F);
- incorporación de otras fuentes oficiales (entidades públicas, SEPS y otras). Por eso el SUIOS no se publica.

### 6.3 No bloquean ninguna de las dos

- V-10 a V-14: almacén UED del dominio A, que no usa el canal de R1;
- R-E2-3: documentarlo en B-4;
- F29-M01, M04 y M05; PIL-01 a PIL-06, PIL-10 y PIL-15;
- registro de UFW de paquetes bloqueados: no recoge el tráfico de participantes, que pasa por Docker;
- copia sintética anterior en `/var/log/syslog` y en el journal (§1.2);
- cabecera de ADR-0029.

**Cerrados en 048:**
- R-E2-5 (barrido del volcado);
- B-8 / C-09 en lo técnico: un solo almacén de registros, a 30 días, sin copia en syslog. Su purga efectiva se comprueba al cumplirse 30 días de servicio.

## 7. Decisiones del responsable

| # | Decisión | Cuándo |
|---|---|---|
| D-1 | Firmar el acta H11-PUB-042 (escriba: «Firmo el acta H11-PUB-042», con la fecha) y abrir el 80 y el 443 en el NSG. **Pendiente**: no hay firma expresa | Ya |
| D-2 | Crear el correo del estudio y comunicar la dirección | Ya |
| D-3 | Elegir el comité de ética y el profesional o servicio jurídico, y enviar §3.3 y §3.4 con sus adjuntos (§3.1). **Preparación autorizada el 28-12-2026; el envío lo hace el responsable** | Ya |
| D-4 | Plazos de la hoja: retiro hasta 30 días tras el cierre; conservación hasta 5 años tras la primera publicación; la precisión de §4.2. **Mantenidos provisionalmente el 28-12-2026, sujetos a la revisión jurídica** | Los confirma V-02 |
| D-5 | Designar a la segunda persona aprobadora, o decidir expresamente sustituir esa protección con un ADR nuevo (no recomendado) | Antes de R-7 |
| D-6 | Autorizar CP-10 en cuanto lo permita la determinación ética | Tras V-01 |
| D-7 | Autorizar el incremento de congelamiento (R-6) | Tras CP-10 y V-02 |
| D-8 | Criterios de inclusión F1 y F2 vigentes (§4.3). **Aceptada el 28-12-2026** | — |
| D-9 | Firmar el acta R1 única y ordenar la apertura. **Pendiente** | Al final |

## 8. Procedimiento para abrir la campaña real

Es el de [R1-PUERTA-B-041 §4](R1-PUERTA-B-041.md), sin cambios. Resumen:
1. **Congelar** (agente, D-7): versiones `THM-*-S1-v1.0`, anclajes reales y `check_real_profile.ps1` con la regresión y las pruebas. Llevar el código al servidor por *bundle*, sin push.
2. **Acta R1** (responsable, D-9), con su código.
3. **Servidor:**
   - `up.sh down` del piloto sintético;
   - `THEMIS_PILOT_PROFILE=real_r1`, `THEMIS_R1_ACT=<código>`, `THEMIS_R1_INSTRUMENT=THM-INSTR-S1-v1.0`;
   - `up.sh up`, que crea el perfil real sin abrir ninguna campaña;
   - guardar los tres secretos sin conexión.
4. **Apertura por dos personas:**
   - el operador: `configure` (con `--selector H11-UED-SEL-1.0.0`) y `request-opening`;
   - el aprobador, con su cuenta y su contraseña: `authorize --act <código>` y `approve-opening`;
   - el operador: `apply-opening`.
5. **Comprobar sin responder:**
   - `up.sh check` y `status`;
   - la hoja final en `/research`;
   - programar el respaldo diario y la copia del `.gpg` fuera del servidor;
   - **no se envían respuestas de prueba al clúster real.**
6. **Seguimiento semanal:**
   - `up.sh status` (recuentos agregados);
   - `up.sh withdraw` y copia del diario fuera del servidor;
   - saldo de Azure;
   - criterio de parada ante abuso (CP-06, CP-17).
7. **Cierre:** al cumplir la meta o el plazo de 56 días, cerrar con `research-operate`, aplicar los retiros pendientes hasta el límite anunciado, congelar la instantánea y analizar con `themis.research.analysis` (MNE-09/10). La publicación se rige por §5.

## 9. Cronograma mínimo

Las duraciones externas no dependen del proyecto y son **estimaciones**.

| Semana | Tarea | Depende de |
|---|---|---|
| 0 (días 1 y 2) | D-1: firma, puertos y despliegue público de RC1 sintético; comprobación desde la computadora y el teléfono. D-2 y D-3: correo y envío de las dos solicitudes | Responsable |
| 0 a 3 | Esperar V-01 y V-02. En paralelo: preparar CP-10, reclutar de 8 a 12 personas, ejecutar `ciiu_check.py` (D-4 de 042), designar al aprobador (D-5) y el agente prepara C-07 | Comité y profesional |
| 2 a 4 | CP-10, con la revisión metodológica unida | Determinación ética |
| 4 a 5 | Incremento de congelamiento (R-6, de 2 a 3 días de trabajo), depósito del prerregistro (R-8), acta R1 (R-10) y apertura por dos personas | CP-10 y V-02 |
| 5 a 13 | Recopilación (hasta 56 días), con seguimiento semanal | — |

**Crédito de Azure:** el coste de la máquina encendida está **por verificar** (orientativamente, de 35 a 45 USD al mes). Conviene desasignarla mientras se esperan las respuestas externas y mantenerla encendida durante la recopilación.

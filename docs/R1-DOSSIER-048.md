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
- actividad (V03), tipo de acuerdo (V04), rango de pago (V07), horas (V08) y tipo de lugar (V17).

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

## 3. Expediente para la evaluación ética y la consulta jurídica

### 3.1 Contenido (todo existe; se adjunta en PDF o como texto)

| # | Documento | Fuente |
|---|---|---|
| 1 | Resumen de la investigación | §3.2 de este expediente |
| 2 | Protocolo metodológico | [MNEMOSYNE-RESEARCH-PROTOCOL-v0.1](MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md) y [complemento del prerregistro S1-R1](MNEMOSYNE-PREREGISTRATION-S1-R1-ADDENDUM-DRAFT.md) |
| 3 | Cuestionario | S1 v0.4 en `https://themis.jorgeandres.dev/research` (después de la firma), o capturas del ensayo, y el [diccionario de datos](MNEMOSYNE-DATA-DICTIONARY-v0.1.md) |
| 4 | Consentimiento informado | Hoja P-v0.8 con la propuesta v1.0 de §4 |
| 5 | Arquitectura de protección de datos | §1 de este expediente |
| 6 | Riesgos y mitigación | §1.4 y [guía CP-10](CP-10-GUIDE-042.md) |
| 7 | Política de publicación agregada | §5 de este expediente |

### 3.2 Resumen de la investigación (para adjuntar)

> **THEMIS: estudio sobre condiciones de trabajo en Ecuador.** Iniciativa independiente de investigación del Ing. Jorge Andrés Urgilés, sin financiación ni afiliación institucional. No es un sistema oficial del Gobierno, del IESS ni de ninguna universidad.
>
> **Objetivos.**
> 1. Describir lo que declaran las personas que trabajaron en Ecuador para otra parte en los últimos 12 meses sobre un solo trabajo: forma de contratación, horario, tiempo, afiliación al IESS, pagos, vacaciones, décimos y utilidades. Es un estudio descriptivo y exploratorio con muestra voluntaria (meta de 400 respuestas válidas, máximo 500); no estima prevalencias de la población.
> 2. A futuro, y solo con una validación metodológica, ética, jurídica y de privacidad, publicar indicadores agregados por organización en un observatorio público, junto con información oficial de las organizaciones. Ninguno se publica en esta fase.
>
> **Participación.** Cuestionario web sin identificadores directos, de unos ‹5 a 7› minutos, para personas de 18 años o más:
> - sin nombre, cédula, correo, teléfono ni cuenta;
> - respuestas en categorías, sin montos exactos y sin texto libre;
> - sin cookies ni rastreadores;
> - cualquier pregunta se puede saltar.
>
> **Organización empleadora (opcional).** La persona puede buscarla en una lista pública de sociedades del SRI que se descarga en su dispositivo. Si confirma una, se envía su RUC, y el servidor lo transforma de inmediato en un código seudónimo de la organización con una clave secreta, sin guardar el RUC. Puede responder sin identificar a su empleador.
>
> **Retiro.** Al enviar recibe un código aleatorio para pedir el borrado hasta ‹plazo›, sin dar su identidad.
>
> **Alojamiento.** Servidor de Microsoft Azure en Estados Unidos (región North Central US), administrado solo por el responsable. Base científica separada; respaldos cifrados; registros técnicos sin IP, conservados 30 días.
>
> **Riesgos.** Una persona que conozca la situación de quien responde podría reconocerla al combinar datos, y eso podría causar temor a represalias. La hoja lo advierte y no garantiza el anonimato. No se publica ningún resultado individual ni con grupos pequeños.

### 3.3 Solicitud de determinación ética (lista para enviar)

**Destinatario:** ‹un comité de ética de investigación en seres humanos que acepte protocolos de investigadores externos›. La pertenencia a una institución no es un requisito que se presuponga: se pregunta. La normativa de los CEISH y su alcance para estudios sociales no clínicos están **pendientes de verificación**.

> **Asunto:** Solicitud de determinación ética (exención o revisión expedita) de un estudio social por cuestionario web
>
> Estimados miembros del Comité:
>
> Soy el Ing. Jorge Andrés Urgilés, investigador independiente. Les presento un estudio descriptivo sobre condiciones de trabajo en Ecuador, mediante un cuestionario web voluntario para personas adultas. Adjunto el resumen, el protocolo, el cuestionario, la hoja de información, la descripción de la protección de datos y la política de publicación.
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
> 3. si la prueba previa de comprensión del cuestionario (de 8 a 12 personas adultas, con casos ficticios y sin guardar experiencias reales) requiere una aprobación propia.
>
> No iniciaré la recopilación hasta conocer su determinación.
>
> Atentamente,
> Jorge Andrés Urgilés
> ‹correo del estudio›

### 3.4 Consulta jurídica breve (lista para enviar)

**Destinatario:** ‹profesional o consultorio jurídico con experiencia en protección de datos en Ecuador›. Si el presupuesto es USD 0, pueden consultarse servicios jurídicos gratuitos. Su existencia y su alcance están **pendientes de verificación**, y la consulta no exige ninguna afiliación.

> **Asunto:** Consulta breve sobre protección de datos en un estudio por cuestionario web
>
> Estimado/a ‹nombre›:
>
> Le solicito una respuesta escrita a seis preguntas sobre un estudio independiente de investigación laboral. Adjunto el resumen, el flujo de datos y la hoja de información, con los apartados pendientes marcados. Le agradeceré que me indique antes sus honorarios, si los hay.
>
> 1. **Respuestas sin identificadores directos.** Las respuestas en categorías, sin nombre, contacto ni IP, ¿son datos personales según la Ley Orgánica de Protección de Datos Personales? ¿Basta el consentimiento informado de la hoja como base de licitud? ¿Debe constar algo más en la hoja, o hay que hacer algún registro o notificación?
> 2. **Identificación indirecta por la organización.** Se guarda un código seudónimo de la organización (HMAC del RUC con una clave secreta), separado de las respuestas. ¿Qué obligaciones añade? ¿Cómo debe custodiarse la clave ante una eventual solicitud de terceros?
> 3. **Alojamiento en Azure, en Estados Unidos.** ¿Qué exige esa transferencia internacional? ¿Es suficiente el contrato estándar de Microsoft como encargado? ¿Qué debe informarse?
> 4. **Catálogo H11.** ¿Es lícito entregar a cada navegador el catálogo de sociedades del SRI publicado como datos abiertos (CC BY 4.0), con la atribución y los cambios descritos, aunque alguna razón social contenga el nombre de una persona?
> 5. **Conservación y retiro.** Propuesta:
>    - retiro hasta ‹30› días después del cierre de la recopilación;
>    - respuestas conservadas hasta ‹5› años después de la primera publicación, para su verificación científica;
>    - respaldos cifrados, hasta 30 días después de borrar los datos;
>    - registros técnicos sin IP, 30 días.
>
>    ¿Son adecuados? ¿Qué debe decir la hoja sobre los respaldos posteriores a un retiro? (El sistema vuelve a borrar la respuesta si se restaura una copia anterior.)
> 6. **Publicación agregada.** ¿Qué límites jurídicos tiene publicar indicadores agregados por organización (empresas o entidades públicas) a partir de declaraciones voluntarias, presentados como declaraciones y no como infracciones comprobadas, con los criterios adjuntos?
>
> El responsable del tratamiento sería yo, a título personal, con un correo exclusivo del estudio como canal de derechos. No abriré la recopilación hasta tener su respuesta a las preguntas 1, 2, 3 y 5. La 4 condiciona la publicación del catálogo con datos reales, y la 6, solo la publicación futura.
>
> Atentamente,
> Jorge Andrés Urgilés
> ‹correo del estudio›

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
| 2 | `[persona o función autorizada, D-26]` | «el investigador responsable, Ing. Jorge Andrés Urgilés» |
| 3 | `[responsable del tratamiento, medio de contacto y canal de ejercicio de derechos — D-26]` | «El Ing. Jorge Andrés Urgilés, investigador independiente, a título personal. Contacto y ejercicio de derechos: ‹correo del estudio›.» |
| 4 | `[base de licitud, lugar y modalidad de almacenamiento, destinatarios o encargados, transferencias si aplican y derechos — revisión jurídica]` | «Con su consentimiento. Los datos se guardan cifrados en tránsito, en un servidor de Microsoft Azure en Estados Unidos que administra solo el responsable; Microsoft presta la infraestructura y no accede a las respuestas. No se ceden a terceros. Puede ejercer sus derechos en ‹correo del estudio›; como las respuestas no llevan su nombre, para borrarlas se usa el código de retiro.» |
| 5 | `[plazo o criterio para respuestas y respaldos, eliminación, y plazo de registros técnicos si corresponden — D-24/CP-08/CP-17]` | «Las respuestas, hasta ‹5› años después de la primera publicación de resultados, y después se eliminan. Las copias de seguridad cifradas, hasta 30 días más. Los registros técnicos del servidor no contienen su dirección IP ni sus respuestas y se borran a los 30 días.» |
| 6 | `[fecha o criterio de congelamiento]`, `[fecha o criterio preciso de congelamiento del conjunto y forma de consultarlo]` y `[límite anunciado]` | «hasta ‹30› días después del cierre de la recopilación, el ‹fecha›, que se indica en la página de retiro» |
| 7 | `[canal aprobado]` | «la página https://themis.jorgeandres.dev/research/retiro» (y, para dudas, ‹correo del estudio›) |
| 8 | `[tratamiento aprobado para respaldos]` | «si alguna vez hubiera que restaurar una copia de seguridad anterior, su respuesta se vuelve a borrar antes de reabrir el servicio» (ya implementado y probado: C-08) |
| 9 | `[límite y vía de atención aprobados]` | «ya no se puede retirar del conjunto congelado; puede escribir a ‹correo del estudio›» |
| 10 | `[contacto aprobado]` | «‹correo del estudio›» |
| 11 | `[Motivo general aprobado, sin copiar respuestas ni datos técnicos]` | «Puede deberse a un problema temporal o a que el estudio ya no recibe respuestas. Puede intentarlo más tarde.» |
| 12 | `[fuente del listado aprobada]` | Ya se sustituye automáticamente con H11 («el Catastro RUC del Servicio de Rentas Internas (SRI), publicado como datos abiertos») |

### 4.2 Dos precisiones que faltan

Sin redundancias nuevas:
1. **Carácter no oficial**, en «Qué es.»: «No es un sistema oficial del Gobierno, del IESS ni de ninguna universidad.» Hoy solo lo dicen la portada y el pie.
2. **Publicación agregada**, en «Uso futuro.» (ya existe): «indicadores agregados por organización», en lugar de «indicadores y clasificaciones de organizaciones». Las clasificaciones (ranking) no están autorizadas (AGENTS.md §4.8). La finalidad anunciada se mantiene sin anticipar una clasificación.

**Redundancias:** se repiten tres veces la explicación de la organización (resumen, detalle y «Más ayuda») y dos veces el riesgo de reconocimiento. Es el diseño por capas aprobado (026): cada capa se lee sola. **No se recomienda quitar nada.** Esas repeticiones son las que protegen la comprensión.

### 4.3 Criterios de inclusión

Son los vigentes:
- **F1:** 18 años o más;
- **F2:** en los últimos 12 meses trabajó en Ecuador para otra persona, empresa, institución u organización a cambio de un pago acordado.

Incluyen el sector público, el trabajo en hogares, las pasantías pagadas y el trabajo por cuenta propia con una parte principal. «Personas que trabajen o hayan trabajado en Ecuador», sin límite temporal, **cambiaría el instrumento** y la comparabilidad del período de referencia. Se propone conservar F1 y F2 (decisión D-8).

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
| D-1 | Firmar el acta H11-PUB-042 (escriba: «Firmo el acta H11-PUB-042», con la fecha) y abrir el 80 y el 443 en el NSG | Ya |
| D-2 | Crear el correo del estudio y comunicar la dirección | Ya |
| D-3 | Elegir el comité de ética y el profesional o servicio jurídico, y enviar §3.3 y §3.4 | Ya |
| D-4 | Fijar las propuestas de la hoja: retiro ‹30› días tras el cierre; conservación ‹5› años tras la primera publicación; las dos precisiones de §4.2 | Ya (las confirma V-02) |
| D-5 | Designar a la segunda persona aprobadora, o decidir expresamente sustituir esa protección con un ADR nuevo (no recomendado) | Antes de R-7 |
| D-6 | Autorizar CP-10 en cuanto lo permita la determinación ética | Tras V-01 |
| D-7 | Autorizar el incremento de congelamiento (R-6) | Tras CP-10 y V-02 |
| D-8 | Confirmar los criterios de inclusión F1 y F2 vigentes (§4.3) | Antes de R-6 |
| D-9 | Firmar el acta R1 única y ordenar la apertura | Al final |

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

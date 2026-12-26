# ADR-0032: Instrumento S1 v0.3 de THEMIS RC1: ocupación CIUO 08, afiliación derivada, beneficios laborales y mapa de píxeles

- **Estado:** Propuesto. El responsable autorizó su implementación en la solicitud 030 (THEMIS RC1). Su aceptación formal queda pendiente.
- **Fecha:** 2026-12-25.
- **Sustituye:** nada. S1 v0.1 y S1 v0.2 siguen vigentes sin cambios en sus ítems, códigos ni huellas.
- **Se mantienen:** ADR-0021, ADR-0027, ADR-0029, ADR-0030 y ADR-0031 (la referencia empresarial de S1 v0.2 se conserva igual en S1 v0.3).

## Contexto

RC1 pide un piloto sintético desplegable con cinco mejoras metodológicas y de experiencia de uso:
- separar la ocupación de la actividad del lugar de trabajo;
- simplificar las preguntas del IESS sin perder trazabilidad;
- preguntar por los décimos y las utilidades además de las vacaciones;
- reunir los beneficios en una sola pantalla;
- ofrecer un mapa para elegir provincia y cantón.

Un cambio metodológico exige una versión nueva, nunca un cambio silencioso.

## Decisión

| Id | Decisión |
|---|---|
| D32-01 | **Versión nueva `SYN-INSTR-S1-v0.3`**: los ítems de S1 v0.2 sin cambios, más cinco ítems nuevos. Usa el catálogo `SYN-CAT-DPA2026` y el diccionario `SYN-DICT-S1-v0.3`, y conserva el consentimiento `SYN-CONSENT-S0-v0.1`. Huella del instrumento `1e9f0c8c…3c29` y del diccionario `009233dc…061c`, ancladas en el inventario (PA-16). S1 sigue siendo solo de admisión: `require_derivable` la rechaza y no se analiza ni se publica |
| D32-02 | **Ocupación principal, Q4b (V21), opcional.** «¿Qué trabajo realizaba principalmente?», con la CIUO 08 del INEC. Solo se guarda el **subgrupo principal** (dos dígitos, 43 códigos `ciuo_XX`) del título oficial que elige la persona. El título y la búsqueda nunca se envían. Estados: NS, PNR, OM y AB. Es una variable distinta de la actividad del lugar (V03) |
| D32-03 | **Granularidad proporcionada.** Los dos dígitos permiten distinguir, por ejemplo, profesionales de la salud de técnicos de nivel medio de la salud, que es lo que el estudio necesita. Los cuatro dígitos (unos 430 grupos), sumados a la referencia de la organización, el cantón y la actividad, harían reconocibles a muchas personas. Más detalle exigirá los criterios de divulgación por organización (PIL-13) |
| D32-04 | **Catálogo CIUO externo.** `SYN-CAT-CIUO08` (formato `THEMIS-CIUO v1`, SHA-256 `240b3709…eb1`): 43 subgrupos y 9 521 títulos de los niveles 2 a 8. Se genera con la biblioteca estándar mediante `scripts/research/build_ciuo_catalog.py` a partir del `ciuo.xlsx` del INEC (`fbfa1deb…b00`). Por la misma razón que la DPA (ADR-0031 D31-02), queda en la carpeta de custodia y no en el repositorio. La búsqueda local ignora tildes, género y número. Cuatro sinónimos breves (docente, obrero, chofer, doctor) **solo amplían** los resultados; están pendientes de revisión metodológica. No se muestran códigos a la persona |
| D32-05 | **IESS simplificado (texto P-v0.4).** El código y el período de cada ítem no cambian:<br>- Q10 (V05): «¿Está afiliado al IESS por ese trabajo?», con la ayuda visible «Si ya no trabaja allí, responda según su situación al terminar.»;<br>- Q11a (V06a): «¿Estuvo afiliado al IESS alguna vez durante ese trabajo?».<br>Se retiran los encabezados de período que confundían: Q10 no pregunta «desde que empezó». Una afiliación por otro trabajo sigue sin contar |
| D32-06 | **V06a derivada de V05 = Sí.** Estar afiliado ahora (o al terminar) por ese trabajo implica haberlo estado alguna vez durante él. Con V05 = `yes`, Q11a no se presenta, V06a se guarda como `yes` y su procedencia **V06a_P** vale `derived`. En cualquier otro caso (`no`, un estado, en blanco o sin alcanzar), Q11a se pregunta y V06a_P vale `declared`. La regla **RL-04 (j)** rechaza cualquier combinación incoherente. V06a_P lleva prefijo V porque la base científica solo admite variables con ese prefijo (r0006); así no hace falta otra migración |
| D32-07 | **Beneficios laborales.** Se añaden Q15.02 (décimo tercer sueldo, V14_02), Q15.03 (décimo cuarto, V14_03) y Q15.04 (utilidades, V14_04), en los últimos 12 meses, con los códigos `received`, `not_received` y `not_due_yet` y los estados NA, NS, PNR, OM y AB:<br>- se preguntan a todas las personas: ningún salto por la afiliación (las reglas rechazan SE);<br>- ninguna respuesta se deduce de otra;<br>- «No recibí utilidades» no indica una irregularidad, porque no todas las organizaciones las reparten, y la ayuda lo dice.<br>V14_01 (vacaciones) conserva el significado aceptado en HARM-02. Los cuatro ítems comparten la pantalla «Beneficios laborales». Es solo presentación: cada uno conserva su variable, sus códigos y su período, y cuenta como una única pregunta en la barra de progreso |
| D32-08 | **Mapa de píxeles.** `SYN-MAP-DPA2026` (formato `THEMIS-PIXMAP v1`, SHA-256 `c8aa50b6…53c0`, 43 KB) es una rejilla nacional de 71 × 80 celdas, con Galápagos en un recuadro aparte y 23 mapas cantonales. Se generó con `scripts/research/build_pixel_map.py` a partir de los polígonos DPA 2020 del INEC, descargados una sola vez con autorización (procedencia en la custodia), y solo usa códigos DPA 2026 oficiales:<br>- la provincia 14 no tiene mapa cantonal porque la geometría de 2020 no trae el cantón 1413, así que sus cantones se eligen solo en la lista;<br>- el mapa es una ayuda para el puntero, oculta a los lectores de pantalla; la búsqueda por nombre sigue siendo la vía accesible y la que siempre funciona;<br>- no usa la ubicación ni servicios de mapas externos;<br>- sin el archivo, el formulario funciona igual |
| D32-09 | **Entrega de los archivos de custodia.** La ruta `/research-catalog/<archivo>` de la web solo entrega `SYN-CAT-CIUO08.json` y `SYN-MAP-DPA2026.json`, desde la misma carpeta y con la misma condición que el catálogo DPA (`THEMIS_H11_ACT`), y solo si la huella coincide con la anclada. En cualquier otro caso responde 404. El navegador los descarga en la guía, a todas las personas por igual |
| D32-10 | **Texto visible P-v0.4** (huella `ccb9eace…68ac`). Incluye los textos de RC1 y la hoja de información con la ocupación y los beneficios. El nuevo texto de Q10 y Q11a se aplica también a las versiones anteriores, porque no cambia códigos ni significados; se registra como versión de texto, igual que P-v0.1 a P-v0.3 |
| D32-12 | **031: redacción en presente, pasado o neutral (texto P-v0.5).** Ninguna variable dice si la persona sigue en ese trabajo. Por decisión del responsable en 031, la guía pregunta «¿Sigue en ese trabajo?» con tres opciones: «Sí», «No, ya terminó» y «Prefiero no decirlo». Esa respuesta **no se envía ni se guarda**: solo elige el tiempo verbal. Sin respuesta, o con «Prefiero no decirlo», se usa la redacción neutral. No cambian los ítems, los códigos, los estados, los períodos ni la huella del instrumento. Las preguntas sobre hechos de un período (Q11b, Q13 y los décimos de los últimos 12 meses) conservan su forma. Queda pendiente de ratificación en CP-10 |
| D32-13 | **031: beneficios de uno en uno.** Los cuatro beneficios dejan de compartir pantalla: cada uno es una pregunta, con el indicador «Beneficio n de 4», y cuenta como una pregunta en la barra general. Un beneficio no presentado queda como AB, igual que cualquier ítem no presentado. Siguen sin saltos y sin deducciones. D32-07 se mantiene salvo en la presentación |
| D32-11 | **Caducidad.** Vale para el piloto sintético R0/S0. Con participantes reales se exigen las condiciones de `docs/PILOT-030-RC1.md` §6 |

## Consecuencias

- Se añaden cinco variables al corpus del piloto, sin migración: r0009 ya admite V21, V06a_P y V14_02 a V14_04. El contrato OpenAPI no cambia.
- La web descarga unos 450 KB más (CIUO y mapa), una vez por página.
- La búsqueda CIUO puede devolver títulos de profesiones homónimas, como «doctor» en el sentido de abogado; la persona elige siempre el título.
- La geometría de 2020 no coincide en todo con la DPA 2026. Por eso el mapa no determina jurisdicciones y lo indica.
- **Alternativas descartadas:**
  - guardar la ocupación en texto libre o con cuatro dígitos (reidentificación);
  - preguntar siempre Q11a (pregunta redundante que confundía);
  - deducir un beneficio de otro o de la afiliación;
  - un mapa de teselas o un servicio externo (red, rastreo y licencias).

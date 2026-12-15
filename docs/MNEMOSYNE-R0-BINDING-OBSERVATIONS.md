# THEMIS — Registro de observaciones vinculantes para MNEMOSYNE R0 (MNE-05 a MNE-07)

**Estado: CANDIDATO, PENDIENTE DE APROBACIÓN.** Preparado en PROMPT 024-A.4 a partir de la revisión independiente HEPHAESTUS de PROMPT 024-A.3 (hallazgos IR-*). Acompaña al [acta preparada de la ERS v0.8](ATHENA-ERS-v0.8-APPROVAL.md). **No autoriza** MNE-05, MNE-06 ni MNE-07: cada uno requiere autorización expresa del responsable. Tampoco autoriza recopilación real, formularios publicados ni contacto con participantes.

**Carácter vinculante.** Si se aprueba con el acta, cada observación es condición de cierre del incremento indicado: el incremento no se da por terminado sin atenderla o sin registrar una decisión expresa del responsable que la sustituya. Donde este registro contradiga la [propuesta MNEMOSYNE](MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md) o el [borrador del cuestionario](MNEMOSYNE-QUESTIONNAIRE-DRAFT-v0.1.md), prevalece este registro. Las referencias normativas e institucionales siguen **pendientes de verificación**; nada aquí es dictamen jurídico ni ético.

**Alcance excluido.** No se añaden direcciones, coordenadas, parroquias, nombres de establecimientos ni identificadores de empleadores, ni como variables ni como metadatos.

## 1. MNE-05 — Protocolo científico y preregistro

| ID | Observación | Origen | Criterio de cierre |
|---|---|---|---|
| OV-05-01 | **Población objetivo.** Definir inclusión y exclusión explícitas: personas mayores de edad que trabajaron en Ecuador en los últimos 12 meses; precisar el tratamiento de sector público, trabajo doméstico, trabajo por cuenta propia sin cliente identificable, pasantías y pluriempleo. | IR-B7 | Definición escrita en el protocolo y coherente con los filtros F1–F2 |
| OV-05-02 | **Período de referencia.** Fijar un único período (por ejemplo, el empleo de referencia durante los últimos 12 meses) y su relación con preguntas sobre la situación «actual». | IR-A1 | Cada variable del diccionario declara su período de referencia |
| OV-05-03 | **Muestreo.** Conveniencia con canales declarados y fechados; tamaño objetivo, duración y criterio de parada del piloto (CP-06); sin ponderación salvo análisis de sensibilidad preregistrado. | Propuesta §3, CP-06 | Plan de muestreo en el protocolo |
| OV-05-04 | **Preregistro.** Preguntas, hipótesis, variables, reglas de limpieza y exclusión, umbral k, tablas publicables y análisis, con huella antes de cualquier dato real (RF-41). Se incluyen las reglas de duplicados (OV-06-07) y de geografías equivalentes (OV-06-05). | RF-41, IR-M2, IR-M8 | Borrador con huella; depósito real solo en R1 (CP-04) |
| OV-05-05 | **Hipótesis descriptivas.** HE-1 a HE-3 se mantienen descriptivas y no confirmatorias. Ningún resultado se formula como infracción ni como prevalencia poblacional. | RB-16, RB-17 | Redacción revisada en el protocolo |
| OV-05-06 | **Análisis e intervalos.** Análisis descriptivo de la muestra con denominador por variable. Sin intervalos de interpretación poblacional; cualquier medida de precisión requiere justificación, método y supuestos preregistrados (RF-37). | IR-M1 | Plan de análisis conforme a RF-37 |
| OV-05-07 | **Sesgos y limitaciones.** Autoselección, cobertura digital, canal, deseabilidad social, confusión de conceptos jurídicos, duplicados no detectables y falta de verificación. | Propuesta §3 | Sección de limitaciones en el protocolo y en toda salida |
| OV-05-08 | **Tasa de participación.** Registrar solo **conteos agregados** de no elegibles y de rechazos del consentimiento, sin respuestas individuales ni marcas de tiempo, para describir la participación. | IR-B6 | Regla en el protocolo y en el diccionario de metadatos |
| OV-05-09 | **Separación de resultados.** Resultados empíricos separados de cualquier experimentación neutrosófica (RB-20); RF-39 queda fuera del protocolo hasta APO-07 y APO-08. | RB-20, D-27 | Declaración en el protocolo |

## 2. MNE-06 — Diccionario de variables

| ID | Observación | Origen | Criterio de cierre |
|---|---|---|---|
| OV-06-01 | **Provincia y cantón opcionales** del **lugar de trabajo**, nunca del domicilio; cantón dependiente de la provincia y preguntado solo con lugar fijo; ambos con NS y PNR. | D-20 | Variables V02 y V16 definidas con reglas de validación |
| OV-06-02 | **Región derivada** de la provincia mediante tabla versionada; nunca preguntada. Definir la derivación para «Varias provincias» (región desconocida o «varias regiones», sin asignación por defecto) y para provincia NS/PNR. | D-20, IR-M8 | Tabla de derivación completa, sin casos indefinidos |
| OV-06-03 | **Trabajo remoto, itinerante y sin lugar fijo.** Sin cantón; para el remoto, documentar que la provincia equivale en la práctica a la provincia del domicilio (riesgo residual a nivel provincial) y valorar en PA-23 si se mantiene. | IR-M9, R-I14 | Riesgo documentado y decisión registrada |
| OV-06-04 | **Catálogo territorial oficial.** Obtenido por el responsable de la fuente oficial (candidato: clasificador geográfico del INEC; denominación, versión, fecha y número de unidades **pendientes de verificación**), sin consultas automatizadas a portales (AGENTS.md §4.6). Versionado, con correspondencias para creaciones y fusiones y regla para unidades especiales (por ejemplo, zonas no delimitadas). | IR-M7, R-I15 | Catálogo con fuente, versión y huella; sin él, MNE-06 no se cierra |
| OV-06-05 | **Geografías equivalentes entre niveles.** Identificar en el catálogo los casos en que una región contiene una sola provincia o una provincia un solo cantón publicable (ejemplo a verificar: región Insular y provincia de Galápagos). En esos casos ambos niveles se tratan como la misma celda a efectos de supresión y reconstrucción por diferencia. | IR-M8 | Lista de equivalencias en el diccionario; casos sintéticos en MNE-08 |
| OV-06-06 | **Ciudad frente a cantón.** La búsqueda por ciudad usa una lista auxiliar de cabeceras o localidades asociadas a su cantón, solo como ayuda de búsqueda: **no se almacena** la localidad elegida ni se incorporan parroquias como variable. | IR-M7 | Especificación de la ayuda en el diccionario |
| OV-06-07 | **Duplicados legítimos frente a técnicos.** Dos respuestas idénticas pueden ser de personas distintas: no se eliminan ni se marcan como duplicadas por coincidencia de contenido. Solo se tratan como duplicados técnicos el mismo envío repetido o la misma fila de un lote importado identificada por huella de lote y posición. | IR-M2 | Regla en el diccionario y en el protocolo de limpieza |
| OV-06-08 | **Estados de desconocimiento y no respuesta.** NS, NA, PNR y omisión codificados distinto de los valores (RB-18). Revisar cada variable: añadir NS donde falte con sentido (por ejemplo, V09 remuneración variable y V12 retrasos) y NA donde el ítem pueda no aplicar (por ejemplo, V05 si el empleo de referencia terminó). | IR-B5 | Matriz variable × estado completa |
| OV-06-09 | **Umbral.** Notación única k = 10 (publicar si n ≥ k, suprimir si n < k), sujeta a D-23; regla de agregación por variable. | IR-B4 | Campo «regla de agregación» en cada variable |
| OV-06-10 | **Variables excluidas.** V15 (tamaño), edad y género fuera, salvo decisión expresa (D-21, D-22). | D-21, D-22 | Diccionario sin esas variables o con la decisión registrada |
| OV-06-11 | **Rangos de remuneración.** Múltiplos del salario básico con valor y año de referencia verificados en fuente oficial (D-28). | D-28 | Valor verificado o marcador explícito «pendiente» |

## 3. MNE-07 — Instrumento y consentimiento

| ID | Observación | Origen | Criterio de cierre |
|---|---|---|---|
| OV-07-01 | **Empleo de referencia.** Definir explícitamente a qué trabajo se refieren las preguntas (por ejemplo, el principal o el más reciente de los últimos 12 meses) y repetir esa referencia en los ítems. | IR-A1 | Texto del instrumento y ayuda |
| OV-07-02 | **Pluriempleo.** Indicar cómo elegir el empleo de referencia cuando hay varios simultáneos; no pedir datos de los demás empleos en la primera versión. | IR-A1, IR-B7 | Regla en el instrumento |
| OV-07-03 | **Personas actualmente desempleadas** con trabajo en los últimos 12 meses: las preguntas sobre la situación «actual» (por ejemplo, Q10) se reformulan en pasado o admiten NA. | IR-A1 | Ninguna pregunta presupone empleo actual |
| OV-07-04 | **Consistencia temporal.** Q8 («lleva o llevó»), Q10 («actualmente») y Q11 («desde cuándo») usan el mismo período y empleo de referencia. | IR-A1 | Revisión cruzada documentada |
| OV-07-05 | **Reglas de salto.** Definir todos los saltos, incluido Q11 cuando Q10 = No, NS o PNR, y los del bloque territorial. | IR-B5 | Tabla de saltos completa y probada con sintéticos |
| OV-07-06 | **Opciones mutuamente excluyentes.** En Q11, «después de empezar» y «con interrupciones» pueden coexistir: separar en dos ítems o convertir en selección múltiple con regla. En Q14, «Ninguno», NS y PNR son excluyentes entre sí y con las demás opciones. | IR-B5 | Cada ítem de respuesta única tiene opciones excluyentes |
| OV-07-07 | **Registro mínimo del consentimiento.** No se guarda un registro individual con marca de tiempo que pueda enlazarse con la respuesta. Se conserva la versión del texto de información y consentimiento en M01 y, si la revisión jurídica lo exige, un conteo agregado. Se armonizan RF-31, la ERS §5 y el cuestionario §3. | IR-M3 | Diseño aprobado por la revisión jurídica |
| OV-07-08 | **Sin promesa de anonimato.** La hoja de información explica la ausencia de identificación directa, el riesgo residual y, si existe código de retiro, que permite reencontrar la respuesta. | IR-A2 | Texto revisado jurídicamente antes de R1 |
| OV-07-09 | **Variantes por decisiones pendientes.** Preparar el cierre y el consentimiento en dos variantes (con y sin código de retiro, D-19) y con marcadores para el responsable del tratamiento (D-26) y la conservación (D-24). | D-19, D-24, D-26 | Variantes documentadas; marcadores sin rellenar hasta la decisión |
| OV-07-10 | **Validación cognitiva.** Diseñar el protocolo de la fase cognitiva (CP-10) sin ejecutarlo: número máximo de personas, guion, consentimiento específico y registro solo de hallazgos de comprensión agregados. | IR-A3, CF-09 | Protocolo listo para revisión; ejecución solo tras CP-10 |
| OV-07-11 | **Categorías de contratación y beneficios.** Revisión experta de V04 (por ejemplo, eventual, por obra o pasantía) y de la lista de V14, con terminología jurídica verificada. | Evaluación científica 024-A.3 | Revisión experta documentada |
| OV-07-12 | **Antiabuso.** Especificar controles sin IP persistente en el corpus, sin CAPTCHA ni servicios de terceros, y la retención de registros técnicos (CP-17). | IR-M4 | Especificación para HER-06 |
| OV-07-13 | **Tabla territorial de una dimensión.** Corregir la redacción del criterio 3 de la propuesta §2.2: «cantón × una sola variable de resultado», nunca cruzado con sector, remuneración ni antigüedad. | IR-B5 | Redacción corregida en la versión aprobada del instrumento |

## 3.1 Organización empleadora **[024-A.5, candidato]**

Aplicables solo si el responsable aprueba D-35 (selector). Especificación en [THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md). La exclusión de identificadores de empleadores de la cabecera de este registro sigue vigente para el corpus: el selector solo deriva categorías.

| ID | Incremento | Observación | Criterio de cierre |
|---|---|---|---|
| OV-05-10 | MNE-05 | Fijar la modalidad (1 o 3; la 2 excluida), la regla de prioridad entre clasificación derivada y declarada, y el análisis de V19 como posible sesgo de cobertura. Ninguna pregunta, tabla ni hipótesis por organización. | Protocolo con modalidad y regla preregistradas |
| OV-06-12 | MNE-06 | Definir V18 (grupos amplios de naturaleza jurídica, con revisión jurídica de las categorías) y V19; tabla de derivación desde el catálogo; la actividad registrada derivada, en grupos amplios, es una variable distinta de V03 declarada (OV-06-14). Hospital, clínica, universidad o institución educativa son actividad o establecimiento, no naturaleza jurídica. | V18 y V19 en el diccionario con regla de agregación |
| OV-06-13 | MNE-06 | Catálogo del selector solo sintético en R0 (`SYN` + 10 dígitos, nombres «SINTÉTICA»); la fuente real requiere D-40 y la verificación de la matriz de fuentes. | Catálogo sintético versionado con huella |
| OV-07-14 | MNE-07 | Ubicar el ítem como opcional y posterior a los bloques centrales, con «prefiero no identificar a mi empleador» visible desde el inicio; sin nombre ni RUC manual en R1 sin autorización específica; nunca nombres de personas. | Redacción y flujo revisados |
| OV-07-15 | MNE-07 | Explicar al participante qué ocurre con la selección (solo se guardan tipo y actividad), la Modalidad 3 y la ausencia de anonimato garantizado; medir en la fase cognitiva el temor a represalias y el abandono. | Texto de información y guion cognitivo |

### 3.2 Condiciones de la ratificación 024-A.6-R **[024-A.7, candidato]**

Hallazgos de 024-A.6 confirmados por la sesión hija de 024-A.6-R (independencia limitada). OV-07-16 se aplica aunque no se apruebe el selector (IR-A1 rige siempre); las demás, solo si se aprueba D-35.

| ID | Incremento | Origen | Observación | Criterio de cierre |
|---|---|---|---|---|
| OV-07-16 | MNE-07 | HR-A2, IR-A1 | Resolver **conjuntamente** el empleo de referencia (IR-A1) y la organización de referencia: distinguir empleador, entidad contratante (incluida la intermediación o tercerización) y lugar efectivo de trabajo, y aplicar la misma referencia a Q4, Q4a y los bloques de afiliación, jornada y pago. | Redacción y ayuda revisadas; validación en la fase cognitiva |
| OV-06-14 | MNE-06 | HR-M1 | Distinguir la actividad económica **declarada** (V03, del lugar donde trabaja) de la actividad **registrada** de la entidad, derivada del catálogo; definir la procedencia **individual** de cada variable derivada (por ejemplo, una para V18 y otra para la actividad registrada) en lugar de una sola V19. | Variables y procedencias definidas en el diccionario |
| OV-05-11 | MNE-05 | HR-M6 | Tratar los valores «derivados» como afirmaciones del cliente, no como hechos verificados por el servidor; el protocolo declara esta limitación y la tiene en cuenta en el análisis de calidad. | Limitación en el protocolo y en las salidas |
| OV-07-17 | MNE-07 | Ratificación 024-A.6-R | Sin afirmaciones absolutas sobre privacidad en el instrumento ni en la información al participante (por ejemplo, «nunca», «no se transmite»): la búsqueda puede revelar información parcial. | Textos revisados |
| OV-07-18 | MNE-07 | 024-A.7 | Q4a se conserva como **borrador pendiente de validación**; el selector sigue siendo opcional y la Modalidad 3 (participar sin identificar al empleador) se mantiene siempre disponible. | Ítem final aprobado solo tras D-35, D-36 y la fase cognitiva |

## 3.3 Preparación de la transición (024-A.9) — contenido mínimo, no desarrollado

Lista de comprobación para cuando el responsable autorice cada incremento. **MNE-05, MNE-06 y MNE-07 no están iniciados.** Las decisiones citadas como autorizadas lo están de forma condicionada a la verificación de 024-A.9 (ver [acta](ATHENA-ERS-v0.8-APPROVAL.md)).

| Incremento | Contenido mínimo | Insumos ya decididos | Pendiente |
|---|---|---|---|
| MNE-05 — Protocolo | Preguntas de investigación y objetivos; hipótesis descriptivas; población objetivo; período de referencia; muestreo voluntario; sesgos y limitaciones; plan de análisis; preregistro; umbral de divulgación | D-16 (R0 documental y sintético); D-23 (k = 10 con supresión complementaria); D-21 y D-22 (exclusiones) | OV-05-01 a OV-05-11 |
| MNE-06 — Diccionario | Variables laborales; naturaleza jurídica (V18); actividad declarada (V03); actividad registrada derivada, condicionada al selector y con identificador a asignar aquí; procedencia individual; provincia, cantón y región derivada; estados NS, NA, PNR y omisión | D-20 (provincia y cantón opcionales del lugar efectivo de trabajo, región derivada); D-35 y D-36 (solo diseño) | Catálogo territorial oficial por verificar; OV-06-01 a OV-06-14 |
| MNE-07 — Instrumento y consentimiento | Empleo de referencia y pluriempleo; empleador, entidad contratante y lugar efectivo de trabajo; afiliación; remuneración; jornada; modalidad contractual; condiciones de subordinación; beneficios declarados; selector opcional solo como diseño; organizaciones no encontradas; consentimiento; reglas de salto; fase cognitiva solo diseñada, pendiente de autorización (CP-10) | D-35 y D-36 (solo diseño); D-21 y D-22 | IR-A1 y HR-A2 (OV-07-16); OV-07-01 a OV-07-18; D-19, D-24, D-26 y D-28 con marcadores |

La cooperación institucional futura (IESS, SRI, Ministerio del Trabajo, INEC, Supercias, universidades) queda **fuera** del alcance de la ERS v0.8: no hay convenios, accesos ni autorizaciones institucionales, y estos incrementos no deben suponerlos.

## 4. Observaciones que no corresponden a MNE-05 a MNE-07

| Hallazgo | Tratamiento |
|---|---|
| IR-A3, IR-M4, IR-M5, IR-M10 | Criterios CP-10 a CP-18 de la [Puerta B-R](MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md#7-criterios-de-aceptación-de-la-recopilación-piloto); bloquean R1, no R0 |
| IR-M11 | Documentación derivada: ver [acta](ATHENA-ERS-v0.8-APPROVAL.md#7-documentación-derivada) |
| Paquete físico del dominio B | ADR HER-04 (D-18); fuera de MNE-05 a MNE-07 |
| HR-A1 (privacidad de la búsqueda) | Vinculante para D-41, su ADR, HER-10 y CP-21: búsqueda directa en el servidor excluida; tamaño mínimo de bloque o descarga local; no correlación entre consultas y respuestas; registros de infraestructura (RNF-24) |
| HR-M2 (persistencia accidental) | Vinculante para HER-10, PA-30 y CP-21: caché HTTP y de *service worker*, autocompletado del navegador, informes de error, telemetría y dispositivos compartidos |
| HR-M4 (estrategia de búsqueda) | Vinculante para el ADR de HER-07 o D-41: diferencias con la subcadena de ADR-0011, construcción y tamaño de los bloques, tamaño del catálogo, actualización y versionado |

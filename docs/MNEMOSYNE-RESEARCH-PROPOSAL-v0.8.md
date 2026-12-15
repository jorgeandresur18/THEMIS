# THEMIS — Propuesta de investigación MNEMOSYNE / HERMES (v0.8 candidata)

**Estado: PENDIENTE DE APROBACIÓN.** Acompaña a la [ERS v0.8 candidata](THEMIS-ERS-v0.8-CANDIDATE.md). Es diseño documental: **no autoriza** formularios publicados, contacto con participantes ni recopilación real. Ninguna afirmación de este documento constituye dictamen jurídico ni ético; las referencias normativas e institucionales están **pendientes de verificación**. **[024-A.4]** Las observaciones de HEPHAESTUS (024-A.3) que deben atender MNE-05, MNE-06 y MNE-07 están en el [registro de observaciones vinculantes](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md); prevalecen sobre este borrador donde lo contradigan.

**Identificabilidad [024-A.4].** El estudio recoge respuestas **sin identificación directa**; no se promete anonimato. Persiste un riesgo residual de reidentificación por combinación de variables, y el código de retiro, si se aprueba (D-19), puede convertir el corpus en un conjunto de datos personales seudonimizados. La calificación jurídica corresponde a la revisión de la Puerta B-R.

## 1. Requisitos de investigación propuestos

Los requisitos formales están en la ERS v0.8 candidata: **RF-29 a RF-46** (§2.2), **RB-16 a RB-23** (§3), **RNF-16 a RNF-25** (§7), **PA-16 a PA-30** (§10) y la **Puerta B-R** (§15). Los relativos a la organización empleadora (RF-43 a RF-46, RNF-24, RNF-25, RB-22, RB-23 y PA-27 a PA-30) están inactivos hasta sus decisiones (ERS §2.2). Resumen por capacidad pedida:

| Capacidad | Requisitos |
|---|---|
| Encuestas voluntarias e instrumentos digitales | RF-29, RF-32, PA-24 |
| Versiones de cuestionarios y diccionario | RF-29, RF-30 |
| Consentimiento informado | RF-31, PA-17 |
| Minimización | RNF-16, RB-19 |
| Importación desde fuentes autorizadas | RF-33 |
| Validación y normalización | RF-34, RB-18 |
| Separación de expedientes | RF-35, RB-16, RNF-18, PA-19 |
| Análisis descriptivo | RF-37, RB-17 |
| Neutrosofía experimental | RF-39, PA-25, ERS §9.2, APO-08 propuesta |
| Resultados agregados | RF-38, RNF-17, PA-20 |
| Indicadores de observatorio | RF-40, PA-26 (publicación: RF-20/21, línea OBS) |
| Reproducibilidad | RF-41, RNF-20, PA-21 |
| Retiro de participantes | RF-36, RB-21, PA-22 |
| Validación sintética | RF-42, PA-16 |

## 2. Matriz preliminar de variables

Todas las variables son **categóricas y cerradas**, con opciones codificadas **NS** (no sé), **NA** (no aplica) y **PNR** (prefiero no responder), distintas de los valores (RB-18). Riesgo de reidentificación (RR): **A** alto, **M** medio, **B** bajo, evaluado por combinación con las demás.

| ID | Variable | Categorías propuestas | Justificación de necesidad | RR | Tratamiento |
|---|---|---|---|---|---|
| V17 | Tipo de lugar de trabajo | Lugar fijo, remoto o teletrabajo, itinerante o varios lugares, sin lugar fijo + PNR | Define a qué se refiere la ubicación y evita registrar domicilios | B | Determina si se preguntan V02 y V16 (ver §2.1) |
| V02 | Provincia del lugar de trabajo | Provincias del catálogo territorial oficial vigente + «Varias provincias», NS, PNR | Distribución territorial de afiliación, modalidad y condiciones (PI-5) | M | **Opcional (D-20).** Publicación según §2.2 |
| V16 | Cantón del lugar de trabajo | Cantones de la provincia elegida (selección dependiente del catálogo) + NS, PNR | Comparaciones cantonales cuando la muestra lo permita (PI-5) | **A** | **Opcional (D-20)**, solo con lugar fijo. Se recopila; se publica únicamente si cumple §2.2; se reduce antes del piloto si PA-23 lo exige |
| V01 | Región | Costa, Sierra, Amazonía, Insular | Nivel de publicación por defecto | B | **Derivada** de V02 mediante el catálogo; no se pregunta. Sin provincia, región desconocida |
| V03 | Sector económico | 8–10 grupos amplios derivados de una clasificación oficial de actividades (codificación pendiente de verificación) + NS | Las condiciones de afiliación varían por actividad | M | Grupos amplios; nunca actividad detallada |
| V04 | Modalidad contractual declarada | Contrato con relación de dependencia, servicios con factura, acuerdo verbal, otra + NS/PNR | Núcleo de THM-R06; coincide con la modalidad de RF-05 | B | — |
| V05 | Afiliación declarada actual | Sí, No + NS/PNR | Variable principal del estudio | B | Declaración, nunca verificación (RB-16) |
| V06 | Continuidad de afiliación | Desde el inicio, después del inicio, con interrupciones, nunca + NS/NA/PNR | Distingue ausencia, inicio posterior y discontinuidad (mismas categorías conceptuales que D2) | B | — |
| V07 | Antigüedad en el trabajo | <6 meses, 6–12 meses, 1–3 años, 3–5 años, >5 años + PNR | Contextualiza continuidad e inicio posterior | M | Rangos amplios |
| V08 | Jornada semanal habitual | <20 h, 20–39 h, 40 h, 41–48 h, >48 h, variable + NS/PNR | Condición laboral central; contexto de dependencia | B | — |
| V09 | Remuneración mensual | Rangos expresados en múltiplos del salario básico (valor y año de referencia pendientes de verificación) + PNR | Relación entre nivel de ingreso y afiliación declarada | M | Rangos, nunca importes |
| V10 | Emisión de facturas por servicios | Sí, No + NS/PNR | Indicio contractual relevante (no concluye dependencia, PA-05) | B | — |
| V11 | Horario establecido por quien contrata | Sí, Parcial, No + NS/PNR | Indicio de dependencia complementario a V10 | B | — |
| V12 | Frecuencia de retrasos en pagos | Nunca, Ocasional, Frecuente, Siempre + NA/PNR | Contexto D1 agregado, sin conciliación individual | B | — |
| V13 | Descuentos declarados | Selección múltiple cerrada: aporte a seguridad social, otros explicados, otros no explicados, ninguno + NS/PNR | Detectar descuentos de aporte sin afiliación declarada (consistencia V05) | B | Sin importes |
| V14 | Vacaciones y beneficios declarados | Por ítem: recibe, no recibe, NS/NA/PNR; ítems y denominaciones pendientes de revisión jurídica | Condiciones laborales declaradas del objetivo | B | Lista cerrada aprobada |
| V15 | Tamaño aproximado del lugar de trabajo | 1–9, 10–49, 50–199, 200+ + NS | Foco en microempresas y pymes (ERS §1) | M | **Opcional (D-21)** |
| V18 **[024-A.5]** | Naturaleza jurídica de la organización empleadora | Compañía mercantil; entidad pública o empresa pública; gobierno autónomo descentralizado; economía popular y solidaria; sin fines de lucro; organismo internacional; persona particular; otra + NS/PNR (categorías pendientes de revisión jurídica) | Las condiciones de afiliación y los regímenes difieren entre sector público y privado (sin inferir el régimen, RB-23) | M (A en territorios pequeños) | **Opcional (D-35, D-38).** Derivada del selector en el dispositivo (Modalidad 1) o declarada; publicación por defecto a nivel región o nacional |
| V19 **[024-A.5; precisada en 024-A.7]** | Procedencia de **cada** variable derivada de la organización (una por V18 y otra por la actividad registrada, que es distinta de la actividad declarada V03; definición en MNE-06). Es una afirmación del cliente, no una verificación del servidor | Derivada del catálogo, declarada, desconocida | Calidad distinta de la clasificación derivada y la declarada; sesgo de cobertura del directorio | B | Metadato analítico; sin identidad ni estado de coincidencia |
| M01 | Versión de instrumento y consentimiento | Códigos internos | Reproducibilidad (RF-41) | B | Metadato |
| M02 | Semana de respuesta | Año y semana ISO | Detectar cambios del instrumento y campañas | M | Nunca fecha y hora exactas |

**Excluidas en la fase inicial:** nombres, cédulas, empleadores, establecimientos, RUC, domicilio, parroquia, direcciones, coordenadas GPS, correos, teléfonos, ubicaciones precisas, documentos, IP o datos del dispositivo, texto libre, origen étnico, religión, salud, discapacidad, afiliación sindical, situación migratoria. **Edad y género** quedan excluidos salvo decisión expresa (D-22): son analíticamente útiles, pero elevan el riesgo combinado; si se aprueban, solo en rangos amplios y con mayoría de edad declarada.

**Riesgo de reidentificación.** Combinaciones de mayor riesgo: cantón (o provincia) × sector × remuneración × antigüedad, especialmente en cantones o sectores pequeños. Mitigaciones: granularidad de publicación separada de la de recopilación (§2.2), categorías amplias, sin marcas temporales exactas, sin microdatos exportables, umbral de celda (RNF-17) con supresión complementaria y verificación de que cada combinación de cuasi-identificadores publicada alcanza el umbral (PA-23). Notación única: umbral **k = 10**; se publica si n ≥ k y se suprime si n < k. El umbral no garantiza el anonimato.

### 2.1 Diccionario geográfico (D-20, revisado en PROMPT 024-A.2)

- **País:** Ecuador, implícito por el filtro de elegibilidad; no se pregunta.
- **Lugar de referencia:** donde la persona **desempeña su actividad laboral**, no su domicilio. Para trabajo remoto el lugar de trabajo suele coincidir con el domicilio; por eso no se pregunta el cantón en ese caso.
- **Catálogo:** clasificador territorial oficial y completo de provincias y cantones (el clasificador geográfico del INEC es el candidato; denominación, versión y número de unidades pendientes de verificación). Se guarda con fuente, versión y fecha. Las respuestas conservan la versión usada; un cambio del catálogo (creación o fusión de cantones) produce una versión nueva y una tabla de correspondencia, sin reescribir respuestas. Las unidades especiales del catálogo, como zonas no delimitadas, se tratan según la regla que se apruebe, nunca asignándolas por defecto.
- **Códigos:** provincia y cantón con los códigos del catálogo; el cantón solo es válido si pertenece a la provincia declarada en esa versión.
- **Ciudad frente a cantón:** se pregunta por el **cantón**, la unidad oficial que contiene la ciudad. La ayuda del formulario aclara que una ciudad corresponde al cantón que la contiene y ofrece búsqueda por nombre dentro de la provincia; no se pide la ciudad como texto.
- **Región:** se deriva de la provincia mediante una tabla versionada del catálogo; nunca se pregunta.

| V17 (tipo de lugar) | Provincia (V02) | Cantón (V16) |
|---|---|---|
| Lugar fijo | Se pregunta (opcional) | Se pregunta (opcional, dependiente) |
| Remoto o teletrabajo | Se pregunta, referida a donde trabaja físicamente la mayor parte del tiempo (opcional) | **No se pregunta** (evita registrar domicilios) |
| Itinerante o varios lugares | Provincia principal o «Varias provincias» (opcional) | No se pregunta |
| Sin lugar fijo | Provincia principal o «Varias provincias» (opcional) | No se pregunta |
| PNR | No se pregunta | No se pregunta |

### 2.2 Privacidad geográfica y criterios de publicación territorial

**Recopilación frente a publicación.** Que una variable se recopile no implica que se publique en esa granularidad. El nivel por defecto es **región**; **provincia** si cada celda publicada supera el umbral; **cantón** solo excepcionalmente.

Criterios para publicar un dato territorial (todos deben cumplirse):

1. La tabla está preregistrada; no hay consultas libres sobre microdatos.
2. Cada celda alcanza el umbral aprobado (k = 10 inicial, D-23: se publica si n ≥ k y se suprime si n < k), con supresión primaria y complementaria; el umbral no es por sí solo garantía de anonimato.
3. Un cantón solo se publica en tablas de una dimensión (por ejemplo, afiliación declarada por cantón), nunca cruzado con sector, remuneración o antigüedad.
4. Ningún valor suprimido puede reconstruirse por diferencia entre cantón, provincia, región y total, ni entre publicaciones sucesivas o actualizaciones de la misma tabla; si no puede garantizarse, se publica en el nivel superior.
5. Las provincias o cantones que no alcanzan el umbral se agregan en «otras provincias» o «resto de la provincia», sin que la agregación permita aislarlos.
6. Los mapas solo sombrean unidades publicables; las demás aparecen como «sin datos suficientes».
7. Toda salida declara que describe una muestra voluntaria y que las diferencias territoriales no son diferencias poblacionales demostradas (RB-17); no hay rankings ni perfiles (RB-19).
8. Las respuestas individuales solo las consulta el investigador designado, en el almacenamiento separado, sin exportación (RNF-17, RNF-18).

### 2.3 Organización empleadora **[024-A.5, candidato]**

Selector opcional (RF-43) sobre el directorio unificado de HERMES (RF-44), con tres modalidades (RB-22): **1**, clasificación derivada en el dispositivo sin conservar la identidad (propuesta inicial para R1); **3**, sin identificar al empleador (alternativa permanente); **2**, vínculo conservado, no habilitada. El corpus solo recibe V18, la actividad registrada derivada y la procedencia de cada una; el identificador y el nombre no se envían con la respuesta, pero la búsqueda puede revelar información parcial y se rige por RNF-24, que excluye la búsqueda directa en el servidor. **Propuesta condicionada, sin privacidad demostrada; requisitos inactivos hasta sus decisiones (ERS §2.2).** No se recogen nombres ni identificadores de empleadores personas naturales, superiores, compañeros ni representantes. Diseño completo, impacto científico, privacidad y casos sintéticos en la [especificación del UED](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md).

**Reducción antes del piloto.** Si la evaluación PA-23 muestra que el cantón es innecesario para las preguntas preregistradas o excesivamente identificativo (por ejemplo, demasiados cantones con pocas respuestas esperadas), se sustituye por provincia o se elimina antes de R1, mediante una versión nueva del instrumento.

## 3. Plan metodológico

**Diseño.** Estudio exploratorio, transversal, descriptivo, con muestra voluntaria no probabilística.

**Preguntas de investigación.**
- PI-1: ¿Qué proporción de los participantes declara no estar afiliado, afiliado con inicio posterior o con interrupciones?
- PI-2: ¿Cómo se distribuye la afiliación declarada según modalidad contractual, región, sector, jornada y rango de remuneración, dentro de la muestra?
- PI-3: ¿Con qué frecuencia coexisten declaraciones que sugieren relación de dependencia (horario, jornada) con facturación por servicios?
- PI-4: ¿Qué proporción de respuestas contiene NS/PNR por variable, y cómo condiciona las conclusiones?
- PI-5 **[024-A.2]**: ¿Cómo se distribuyen territorialmente, dentro de la muestra, la afiliación declarada, las modalidades contractuales y las condiciones laborales, por región, provincia y, cuando la muestra lo permita, cantón, y por sector económico? Solo descripción y visualización agregada; las diferencias entre territorios no se interpretan como poblacionales.

**Hipótesis exploratorias** (preregistradas como descriptivas, no confirmatorias): HE-1, la no afiliación declarada es más frecuente entre quienes declaran facturar que entre quienes declaran contrato de dependencia; HE-2, las interrupciones de afiliación declaradas se concentran en antigüedades bajas; HE-3, los retrasos de pago declarados coexisten con mayor no afiliación declarada. Las hipótesis experimentales sobre neutrosofía se formulan aparte (RB-20).

**Población objetivo.** Personas mayores de edad que trabajaron en Ecuador en los últimos 12 meses mediante relación laboral o prestación de servicios. **Población alcanzada** = quienes reciben la invitación por los canales usados y deciden responder; no es la población objetivo. **Elegibilidad:** dos preguntas de filtro (mayoría de edad; trabajo en Ecuador en los últimos 12 meses). Quien no las cumple termina sin que se guarde ninguna respuesta; las respuestas de filtro no se almacenan como variables.

**Muestreo y sesgos.** Muestreo por conveniencia con canales declarados y fechados. Sesgos esperados: autoselección (más participación de quienes perciben problemas), cobertura digital, sesgo de canal y de deseabilidad social. Mitigaciones: registrar el canal agregado, comparar marginales con estadísticas oficiales de empleo solo como diagnóstico de diferencias (fuente pendiente de verificación) y **no** extrapolar. Cualquier ponderación sería un análisis de sensibilidad, no una estimación poblacional (RB-17).

**Validez del instrumento.** Revisión por especialistas laborales; pruebas de comprensión con respuestas sintéticas en R0; prueba cognitiva con personas solo como parte de R1 y bajo sus condiciones; registro de cambios de versión. Como la ambigüedad real solo se detecta con personas, R1 empieza con una **fase cognitiva acotada** (pocas personas, sin almacenar respuestas sustantivas, solo hallazgos de comprensión agregados); sus cambios generan una versión nueva del instrumento antes de abrir la recopilación del piloto. La fase cognitiva requiere su propia autorización previa (CP-10).

**Preregistro.** Antes de recibir datos reales: preguntas, hipótesis, variables, reglas de limpieza, tamaño mínimo para reportar, análisis y salidas, con huella (RF-41).

**Protocolo de exclusión y limpieza.** Reglas versionadas: sin consentimiento → no se guarda; versión de instrumento desconocida → rechazo; respuestas totalmente NS/PNR → se conservan y se cuentan, excluidas de cruces; incoherencias lógicas definidas (por ejemplo, «nunca afiliado» con descuento de aporte) → se marcan, no se corrigen. Los duplicados no pueden detectarse con certeza sin identificadores; se documenta esta limitación.

**Respuestas incompletas.** Se conservan; cada análisis declara su denominador por variable; sin imputación salvo regla preregistrada y análisis de sensibilidad.

**Análisis descriptivo [024-A.4].** Frecuencias y proporciones de la muestra alcanzada, con denominador por variable; tablas cruzadas preregistradas; supresión por umbral aplicada antes de exportar. En una muestra voluntaria no probabilística **no se calculan intervalos de confianza con interpretación poblacional**. Cualquier intervalo o medida de precisión requiere que el preregistro fije su justificación, método y supuestos (por ejemplo, un modelo de muestreo hipotético declarado) y se rotula como condicionado a esos supuestos (RF-37).

**Experimentación neutrosófica posterior.** Proposiciones sobre consistencia de respuestas (RF-39), con rúbrica y líneas base propias, tras APO-07 y APO-08. No sustituye el análisis descriptivo.

**Limitaciones.** No representatividad; declaraciones sin verificación; sesgo de autoselección y deseabilidad; imposibilidad de seguimiento; categorías amplias que pierden detalle; posible confusión de conceptos jurídicos por los participantes.

## 4. Alternativas de recopilación (HERMES)

| Criterio | A. Formulario propio de THEMIS | B. Google Forms + importación CSV | C. Archivo estructurado conforme al diccionario |
|---|---|---|---|
| Privacidad | Máximo control; sin rastreadores (RNF-22) | Tercero encargado; posible registro de datos de acceso y transferencia internacional; requiere evaluación jurídica | Depende de quién produce el archivo; THEMIS solo recibe lo validado |
| Seguridad | Exige servicio expuesto a internet con HTTPS y endurecimiento | Seguridad del proveedor; riesgo de configuración (recoger correos, edición compartida) | Superficie mínima en THEMIS |
| Costos | Infraestructura contratada y operación (hoy fuera de RNF-12) | Bajo costo directo | Ninguno adicional |
| Facilidad de uso | Alta tras construirlo; desarrollo propio | Alta e inmediata | No apta para participantes; es un canal de intercambio |
| Control de datos | Total | Parcial; datos residen en el proveedor | Total desde la recepción |
| Reproducibilidad | Versión de instrumento en código | Versiones manuales; riesgo de deriva entre formulario y diccionario | Alta si el diccionario es la referencia |
| Trazabilidad | Completa | Desde la exportación (huella del CSV) | Desde la recepción |
| Gestión de versiones | Nativa (RF-29) | Externa, manual | Por diccionario |
| Portabilidad | Alta | Dependencia del proveedor; CSV portable | Alta |

**Recomendación propuesta (D-17), revisada en PROMPT 024-A.1 con la preferencia del autor:** **A como canal principal**: prototipo local y sintético en R0; en R1, condicionado a la decisión de infraestructura expuesta (D-29) y a la Puerta B-R. **B y C se mantienen como importación autorizada** mediante RF-33: C desde R0 para validación sintética; B solo como alternativa o respaldo en R1, condicionada a evaluación jurídica de encargado y transferencia, cuenta propia del responsable y configuración sin correos ni datos de acceso. Si D-29 no se aprueba, el piloto con A no puede empezar y B pasa a ser la única vía de R1, sujeta a la misma evaluación.

## 5. Privacidad y criterios de la Puerta B-R

Criterios necesarios antes de autorizar un piloto real (ninguno se declara cumplido):

1. Revisión jurídica documentada de LOPDP aplicada: responsable del tratamiento, base de licitud, encargados, transferencias y atención de derechos.
2. Revisión ética por la vía aplicable (comité o mecanismo pendiente de verificación).
3. Hoja de información al participante y consentimiento aprobados y versionados.
4. Mecanismo de retiro y sus límites comunicados (RF-36, D-19). El código de retiro permite reencontrar una respuesta; aunque no se vincule con identidades, la revisión jurídica debe valorar si convierte el corpus en seudonimizado y sus efectos.
5. Política de conservación con plazos y purga verificable (RNF-19).
6. Control de acceso y separación de identidades operativas (B-07): quien aprueba no ejecuta; accesos nominales y auditados.
7. Seguridad del almacenamiento y aislamiento del corpus (RNF-18).
8. Protocolo de incidentes y brechas (RNF-23).
9. Minimización (RNF-16) y diccionario aprobado.
10. Evaluación de reidentificación y umbrales (RNF-17, PA-23).
11. Supresión de información identificativa en importaciones (RF-33).
12. Validación completa con respuestas sintéticas (PA-16 a PA-22 y PA-24).

## 6. Matriz de riesgos de investigación (propuesta)

| ID | Riesgo | Prob. | Impacto | Mitigación |
|---|---|---|---|---|
| R-I1 | Reidentificación por combinación de variables, en particular cantón × sector × remuneración × antigüedad | M | A | Publicación separada de recopilación, cantón sin cruces, umbrales, sin microdatos (RNF-16/17, §2.2) |
| R-I13 | Reconstrucción de valores suprimidos por diferencia entre geografías anidadas o publicaciones sucesivas | M | A | Criterio 4 de §2.2; tablas preregistradas; PA-20 |
| R-I14 | Registrar indirectamente el domicilio de trabajadores remotos | M | A | Sin cantón para remotos e itinerantes (§2.1) |
| R-I15 | Catálogo territorial desactualizado o mal versionado | M | M | Catálogo oficial versionado, correspondencias, respuestas con su versión |
| R-I2 | Presentar la muestra voluntaria como representativa | A | A | RB-17, plantillas de salida con limitaciones obligatorias |
| R-I3 | Uso de respuestas como acusación contra empleadores | M | A | Sin empleadores en el corpus (RB-19), sin salidas por empresa |
| R-I4 | Contaminación entre dominios A y B | B | A | RF-35, RNF-18, PA-19 |
| R-I5 | Tratamiento sin base jurídica o consentimiento inválido | M | A | Puerta B-R, revisión jurídica, PA-17 |
| R-I6 | Transferencia a terceros no evaluada (formulario externo) | M | A | D-17; evaluación previa; importación sin columnas identificativas |
| R-I7 | Respuestas fraudulentas o automatizadas | M | M | Controles antiabuso no identificativos; marcado en limpieza; limitación documentada |
| R-I8 | Instrumento ambiguo (conceptos jurídicos) | A | M | Revisión experta, pruebas de comprensión, NS explícito |
| R-I9 | Deriva entre formulario y diccionario | M | M | Diccionario como referencia; rechazo en importación |
| R-I10 | Interpretar salidas neutrosóficas como veracidad o probabilidad | M | M | RB-20, APO-08, rótulos experimentales |
| R-I11 | Conflicto de interés del responsable | M | M | Separación de reclamos propios (ERS §15), revisión independiente |
| R-I12 | Imposibilidad de retiro tras agregación | A | B | Congelamiento declarado y comunicado (RB-21) |
| R-I16 **[024-A.5]** | Revelación del empleador por el texto de búsqueda del selector | M | A | RNF-24; búsqueda por bloques o local (D-41); registros sin consultas |
| R-I17 **[024-A.5]** | Reidentificación y represalias por naturaleza jurídica × actividad × territorio en organizaciones pequeñas o únicas | M | A | Modalidad 1 sin identidad; V18 amplia; PA-23 ampliada; publicación a nivel superior |
| R-I18 **[024-A.5]** | Sesgo de cobertura del directorio (informalidad, personas naturales) y calidad heterogénea de la clasificación | A | M | V19; análisis separado o regla preregistrada; limitación declarada |
| R-I19 **[024-A.5]** | Abandono o menor participación por temor al ítem de organización | M | M | Ítem opcional y tardío, Modalidad 3 visible; medición en la fase cognitiva |
| R-I20 **[024-A.5]** | Habilitación silenciosa de la Modalidad 2 o uso de fuentes no autorizadas | B | A | RB-22, RNF-25, PA-30, CP-19, CP-20 |

## 7. Criterios de aceptación de la recopilación piloto

El piloto R1 solo puede autorizarse si se cumplen todos. Ninguno se declara cumplido. CP-10 rige además **antes** de la fase cognitiva, que es la primera actividad de R1 con personas. **[024-A.4]** CP-01, CP-02 y CP-08 se precisaron y CP-10 a CP-18 se añadieron a partir de la revisión HEPHAESTUS 024-A.3.

| ID | Criterio |
|---|---|
| CP-01 | ERS v0.8 aprobada y decisiones D-14 a D-31 resueltas. Solo pueden diferirse expresamente las que no afectan al piloto (D-27 y D-30, y D-21/D-22 si se mantiene su exclusión); las de CP-11 **no pueden diferirse**. **[024-A.5]** Si R1 incluye el selector, también D-32 a D-41, de las que solo D-39 puede diferirse (con la Modalidad 2 deshabilitada). |
| CP-02 | PA-16 a PA-22 y PA-24 aprobadas con respuestas sintéticas en un entorno desechable; PA-23 documentada. PA-25 solo si RF-39 se habilita tras APO-07 y APO-08. |
| CP-03 | Criterios 1 a 12 de §5 documentados y revisados por el responsable. |
| CP-04 | Preregistro publicado o depositado con huella antes de recibir la primera respuesta real. |
| CP-05 | Canal de recopilación aprobado (D-17), con configuración verificada y sin datos identificativos. |
| CP-06 | Tamaño objetivo y duración acotados del piloto, y criterio de parada (incidente, tasa de respuestas anómalas). |
| CP-07 | B-07 resuelto: identidades operativas separadas y auditadas. |
| CP-08 | Política de conservación y eliminación aprobada (D-24, RNF-19); restauración y purga del corpus probadas, incluida la relación con respaldos; protocolo de incidentes y brechas aprobado (RNF-23), con responsable, plazos y un ensayo documentado. |
| CP-09 | Autorización expresa y separada del responsable para iniciar R1. |
| CP-10 | **Fase cognitiva:** protocolo propio (número máximo de personas, guion, consentimiento específico, ninguna respuesta sustantiva almacenada, solo hallazgos de comprensión agregados y sin identificación directa), revisado jurídica y éticamente **antes** de involucrar a cualquier persona, y autorizado expresamente por el responsable por separado de CP-09. |
| CP-11 | **Decisiones que no pueden diferirse:** D-17 (canal de R1), D-19 (retiro), D-20 y D-23 (territorio y umbral), D-24 (conservación), D-25 (vía ética), D-26 (responsable del tratamiento y revisor jurídico), D-28 (rangos de remuneración) y D-29 si el canal es el formulario propio, o un canal alternativo autorizado. **[024-A.5]** Con selector, además D-35, D-38, D-40 y D-41. |
| CP-12 | **Separación entre operador y aprobador:** quien opera la recopilación, el corpus o el análisis no aprueba sus propias configuraciones, exclusiones ni publicaciones. Con un único investigador, el aprobador independiente se designa por escrito (en relación con D-26 y B-07). Los accesos son nominales y auditados. |
| CP-13 | **Conflictos de interés:** declaración del responsable; ningún reclamo laboral propio ni caso del dominio A interviene en el estudio (RB-12, ERS §15); revisión independiente de los análisis preregistrados antes de difundirlos. |
| CP-14 | **Invitaciones neutrales y voluntarias:** texto y canales aprobados y fechados; sin dirigirse a personas o empleadores concretos; sin captación en procesos de selección ni mediante relaciones de subordinación; sin incentivos que comprometan la voluntariedad; la invitación no afirma anonimato. |
| CP-15 | **Accesibilidad:** RNF-21 verificada (objetivo WCAG 2.2 AA, uso en móvil, lenguaje claro y tiempo estimado confirmado en la fase cognitiva). |
| CP-16 | **Protección frente a reidentificación:** PA-23 con la decisión documentada sobre el cantón; tratamiento de geografías equivalentes entre niveles; reglas de publicación de §2.2; acceso a microdatos restringido al investigador designado. |
| CP-17 | **Prevención de abuso sin rastreadores:** controles contra envíos automatizados sin servicios, scripts ni CAPTCHA de terceros; los registros técnicos del servidor o del proxy no se incorporan al corpus y tienen una retención mínima definida y aprobada; criterio de parada ante abuso (CP-06). |
| CP-18 | **Evaluación de impacto:** la revisión jurídica determina si la normativa aplicable exige una evaluación de impacto en protección de datos (pendiente de verificación); si la exige, está aprobada antes de R1. |

**[024-A.5]** Solo si R1 incluye el selector de organizaciones (RF-43). Revisión y autorización diferenciadas: la selección y la clasificación derivada se evalúan en esta puerta; la persistencia de identificadores institucionales y la vinculación con respuestas (Modalidad 2) quedan **fuera** y prohibidas sin D-39.

| ID | Criterio |
|---|---|
| CP-19 | Modalidades aprobadas expresamente (1 y 3, D-38). La Modalidad 2 exige su propia revisión jurídica y ética, consentimiento específico y autorización separada. |
| CP-20 | Catálogo del selector con fuente, versión, huella y condiciones de reutilización verificadas (D-40, RNF-25), sin personas naturales ni campos personales. |
| CP-21 | **[revisado en 024-A.7]** Privacidad de la búsqueda verificada en el canal real (RNF-24, PA-30): búsqueda directa en el servidor excluida; información observable en tránsito acotada (tamaño mínimo de bloque o descarga local); consultas no correlacionables con las respuestas; registros de infraestructura, caché, autocompletado, persistencia accidental, telemetría y dispositivos compartidos evaluados; ninguna consulta ni identidad en el corpus ni en registros técnicos. La ausencia de cookies o registros de aplicación no basta como prueba. |
| CP-22 | PA-23 ampliada con V18 y el riesgo de represalias en organizaciones pequeñas; la información al participante explica el selector y las modalidades sin prometer anonimato. |

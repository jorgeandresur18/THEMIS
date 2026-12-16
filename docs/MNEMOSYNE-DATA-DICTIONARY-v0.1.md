# THEMIS — Diccionario de variables científicas MNEMOSYNE (v0.1, MNE-06)

**Estado: CERRADO DOCUMENTALMENTE PARA R0, VARIANTE S0 (PROMPT 024-B.2.6).** Redactado en PROMPT 024-B.2, consolidado en PROMPT 024-B.2.2 y **corregido en PROMPT 024-B.2.4** (16 de diciembre de 2026, entorno TRABAJO) tras la revisión independiente 024-B.2.3, cuyo dictamen fue **APROBADO CON CORRECCIONES** (comunicado por el responsable; informe no versionado). La verificación independiente focalizada 024-B.2.5 emitió dictamen favorable con siete observaciones no bloqueantes; el responsable lo aceptó y autorizó el cierre en 024-B.2.6, donde se corrigieron tres erratas documentales. El cierre no autoriza S1, implementación ni actividad real. Incorpora la autorización expresa del responsable para MNE-06 y sus decisiones de 024-B.2.2 y 024-B.2.4 (§11). Las correcciones se resumen en el [anexo B](#anexo-b-correcciones-de-024-b24). Alcance **exclusivamente documental y sintético**, para la línea R0 y la **variante S0**. No autoriza implementación, formularios, recopilación, importación de catálogos ni de datos institucionales, contacto con participantes ni depósito del preregistro. Las Puertas B y B-R siguen cerradas. Las referencias normativas e institucionales están **pendientes de verificación**.

**Base.** [ERS v0.8](THEMIS-ERS-v0.8.md); [acta](ATHENA-ERS-v0.8-APPROVAL.md); MNE-05 cerrado para R0/S0: [protocolo](MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md) (SHA-256 `F645A96D…E948`), [preregistro](MNEMOSYNE-PREREGISTRATION-DRAFT-v0.1.md) (`3AB378FD…AAA9`) y [registro de cumplimiento](MNEMOSYNE-MNE-05-OBSERVATIONS-COMPLIANCE.md) (`CA1901CC…D592`); [observaciones vinculantes](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md); [propuesta](MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md); [borrador del cuestionario](MNEMOSYNE-QUESTIONNAIRE-DRAFT-v0.1.md); [DATA-GOVERNANCE §7](DATA-GOVERNANCE.md#7-datos-de-investigación-mnemosyne).

**Precedencia.** Prevalecen la ERS, el registro de observaciones vinculantes y las definiciones cerradas de MNE-05. **Diez** tablas de §§4–5 se reproducen **literalmente** del protocolo cerrado: estados de respuesta y denominadores (§4); bandas de antigüedad (§5.1); componentes y estados E1–E4 (§5.2); configuraciones, estados de jornada, matriz CD-2 y matriz CD-4 (§5.3); y reglas RL-01 a RL-11 (§5.4). Dentro de ellas, las referencias de sección (§) remiten al protocolo. Las demás tablas de esas secciones (distinción de estados no sustantivos, regla de §4.1 y matriz variable × estado) son **propias de MNE-06** y no se reproducen del protocolo **[precisado en 024-B.2.6]**. Si este diccionario difiere de MNE-05, rige MNE-05 y se registra el conflicto. MNE-05 no se reabre.

**Documentos asociados de MNE-06.** [Especificación del catálogo territorial](MNEMOSYNE-TERRITORIAL-CATALOG-SPEC-v0.1.md) y [registro de cumplimiento de OV-06](MNEMOSYNE-MNE-06-OBSERVATIONS-COMPLIANCE.md).

**Notación.** `N_apl(Y; X = x)`: base de `Y` restringida a las respuestas con `X = x`.

---

## 1. Convenciones

| Elemento | Convención |
|---|---|
| Identificador estable | `Vnn` (variable declarada o derivada), `Mnn` (metadato de respuesta), `Knn` (técnico, fuera del conjunto analítico), `Qnn` (marca de calidad), `CNT-nn` (contador agregado), `E1`–`E4`, `CD-1`–`CD-5`, `P1`–`P5`, `IL-1` (resultados analíticos). Un identificador nunca se reutiliza con otro significado |
| Nombre técnico | Inglés, `snake_case` (AGENTS.md §7) |
| Nombre descriptivo | Español |
| Código de categoría | Inglés, `snake_case`, estable y **distinto de la etiqueta visible**. Las etiquetas visibles (por ejemplo, «Servicios con factura») las fija MNE-07 y nunca se almacenan |
| Códigos de estado reservados | `NS`, `PNR`, `OM`, `AB`, `NA`, `SE` (§4). Ningún código sustantivo coincide con un código reservado |
| Códigos territoriales | Texto, tal como figuran en el catálogo oficial verificado, con ceros a la izquierda; nunca numéricos. En este documento solo se usan códigos sintéticos `SYN-…` |
| Clases | **D** declarada; **DR** derivada; **M** metadato de respuesta; **K** técnico; **Q** marca de calidad; **R** resultado analítico (no se almacena como respuesta); **CNT** contador agregado |
| Obligatoriedad | Ningún ítem sustantivo es obligatorio; solo el consentimiento y los filtros, que **no** se almacenan como variables |

## 2. Inventario de la variante S0

### 2.1 Variables y metadatos

| ID | Nombre técnico | Nombre descriptivo | Clase | Tipo | Cardinalidad | Unidad | Período | Aplicabilidad y salto | Procedencia |
|---|---|---|---|---|---|---|---|---|---|
| V17 | `workplace_type` | Tipo de lugar de trabajo | D | Código categórico | 1 código o 1 estado | — | Mayor parte del tiempo en los 12 meses | Siempre | Participante |
| V02 | `work_province` | Provincia del lugar efectivo de trabajo | D | Código territorial (texto) | 1 código o 1 estado | — | Mayor parte del tiempo en los 12 meses | SE si V17 = PNR | Participante; catálogo |
| V16 | `work_canton` | Cantón del lugar efectivo de trabajo | D | Código territorial (texto) | 1 código o 1 estado | — | Mayor parte del tiempo en los 12 meses | Solo si V17 = `fixed_site` y V02 es una provincia; en otro caso SE | Participante; catálogo |
| V01 | `work_region` | Región del lugar de trabajo | DR | Código derivado | 1 código derivado | — | Igual que V02 | Siempre derivada | Tabla regional versionada |
| V03 | `workplace_activity` | Actividad del lugar de trabajo | D | Código categórico | 1 código o 1 estado | — | Situación habitual en los 12 meses | Siempre | Participante; CIIU 4.1 V2 agrupada (§11.2) |
| V04 | `contract_modality` | Modalidad contractual declarada | D | Código categórico | 1 código o 1 estado | — | Situación habitual en los 12 meses | Siempre | Participante |
| V10 | `issues_invoices` | Emisión de facturas a quien contrata | D | Código categórico | 1 código o 1 estado | — | Situación habitual en los 12 meses | Siempre | Participante |
| V11 | `schedule_set_by_contractor` | Horario fijado por quien contrata | D | Código categórico | 1 código o 1 estado | — | Situación habitual en los 12 meses | Siempre | Participante |
| V07 | `job_tenure_band` | Duración del empleo de referencia | D | Código ordinal | 1 código o 1 estado | Tiempo (meses y años) | Toda la relación | Siempre | Participante |
| V08 | `weekly_hours_band` | Jornada semanal habitual | D | Código ordinal con categoría no ordinal `variable` | 1 código o 1 estado | Horas por semana | Situación habitual en los 12 meses | Siempre | Participante |
| V05 | `affiliation_last_state` | Último estado de afiliación | D | Código categórico | 1 código o 1 estado | — | Hoy si continúa; al terminar si terminó | Siempre | Participante |
| V06a | `affiliation_ever` | Afiliación en algún momento de la relación | D | Código categórico | 1 código o 1 estado | — | Toda la relación | Siempre | Participante |
| V06b | `affiliation_start` | Momento de inicio de la afiliación | D | Código categórico | 1 código o 1 estado | — | Toda la relación | Solo si V06a = `yes`; en otro caso SE | Participante |
| V06c | `affiliation_interruptions` | Interrupciones de la afiliación | D | Código categórico | 1 código o 1 estado | — | Toda la relación | Solo si V06a = `yes`; en otro caso SE | Participante |
| V09 | `monthly_pay_band` | Remuneración mensual habitual | D | Código ordinal | 1 código o 1 estado | USD por múltiplos exactos del SBU versionado (D-28, §11.3) | Situación habitual en los 12 meses | Siempre | Participante |
| V12 | `pay_delay_frequency` | Frecuencia de retrasos en los pagos | D | Código ordinal | 1 código o 1 estado | — | Situación habitual en los 12 meses | Siempre (admite NA declarado) | Participante |
| V13 | `pay_deductions` | Descuentos declarados | D | Conjunto de códigos | 1 a 3 códigos no excluyentes, o 1 código excluyente, o 1 estado | — | Situación habitual en los 12 meses | Siempre | Participante |
| V14_nn | `benefit_nn` | Beneficio declarado `nn` | D | Código categórico por ítem | 1 código o 1 estado por ítem | — | Situación habitual en los 12 meses | Siempre (admite NA declarado) | Participante; lista pendiente de revisión jurídica |
| M01a | `instrument_version` | Versión del instrumento | M | Identificador de versión | 1 | — | Al responder | Siempre | Sistema |
| M01b | `consent_text_version` | Versión del texto de información y consentimiento | M | Identificador de versión | 1 | — | Al responder | Siempre | Sistema |

**M02 excluida (decisión del responsable, 024-B.2.4).** La semana ISO de la respuesta **no** forma parte de las futuras respuestas científicas (§2.4, §11.4). El identificador `M02` queda retirado y no se reutiliza.

**Versión del catálogo territorial.** No se añade un metadato por respuesta: cada versión del instrumento (M01a) se vincula a una única versión del diccionario y del catálogo territorial (RF-29, RF-30). Un cambio de catálogo exige una versión nueva del instrumento, sin reescribir respuestas.

### 2.2 Elementos técnicos y marcas de calidad (fuera del análisis sustantivo)

| ID | Nombre técnico | Contenido | En la instantánea analítica | Justificación |
|---|---|---|---|---|
| K01 | `response_id` | Código aleatorio de la respuesta | Sí, como clave interna; nunca se exporta | Integridad interna del corpus (ERS §5) |
| K02 | `submission_key` | Clave aleatoria generada para cada envío, sin relación con la persona | **No** | Detección de duplicados técnicos antes de guardar (RL-07, PA′-6). Conservación sujeta a D-24 |
| K03 | `import_batch_sha256`, `import_row_position` | Huella del lote y posición de fila | **No**; solo en el manifiesto de importación | Duplicados técnicos en importaciones autorizadas (RL-07) |
| K04 | `withdrawal_code_hash` | Huella del código de retiro | **No** | **Reservado**: solo si D-19 habilita el retiro (RF-36) |
| Q01 | `il1_flag` | Marca de IL-1 | Sí | RL-06; SA-01; T-15 |
| Q02 | `antiabuse_flag` | Marca de la revisión antiabuso | Sí | RL-09; SA-04; T-15. Criterio pendiente (PP-10, CP-17) |

### 2.3 Resultados analíticos (clase R; se calculan sobre la instantánea, no se almacenan como respuesta)

| ID | Definición | Insumos | Tablas |
|---|---|---|---|
| E1–E4 | §5.2 | V05, V06a, V06b, V06c | T-02, T-03 a T-10, T-14 |
| CD-1 a CD-5 | §5.3 | V04, V10, V11, V08, V05, V06a–c, V13 | T-08, T-09, T-15 |
| JV | Indicador auxiliar «jornada variable» de CD-2 | CD-1, V08 | T-08 |
| P1–P5 | Desglose de CD-4 verdadero | E3, E4 | T-08 |
| G07 | Grupo de antigüedad para HE-2: `low` (B1, B2), `not_low` (B3 a B5) | V07 | T-09 |
| G12 | Grupo de retrasos para HE-3: `high` (`frequent`, `always`), `low` (`never`, `occasional`) | V12 | T-10 |
| D13 | Componente «V13 incluye aporte» de CD-5: V si contiene `ss_contribution`; F si contiene códigos sustantivos sin él o `none`; I si NS, PNR, OM o AB | V13 | T-15 |
| m(v), HE-4 | Protocolo §6.2 | Estados de V04, V06a–c, V14_nn, V07, V08 | T-11 |

### 2.4 Excluidas y reservadas

- **Excluidas en S0:** V15 (D-21); edad y género (D-22); V18, V19, actividad registrada, selector institucional e identificadores empresariales asociados a respuestas (PP-09, ratificada); nombres, documentos, contactos, empleadores, RUC, establecimientos, domicilios, parroquias, direcciones, coordenadas, IP, datos de dispositivo, texto libre y datos sensibles (RNF-16, RNF-22). Indicador de pluriempleo omitido (PP-05, ratificada en 024-B.2.2). **M02** (semana ISO de la respuesta) y cualquier otra marca temporal por respuesta (decisión 2 de 024-B.2.4).
- **Reservadas para S1 (condicionada; no definidas aquí):** `V18` (naturaleza jurídica), `V20` (actividad económica registrada derivada; alias `ACT` en T-16 del protocolo), `P18` y `PAR` (procedencias individuales). Su definición corresponde a OV-06-12 a OV-06-14 solo si se habilita S1 (D-38, D-41, C-02). No se desarrollan el catálogo empresarial ni el selector.

## 3. Fichas de variables

Campos de tipo, cardinalidad, unidad, período, aplicabilidad y procedencia: §2.1. Todas las variables son **opcionales** (sin respuesta → OM). Regla de agregación común: `k = 10`, se suprime si `n < k`; `n ≥ k` es **necesario, pero no suficiente**; supresión complementaria y evaluación de reconstrucción, atributos y represalias (DATA-GOVERNANCE §7.1). Denominadores: protocolo §13.2.

### V17 — Tipo de lugar de trabajo

| Campo | Contenido |
|---|---|
| Definición | Dónde desempeña principalmente la persona el empleo de referencia |
| Códigos | `fixed_site` (lugar fijo), `remote` (remoto o teletrabajo), `itinerant` (varios lugares o itinerante), `no_fixed_site` (sin lugar fijo); estados: PNR, OM, AB |
| Saltos que controla | V02 es SE si V17 = PNR. V16 solo se presenta con `fixed_site`. `multi_province` en V02 solo se ofrece con `itinerant` o `no_fixed_site` |
| Justificación | Define a qué se refiere la ubicación y evita registrar domicilios (D-20, OV-06-03) |
| Riesgo | Bajo; `remote` hace que V02 se aproxime a la provincia del domicilio (§7.3) |
| Validación | Un código o un estado; ningún NS ni NA |
| Agregación | Nacional; no se cruza con V16 |
| Denominadores | `N_apl(V17) = N_val` (siempre aplicable) |
| Trazabilidad | RF-30; OV-06-01, OV-06-03; PI-5 (control); T-01; PA-23 |

### V02 — Provincia del lugar efectivo de trabajo

| Campo | Contenido |
|---|---|
| Definición | Provincia donde está el lugar efectivo de trabajo; en trabajo remoto, donde la persona trabaja físicamente la mayor parte del tiempo. **Nunca el domicilio** como concepto preguntado |
| Códigos | Códigos de provincia regular (01–24) del catálogo vinculado a M01a (DPA 2026; especificación territorial §9); `multi_province` (solo con V17 en `itinerant` o `no_fixed_site`); `special_or_undetermined` (ubicación especial o no determinada, p. ej. zonas 90; **no** equivale a NS, NA ni PNR); estados: NS, PNR, OM, AB, SE |
| Saltos | Condición de presentación de exclusión: V02 se presenta salvo que V17 = PNR (entonces SE). Con V17 en OM o AB la condición se cumple: si V02 no se presentó, es AB (§4.1) |
| Justificación | Distribución territorial (PI-5); opcional por D-20 |
| Riesgo | Medio; alto en combinación con V03, V09 y V07 en provincias pequeñas |
| Validación | Código de provincia regular (`unit_type` regular, `selectable`) de la versión de catálogo de la respuesta; `multi_province` solo con V17 en `itinerant` o `no_fixed_site` (RL-04 (f)). **Ningún código de unidad especial** (provincia 90 «ZONA EN ESTUDIO» ni sus unidades) es válido en V02: la única forma de declarar una ubicación especial es `special_or_undetermined` (RL-04 (a); especificación territorial §9.2) |
| Agregación | Provincia solo si todas las celdas de la tabla cumplen; si no, región o «otras provincias»; geografías equivalentes como una sola celda |
| Denominadores | `N_apl(V02) = N_val − SE(V02)`; T-12: `N_apl(Y; V02 = p)` |
| Trazabilidad | RF-30; OV-06-01, OV-06-04, OV-06-05; PI-5; AD-06; T-01, T-12 |

### V16 — Cantón del lugar efectivo de trabajo

| Campo | Contenido |
|---|---|
| Definición | Cantón donde está el lugar fijo de trabajo. Una ciudad se identifica por el cantón que la contiene |
| Códigos | Códigos de cantón del catálogo de la respuesta, filtrados por V02; estados: NS, PNR, OM, AB, SE |
| Saltos | Condición de presentación positiva: V17 = `fixed_site` **y** V02 es un código de provincia regular. Si la condición no se cumple con los valores guardados (incluido V17 o V02 en NS, PNR, OM o AB, `multi_province` o `special_or_undetermined`), V16 es SE; si se cumple y V16 no se presentó, es AB (§4.1). Cambiar V02 borra V16 en el instrumento |
| Ayuda de búsqueda | Nombres oficiales de cantón y cabeceras cantonales oficiales (DPA 2026) como alias, **solo de cantones regulares de la provincia elegida en V02**; normalización de mayúsculas, tildes y espacios solo para buscar; el alias elegido y la consulta **no se almacenan** y no se incorporan parroquias (OV-06-06; especificación territorial §2.6). Homónimos: el nombre «MORONA» del código especial `9009` nunca se ofrece; la búsqueda dentro de la provincia `14` solo devuelve el cantón regular `1401` (especificación territorial §9.2) |
| Justificación | Comparaciones cantonales excepcionales (PI-5, T-13) |
| Riesgo | **Alto** |
| Validación | Cantón regular (`selectable`) que pertenece a V02 en la versión de catálogo de la respuesta, según `parent_code` derivado del código y nunca del nombre; ningún cantón con V17 distinto de `fixed_site` ni con V02 no provincial; ningún código especial (`90xx`) (RL-04 (a), (c), (e)) |
| Agregación | Solo tabla de una dimensión V05 × V16 (T-13); nunca cruzado con sector, remuneración, antigüedad ni modalidad; reducción a provincia si PA-23 lo exige |
| Denominadores | `N_apl(V05; V16 = c)` entre respuestas con lugar fijo y V16 sustantivo |
| Trazabilidad | RF-30; OV-06-01, OV-06-03, OV-06-04, OV-06-06; PI-5; AD-06; T-13 |

### V01 — Región del lugar de trabajo (derivada)

| Campo | Contenido |
|---|---|
| Definición | Región derivada de V02 mediante la tabla regional versionada; **nunca se pregunta** |
| Códigos | `region_coast` (R1 Costa, 7 provincias), `region_highlands` (R2 Sierra, 10), `region_amazon` (R3 Amazonía, 6), `region_insular` (R4 Insular, 1) según la tabla verificada (especificación territorial §9.3); `region_multi` si V02 = `multi_province`; `region_unknown` si V02 es `special_or_undetermined` o está en NS, PNR, OM, AB o SE. Correspondencia entre `R1`–`R4` de la tabla regional y estos códigos: especificación territorial §9.6 |
| Regla | Derivación determinista según la especificación territorial §4; **sin región por defecto** (OV-06-02) |
| Justificación | Nivel de divulgación por defecto |
| Riesgo | Bajo |
| Validación | Toda respuesta recibe exactamente un valor derivado; ningún caso indefinido |
| Agregación | Región; `region_multi` y `region_unknown` forman la fila «región desconocida o varias»; `region_insular` y la provincia de Galápagos son geografía equivalente (una sola celda) |
| Denominadores | T-07: `N_apl(Y; V01 = r)` |
| Trazabilidad | RF-30; OV-06-02, OV-06-05; PI-2, PI-5; T-07, T-08 |

### V03 — Actividad del lugar de trabajo

| Campo | Contenido |
|---|---|
| Definición | Actividad económica a la que se dedica principalmente el lugar donde trabaja la persona (**declarada** por ella). No es la naturaleza jurídica ni la actividad registrada de una entidad (RB-23); nunca se completa ni se corrige con registros |
| Códigos | 12 grupos amplios `act_g01` … `act_g12` sobre las 21 secciones de la **CIIU 4.1 V2 (INEC)**, agrupación **propia de THEMIS autorizada por el responsable, no una clasificación oficial del INEC** (tabla V03-G, §11.2); estados: NS, PNR, OM, AB. `act_g11` agrupa la sección T: **actividades de los hogares como empleadores y actividades no diferenciadas de los hogares como productores para uso propio** |
| Interpretación de `act_g11` **[corregida en 024-B.2.4]** | Significa únicamente que la persona **declara** que el lugar donde trabaja es un hogar que actúa como empleador (o una actividad de un hogar para uso propio). **No** identifica por sí solo el trabajo doméstico remunerado como categoría jurídica, ni su eventual régimen, ni la existencia de relación laboral. El trabajo doméstico remunerado está **incluido** en la población (protocolo §8.3), pero el diccionario S0 no tiene una variable que lo determine; `act_g11` solo sirve como **indicador de riesgo de divulgación y represalias** (empleador persona natural, RB-22) |
| No inferencia | Ningún valor de V03 completa, corrige ni sustituye V04, V05, V06a–c, V10, V11 ni ninguna configuración; ninguna regla deduce una modalidad laboral, un régimen o una afiliación esperada a partir del grupo económico (DD-47, DD-48). V03 tampoco se compara con la actividad registrada de una entidad (solo S1; OV-06-14) |
| Fuente | `ciiu 4.1 v2.xlsx`, SHA-256 `F5E6C7DDB03DDE33ADEB05537783277A3F9366FE8B0F4DDE4E71A85FFA2B582C`; nombres de sección verificados contra el archivo; correspondencia local `ciiu41v2_secciones_grupos_v03.csv` (identificadores `V03_G01` … `V03_G12`, equivalentes a `act_g01` … `act_g12`; especificación territorial §9.6) |
| Justificación | La afiliación declarada puede variar por actividad (PI-2) |
| Riesgo | Medio; **alto** en `act_g11` combinado con territorio (hogares empleadores identificables en territorios pequeños) |
| Validación | Código existente en la versión del diccionario |
| Agregación | Nacional; grupos amplios; nunca actividad detallada. Colapso solo mediante la regla jerárquica preregistrada V03-AGG (§11.2.1, propuesta PP-14), decidida antes del depósito y aplicada a toda la tabla; ninguna reagrupación posterior según resultados |
| Denominadores | T-04: `N_apl(V05; V03 = x)` |
| Trazabilidad | RF-30; OV-06-14 (distinción frente a la actividad registrada, solo S1); PI-2; AD-03; T-04 |

### V04 — Modalidad contractual declarada

| Campo | Contenido |
|---|---|
| Definición | Forma de contratación del empleo de referencia según la persona |
| Códigos | `dependent_contract` (contrato con relación de dependencia), `invoiced_services` (servicios con factura), `verbal_agreement` (acuerdo verbal), `paid_internship` (práctica o pasantía remunerada; PP-02), `other`; estados: NS, PNR, OM, AB |
| Justificación | Agrupación principal (PI-2, HE-1); componentes de CD-1 y CD-3 |
| Riesgo | Bajo; `paid_internship` puede formar grupos pequeños |
| Validación | Un código o un estado; la etiqueta visible nunca se almacena |
| Agregación | Nacional, región y provincia; **nunca por cantón**; `paid_internship` puede agregarse en `other` solo como supresión preregistrada |
| Denominadores | T-03: `N_apl(V05; V04 = x)`; T-07b y T-12b |
| Trazabilidad | RF-30; OV-07-11 (revisión experta en MNE-07); PI-2, PI-3, PI-5; HE-1, HE-4; T-03, T-07, T-08, T-11, T-12 |

### V10 — Emisión de facturas

| Campo | Contenido |
|---|---|
| Definición | Si la persona emite facturas por su trabajo a quien la contrata |
| Códigos | `yes`, `no`; estados: NS, PNR, OM, AB |
| Justificación | Componente B de CD-1 (PI-3); no concluye dependencia (PA-05) |
| Riesgo | Bajo |
| Validación | Un código o un estado |
| Agregación | Nacional, a través de CD-1 y CD-2 |
| Denominadores | Componente de `N_apl(CD-1)` |
| Trazabilidad | RF-30; PI-3; AD-04; T-01, T-08 |

### V11 — Horario fijado por quien contrata

| Campo | Contenido |
|---|---|
| Definición | Si quien contrata fija el horario de trabajo |
| Códigos | `yes`, `partial`, `no`; estados: NS, PNR, OM, AB. `partial` y `no` hacen falso el componente C de CD-1 |
| Justificación | Indicador descriptivo declarado (PP-06, ratificada en 024-B.2.2); **sin conclusión jurídica sobre subordinación** |
| Riesgo | Bajo |
| Validación | Un código o un estado |
| Agregación | Nacional, a través de CD-1 y CD-2 |
| Denominadores | Componente de `N_apl(CD-1)` |
| Trazabilidad | RF-30; PI-3; AD-04; T-01, T-08 |

### V07 — Duración del empleo de referencia

| Campo | Contenido |
|---|---|
| Definición | Duración total del empleo de referencia hasta hoy o hasta su término |
| Códigos | `b1` a `b5`, con los límites del protocolo §6.1 (§5.1); estados: **NS** (añadido en MNE-06), PNR, OM, AB |
| Justificación | Contexto de la trayectoria (HE-2) |
| Riesgo | Medio |
| Validación | Un código o un estado; MNE-07 debe reproducir los límites en las opciones |
| Agregación | Nacional; grupos `low` y `not_low` (G07) |
| Denominadores | T-09: `N_apl(CD-4; V07 = b)` |
| Trazabilidad | RF-30; OV-06-08; HE-2, HE-4; AE-2, AE-4; T-09, T-11 |

**NS en V07.** Se añade porque la duración puede no recordarse con precisión (sesgo de recuerdo) y porque así todos los ítems de HE-4 ofrecen NS y PNR, lo que permite usar `m(v)` en lugar de `m_PNR(v)` (protocolo §6.2). **Autorizado por el responsable en 024-B.2.2.**

### V08 — Jornada semanal habitual

| Campo | Contenido |
|---|---|
| Definición | Horas que la persona trabaja normalmente por semana en el empleo de referencia |
| Códigos | `h_lt20` (<20 h), `h20_39` (20–39 h), `h40` (40 h), `h41_48` (41–48 h), `h_gt48` (>48 h), `variable`; estados: NS, PNR, OM, AB. **Sin NA ni regla de salto**: CD-2 conserva como hipotéticas las columnas NA y SE |
| Justificación | Componente J de CD-2 (PI-3); contexto (PI-2) |
| Riesgo | Bajo |
| Validación | Un código o un estado |
| Agregación | Nacional; colapso preregistrado permitido: {`h_lt20`, `h20_39`}, {`h40`, `h41_48`, `h_gt48`}, {`variable`} |
| Denominadores | T-05: `N_apl(V05; V08 = x)` |
| Trazabilidad | RF-30; PI-2, PI-3; HE-4; T-05, T-08, T-11 |

### V05 — Último estado de afiliación

| Campo | Contenido |
|---|---|
| Definición | Si la persona estaba afiliada a la seguridad social por el empleo de referencia en su último estado: hoy si el empleo continúa; al terminar si terminó. Declaración, nunca verificación (RB-16) |
| Códigos | `yes`, `no`; estados: NS, PNR, OM, AB. **Sin NA**: al definirse como último estado, siempre aplica (OV-06-08, OV-07-03) |
| Justificación | Resultado principal (E1) |
| Riesgo | Bajo; sensible en grupos homogéneos (divulgación de atributos) |
| Validación | Un código o un estado; IL-1 con V06a (§5) |
| Agregación | Nacional, región, provincia; cantón solo en T-13 |
| Denominadores | `N_apl(V05) = N_val`; filas `N_apl(V05; X = x)` |
| Trazabilidad | RF-30; OV-05-02; PI-1, PI-2, PI-5; HE-1, HE-3; T-02 a T-07, T-10, T-12, T-13 |

### V06a, V06b y V06c — Trayectoria de afiliación

| Campo | Contenido |
|---|---|
| Definición | V06a: afiliación en algún momento de la relación. V06b: momento de inicio. V06c: interrupciones. Toda la relación |
| Códigos | V06a: `yes`, `no`. V06b: `from_start`, `after_start`. V06c: `yes`, `no`. Estados: NS, PNR, OM, AB en los tres; SE en V06b y V06c |
| Saltos | V06b y V06c solo si V06a = `yes`; en otro caso SE (protocolo §7.2, regla 5) |
| Justificación | E2, E3, E4 y CD-4 (PI-1); separan opciones que podían coexistir (OV-07-06) |
| Riesgo | Bajo |
| Validación | Valor sustantivo en V06b o V06c con V06a distinto de `yes`, o SE con V06a = `yes` → rechazo (RL-04) |
| Agregación | Nacional; región si cumple |
| Denominadores | `N_apl(V06a) = N_val`; `N_apl(V06b) = N_apl(V06c)` = respuestas con V06a = `yes` |
| Trazabilidad | RF-30; OV-05-02, OV-07-06; PI-1; HE-2, HE-4; T-02, T-08, T-09, T-11 |

### V09 — Remuneración mensual habitual

| Campo | Contenido |
|---|---|
| Definición | Rango de la remuneración mensual habitual del empleo de referencia; los rangos se **muestran en USD** y se construyen como múltiplos del salario básico unificado (SBU) de un año de referencia versionado |
| Códigos | `p1` a `p5`; límites en **múltiplos exactos** del SBU (D-28, autorizado para R0 en 024-B.2.4): `p1` < 1; 1 ≤ `p2` < 1,5; 1,5 ≤ `p3` < 2; 2 ≤ `p4` < 3; `p5` ≥ 3. Con la **referencia sintética de R0** (SBU 2026 = USD 482): `p1` < 482; 482 ≤ `p2` < 723; 723 ≤ `p3` < 964; 964 ≤ `p4` < 1 446; `p5` ≥ 1 446 (USD). El valor y el año definitivos de R1 se verifican y congelan antes del piloto (§11.3). Estados: **NS** (añadido por OV-06-08, para remuneración variable), PNR, OM, AB |
| Interpretación | `p1` (por debajo del SBU) **nunca** se lee como infracción: puede reflejar jornada parcial, remuneración variable o declaración aproximada. El código guardado es la banda, nunca el importe |
| Versionado | El año del SBU y los límites en USD se verifican en fuente oficial y se congelan **antes del piloto** (R1), junto con la versión del instrumento; no cambian dentro de esa versión; un cambio exige versión nueva de M01a. SBU 2027 = USD 500 **no** se usa como definitivo hasta verificar el acuerdo ministerial |
| Justificación | Relación entre nivel de ingreso y afiliación declarada (PI-2) |
| Riesgo | Medio; alto combinado con territorio y actividad |
| Validación | Un código o un estado; nunca importes |
| Agregación | Nacional; colapso preregistrado permitido: {`p1`}, {`p2`, `p3`}, {`p4`, `p5`} |
| Denominadores | T-06: `N_apl(V05; V09 = x)` |
| Trazabilidad | RF-30; OV-06-08, OV-06-11; D-28; PI-2; T-06 |

### V12 — Frecuencia de retrasos en los pagos

| Campo | Contenido |
|---|---|
| Definición | Con qué frecuencia recibe o recibió sus pagos con retraso |
| Códigos | `never`, `occasional`, `frequent`, `always`; estados: **NS** (añadido por OV-06-08), NA (por ejemplo, si no hubo pagos periódicos), PNR, OM, AB |
| Justificación | HE-3 |
| Riesgo | Bajo |
| Validación | Un código o un estado |
| Agregación | Nacional; grupos G12 |
| Denominadores | T-10: `N_apl(V05; V12 = x)`; V12 en NA o SE se excluye de las filas y se cuenta **en nota** |
| Trazabilidad | RF-30; OV-06-08; HE-3; AE-3; T-10 |

### V13 — Descuentos declarados

| Campo | Contenido |
|---|---|
| Definición | Descuentos que aparecen en los pagos del empleo de referencia (selección múltiple) |
| Códigos | No excluyentes: `ss_contribution` (aporte a seguridad social), `other_explained`, `other_unexplained`. Excluyente: `none`. Estados excluyentes: NS, PNR, OM, AB |
| Justificación | Componente D13 de CD-5 (señal de revisión) |
| Riesgo | Bajo |
| Validación | Uno a tres códigos no excluyentes, sin repetición; o solo `none`; o un solo estado. Cualquier combinación de `none`, NS o PNR con otro código → rechazo (RL-04, OV-07-06) |
| Agregación | Nacional, a través de CD-5 |
| Denominadores | Componente de `N_apl(CD-5)` |
| Trazabilidad | RF-30; OV-07-06; T-01, T-15 |

### V14_nn — Beneficios declarados

| Campo | Contenido |
|---|---|
| Definición | Para cada beneficio de la lista aprobada, si la persona lo recibe o recibió en el empleo de referencia |
| Códigos | Por ítem: `receives`, `not_receives`; estados: NS, NA, PNR, OM, AB |
| Ítems | `V14_01` … `V14_nn`; **lista y denominaciones pendientes de revisión jurídica** (OV-07-11, MNE-07). No se fijan denominaciones jurídicas sin verificación |
| Justificación | Condiciones laborales declaradas del objetivo general; HE-4 (ítems jurídicos); T-11. **Decisión del responsable (024-B.2.4):** se conservan **únicamente** los ítems `V14_nn` con justificación y trazabilidad científica documentadas (vínculo con HE-4 o T-11 y con el objetivo general), sujetos a revisión jurídica (OV-07-11); los ítems sin esa trazabilidad se excluyen antes de congelar el instrumento |
| Riesgo | Bajo |
| Validación | Un código o un estado por ítem |
| Agregación | Nacional, por ítem |
| Denominadores | `N_apl(V14_nn)` por ítem |
| Trazabilidad | RF-30; OV-07-11; OG; HE-4; T-01, T-11 |

### M01a y M01b — Metadatos

| Campo | Contenido |
|---|---|
| Definición | M01a: versión del instrumento (vinculada a diccionario y catálogo). M01b: versión del texto de información y consentimiento (OV-07-07) |
| Validación | M01a y M01b existentes y no retiradas (RL-03). Ninguna fecha, hora ni semana asociada a la respuesta (RL-04 (g)) |
| Justificación | Reproducibilidad (RF-41). **M02 excluida** por decisión del responsable (024-B.2.4): ninguna PI ni tabla T la usa; el control de campañas y de cambios del instrumento se apoya en M01a y en los contadores agregados (§8) |
| Riesgo | Bajo |
| Agregación | M01 por versión |
| Trazabilidad | RF-29, RF-31, RF-41; OV-07-07; PA-24 (cumplida a fortiori: no se conserva ninguna marca temporal por respuesta) |

**Relación con MNE-05.** El protocolo cerrado menciona M02 como metadato y como precisión temporal máxima (protocolo §8.6 y §12.1; PA-24). La exclusión es más restrictiva y compatible con esos textos; MNE-05 **no** se modifica y el cambio se registra como cambio metodológico de MNE-06 ([registro OV-06](MNEMOSYNE-MNE-06-OBSERVATIONS-COMPLIANCE.md), §5).

## 4. Estados y denominadores

Reproducido del protocolo §§12.2 y 13.2:

| Estado | Código | Definición | Aplicable | Sustantivo |
|---|---|---|---|---|
| Valor sustantivo | — | Una categoría de la lista del ítem | Sí | Sí |
| Desconocimiento | NS | La persona eligió «No sé» | Sí | No |
| Preferencia de no responder | PNR | La persona eligió «Prefiero no responder» | Sí | No |
| Omisión | OM | Ítem **presentado** y aplicable, sin respuesta | Sí | No |
| No presentado por abandono | AB | Ítem aplicable que **no llegó a presentarse** porque la persona terminó antes de alcanzarlo | Sí | No |
| No aplica declarado | NA | La persona eligió «No aplica» | No | No |
| Salto estructural | SE | Ítem no presentado porque la regla de salto, evaluada con las respuestas guardadas anteriores, lo excluye | No | No |

| Símbolo | Definición |
|---|---|
| `N_val` | Respuestas válidas de la instantánea tras RL-01 a RL-11 |
| `NA(v)`, `SE(v)` | Respuestas con NA declarado o salto estructural en el ítem `v` |
| `N_apl(v)` | `N_val − NA(v) − SE(v)`: respuestas a las que se aplicó `v` |
| `NS(v)`, `PNR(v)`, `OM(v)`, `AB(v)` | Respuestas aplicables con desconocimiento, preferencia de no responder, omisión o no presentación por abandono |
| `N_sus(v)` | `N_apl(v) − NS(v) − PNR(v) − OM(v) − AB(v)` |
| `N_apl(CD)` | `N_val −` respuestas con CD no aplicable |
| `N_det(CD)` | Respuestas con CD verdadero o falso |
| `N_apl(Y; X = x)` | Base de `Y` restringida a las respuestas con `X = x` |
| `U(Y)` | Respuestas útiles para el resultado `Y`: `N_sus(Y)` o `N_det(CD)` |

**Distinción entre estados no sustantivos** (tabla propia de MNE-06, no reproducida del protocolo; incluye NA y SE, que no son datos faltantes) **[rótulo corregido en 024-B.2.6]**:

| Situación | Estado | Clase |
|---|---|---|
| La persona no conoce el dato | NS | Desconocido (aplicable) |
| La persona no quiere darlo | PNR | Faltante por decisión (aplicable) |
| Ítem presentado sin respuesta | OM | Faltante (aplicable) |
| Ítem no alcanzado por terminar antes | AB | No presentado, aplicable |
| La persona declara que no aplica | NA | No aplicable |
| Ítem excluido por la regla de salto | SE | No aplicable, no presentado |

**Regla de asignación SE/AB:** un ítem no presentado es SE si la regla de salto, aplicada a las respuestas anteriores guardadas, lo excluye; en otro caso, AB.

### 4.1 Aplicación de la regla SE/AB cuando el ítem filtro no se presentó **[024-B.2.4]**

**Problema (H-03).** La versión anterior asignaba AB a V16 cuando V17 era AB (tabla de §6), mientras la ficha de V16 asignaba SE en ese mismo caso. Se resuelve aplicando literalmente la regla del protocolo cerrado, sin modificarlo.

**Regla operativa.** Cada ítem condicionado tiene una **condición de presentación** evaluada con los valores guardados de los ítems anteriores:

1. Si el ítem no se presentó y su condición **no se cumple**, el estado es **SE**.
2. Si el ítem no se presentó y su condición **se cumple**, el estado es **AB** (o OM si se presentó sin respuesta).
3. Una condición **positiva**, que exige un valor sustantivo concreto del filtro, **no se cumple** cuando el filtro está en NS, PNR, OM o AB.
4. Una condición **de exclusión**, que solo excluye ante un valor concreto, **se cumple** cuando el filtro está en OM o AB.

| Ítem | Tipo de condición | Condición de presentación | Filtro en NS, PNR u OM | Filtro en AB |
|---|---|---|---|---|
| V02 | Exclusión | V17 distinto de PNR | V17 = PNR → SE; V17 = OM → se presenta (OM o AB si no se alcanzó) | AB |
| V16 | Positiva | V17 = `fixed_site` **y** V02 provincia regular | SE | SE |
| V06b, V06c | Positiva | V06a = `yes` | SE | SE |

**Contraste con MNE-05 y precedencia.** El resultado coincide con el protocolo cerrado: §7.2, regla 5 (E3 y E4 son no aplicables **si y solo si** V06a no es Sí) y la matriz de §7.3.2 (V06a en NS, PNR, OM **o AB** → V06b y V06c = NAp (SE); CD-4 = I). La frase de §12.2 «un ítem no presentado por abandono nunca se clasifica automáticamente como SE» se respeta: el SE no se deriva del abandono, sino de la condición de presentación evaluada sobre lo guardado; cuando la condición se cumple, el ítem no alcanzado es AB. No se identifica conflicto normativo; la interpretación queda registrada en el [registro OV-06](MNEMOSYNE-MNE-06-OBSERVATIONS-COMPLIANCE.md), §3.2. Si una verificación o el responsable leyeran §12.2 de forma incompatible con §7.3.2, el conflicto estaría dentro del propio protocolo y requeriría decisión expresa; MNE-06 no lo resolvería por sí mismo.

**Efecto en denominadores.** Los SE así asignados quedan fuera de `N_apl(v)`; los AB quedan dentro y entran como posibles positivos solo en SA-03. Los límites de SA-03 para V16, V06b y V06c son, por tanto, **condicionales** a que el filtro tenga el valor que habilita el ítem (como ya establece el protocolo para E3 y E4). Casos DD-49 a DD-54.

### 4.2 Bases nulas, matriz de estados y sensibilidad

**Bases nulas:** denominador 0 → **«no calculable (n.c.)»**: no se divide ni se informa 0 %. Distinto de 0 casos sobre base positiva y de «suprimido». Con `N_val = 0`, las tasas son n.c.; los contadores de flujo de §8 siguen siendo válidos.

**Matriz variable × estado (OV-06-08)** (✓ = estado admitido; — = no admitido):

| Variable | NS | PNR | OM | AB | NA | SE |
|---|---|---|---|---|---|---|
| V17 | — | ✓ | ✓ | ✓ | — | — |
| V02 | ✓ | ✓ | ✓ | ✓ | — | ✓ |
| V16 | ✓ | ✓ | ✓ | ✓ | — | ✓ |
| V03 | ✓ | ✓ | ✓ | ✓ | — | — |
| V04 | ✓ | ✓ | ✓ | ✓ | — | — |
| V10 | ✓ | ✓ | ✓ | ✓ | — | — |
| V11 | ✓ | ✓ | ✓ | ✓ | — | — |
| V07 | ✓ | ✓ | ✓ | ✓ | — | — |
| V08 | ✓ | ✓ | ✓ | ✓ | — | — |
| V05 | ✓ | ✓ | ✓ | ✓ | — | — |
| V06a | ✓ | ✓ | ✓ | ✓ | — | — |
| V06b | ✓ | ✓ | ✓ | ✓ | — | ✓ |
| V06c | ✓ | ✓ | ✓ | ✓ | — | ✓ |
| V09 | ✓ | ✓ | ✓ | ✓ | — | — |
| V12 | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| V13 | ✓ | ✓ | ✓ | ✓ | — | — |
| V14_nn | ✓ | ✓ | ✓ | ✓ | ✓ | — |

V01 es derivada y no admite estados de respuesta: recibe `region_unknown` o `region_multi` (§3). Los metadatos no admiten estados.

**Sensibilidad (SA-03).** Alcance y límites del protocolo §13.5.1, sin cambios: solo se reasignan estados aplicables no sustantivos del resultado; NA, SE y NAp nunca son posibles positivos.

## 5. Afiliación, configuraciones y reglas (reproducido del protocolo cerrado)

### 5.1 Bandas de antigüedad (protocolo §6.1)

| Banda | Límites | Grupo HE-2 |
|---|---|---|
| B1 | `0 ≤ d < 6 meses` | Baja |
| B2 | `6 meses ≤ d ≤ 12 meses` | Baja |
| B3 | `12 meses < d ≤ 3 años` | No baja |
| B4 | `3 años < d ≤ 5 años` | No baja |
| B5 | `d > 5 años` | No baja |

Códigos: B1 → `b1` … B5 → `b5`; grupo Baja → `low`, No baja → `not_low`.

### 5.2 Componentes y estados de afiliación (protocolo §7.2)

| Componente | Contenido | Categorías propuestas | Período | Aplicabilidad |
|---|---|---|---|---|
| V05 | **Último estado** de afiliación en el empleo de referencia | Sí, No, NS, PNR | Hoy si el empleo continúa; al terminar si terminó | Siempre |
| V06a | Afiliación **en algún momento** de la relación | Sí, No, NS, PNR | Toda la relación | Siempre |
| V06b | **Momento de inicio** de la afiliación | Desde el inicio, Después del inicio, NS, PNR | Toda la relación | Solo si V06a = Sí; en otro caso, salto estructural |
| V06c | **Interrupciones** de la afiliación | Sí, No, NS, PNR | Toda la relación | Solo si V06a = Sí; en otro caso, salto estructural |
| V07 | **Duración** del empleo de referencia | Bandas B1 a B5 (§6.1) + PNR (NS a valorar en MNE-06) | Desde su inicio hasta hoy o hasta su término | Siempre |

| Estado | Denominación | Verdadero | Falso | Indeterminado | No aplicable |
|---|---|---|---|---|---|
| E1 | Sin afiliación declarada en el último estado | V05 = No | V05 = Sí | V05 en NS, PNR, OM o AB | No se prevé |
| E2 | Sin afiliación declarada durante toda la relación | V06a = No | V06a = Sí | V06a en NS, PNR, OM o AB | No se prevé |
| E3 | Afiliación iniciada posteriormente | V06b = Después del inicio | V06b = Desde el inicio | V06b en NS, PNR, OM o AB | V06b = SE (V06a distinto de Sí) |
| E4 | Interrupciones de afiliación declaradas | V06c = Sí | V06c = No | V06c en NS, PNR, OM o AB | V06c = SE (V06a distinto de Sí) |

**Correspondencia de códigos:** Sí → `yes`; No → `no`; Desde el inicio → `from_start`; Después del inicio → `after_start`. MNE-06 resuelve la nota «NS a valorar» de V07 añadiendo NS (§3).

**Reglas** (protocolo §7.2): E3 y E4 pueden coexistir y su unión es CD-4, sin doble conteo; E2 no se infiere de E1; ningún componente se completa a partir de otro; **IL-1**: V05 = Sí y V06a = No, se marca (Q01) y no se corrige; un valor sustantivo en V06b o V06c con V06a distinto de Sí, o un SE con V06a = Sí, se rechaza (RL-04); los límites de SA-03 para E3 y E4 son condicionales a V06a = Sí.

### 5.3 Configuraciones declarativas (protocolo §7.3)

Cuatro estados lógicos: V, F, I (componente en NS, PNR, OM o AB) y NAp (componente en NA o SE). `A OR B`: V si alguno es V; F si ambos son F; NAp si ninguno es V y alguno es NAp; I en otro caso. `A AND B`: precedencia **F > NAp > I > V**. No son infracciones jurídicas y no se aplican a respuestas individuales con fines de decisión.

| ID | Denominación | Definición | PI |
|---|---|---|---|
| CD-1 | Factura y horario fijado | `(V04 = Servicios con factura OR V10 = Sí) AND V11 = Sí`. Componentes: `A = (V04 = Servicios con factura)`, `B = (V10 = Sí)`, `C = (V11 = Sí)`; V11 en {No, En parte} hace C falso | PI-3 |
| CD-2 | Factura, horario fijado y jornada de 40 h o más | `CD-1 AND J`, con `J = (V08 en {40 h, 41–48 h, >48 h})` según la matriz de §7.3.1 | PI-3 |
| CD-3 | Contrato con relación de dependencia sin afiliación declarada en el último estado | `(V04 = Contrato con relación de dependencia) AND E1`. **No mide subordinación**: combina modalidad declarada y último estado | PI-2 (complementario a T-03) |
| CD-4 | Afiliación tardía o interrumpida declarada | `E3 OR E4`, con la regla de aplicabilidad de §7.3.2 | PI-1 |
| CD-5 | **Señal de revisión:** descuento de aporte sin afiliación en ningún momento | `(V13 incluye «aporte a seguridad social») AND E2` | Calidad (T-15) |

**Correspondencia de códigos:** Servicios con factura → `invoiced_services`; Contrato con relación de dependencia → `dependent_contract`; En parte → `partial`; 40 h, 41–48 h, >48 h → `h40`, `h41_48`, `h_gt48`; «aporte a seguridad social» → `ss_contribution`.

| Estado de jornada | Valores de V08 | Estado lógico de J | Indicador auxiliar |
|---|---|---|---|
| Satisface | 40 h, 41–48 h, >48 h | V | — |
| No satisface | <20 h, 20–39 h | F | — |
| Variable | Variable | I | **Jornada variable** |
| Desconocida | NS, PNR, OM, AB | I | — |
| No aplicable | NA (solo si MNE-06 la añade) | NAp | — |
| Salto estructural | SE | NAp | — |

| CD-1 \ J | Satisface | No satisface | Variable | Desconocida | No aplicable (NA) | Salto estructural (SE) |
|---|---|---|---|---|---|---|
| V | **V** | F | **I** (con indicador «jornada variable») | I | NAp | NAp |
| F | F | F | F | F | F | F |
| I | I | F | I | I | NAp | NAp |
| NAp | NAp | F | NAp | NAp | NAp | NAp |

MNE-06 **no** añade NA ni regla de salto a V08: las columnas NA y SE siguen siendo hipotéticas y se conservan por completitud. «Jornada variable» es un indicador auxiliar (JV) dentro de los I de CD-2, no un quinto estado; solo se marca con CD-1 V y V08 = `variable`.

| V06a | E3 | E4 | CD-4 | Desglose |
|---|---|---|---|---|
| Sí | V | F | **V** | P1: solo E3 |
| Sí | F | V | **V** | P2: solo E4 |
| Sí | V | V | **V** | P3: E3 y E4 |
| Sí | V | I | **V** | P4: E3 con E4 indeterminado |
| Sí | I | V | **V** | P5: E4 con E3 indeterminado |
| Sí | F | F | F | — |
| Sí | F | I | I | — |
| Sí | I | F | I | — |
| Sí | I | I | I | — |
| No | NAp (SE) | NAp (SE) | NAp | — |
| NS, PNR, OM o AB | NAp (SE) | NAp (SE) | **I** | — |
| Sí | NAp (SE) en E3 o E4 | — | Imposible | Rechazo por RL-04 |
| Distinto de Sí | V, F o I en E3 o E4 | — | Imposible | Rechazo por RL-04 |

`P1 + P2 + P3 + P4 + P5 = CD-4 verdadero`. `N_apl(CD-2) = N_val − NAp(CD-2)`; `N_apl(CD-4) = N_val − (respuestas con V06a = No)`; `N_det(CD) = V + F`. CD-5 no es incoherencia; la única incoherencia lógica es IL-1. V13 con aporte y V05 = No cuando V06a = Sí no es señal.

### 5.4 Reglas de limpieza (protocolo §12.1)

| ID | Condición | Tratamiento |
|---|---|---|
| RL-01 | Sin consentimiento afirmativo de la versión vigente | No se guarda nada (RF-31); evento agregado |
| RL-02 | No elegible por F1 o F2 | No se guarda; evento agregado (§12.3) |
| RL-03 | Versión de instrumento desconocida o retirada | Rechazo |
| RL-04 | Columnas o valores fuera del diccionario; columnas identificativas; violación de saltos (§7.2, regla 5; cantón con lugar no fijo); opciones excluyentes combinadas; cantón fuera de su provincia | Rechazo conforme a RF-33 y MNE-06 |
| RL-05 | Todos los ítems aplicables en NS, PNR, OM o AB | Se conserva y cuenta en `N_val`; no aporta valores sustantivos |
| RL-06 | Incoherencia lógica definida (IL-1) | Se marca, **no se corrige**; incluida en el principal, excluida en SA-01. CD-5 **no** es incoherencia |
| RL-07 | Duplicado técnico: el mismo envío repetido (misma clave de envío generada para ese envío, sin relación con la persona) o la misma fila de un lote importado (huella de lote y posición) | Se conserva una copia; las demás se descartan con traza. Las coincidencias de contenido entre envíos distintos **no** son duplicados (OV-06-07) |
| RL-08 | S1: valor derivado y declarado para la misma variable | Inconsistencia técnica; excluida de los análisis de organización |
| RL-09 | Marca de la revisión antiabuso documentada (CP-17, PP-10) | Se conserva marcada; se excluye **solo** si cumple un criterio aprobado antes de los datos; SA-04 compara |
| RL-10 | Retiro antes del congelamiento (si D-19 lo habilita) | Eliminación de la respuesta y derivados no agregados (RB-21) |
| RL-11 | Registro rotulado `SYN` en una instantánea real | Rechazo |

**Concreción de RL-04 en el diccionario:** (a) código no listado para la variable o etiqueta visible en lugar de código; (b) columna no listada en §2 o identificativa (incluidas V18, V20 y cualquier identificador empresarial en S0); (c) violación de saltos de §3; (d) `none`, NS o PNR combinados en V13; (e) cantón que no pertenece a V02 en la versión de catálogo de M01a; (f) `multi_province` con V17 distinto de `itinerant` o `no_fixed_site`; (g) **[024-B.2.4]** cualquier columna M02 o marca temporal asociada a la respuesta (fecha, hora o semana); (h) **[024-B.2.4]** código de unidad especial (zona 90) en V02 o V16. **RL-07 (OV-06-07):** dos respuestas idénticas de envíos distintos no se eliminan ni se marcan. RL-08 no aplica en S0.

## 6. Geografía laboral

| Situación (V17) | V02 | V16 | V01 |
|---|---|---|---|
| `fixed_site` | Provincia, NS, PNR, OM o AB | Si V02 es provincia: cantón de V02, NS, PNR, OM o AB; si no: SE | Región de V02 o `region_unknown` |
| `remote` | Provincia donde trabaja físicamente la mayor parte del tiempo, NS, PNR, OM o AB | SE | Región de V02 o `region_unknown` |
| `itinerant` | Provincia principal, `multi_province`, NS, PNR, OM o AB | SE | Región, `region_multi` o `region_unknown` |
| `no_fixed_site` | Provincia principal, `multi_province`, NS, PNR, OM o AB | SE | Región, `region_multi` o `region_unknown` |
| PNR | SE | SE | `region_unknown` |
| OM | Provincia, NS, PNR, OM o AB (sin `multi_province`) | SE | Región de V02 o `region_unknown` |
| AB | AB | SE (condición positiva no cumplida, §4.1) | `region_unknown` |

- **No se recogen** domicilios, coordenadas, parroquias ni direcciones; no hay texto libre de ciudad.
- **Pertenencia:** V16 pertenece a V02 en la versión del catálogo vinculada a M01a.
- **Derivación regional:** determinista mediante la tabla regional versionada; **sin región por defecto** para `multi_province`, estados no sustantivos o unidades especiales sin regla (especificación territorial §4).
- **Ubicación especial o no determinada (024-B.2.2, armonizada en 024-B.2.4):** en toda fila de la tabla anterior donde V02 admite «Provincia», admite también `special_or_undetermined`; entonces V16 = SE y V01 = `region_unknown`. Las zonas 90 de la DPA 2026 (`9006` Juval; `9009` con la parroquia Sinaí-Cuchaentza) **no** se ofrecen como provincias ni como cantones; su código nunca se almacena en V02 ni en V16 (RL-04 (h)); la única vía es `special_or_undetermined`, sin asignación a una provincia, cantón o región (especificación territorial §9.2).
- **Inconsistencias de las fuentes (024-B.2.4):** la discrepancia de Sinaí-Cuchaentza, la ausencia de `160167` en una hoja de la DPA y la homonimia «MORONA» (`9009` y `1401`) se documentan en la especificación territorial §9.2; ninguna produce asignaciones territoriales automáticas.
- **Geografías equivalentes:** estructurales (catálogo) y dinámicas (por tabla), según la especificación territorial §5.

## 7. Privacidad y minimización

### 7.1 Necesidad de cada variable

| Variable | Necesidad (pregunta o regla que la exige) | Sin ella |
|---|---|---|
| V17 | Control de V02 y V16; evita domicilios | No podría excluirse el cantón en remotos |
| V02 | PI-5 (T-12); derivación de V01 | Sin región ni provincia |
| V16 | PI-5 excepcional (T-13) | Se perdería T-13; candidata a reducción por PA-23 |
| V01 | PI-2, PI-5 (T-07, T-08) | Sin nivel de divulgación por defecto |
| V03 | PI-2 (T-04) | Sin contexto sectorial |
| V04 | PI-2, PI-3, HE-1, CD-1, CD-3 | Núcleo del estudio |
| V10, V11 | CD-1, CD-2 (PI-3) | Sin PI-3 |
| V07 | HE-2 (T-09) | Sin HE-2 |
| V08 | CD-2 (PI-3), PI-2 (T-05) | Sin CD-2 |
| V05, V06a–c | PI-1, E1 a E4, CD-3 a CD-5 | Sin resultado principal |
| V09 | PI-2 (T-06) | Sin contexto de ingreso |
| V12 | HE-3 (T-10) | Sin HE-3 |
| V13 | CD-5 (T-15) | Sin señal de calidad |
| V14_nn | Objetivo general; HE-4; T-11 | Sin beneficios declarados. Ninguna PI la cruza: **solo** se conservan los ítems con justificación y trazabilidad científica documentadas, sujetos a revisión jurídica (decisión 3 de 024-B.2.4) |
| M01a, M01b | RF-29, RF-31, RF-41 | Sin reproducibilidad |
| M02 | **Excluida** (decisión 2 de 024-B.2.4): ninguna PI ni tabla T la usa | — |

### 7.2 Riesgos

| Riesgo | Combinación o mecanismo | Control |
|---|---|---|
| Reidentificación | V16 o V02 × V03 × V09 × V07, en territorios o actividades pequeñas | Tablas preregistradas de una variable de agrupación; cantón solo en T-13; colapsos preregistrados; acceso a microdatos restringido (RNF-17) |
| Reconstrucción por diferencia | Cantón, provincia, región y total; geografías equivalentes; publicaciones sucesivas | Supresión complementaria; equivalencias como una sola celda |
| Divulgación de atributos | Grupo homogéneo en V05 u otra variable sensible | Agregación o supresión aunque `n ≥ 10` (PA-23) |
| Represalias | Hogares como empleadores (`act_g11`, posible trabajo doméstico), `paid_internship`, actividades pequeñas en un territorio | Nivel superior; regla V03-AGG (§11.2.1); ninguna tabla por organización ni por hogar |
| Domicilio indirecto | `remote` con V02 | Sin cantón; riesgo residual provincial; PP-13 ratificada en 024-B.2.2 (V02 opcional para `remote`, sin domicilio), sujeta a PA-23 |
| Temporalidad | Marcas temporales por respuesta | M02 excluida; ninguna fecha, hora ni semana por respuesta (RL-04 (g)) |
| Vínculo entre dominios | Claves compartidas con DIKE | Ninguna clave común; K01 aleatorio; sin referencias a expedientes (RF-35, RB-12) |

`k = 10` es condición **necesaria, pero no suficiente**. No se promete anonimato.

## 8. Contadores agregados de participación (OV-05-08)

Contadores enteros, incrementados de forma atómica, **por versión del instrumento** (M01a). **No** se crean registros individuales por evento, ni se enlazan con respuestas, ni llevan marca temporal, IP o datos del dispositivo. Los canales solo se cuentan en agregado (PP-04, ratificada en 024-B.2.2), y solo para aperturas.

| ID | Contador | Evento | Unidad | Regla de incremento | Denominador o uso |
|---|---|---|---|---|---|
| CNT-01 | `info_opened` | Carga de la hoja de información | Evento (no persona; las recargas cuentan) | +1 por carga, solo si puede contarse sin identificar; si no, «no disponible» | Ninguno; descriptivo |
| CNT-01c | `info_opened_by_channel` | Igual, por canal `CH-nn` | Evento | Activo (PP-04 ratificada) | Descriptivo |
| CNT-02 | `consent_accepted` | «Acepto participar» | Evento | +1 por aceptación | Base de CNT-04 y CNT-05 |
| CNT-03 | `consent_declined` | «No acepto» | Evento | +1 por rechazo explícito | Tasa descriptiva `CNT-03 / (CNT-02 + CNT-03)` |
| CNT-04 | `ended_by_f1` | Terminación por F1 | Evento | +1; nada se guarda | Sobre CNT-02 |
| CNT-05 | `ended_by_f2` | Terminación por F2 | Evento | +1; nada se guarda | Sobre CNT-02 |
| CNT-06 | `responses_saved` (`C_g`) | Envío admitido y almacenado | Respuesta | +1 en la misma operación atómica que el guardado (PA′-2) | Magnitud de parada (máximo 500) |
| CNT-07 | `duplicates_pre_save` | Envío con clave ya registrada | Envío | +1; no se guarda; CNT-06 no cambia | Descriptivo |
| CNT-08 | `duplicates_post_save` | Duplicado técnico detectado en la limpieza | Respuesta | +1; CNT-06 no cambia (PA′-7) | Descriptivo |
| CNT-09 | `rejected_rl03_rl04` | Rechazo por RL-03 o RL-04 | Envío o fila | +1 | Descriptivo |
| CNT-10 | `withdrawals` | Retiro antes del congelamiento | Respuesta | +1 solo si D-19 lo habilita; CNT-06 no cambia | Descriptivo |
| CNT-11 | `rejected_after_limit` | Envío tras `C_g = 500` | Envío | +1; nada se guarda | Descriptivo |
| CNT-12 | `rejected_after_deadline` | Envío tras el día 56 | Envío | +1; nada se guarda | Descriptivo |
| CNT-13 | `batches_rejected_capacity` | Lote que excede la capacidad restante | Lote | +1; ninguna fila se guarda | Descriptivo |
| CNT-14 | `responses_valid` (`N_val`) | Cálculo sobre la instantánea | Respuesta | Recuento tras RL-01 a RL-11 | Base de análisis |
| CNT-15 | `useful_by_outcome` (`U(Y)`) | Cálculo sobre la instantánea | Respuesta | Un valor por resultado: E1, E3, E4, CD-1 y CD-4 (T-14) | Describe la base útil |

**Interpretación.** La diferencia CNT-02 − CNT-06 **no** mide exclusivamente abandonos: incluye terminaciones por filtros, envíos rechazados por cierre y abandonos sin envío, entre otros. No se atribuye a causas individuales. Los contadores se divulgan en T-14 bajo las reglas de divulgación; con `N_val = 0` siguen siendo válidos.

## 9. Variantes

| Elemento | S0 (ratificada) | S1 (condicionada) |
|---|---|---|
| Modalidades | Solo 3 | 1 y 3; 2 deshabilitada |
| V18, V20, P18, PAR | Excluidas; su presencia provoca rechazo (RL-04) | Definición en MNE-06 al habilitar S1 (OV-06-12 a OV-06-14) |
| RL-08, Q03 | No aplican | Aplican |
| T-16, SA-06 | No existen | Existen |
| Catálogo empresarial y selector | No se desarrollan | Condicionados a D-32, D-37, D-41 y sus ADR |

## 10. Trazabilidad

### 10.1 Tablas de MNE-05 → insumos del diccionario

| Tabla | Insumos | ¿Todos definidos? |
|---|---|---|
| T-01 | Todas las variables de §2.1 con sus estados | Sí (V03 fijada; V09 con múltiplos exactos del SBU, D-28; V14_nn pendiente de MNE-07) |
| T-02 | V05, V06a, V06b, V06c | Sí |
| T-03 | V05, V04 | Sí |
| T-04 | V05, V03 | Sí (12 grupos, §11.2) |
| T-05 | V05, V08 | Sí |
| T-06 | V05, V09 | Sí; valor y año del SBU de R1 por verificar y congelar antes del piloto (D-28) |
| T-07 | V05, V04, V01 | Sí (4 regiones verificadas) |
| T-08 | V04, V10, V11, V08, V05, V06a–c; JV; P1–P5 | Sí |
| T-09 | V06a–c, V07, G07 | Sí |
| T-10 | V05, V12, G12 | Sí |
| T-11 | Estados de todos los ítems; m(v) | Sí |
| T-12 | V05, V04, V02 | Sí, con catálogo pendiente |
| T-13 | V05, V16, V17 | Sí, con catálogo pendiente |
| T-14 | CNT-01 a CNT-15 | Sí |
| T-15 | Q01, Q02, V13, V06a (CD-5) | Sí; Q02 depende de PP-10 |
| T-16 | Reservada a S1 | No aplica a S0 |

### 10.2 Variable → requisitos y análisis

| Variable | RF | OV | PI / HE | Análisis | Tablas |
|---|---|---|---|---|---|
| V17 | RF-30 | OV-06-01, OV-06-03 | PI-5 | AD-01, AD-06 | T-01, T-13 |
| V02 | RF-30 | OV-06-01, OV-06-04, OV-06-05 | PI-5 | AD-06 | T-01, T-12 |
| V16 | RF-30 | OV-06-01, OV-06-03, OV-06-04, OV-06-06 | PI-5 | AD-06 | T-13 |
| V01 | RF-30 | OV-06-02, OV-06-05 | PI-2, PI-5 | AD-03, AD-06 | T-07, T-08 |
| V03 | RF-30 | OV-06-14 (S1) | PI-2 | AD-03 | T-04 |
| V04 | RF-30 | OV-07-11 | PI-2, PI-3, PI-5; HE-1, HE-4 | AD-03, AD-04, AE-1 | T-03, T-07, T-08, T-11, T-12 |
| V10, V11 | RF-30 | — | PI-3 | AD-04 | T-08 |
| V07 | RF-30 | OV-06-08 | HE-2, HE-4 | AE-2, AE-4 | T-09, T-11 |
| V08 | RF-30 | — | PI-2, PI-3; HE-4 | AD-03, AD-04 | T-05, T-08, T-11 |
| V05 | RF-30 | OV-05-02, OV-06-08 | PI-1, PI-2, PI-5; HE-1, HE-3 | AD-02, AD-03, AD-06 | T-02 a T-07, T-10, T-12, T-13 |
| V06a–c | RF-30 | OV-05-02, OV-07-06 | PI-1; HE-2, HE-4 | AD-02, AE-2 | T-02, T-08, T-09, T-11 |
| V09 | RF-30 | OV-06-08, OV-06-11 | PI-2 | AD-03 | T-06 |
| V12 | RF-30 | OV-06-08 | HE-3 | AE-3 | T-10 |
| V13 | RF-30 | OV-07-06 | Calidad | AD-07 | T-15 |
| V14_nn | RF-30 | OV-07-11 | OG; HE-4 | AD-01, AE-4 | T-01, T-11 |
| M01a, M01b | RF-29, RF-31, RF-41 | OV-07-07 | — | — | Manifiesto |
| CNT-01 a CNT-15 | RF-41 | OV-05-08 | OE-6 | AD-08 | T-14 |

## Anexo A. Comprobaciones documentales con casos sintéticos

**Naturaleza.** Cotejos **de escritorio** de la sesión redactora: se aplican las reglas de este diccionario a entradas sintéticas `SYN` y se compara con el resultado esperado. **No** son pruebas de software, validación funcional ni revisión independiente. El catálogo usado es el sintético de la especificación territorial §8.

| ID | Grupo | Entradas sintéticas | Regla | Esperado | Estado |
|---|---|---|---|---|---|
| DD-01 | Categorías | `SYN-DD-01`: V04 = `paid_internship` | §3 V04 | Válido | Conforme |
| DD-02 | Categorías | `SYN-DD-02`: V04 almacena la etiqueta «Servicios con factura» | §1; RL-04 (a) | Rechazo | Conforme |
| DD-03 | Categorías | `SYN-DD-03`: V05 = `maybe` | RL-04 (a) | Rechazo | Conforme |
| DD-04 | Cardinalidad | `SYN-DD-04`: V13 = {`ss_contribution`, `other_explained`} | §3 V13 | Válido (2 códigos) | Conforme |
| DD-05 | Cardinalidad | `SYN-DD-05`: V13 = {`none`, `ss_contribution`} | RL-04 (d) | Rechazo | Conforme |
| DD-06 | Cardinalidad | `SYN-DD-06`: V13 = {NS, `other_explained`} | RL-04 (d) | Rechazo | Conforme |
| DD-07 | Tipos | `SYN-DD-07`: código territorial almacenado como número, sin el prefijo y ceros del original | §1; especificación territorial §3 | Rechazo | Conforme |
| DD-08 **[corregido 024-B.2.4]** | Tipos | `SYN-DD-08`: respuesta con columna M02 = `2026-W51` | §2.1 (M02 excluida); RL-04 (g) | Rechazo | Conforme |
| DD-09 **[corregido 024-B.2.4]** | Tipos | `SYN-DD-09`: respuesta con una fecha `2026-12-16` en cualquier columna | RL-04 (g) | Rechazo | Conforme |
| DD-10 | Saltos | `SYN-DD-10`: V17 = `remote`, V02 = `SYN-P01`, V16 = `SYN-P01-C01` | RL-04 (c) | Rechazo | Conforme |
| DD-11 | Saltos | `SYN-DD-11`: V17 = `fixed_site`, V02 = `SYN-P01`, V16 = SE | §2.1; RL-04 (c) | Rechazo (correspondía presentar V16; si no se alcanzó, AB) | Conforme |
| DD-12 | Saltos | `SYN-DD-12`: V17 = PNR | §6 | V02 = SE, V16 = SE, V01 = `region_unknown` | Conforme |
| DD-13 | Saltos | `SYN-DD-13`: V06a = `no`, V06b = `from_start` | RL-04 (c) | Rechazo | Conforme |
| DD-14 | Saltos | `SYN-DD-14`: V06a = `yes`, V06b = SE | RL-04 (c) | Rechazo | Conforme |
| DD-15 | Saltos | `SYN-DD-15`: V17 = `fixed_site`, V02 = `multi_province` | RL-04 (f) | Rechazo | Conforme |
| DD-16 | Territorio | `SYN-DD-16`: V02 = `SYN-P02`, V16 = `SYN-P01-C03` | RL-04 (e) | Rechazo | Conforme |
| DD-17 | Territorio | `SYN-DD-17`: V16 = `SYN-P01-C09` (no existe en `SYN-CAT-v1`) | RL-04 (e) | Rechazo | Conforme |
| DD-18 | Territorio | `SYN-DD-18`: V02 = `SYN-P05` (única provincia de `SYN-R4`) | §6; especificación §5 | V01 = `SYN-R4`; equivalencia estructural registrada | Conforme |
| DD-19 **[corregido 024-B.2.4]** | Territorio | `SYN-DD-19`: V02 almacena `SYN-ZND-01` (código de unidad especial no seleccionable) | §3 V02; RL-04 (h); esp. §2.2 | Rechazo: una ubicación especial solo se declara con `special_or_undetermined` (DD-40) | Conforme |
| DD-20 | Territorio | `SYN-DD-20`: respuesta con `SYN-P01-C02`, fusionado en `SYN-P01-C01` en `SYN-CAT-v2` | Especificación §4 | La respuesta conserva el código de v1; la correspondencia se aplica en el análisis sin reescribir | Conforme |
| DD-21 | Estados | `SYN-DD-21`: envío anticipado tras presentar V09 sin respuesta; V12 a V14 no alcanzados | §4 | V09 = OM; V12, V13 y V14_nn = AB | Conforme |
| DD-22 | Estados | `SYN-DD-22`: abandono sin envío tras aceptar el consentimiento | §4; §8 | Nada se guarda; CNT-02 +1; CNT-06 sin cambio | Conforme |
| DD-23 | Estados | `SYN-DD-23`: V12 = NA | §3 V12 | Fuera de `N_apl(V12)`; en T-10, nota | Conforme |
| DD-24 | Configuraciones | `SYN-DD-24` (oráculo A-01): V04 = `invoiced_services`, V10 = `yes`, V11 = `yes`, V08 = `h41_48` | §5.3 | CD-1 V; CD-2 V | Conforme |
| DD-25 | Configuraciones | `SYN-DD-25` (oráculo A-03): CD-1 V; V08 = `variable` | §5.3 | CD-2 I con JV | Conforme |
| DD-26 | Configuraciones | `SYN-DD-26` (oráculo B-04): V06a = `yes`, V06b = `after_start`, V06c = NS | §5.3 | CD-4 V; P4 | Conforme |
| DD-27 | Configuraciones | `SYN-DD-27`: V13 = {`ss_contribution`}, V06a = `no` | §5.3; D13 | CD-5 V (señal, no incoherencia) | Conforme |
| DD-28 | Configuraciones | `SYN-DD-28`: V05 = `yes`, V06a = `no` | §5.2 | IL-1; Q01 marcada; SA-01 la excluye | Conforme |
| DD-29 | Denominadores | `SYN-DD-29`: instantánea vacía | §4 | Tasas n.c.; CNT siguen válidos | Conforme |
| DD-30 | Denominadores | `SYN-DD-30` (oráculo A.3 del protocolo): V05 Sí 61, No 29, NS 14, PNR 9, OM 5, AB 2 | §4 | `N_apl = 120`; `N_sus = 90`; E1 = 29/120 | Conforme |
| DD-31 | Contadores | `SYN-DD-31`: consentimiento aceptado y terminación por F2 | §8 | CNT-02 +1; CNT-05 +1; nada se guarda | Conforme |
| DD-32 | Contadores | `SYN-DD-32`: reenvío con la misma K02 | §8 | CNT-07 +1; CNT-06 sin cambio | Conforme |
| DD-33 | Contadores | `SYN-DD-33`: envío con `C_g = 500` | §8 | CNT-11 +1; nada se guarda | Conforme |
| DD-34 | Contadores | `SYN-DD-34`: lote de 30 filas con capacidad 20 | §8 | CNT-13 +1; CNT-06 sin cambio | Conforme |
| DD-35 | Contadores | `SYN-DD-35`: retiro tras alcanzar el límite (si D-19) | §8 | CNT-10 +1; CNT-06 sigue en 500 | Conforme |
| DD-36 | Variantes | `SYN-DD-36`: respuesta S0 con columna V18 | §9; RL-04 (b) | Rechazo | Conforme |
| DD-37 | Variantes | `SYN-DD-37`: lote S0 con columna de RUC empresarial | RL-04 (b) | Rechazo del lote completo | Conforme |
| DD-38 | Trazabilidad | T-01 a T-15 frente a §10.1 | §10.1 | Todas con insumos definidos; T-16 solo S1 | Conforme |
| DD-39 **[actualizado 024-B.2.4]** | Necesidad | Cada variable de §2.1 frente a §7.1 | §7.1 | Todas justificadas; M02 excluida y V14_nn limitada a ítems con trazabilidad (decisiones 2 y 3 de 024-B.2.4) | Conforme |
| DD-40 **[024-B.2.2]** | Territorio | `SYN-DD-40`: V17 = `fixed_site`, V02 = `special_or_undetermined` | §6; esp. §9.2 | V16 = SE; V01 = `region_unknown`; no equivale a NS, NA ni PNR | Conforme |
| DD-41 **[024-B.2.2]** | Territorio | `SYN-DD-41`: V02 = provincia sintética de la región con una sola provincia | V01; esp. §9.4 | V01 = región; región y provincia tratadas como una sola celda | Conforme |
| DD-42 **[024-B.2.2; corregido 024-B.2.4]** | Actividad | `SYN-DD-42`: V03 = `act_g11` | V03; §11.2 | Válido; se interpreta solo como lugar de trabajo declarado en un hogar que actúa como empleador; **no** como categoría jurídica de trabajo doméstico ni como actividad registrada | Conforme |
| DD-43 **[024-B.2.2]** | Actividad | Tabla V03-G frente a las 21 secciones A–U | §11.2 | Cobertura total; cada sección en un solo grupo; 12 grupos no vacíos | Conforme |
| DD-44 **[024-B.2.2]** | Remuneración | `SYN-DD-44`: V09 = `p1` en instrumento con referencia SBU sintética 2026 | V09; §11.3 | Válido; ninguna marca de infracción ni importe guardado | Conforme |
| DD-45 **[024-B.2.2]** | Remuneración | Respuestas de dos versiones de M01a con años de SBU distintos agregadas como una sola banda | V09 (versionado) | Rechazo de la agregación sin regla de comparabilidad versionada | Conforme |
| DD-46 **[024-B.2.2]** | Territorio | `SYN-DD-46`: alias de búsqueda elegido almacenado junto a V16 | V16; esp. §2.6 | Rechazo (RL-04 (b)): solo se guarda el código de cantón | Conforme |
| DD-47 **[024-B.2.4]** | No inferencia | `SYN-DD-47`: V03 = `act_g11`, V04 = `invoiced_services`, V10 = `yes`, V11 = `no` | V03 (no inferencia); §5.3 | Válido. V04 se conserva; ninguna regla deduce modalidad, régimen ni relación laboral desde V03; CD-1 = F (componente C falso por V11); ninguna marca | Conforme |
| DD-48 **[024-B.2.4]** | No inferencia | `SYN-DD-48`: V03 = `act_g11`, V04 = NS, V05 = NS | V03 (no inferencia); §4 | V04 y V05 conservan NS; ningún valor se imputa a partir de V03; E1 = I | Conforme |
| DD-49 **[024-B.2.4]** | Estados | `SYN-DD-49`: envío anticipado antes de V06a | §4.1 | V06a = AB; V06b = SE; V06c = SE; E3 y E4 = NAp; CD-4 = I (coincide con protocolo §7.3.2) | Conforme |
| DD-50 **[024-B.2.4]** | Estados | `SYN-DD-50`: envío anticipado antes de V17 | §4.1; §6 | V17 = AB; V02 = AB; V16 = SE; V01 = `region_unknown` | Conforme |
| DD-51 **[024-B.2.4]** | Estados | `SYN-DD-51`: V17 = `fixed_site`; envío anticipado antes de V02 | §4.1 | V02 = AB; V16 = SE (condición positiva no cumplida) | Conforme |
| DD-52 **[024-B.2.4]** | Estados | `SYN-DD-52`: V17 = `fixed_site`, V02 = `SYN-P01`; envío anticipado antes de V16 | §4.1 | V16 = AB; dentro de `N_apl(V16)` | Conforme |
| DD-53 **[024-B.2.4]** | Estados | `SYN-DD-53`: V17 = OM; envío anticipado antes de V02 | §4.1 | V02 = AB (condición de exclusión cumplida); V16 = SE | Conforme |
| DD-54 **[024-B.2.4]** | Estados | `SYN-DD-54`: V06a = `yes`; envío anticipado antes de V06b | §4.1 | V06b = AB; V06c = AB; E3 = I; E4 = I; CD-4 = I; ambas dentro de `N_apl(V06b)` y `N_apl(V06c)` | Conforme |
| DD-55 **[024-B.2.4]** | Territorio | `SYN-DD-55`: V17 = `fixed_site`, V02 = `SYN-P01`, V16 = `SYN-ZND-01` | RL-04 (e), (h) | Rechazo: la unidad especial no es cantón seleccionable ni pertenece a `SYN-P01` | Conforme |
| DD-56 **[024-B.2.4]** | Agregación V03 | Bases sintéticas de T-04 por grupo: `act_g01` 40, `act_g02` 35, `act_g03` 22, `act_g04` 60, `act_g05` 25, `act_g06` 30, `act_g07` 28, `act_g08` 21, `act_g09` 24, `act_g10` 26, `act_g11` 8, `act_g12` 23 | §11.2.1 (V03-AGG, propuesta PP-14) | N0 no cumple (`act_g11` = 8 < 20). N1: {`act_g11`, `act_g12`} = 31 y demás pares ≥ 20 → se aplica N1 a toda la tabla | Conforme |
| DD-57 **[024-B.2.4]** | Agregación V03 | Dos instantáneas `SYN` con las mismas bases por grupo que DD-56 y distribuciones de E1 distintas (en una, todas `no`; en otra, todas `yes`) | §11.2.1 | Mismo nivel (N1) en ambas: la regla solo usa bases de fila, nunca valores del resultado | Conforme |
| DD-58 **[024-B.2.4]** | Remuneración | Límites de V09 con la referencia sintética R0 (SBU = 482): importes 481, 482, 722, 723, 1 445, 1 446 | V09; §11.3 (múltiplos exactos) | `p1`, `p2`, `p2`, `p3`, `p4`, `p5`; bandas exhaustivas y sin solapamientos; solo se guarda la banda | Conforme |

### A.1 Reutilización de los 81 oráculos de MNE-05

| Grupo (protocolo, anexo C) | Casos | Uso en MNE-06 | Reproducible con los códigos del diccionario |
|---|---|---|---|
| A — CD-2 | A-01 a A-21 (21) | §5.3; DD-24, DD-25 | Sí: los valores de V04, V10, V11 y V08 tienen código en §3 |
| B — CD-4 | B-01 a B-14 (14) | §5.3; DD-26 | Sí: V06a–c codificadas |
| C — Denominadores | C-01 a C-12 (12) | §4; DD-21 a DD-23, DD-29 | Sí |
| D — Sensibilidad y expectativas | D-01 a D-15 (15) | §4, §5.1; D-14 sigue siendo oráculo de la regla de comparabilidad, aunque con NS en V07 el diccionario permite usar `m(v)` | Sí |
| E — Regla de parada | E-01 a E-11 (11) | §8; DD-32 a DD-35 | Sí: CNT-06, CNT-07, CNT-08, CNT-10, CNT-11, CNT-12, CNT-13 |
| F — Correspondencia | F-01 a F-08 (8) | §10 | Sí |

**Total:** 81 oráculos heredados y 58 casos propios de MNE-06 (DD-01 a DD-58): 46 de 024-B.2 y 024-B.2.2, de los cuales 5 se corrigieron o actualizaron en 024-B.2.4 (DD-08, DD-09, DD-19, DD-39 y DD-42), y 12 nuevos de 024-B.2.4 (DD-47 a DD-58).

## 11. Consolidación con fuentes y decisiones del responsable (PROMPT 024-B.2.2)

### 11.1 Decisiones incorporadas

| Decisión | Contenido | Efecto en el diccionario |
|---|---|---|
| PP-04 ratificada | Solo conteos agregados de aperturas por canal | CNT-01c activo; sin canal por respuesta |
| PP-05 ratificada | Sin indicador de pluriempleo | Ninguna variable añadida |
| PP-06 ratificada | V11 y V08 como indicadores descriptivos | Sin conclusión jurídica sobre subordinación |
| PP-13 ratificada | V02 opcional para `remote`, sin domicilio | Sujeta a PA-23 (MNE-10) |
| NS en V07 | Autorizado | Ficha V07 |
| Regiones | Fuentes INEC autorizadas (Boletín Censo 2022; GAD Provinciales 2025) | V01 con 4 regiones verificadas |
| Unidades 90 | Opción «ubicación especial o no determinada», sin resolver la discrepancia DPA/CGE | V02 `special_or_undetermined` |
| Búsqueda territorial | Nombres oficiales y cabeceras como alias; normalización solo para buscar | V16, ayuda de búsqueda |
| V03 | CIIU 4.1 V2 con agrupación THEMIS de 12 grupos | §11.2 |
| D-28 | USD con SBU versionado; 482 como referencia sintética 2026 | §11.3 |

**Decisiones del responsable de 024-B.2.4** (transcripción literal en el [registro OV-06](MNEMOSYNE-MNE-06-OBSERVATIONS-COMPLIANCE.md), §4; solo para el diseño documental R0):

| N.º | Decisión | Efecto en el diccionario |
|---|---|---|
| 1 | D-28: múltiplos exactos del SBU como fundamento de las bandas; valor y año definitivos de R1 verificados y congelados antes del piloto | V09; §11.3 (la variante redondeada queda descartada) |
| 2 | Excluir M02 de las futuras respuestas científicas | §2.1, §2.4, ficha M01; RL-04 (g); DD-08, DD-09 |
| 3 | Conservar solo los ítems V14_nn con justificación y trazabilidad científica, sujetos a revisión jurídica | Ficha V14_nn; §7.1; §11.4 |
| 4 | Mantener S0 como variante básica | §2.4, §9 sin cambios |
| 5 | Mantener los 12 grupos de actividad económica con las correcciones indicadas | §3 V03; §11.2 |
| 6 | Mantener provincia y cantón como campos opcionales | V02, V16 sin cambios |
| 7 | `k = 10` como condición necesaria, pero no suficiente, de divulgación | §3, §7.2 sin cambios |
| 8 | Conservar originales y derivados de los catálogos fuera del repositorio público hasta verificar su reutilización | Especificación territorial §9.1 |

**Siguen pendientes:** PP-10, PP-11, PP-12 y la nueva propuesta PP-14 (V03-AGG, §11.2.1); IR-A1 y HR-A2 (hasta MNE-07); valor y año del SBU de R1 (antes del piloto); lista de V14 (revisión jurídica, MNE-07); revisión experta de V04; condiciones de reutilización de las fuentes INEC.

### 11.2 Tabla V03-G — Agrupación THEMIS de la CIIU 4.1 V2

Agrupación **propia de THEMIS**, autorizada por el responsable; **no es una clasificación oficial del INEC**. Los nombres de sección se verificaron contra `ciiu 4.1 v2.xlsx` (nivel 1, 21 secciones; la versión 2 recodifica 70 códigos respecto de 4.1, sin alterar las letras de sección).

| Código | Secciones CIIU 4.1 V2 | Alcance (resumen de los nombres oficiales) |
|---|---|---|
| `act_g01` | A | Agricultura, ganadería, silvicultura y pesca |
| `act_g02` | B, C, D, E | Minas y canteras; manufactura; electricidad, gas, vapor y aire acondicionado; agua, alcantarillado, desechos y saneamiento |
| `act_g03` | F | Construcción |
| `act_g04` | G | Comercio al por mayor y al por menor; reparación de vehículos |
| `act_g05` | H, J | Transporte y almacenamiento; información y comunicación |
| `act_g06` | I | Alojamiento y servicio de comidas |
| `act_g07` | K, L, M, N | Financieras y seguros; inmobiliarias; profesionales, científicas y técnicas; servicios administrativos y de apoyo |
| `act_g08` | O | Administración pública y defensa; seguridad social de afiliación obligatoria |
| `act_g09` | P | Enseñanza |
| `act_g10` | Q | Salud humana y asistencia social |
| `act_g11` | T | Actividades de los hogares como empleadores; actividades no diferenciadas de los hogares como productores de bienes y servicios para uso propio |
| `act_g12` | R, S, U | Artes, entretenimiento y recreación; otras actividades de servicios; organizaciones extraterritoriales |

Cobertura: 21 de 21 secciones; ninguna duplicada; 12 grupos no vacíos (CHK-C01 a CHK-C04). Los identificadores son estables: una reagrupación futura crea códigos nuevos. V03 sigue siendo declarativa y distinta de la actividad registrada de una organización (RB-23; OV-06-14). Las etiquetas visibles las fija MNE-07. **Corrección de 024-B.2.4:** `act_g11` describe el lugar de trabajo declarado (un hogar), no la categoría jurídica de trabajo doméstico remunerado ni su régimen; ver la ficha de V03 y DD-47, DD-48.

#### 11.2.1 Regla de agregación V03-AGG (propuesta PP-14, pendiente de ratificación antes del depósito)

Regla jerárquica **fija y preregistrable** para T-04, la única tabla que usa V03. Evita reagrupaciones oportunistas según los resultados.

| Nivel | Grupos publicados |
|---|---|
| N0 | Los 12 grupos `act_g01` … `act_g12` |
| N1 | {`act_g01`}; {`act_g02`, `act_g03`}; {`act_g04`, `act_g06`}; {`act_g05`, `act_g07`}; {`act_g08`}; {`act_g09`, `act_g10`}; {`act_g11`, `act_g12`} |
| N2 | {`act_g01`, `act_g02`, `act_g03`}; {`act_g04`, `act_g05`, `act_g06`, `act_g07`}; {`act_g08`, `act_g09`, `act_g10`}; {`act_g11`, `act_g12`} |
| N3 | Sin desagregación por V03 (solo total nacional) |

**Procedimiento:**

1. Se calcula la base de cada fila sustantiva, `N_apl(V05; V03 = grupo)`, en la instantánea congelada.
2. Se elige el **primer** nivel (N0 → N3) en el que **todas** las filas sustantivas tienen base ≥ 20 (`2k`, propuesta). La fila «V03 sin valor sustantivo» no interviene en la elección y sigue las reglas ordinarias de supresión.
3. El nivel elegido se aplica a **toda** la tabla, nunca a filas sueltas.
4. La elección usa **solo** las bases de fila; nunca los recuentos ni las proporciones de E1, ni la divulgabilidad de sus celdas.
5. Después se aplican las reglas ordinarias de divulgación (supresión primaria y complementaria, atributos y represalias; protocolo §15.2). En particular, `act_g11` nunca se publica por debajo del nivel nacional.
6. Cualquier otra agrupación de V03 es exploración posterior no preregistrada (protocolo §13.6).

El umbral 20 es metodológico (permite que una fila contenga, al menos en principio, una celda y su complemento con `n ≥ 10`) y no sustituye `k = 10`. Casos DD-56 y DD-57.

### 11.3 D-28 — Rangos de remuneración (múltiplos exactos, autorizados para R0 en 024-B.2.4)

| Banda | Múltiplo del SBU | USD con referencia sintética R0 (SBU 2026 = 482) |
|---|---|---|
| `p1` | < 1 | < 482 |
| `p2` | 1 – < 1,5 | 482 – < 723 |
| `p3` | 1,5 – < 2 | 723 – < 964 |
| `p4` | 2 – < 3 | 964 – < 1 446 |
| `p5` | ≥ 3 | ≥ 1 446 |

**Decisión (024-B.2.4).** El responsable autorizó los múltiplos exactos del SBU como fundamento de las bandas. El valor y el año definitivos de R1 deben verificarse en fuente oficial y congelarse antes del piloto. La variante redondeada (500, 750, 1 000, 1 500) analizada en 024-B.2.2 queda **descartada** y se conserva aquí solo como antecedente.

**Fuente del valor:** Acuerdo Ministerial MDT-2025-195 (SBU 2026 = USD 482,00 desde el 1 de enero de 2026; publicación en Registro Oficial pendiente de verificación). El Decreto Ejecutivo 538 solo dispone tramitar USD 500 para 2027 mediante un acuerdo futuro; **no** se usa como definitivo.

**Justificación de los múltiplos exactos:** (a) el límite inferior de `p2` coincide con el SBU vigente y permite contar «por debajo del SBU» sin calcular importes; (b) la anchura creciente reduce celdas pequeñas en ingresos altos; (c) el colapso preregistrado {`p1`}, {`p2`,`p3`}, {`p4`,`p5`} se mantiene; (d) la definición en múltiplos facilita comparar versiones con años distintos.

**Consecuencias:** importes no redondeados en pantalla (723, 964, 1 446), cuya presentación comprensible corresponde a MNE-07 y a la fase cognitiva; la variante redondeada descartada habría desplazado los límites respecto del SBU (482–499 en `p1`). El año y los límites se fijan antes de congelar el instrumento R1; un cambio de SBU (p. ej., 2027) exige una versión nueva de M01a y una regla de comparabilidad preregistrada (DD-45); ninguna banda se interpreta como infracción. La definición bruta o líquida de la remuneración se fija con la redacción en MNE-07.

### 11.4 Necesidad de V14_nn y M02 (resuelta en 024-B.2.4)

| Elemento | Uso analítico | Riesgo | Decisión del responsable |
|---|---|---|---|
| V14_nn | HE-4 (indicador `m(v)`); T-11; objetivo general | Bajo | **Conservar únicamente** los ítems con justificación y trazabilidad científica documentadas, sujetos a revisión jurídica; MNE-07 fija la lista y excluye los demás antes del congelamiento |
| M02 | Ninguna tabla T ni PI la usa | Medio (temporalidad) | **Excluida** de las futuras respuestas científicas; el control de campañas y de versiones se apoya en M01a y en los contadores agregados |

## Anexo B. Correcciones de 024-B.2.4

Hallazgos de la revisión independiente 024-B.2.3 (**APROBADO CON CORRECCIONES**), según la solicitud de 024-B.2.4; el informe no está versionado. Detalle y estado en el [registro OV-06](MNEMOSYNE-MNE-06-OBSERVATIONS-COMPLIANCE.md), §3.

| Hallazgo | Corrección en este diccionario | Ubicación |
|---|---|---|
| H-01 Actividad económica | `act_g11` = lugar de trabajo declarado en un hogar empleador; sin inferir trabajo doméstico como categoría jurídica, régimen ni modalidad | §3 V03; §7.2; §11.2; DD-42, DD-47, DD-48 |
| H-02 Catálogo territorial | Referencias a la especificación territorial §9.2; homonimia «MORONA» en la ayuda de búsqueda; sin asignaciones automáticas | §3 V16; §6 |
| H-03 Estados de respuesta | Regla SE/AB por condición de presentación, contrastada con el protocolo cerrado | §4.1; §6; DD-49 a DD-54 |
| H-04 Unidades especiales | Zonas 90 nunca en V02 ni V16; solo `special_or_undetermined`; DD-19 armonizado | §3 V02, V16; §5.4 (h); §6; DD-19, DD-55 |
| H-06 Huellas | Huella completa de la CIIU en la ficha de V03; huellas de todas las fuentes en la especificación territorial §9.1 | §3 V03 |
| H-08 Correspondencias | `R1`–`R4` ↔ `region_*`; `V03_Gnn` ↔ `act_gnn` | §3 V01, V03; especificación §9.6 |
| H-09 Referencias desfasadas | Estados de D-28, M02 y V14_nn; DD-08, DD-09 | §2, §3, §7, §10, §11 |
| H-11 Agrupación de V03 | Regla V03-AGG (propuesta PP-14) | §11.2.1; DD-56, DD-57 |
| Decisiones 024-B.2.4 | D-28 (múltiplos exactos); M02 excluida; V14_nn con trazabilidad | §2, §3, §11; DD-58 |

H-05, H-07 y H-10 se corrigen en la especificación territorial (columnas del alias, papel del Marco Maestro SIEH 2021 y rutas locales).

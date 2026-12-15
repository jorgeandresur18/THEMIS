# THEMIS — Registro de cambios ERS 0.7 → 0.8 (candidata)

**Estado: PENDIENTE DE APROBACIÓN.** Compara la [ERS v0.7 vigente](THEMIS-ERS-v0.7.md) (SHA-256 `8EF2BFDACC92598C76F8A8E5E74407F15927F29EB4F2247FA6688166068E2299`, intacta) con la [candidata v0.8](THEMIS-ERS-v0.8-CANDIDATE.md). Toda línea nueva de la candidata se marca **[v0.8]**.

## 1. Requisitos conservados

Sin cambios de texto: **RF-01 a RF-28** (18 obligatorios con sus prioridades), **RNF-01 a RNF-15**, **RB-01 a RB-15**, **PA-01 a PA-15**. Ningún identificador existente se reasigna.

**[024-A.4] Verificación reproducible.** El informe de PROMPT 024-A no está versionado; la verificación se reprodujo de forma independiente en 024-A.3 y se repitió en 024-A.4 sobre el texto final: v0.7 tiene **73 identificadores únicos** (28 RF + 15 RNF + 15 RB + 15 PA) en **84 filas documentales con identificador** (los RF ocupan 39 filas: 28 definiciones, 7 ampliaciones de §2.1 y 4 precisiones R2). Las 84 filas se conservan literalmente en v0.8. La cifra de «102 definiciones» citada en 024-A.3 era errónea y queda corregida en el [acta preparada](ATHENA-ERS-v0.8-APPROVAL.md#2-integridad).

## 2. Identificadores nuevos

| Tipo | Nuevos | Asunto |
|---|---|---|
| RF | RF-29 a RF-46 | Instrumentos, diccionario, consentimiento, formulario propio, importación, validación, separación, retiro, análisis, agregación, neutrosofía experimental, indicadores, reproducibilidad, datos sintéticos; RF-43 a RF-46 (024-A.5, inactivos hasta sus decisiones): selector, directorio unificado, coincidencias y derivación |
| RB | RB-16 a RB-23 | Declaraciones no probatorias, no representatividad, no respuesta, sin empleadores, empírico frente a experimental, retiro; RB-22 y RB-23 (024-A.5): modalidades y distinciones institucionales |
| RNF | RNF-16 a RNF-25 | Minimización, divulgación, aislamiento, conservación, reproducibilidad, accesibilidad, sin rastreadores, incidentes; RNF-24 y RNF-25 (024-A.5): privacidad de la búsqueda y fuentes del catálogo |
| PA | PA-16 a PA-30 | Aceptación del dominio B con datos sintéticos y evaluación de reidentificación; PA-24 a PA-26 añadidos en 024-A.4 para RF-32, RF-39 y RF-40; PA-27 a PA-30 en 024-A.5 para RF-43 a RF-46 |
| Líneas | THM-R06 | Encuesta exploratoria de condiciones laborales y afiliación |
| Versiones | Líneas R0, R1 y OBS | Diseño sintético, piloto real, observatorio. La línea OBS se denominaba «R2» hasta 024-A.4; «R2» queda reservado al paquete probatorio de afiliación y a su adenda temporal |
| Puerta | B-R | Piloto de investigación con personas |

## 3. Diferencias por sección

| Sección | v0.7 | v0.8 candidata |
|---|---|---|
| Encabezado | «Repositorio privado» | Repositorio público por decisión del propietario (B-03); estado pendiente de aprobación |
| Naturaleza | Mención a una marca comercial | Autoría personal, sin eslogan ni referencias comerciales |
| Control de configuración | Solo v0.7 | Añade el control del delta v0.8 y los IDs nuevos |
| §1 | Un dominio de expedientes | Dominios A y B independientes |
| §1.1 | Investigador reservado sin funciones | Investigador activo en R0 con sintéticos; actor Participante |
| §1.2 | 0.3 incluye entrevistas | Añade las líneas R0, R1 y OBS; encuestas adelantadas; entrevistas siguen en 0.3; exclusiones del dominio B |
| §2.2 | — | RF-29 a RF-46 |
| §3 | RB-01 a RB-15 | Añade RB-16 a RB-23 |
| §5 | Entidades futuras de investigación genéricas | Modelo lógico del dominio B separado (diseño físico pendiente de ADR) |
| §6 | — | Fuentes de respuestas e indicadores oficiales como referencia |
| §7 | RNF-01 a RNF-15 | Añade RNF-16 a RNF-25 |
| §9 | Proposición = hallazgo | §9.2: proposición distinta para respuestas, APO-08 propuesta |
| §10 | PA-01 a PA-15 | Añade PA-16 a PA-30 |
| §11 | Ruta D2 única | Líneas A y B; backlog propuesto |
| §12 | Pendientes de v0.7 | Pendientes de v0.8 y decisiones D-14 a D-41 (D-31 ejecutada) |
| §14 | THM-R01 a R05 | THM-R06 y §14.3 |
| §15 | Puertas A, B, C | Añade Puerta B-R; entregables con repositorio público |
| Anexo D | — | Resumen del delta |

## 4. Conflictos identificados

| ID | Conflicto | Tratamiento propuesto |
|---|---|---|
| CF-01 | §1.2 v0.7 sitúa la investigación de campo en 0.3; el autor quiere adelantar encuestas | Línea R0/R1 independiente; entrevistas mantienen 0.3 (D-16) |
| CF-02 | §9 y RESEARCH-METHODOLOGY definen la proposición neutrosófica como hallazgo de expediente | §9.2 y APO-08; sin cambiar métodos ni APO-07 |
| CF-03 | RNF-12 exige ejecución local sin servicios externos ni infraestructura contratada; un formulario real necesita exposición a internet o un tercero | Decisión de canal e infraestructura (D-17, D-29); R0 no requiere ninguno |
| CF-04 | RF-19/20/21 (comunidad y agregados públicos) podrían confundirse con las encuestas | Funcionalidades distintas; RF-40 calcula internamente, publicar sigue en RF-20/21 |
| CF-05 | Aceptación del paquete probatorio R2: sus ejemplos «no amplían el catálogo de DIK-06»; el dominio diario ya está implementado | [Adenda temporal al paquete probatorio R2](R2-TEMPORAL-ADDENDUM-CANDIDATE.md) |
| CF-06 | RB-12 prohíbe usar expedientes en investigación | Se refuerza con RF-35/RB-16; la separación es bidireccional |
| CF-07 | Puerta B es genérica para personas | Puerta B-R añade criterios del dominio B sin sustituir la Puerta B |
| CF-08 | ERS v0.5–v0.7 y SAD mencionan repositorio privado | v0.8 lo sustituye (B-03); SAD ya remite a la decisión |
| CF-09 | La ambigüedad real del instrumento solo se detecta con personas, pero la línea R0 es exclusivamente sintética (identificado en 024-A.1) | Fase cognitiva acotada al inicio de R1, sin almacenar respuestas sustantivas y con autorización específica previa (CP-10, añadido en 024-A.4) |
| CF-10 | Mayor resolución geográfica (cantón) frente a minimización (RNF-16) y control de divulgación (RNF-17) | Recopilación opcional del lugar de trabajo separada de la publicación; criterios territoriales y reducción antes del piloto si PA-23 lo exige (D-20) |
| CF-11 | Selector frente a RB-19 y RNF-16 (024-A.5) | Modalidad 1 con derivación en el dispositivo; RB-19 precisada; RNF-16 referido al corpus y las respuestas (024-A.7); búsqueda directa en el servidor excluida |
| CF-12 | ADR-0010 solo admite «compañía» | ADR nuevo (HER-07) sin modificar ADR-0010 |
| CF-13 | ADR-0011 sin similitud; los bloques no reproducen la subcadena | Coincidencia literal y selección explícita; ADR para D-41 |
| CF-14 | RF-03 reserva la búsqueda por RUC real | En R0 solo `SYN`; RUC real tras D-40 |
| CF-15 | AGENTS.md §4.6 prohíbe scraping y consultas automatizadas | Solo archivos oficiales o API autorizada (RNF-25) |

## 4.1 Revisión 024-A.2: ámbito geográfico

Sin identificadores nuevos de requisitos. Se amplían RF-30 (catálogo territorial oficial versionado, cantón dependiente de provincia, región derivada), RB-19 (sin establecimientos; comparaciones territoriales no poblacionales, sin rankings), RNF-16 (lugar de trabajo, no domicilio; sin parroquia, dirección ni coordenadas), RNF-17 (granularidad de publicación separada, tablas preregistradas, control de reconstrucción, acceso restringido), PA-20 (reconstrucción entre geografías y publicaciones) y PA-23 (combinaciones territoriales y remotos), además de §1.2, §5, §6 y el anexo D. En la propuesta MNEMOSYNE: variables V17 y V16 nuevas, V02 redefinida, V01 derivada, PI-5, §2.1 y §2.2, riesgos R-I13 a R-I15. La adenda temporal R2 no cambia.

## 4.2 Revisión 024-A.4: remediación HEPHAESTUS (024-A.3)

Correcciones documentales previas al acta; los totales pasan a 42 RF, 23 RNF, 21 RB y **26 PA**.

| Hallazgo | Documento | Cambio |
|---|---|---|
| IR-A2 | ERS §§1, 2.2, 14; propuesta; cuestionario | «Anónimo» sustituido por «sin identificación directa»; riesgo residual de reidentificación y posible seudonimización declarados |
| IR-M1 | ERS RF-37; propuesta §3 | Análisis descriptivo; ningún intervalo con interpretación poblacional; intervalos solo con justificación y supuestos preregistrados |
| IR-M6 | ERS RF-36; planificación | Validación sintética en la línea R0 (M R0) separada de la habilitación real en R1 (P R1) |
| IR-M12 | [Acta preparada](ATHENA-ERS-v0.8-APPROVAL.md) | Huellas SHA-256 completas de los siete candidatos |
| IR-B1 | ERS §14 | §14.2 precede a §14.3 |
| IR-B2 | Este registro | CF-09 incorporado; verificación textual reproducida y cifra «102» corregida |
| IR-B3 | ERS, registro, planificación, adenda | «R2» reservado al paquete probatorio; línea de observatorio renombrada «OBS» |
| IR-B4 | ERS RNF-17; propuesta §2 | Notación única: umbral k = 10, publicar si n ≥ k, suprimir si n < k |
| Cobertura | ERS §10 | PA-24 (RF-32), PA-25 (RF-39, tras APO-07/APO-08) y PA-26 (RF-40) |
| Puerta B-R | ERS §15; propuesta §7 | CP-01 restringido a decisiones diferibles; CP-10 a CP-18 nuevos |
| Adenda | Adenda temporal | Referencia a `DIKE-REMEDIATION-023B.md` §1, A-03 desambiguado, incorporación a la línea base al aprobarse; N-02 abierto |

Los demás hallazgos de 024-A.3 quedan como condiciones vinculantes en el [registro de observaciones](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md).

## 4.3 Revisión 024-A.5: organización empleadora y directorio unificado

Diseño documental y sintético autorizado por el responsable; no autoriza tratamiento real. Totales: **46 RF, 25 RNF, 23 RB y 30 PA** (124 identificadores; los 73 de v0.7 se conservan literalmente). Especificación en [THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md).

| Tipo | Identificadores | Asunto |
|---|---|---|
| RF | RF-43 a RF-46 | Selector opcional; directorio unificado en HERMES; coincidencias; derivación en Modalidad 1. Consolidan los ocho RF propuestos (RF-43 a RF-50) |
| RB | RB-22, RB-23 | Modalidades de identificación institucional; distinciones entre organización, establecimiento, lugar de trabajo y régimen |
| RNF | RNF-24, RNF-25 | Privacidad de la búsqueda; fuentes y minimización del catálogo |
| PA | PA-27 a PA-30 | Aceptación sintética del selector, del catálogo, de las coincidencias y de la no persistencia |
| Precisiones | RB-19, PA-23 | Selección transitoria condicionada; combinaciones con naturaleza jurídica |
| Puerta B-R | CP-19 a CP-22 | Solo si R1 incluye el selector |
| Decisiones | D-32 a D-41 | Pendientes |

**Conflictos nuevos:** CF-11 (RB-19/RNF-16 frente al selector), CF-12 (ADR-0010, tipo de contribuyente), CF-13 (ADR-0011, sin similitud), CF-14 (RF-03, búsqueda por RUC real) y CF-15 (AGENTS.md §4.6, sin scraping). Tratamiento en la especificación del UED, §2. Ningún ADR aceptado se modifica.

## 4.4 Revisión 024-A.7: consolidación tras la ratificación 024-A.6-R

Solo correcciones imprescindibles; **sin identificadores nuevos** (46 RF, 25 RNF, 23 RB y 30 PA).

| Origen | Cambio |
|---|---|
| HR-M3 | ERS §2.2: los requisitos del selector quedan **inactivos** hasta sus decisiones, escalonadas por nivel (diseño, implementación sintética, participantes reales) |
| HR-M5 | RNF-16 regula el corpus y las respuestas; el catálogo, RNF-25; su consulta, RNF-24 |
| HR-A1, HR-M2 y opción (c) de la sesión hija | RNF-24 excluye la búsqueda directa en el servidor y enumera los vectores (transmisión, correlación, infraestructura, caché, autocompletado, persistencia, telemetría y dispositivos compartidos); PA-30 y CP-21 precisados |
| HR-M1, HR-M6 | RF-46: actividad registrada derivada distinta de V03 declarada; procedencia por variable; lo «derivado» es afirmación del cliente |
| Frases absolutas (sesión hija) | ERS §1, UED §§2, 9 y 10, propuesta §2.3 y cuestionario Q4a sin afirmaciones absolutas de privacidad |
| HR-B1, HR-B2 | Tablas §2 y §3 de este registro actualizadas; CF-10 a CF-15 ordenados |
| HR-A2 y demás | Condiciones vinculantes OV-05-11, OV-06-14 y OV-07-16 a OV-07-18; HR-A1, HR-M2 y HR-M4 vinculantes para D-41, su ADR y HER-10 |
| Acta | Reestructurada: alcance por niveles, cláusulas, matriz D-14 a D-41, independencia de las revisiones; referencia a TEST-PLAN corregida a PA-16 a PA-30 |

N-02 sigue abierto como condición de DIK-09.

## 4.5 Revisión 024-A.9: corrección de PA-23 y PA-30 y autorización del responsable

Tras la verificación HEPHAESTUS de PROMPT 024-A.8 (sesión independiente; informe no versionado, dictamen comunicado por el responsable), que señaló dos inconsistencias de aceptación en el UED. **Sin identificadores nuevos** (46 RF, 25 RNF, 23 RB, 30 PA).

| Requisito | Inconsistencia | Corrección |
|---|---|---|
| PA-23 | Usaba V03 (actividad **declarada**) para la actividad derivada del selector | Distingue V03 declarada, actividad registrada derivada (identificador definitivo a cargo de MNE-06), V18, V19, V02/V16 y demás variables autorizadas; mantiene k = 10, supresión complementaria, reconstrucción y riesgo residual, sin presentar k como garantía ni como autorización de publicación |
| PA-30 | Mezclaba el catálogo institucional con la instantánea científica y afirmaba que los registros técnicos solo contenían variables científicas | Separa (A) catálogo institucional del UED, (B) corpus e instantánea del dominio B y (C) registros técnicos, cada uno con su verificación; coherente con RB-19, RB-22, RNF-24, RNF-25 y CP-21 |

Armonizados en la especificación del UED (§12 y casos 15 y 17). El responsable registró en el [acta](ATHENA-ERS-v0.8-APPROVAL.md) su autorización expresa de D-14, D-15, D-16, D-20, D-21, D-22, D-23, D-31, D-35 y D-36, condicionada a la verificación de este incremento. La v0.8 **no está vigente** hasta esa verificación.

## 5. Lo que no cambia

ADR aceptados, métodos y rúbricas de APOLLO, APO-07, OBS-01/OBS-02, el paquete R2 y sus huellas, el esquema y la API vigentes. La candidata no autoriza implementación ni datos reales.

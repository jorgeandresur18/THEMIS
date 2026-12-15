# THEMIS — Registro de cambios ERS 0.7 → 0.8 (candidata)

**Estado: PENDIENTE DE APROBACIÓN.** Compara la [ERS v0.7 vigente](THEMIS-ERS-v0.7.md) (SHA-256 `8EF2BFDACC92598C76F8A8E5E74407F15927F29EB4F2247FA6688166068E2299`, intacta) con la [candidata v0.8](THEMIS-ERS-v0.8-CANDIDATE.md). Toda línea nueva de la candidata se marca **[v0.8]**.

## 1. Requisitos conservados

Sin cambios de texto: **RF-01 a RF-28** (18 obligatorios con sus prioridades), **RNF-01 a RNF-15**, **RB-01 a RB-15**, **PA-01 a PA-15**. Verificación textual en el informe de PROMPT 024-A. Ningún identificador existente se reasigna.

## 2. Identificadores nuevos

| Tipo | Nuevos | Asunto |
|---|---|---|
| RF | RF-29 a RF-42 | Instrumentos, diccionario, consentimiento, formulario propio, importación, validación, separación, retiro, análisis, agregación, neutrosofía experimental, indicadores, reproducibilidad, datos sintéticos |
| RB | RB-16 a RB-21 | Declaraciones no probatorias, no representatividad, no respuesta, sin empleadores, empírico frente a experimental, retiro |
| RNF | RNF-16 a RNF-23 | Minimización, divulgación, aislamiento, conservación, reproducibilidad, accesibilidad, sin rastreadores, incidentes |
| PA | PA-16 a PA-23 | Aceptación del dominio B con datos sintéticos y evaluación de reidentificación |
| Líneas | THM-R06 | Encuesta exploratoria de condiciones laborales y afiliación |
| Versiones | R0, R1, R2 | Diseño sintético, piloto real, observatorio |
| Puerta | B-R | Piloto de investigación con personas |

## 3. Diferencias por sección

| Sección | v0.7 | v0.8 candidata |
|---|---|---|
| Encabezado | «Repositorio privado» | Repositorio público por decisión del propietario (B-03); estado pendiente de aprobación |
| Naturaleza | Mención a una marca comercial | Autoría personal, sin eslogan ni referencias comerciales |
| Control de configuración | Solo v0.7 | Añade el control del delta v0.8 y los IDs nuevos |
| §1 | Un dominio de expedientes | Dominios A y B independientes |
| §1.1 | Investigador reservado sin funciones | Investigador activo en R0 con sintéticos; actor Participante |
| §1.2 | 0.3 incluye entrevistas | Añade R0/R1/R2; encuestas adelantadas; entrevistas siguen en 0.3; exclusiones del dominio B |
| §2.2 | — | RF-29 a RF-42 |
| §3 | RB-01 a RB-15 | Añade RB-16 a RB-21 |
| §5 | Entidades futuras de investigación genéricas | Modelo lógico del dominio B separado (diseño físico pendiente de ADR) |
| §6 | — | Fuentes de respuestas e indicadores oficiales como referencia |
| §7 | RNF-01 a RNF-15 | Añade RNF-16 a RNF-23 |
| §9 | Proposición = hallazgo | §9.2: proposición distinta para respuestas, APO-08 propuesta |
| §10 | PA-01 a PA-15 | Añade PA-16 a PA-23 |
| §11 | Ruta D2 única | Líneas A y B; backlog propuesto |
| §12 | Pendientes de v0.7 | Pendientes de v0.8 y decisiones D-14 a D-31 |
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
| CF-05 | Aceptación R2: sus ejemplos «no amplían el catálogo de DIK-06»; el dominio diario ya está implementado | [Adenda temporal R2](R2-TEMPORAL-ADDENDUM-CANDIDATE.md) |
| CF-06 | RB-12 prohíbe usar expedientes en investigación | Se refuerza con RF-35/RB-16; la separación es bidireccional |
| CF-07 | Puerta B es genérica para personas | Puerta B-R añade criterios del dominio B sin sustituir la Puerta B |
| CF-08 | ERS v0.5–v0.7 y SAD mencionan repositorio privado | v0.8 lo sustituye (B-03); SAD ya remite a la decisión |
| CF-10 | Mayor resolución geográfica (cantón) frente a minimización (RNF-16) y control de divulgación (RNF-17) | Recopilación opcional del lugar de trabajo separada de la publicación; criterios territoriales y reducción antes del piloto si PA-23 lo exige (D-20) |

## 4.1 Revisión 024-A.2: ámbito geográfico

Sin identificadores nuevos de requisitos. Se amplían RF-30 (catálogo territorial oficial versionado, cantón dependiente de provincia, región derivada), RB-19 (sin establecimientos; comparaciones territoriales no poblacionales, sin rankings), RNF-16 (lugar de trabajo, no domicilio; sin parroquia, dirección ni coordenadas), RNF-17 (granularidad de publicación separada, tablas preregistradas, control de reconstrucción, acceso restringido), PA-20 (reconstrucción entre geografías y publicaciones) y PA-23 (combinaciones territoriales y remotos), además de §1.2, §5, §6 y el anexo D. En la propuesta MNEMOSYNE: variables V17 y V16 nuevas, V02 redefinida, V01 derivada, PI-5, §2.1 y §2.2, riesgos R-I13 a R-I15. La adenda temporal R2 no cambia.

## 5. Lo que no cambia

ADR aceptados, métodos y rúbricas de APOLLO, APO-07, OBS-01/OBS-02, el paquete R2 y sus huellas, el esquema y la API vigentes. La candidata no autoriza implementación ni datos reales.

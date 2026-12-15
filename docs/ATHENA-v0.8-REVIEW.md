# THEMIS — Revisión del paquete v0.8 y consolidación de decisiones (PROMPT 024-A.1)

**Estado:** paquete preparado para **aprobación expresa del autor**. La ERS v0.8 y la adenda temporal R2 siguen **PENDIENTES DE APROBACIÓN**; la v0.7 sigue vigente. Este informe no aprueba nada ni autoriza recopilación real.

## 1. Revisión de la ERS v0.8 candidata

**Verificado:**

- **Conservación:** los 28 RF (18 obligatorios con prioridades), 15 RNF, 15 RB y 15 PA de v0.7 están en la candidata con texto idéntico.
- **Identificadores:** sin duplicados; nuevos y contiguos: RF-29 a RF-42, RNF-16 a RNF-23, RB-16 a RB-21, PA-16 a PA-23. Totales de la candidata: 42 RF, 23 RNF, 21 RB y 23 PA.
- **Separación de dominios:** declarada en §1 y exigida por RF-35, RB-12, RB-16, RB-19, RNF-18 y PA-19, en ambos sentidos.
- **Arquitectura:** compatible con el monolito modular (ADR-0001) si el corpus vive en una base separada del mismo servicio PostgreSQL; requiere un ADR propio (HER-04, D-18). El formulario real choca con RNF-12 (ver CF-03).
- **HEPHAESTUS:** B-03 corregido en la candidata; N-01 a N-04, B-07 y M-05 siguen abiertos y planificados.

**Defectos encontrados y corregidos en la candidata (antes de aprobación):**

| ID | Defecto | Corrección |
|---|---|---|
| R-01 | Dos líneas del actor «Investigador» con estados aparentemente contradictorios | La línea v0.8 declara que precisa la de v0.7, que se conserva para el dominio A y 0.1 |
| R-02 | RF-32 (R1) parecía impedir el prototipo local planificado en R0 | RF-32 admite en R0 solo un prototipo local sintético sin exposición |
| R-04 | RB-17, RB-18, RB-20 y RNF-22 sin criterio de aceptación | Incorporados a PA-16, PA-19 y PA-21 |

**Cobertura residual:** RF-39 y RF-40 no tienen PA porque dependen de APO-08 y de la definición de indicadores. RNF-19, RNF-21 y RNF-23 se verifican como criterios del piloto (CP-03, CP-08), no como PA de software.

## 2. Revisión de la adenda temporal R2

Formaliza el dominio diario [2024-01-01, 2025-12-31], los extremos inclusivos, la conservación de la semántica R2, la compatibilidad entre períodos y evidencias, la incertidumbre, la atribución histórica y los solapes heredados. Distingue el dominio sintético del futuro dominio de datos reales, que deja sin definir. Corresponde a lo implementado en `0011_temporal_attribution`, salvo la cláusula 2.8 (emisión por documento, N-02), que se declara como condición de DIK-09.

| ID | Defecto | Corrección |
|---|---|---|
| R-03 | Asignaba a la observación el estado `not_applicable`, que el esquema no admite | La observación conserva `known`/`unknown`; emisión y vigencia, además `not_applicable` en sus casos |

Conclusión: apta para aprobación; debe aprobarse antes de cerrar DIK-09, no antes de empezarlo.

## 3. Matriz de decisiones D-14 a D-31

Estado de todas: **PENDIENTE**. Las preferencias del autor se tratan como propuestas.

| ID | Descripción | Alternativas | Recomendada | Justificación | Riesgos | Dependencias | Consecuencias de aprobar |
|---|---|---|---|---|---|---|---|
| D-14 | Aprobar la ERS v0.8 como nueva línea base documental | Aprobar · aprobar con observaciones · rechazar | Aprobar con observaciones tras revisión independiente | Requisitos previos intactos; delta acotado y trazado | Aprobar sin revisión independiente | Este paquete | v0.8 sustituye a v0.7 como base; habilita planificar R0, no R1 |
| D-15 | Aprobar la adenda temporal R2 | Aprobar · modificar | Aprobar | Formaliza lo implementado sin cambiar semántica | Confundir dominio sintético con real | Ninguna | Cierra el conflicto CF-05; condición para cerrar DIK-09 |
| D-16 | Crear líneas R0/R1/R2 y adelantar encuestas respecto de 0.3 | Aprobar · mantener en 0.3 | Aprobar (preferencia del autor) | R0 es solo sintético y no depende de la ruta D2 | Desviar capacidad de la Línea A | D-14 | Encuestas antes que entrevistas; R1 sigue tras Puerta B-R |
| D-17 | Canal de recopilación | A propio · B Google Forms + CSV · C archivo estructurado · combinaciones | **A principal**; B y C como importación autorizada (preferencia del autor) | A da control total y cumple RNF-22; C permite validar en R0 | A necesita infraestructura (D-29); B implica tercero y transferencia | D-29, revisión jurídica | Se construye el prototipo A local; B solo con evaluación previa |
| D-18 | Separación física del corpus | Base separada · esquema separado | Base separada con roles y respaldos propios (preferencia del autor) | Impide accesos accidentales desde el dominio A y separa respaldos y purgas | Más configuración y migraciones propias | ADR (HER-04) | Segundo almacenamiento; RF-35/RNF-18 verificables |
| D-19 | Mecanismo de retiro | Código aleatorio hasta congelamiento · sin retiro tras envío | Código aleatorio hasta congelamiento | Única forma de retirar una respuesta anónima | El código vuelve reencontrable la respuesta (posible seudonimización) | Revisión jurídica | RF-36/RB-21 activos; límite comunicado al participante |
| D-20 | Resolución geográfica del lugar de trabajo (**revisada en 024-A.2**) | Solo región · provincia opcional · provincia y cantón opcionales dependientes, región derivada | **Provincia y cantón opcionales** (cantón dependiente de la provincia y solo con lugar fijo), **región derivada** de un catálogo territorial oficial versionado; referencia = lugar de trabajo, no domicilio; tipo de lugar (V17) para remotos, itinerantes y sin lugar fijo; publicación por defecto en región o provincia y cantón solo bajo los criterios de MNEMOSYNE §2.2 (propuesta del autor) | Permite PI-5 (distribución territorial descriptiva) y comparaciones cantonales cuando la muestra lo permita; separar recopilación de publicación conserva el valor sin publicar celdas pequeñas | Reidentificación en cantones pequeños y combinaciones con sector, remuneración y antigüedad; reconstrucción por diferencia entre geografías anidadas; registro indirecto del domicilio de remotos; catálogo desactualizado | D-23, PA-23, verificación del catálogo oficial, D-26 | V17, V02 y V16 entran en el instrumento; si PA-23 lo exige, el cantón se reduce a provincia antes de R1 |
| D-21 | Tamaño del lugar de trabajo | Incluir rangos · excluir | Excluir de la primera versión | Sin pregunta preregistrada que lo exija; eleva riesgo combinado | Menos contexto de pymes | D-23 | V15 fuera; puede añadirse en versión posterior |
| D-22 | Edad y género | Excluir · rangos amplios | Excluir (preferencia: sin demografía no justificada) | No responden a PI-1…PI-5 y elevan reidentificación | Sin análisis por grupo | — | Solo filtro de mayoría de edad, no almacenado |
| D-23 | Umbral de celda y supresión | n<10 · otro umbral | n<10 con supresión primaria y complementaria, verificación de combinaciones y control de reconstrucción entre geografías anidadas y publicaciones sucesivas | Heredado de §14.1; coherente con RNF-17 | El umbral no garantiza anonimato | — | Regla fija para PA-20/PA-23 y para la publicación territorial |
| D-24 | Plazos de conservación del dominio B | Definir plazos | Definir tras revisión jurídica | RNF-19 lo exige antes de R1 | Plazos sin base jurídica | D-26 | Política aplicable a respuestas, códigos e instantáneas |
| D-25 | Vía de revisión ética | Comité aplicable · revisión independiente documentada | Verificar primero el mecanismo aplicable | Institución competente pendiente de verificación | Iniciar sin revisión válida | — | Criterio 2 de la Puerta B-R |
| D-26 | Responsable del tratamiento y revisor jurídico | Designar | Designar antes de MNE-12 | LOPDP exige roles y base de licitud (revisión pendiente) | Sin revisor disponible (R-O2) | — | Desbloquea D-24, D-19 y la evaluación de B |
| D-27 | Neutrosofía sobre respuestas (APO-08) | Aprobar revisión · diferir | Diferir hasta APO-07 (preferencia: separada de lo empírico) | Proposición distinta; evita mezclar con descriptivos | Expectativa de resultados experimentales tempranos | APO-07 | RF-39 sigue experimental y fuera de la ruta crítica |
| D-28 | Referencia de rangos de remuneración | Múltiplos del salario básico · importes fijos | Múltiplos con valor de referencia verificado | Estable entre años; comprensible | Valor de referencia no verificado | Verificación oficial | V09 definida en el diccionario |
| D-29 | Infraestructura expuesta para el formulario propio | Contratar · no contratar | Decidir antes de la Puerta B-R | A exige servicio en internet con HTTPS; excepción a RNF-12 | Costo, superficie de ataque, operación | D-17, Puerta B | Sin aprobación, el piloto con A no puede empezar |
| D-30 | Incremento correctivo previo a DIK-09 | Antes de DIK-09 · dentro de DIK-09 | Incremento corto previo (N-01, N-02, N-04, M-05) | Condiciones de HEPHAESTUS 023-C | Retrasar la Línea A | — | DIK-09 empieza sobre catálogo anclado y emisión por documento |
| D-31 | Publicar los commits locales | Push ahora · tras revisión | Tras revisar este paquete | El repositorio es público | Publicar candidatos como si fueran vigentes | D-14 | Los documentos quedan públicos con su estado de pendientes |

## 4. Ruta crítica hacia el piloto R1

| Paso | Actividad | Bloquea a | Puede ir en paralelo con |
|---|---|---|---|
| 1 | Aprobación de requisitos (D-14, D-16) | Todo lo demás | Línea A completa |
| 2 | Protocolo y preregistro borrador (MNE-05) | 3, 5 | Designación jurídica (D-26), D-25 |
| 3 | Diseño del cuestionario y diccionario (MNE-06, MNE-07) | 4, 5 | ADR del corpus (HER-04, D-18) |
| 4 | Prototipo funcional local y sintético (HER-04 a HER-06, MNE-11) | 5 | Generador sintético (MNE-08) |
| 5 | Validación sintética (MNE-09, MNE-10; PA-16 a PA-23) | 7 | Revisión jurídica y ética |
| 6 | Revisión jurídica, ética y de seguridad (MNE-12; D-19, D-24, D-26, D-29; B-07) | 7 | Paso 5 |
| 7 | Puerta B-R (CP-01 a CP-08) | 8 | — |
| 8 | Autorización expresa del piloto (CP-09) y fase cognitiva inicial de R1 | Piloto | — |

**Bloqueos obligatorios:** aprobación de requisitos; validación sintética completa; revisión jurídica y ética; B-07; decisión de infraestructura para el formulario propio (D-29) o canal alternativo autorizado; Puerta B-R. **No bloquean R1:** DIK-09, OBS-02, APOLLO y APO-08.

## 5. Conflictos y riesgos pendientes

- **CF-03 (RNF-12):** el formulario propio prioritario exige infraestructura expuesta, hoy excluida; sin D-29 el canal A no llega a R1.
- **CF-09 (nuevo):** la ambigüedad real solo se detecta con personas, pero R0 es sintético. Se resuelve con una fase cognitiva acotada al inicio de R1, ya incorporada a la propuesta.
- **Resolución geográfica (024-A.2):** D-20 se revisó para recopilar provincia y cantón opcionales del lugar de trabajo con región derivada. Riesgos nuevos R-I13 (reconstrucción por diferencia), R-I14 (domicilio de remotos) y R-I15 (catálogo); el catálogo territorial oficial está pendiente de verificación. Se actualizaron RF-30, RB-19, RNF-16, RNF-17, PA-20 y PA-23 sin nuevos identificadores.
- **Seudonimización por el código de retiro** (D-19): pendiente de valoración jurídica.
- **Elegibilidad:** se añadió un filtro no almacenado (mayoría de edad y trabajo en Ecuador en 12 meses).
- **Riesgos principales:** reidentificación (R-I1), falsa representatividad (R-I2), tercero en el canal B (R-I6), ambigüedad jurídica del instrumento (R-I8) y falta de revisor jurídico (R-O2).
- **HEPHAESTUS abiertos:** N-01 a N-04, B-07, M-05. La documentación de recuperación de N-03 está corregida en `ATLAS-ENVIRONMENTS.md`; la prueba de restauración sigue pendiente.

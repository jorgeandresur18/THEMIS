# THEMIS
## Especificación de Requisitos de Software (ERS)
- **Responsable del proyecto:** responsable de THEMIS identificado en la línea base vigente.
- **Afiliación:** iniciativa independiente de investigación y desarrollo, a título personal.
- **Identificador:** THM-SRS-001 | **Revisión vigente:** 0.8 | Edición de activación derivada de la [candidata verificada](THEMIS-ERS-v0.8-CANDIDATE.md); sustituye a la [v0.7](THEMIS-ERS-v0.7.md).
- **Estado:** **VIGENTE DESDE EL 16 DE DICIEMBRE DE 2026.** Activación documental autorizada en PROMPT 024-A.12 tras la verificación independiente de 024-A.11. El [acta](ATHENA-ERS-v0.8-APPROVAL.md) registra las decisiones, las huellas y las condiciones C-01 a C-08. Esta edición no autoriza implementación, recopilación de datos reales, formularios publicados ni contacto con participantes.
- **Jurisdicción inicial:** Ecuador. **Idioma:** español. **Moneda:** USD.
- **Propiedad intelectual:** reservada. **[v0.8, B-03]** Repositorio público por [decisión del propietario](ATLAS-PUBLIC-REPOSITORY-DECISION.md) (sustituye la condición «repositorio privado» de D-09); no se incorpora licencia abierta sin autorización expresa del responsable.

**Historial:** 0.2 identidad y responsabilidad; 0.3 mora, investigación y neutrosofía experimental; 0.4 nomenclatura y línea base; 0.5 consolidación inicial (anexo A); 0.6 remediación de la revisión independiente (anexo B); 0.7 prioridad D2 y modelo probatorio (anexo C); **0.8: dominio de investigación científica (anexo D), activada en 024-A.12**.

**Control de configuración:** **[v0.8]** el delta de esta edición se marca **[v0.8]** y se resume en el anexo D y en el [registro de cambios 0.7 → 0.8](ATHENA-ERS-v0.8-CHANGELOG.md). Se conservan sin cambios de texto los 28 RF, 15 RNF, 15 RB y 15 PA de v0.7; los requisitos nuevos usan identificadores no utilizados (RF-29 a RF-46, RNF-16 a RNF-25, RB-16 a RB-23, PA-16 a PA-30). Totales: 46 RF, 25 RNF, 23 RB y 30 PA (124 identificadores). RF-43 a RF-46, RNF-24, RNF-25, RB-22, RB-23 y PA-27 a PA-30 proceden de PROMPT 024-A.5 (selector y [directorio unificado de organizaciones empleadoras](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md)). **Terminología [024-A.4]:** «R2» designa exclusivamente el paquete probatorio de afiliación aprobado en PROMPT 019 (y su adenda temporal); las líneas de investigación se denominan «línea R0», «línea R1» y «línea OBS» (observatorio). Lo que sigue procede de v0.7: el [registro de aprobación](ATHENA-ERS-v0.7-APPROVAL.md) fija la huella de la [candidata R2 revisada](THEMIS-ERS-v0.7-CANDIDATE-R2.md) y sus cuatro documentos acompañantes. Las marcas «candidata» del texto se conservan como etiquetas de procedencia del delta, no como estado de esta edición. Se preservan los 28 RF originales, incluidos los 18 obligatorios y sus prioridades. Las decisiones documentales de §2.1 rigen en el alcance aprobado; el [contrato probatorio y AFF-001](AFFILIATION-EVIDENCE-SPEC-v0.7-CANDIDATE-R2.md) y los [controles](AFFILIATION-EVIDENCE-CONTROLS-v0.7-R2.md) son referencias de diseño, no contratos ejecutables autorizados. **OBS-01 y OBS-02** del registro son condiciones obligatorias de su futura implementación y habilitación. Los contratos de software vigentes no cambian.

**Naturaleza:** especificación de producto y plan técnico; no acredita software implementado ni autorización institucional. THEMIS es una iniciativa independiente de investigación y desarrollo del Ing. Jorge Andrés Urgilés y no es un sistema oficial del IESS ni de ninguna institución. **[v0.8]** Identidad sin eslogan ni referencias comerciales (AGENTS.md §1).

**Activación de la adenda temporal R2 (D-15, C-07):** la [adenda temporal verificada](R2-TEMPORAL-ADDENDUM-CANDIDATE.md) se incorpora por referencia como complemento normativo del paquete probatorio R2 y prevalece en caso de conflicto sobre su dominio temporal sintético. Rige el texto con la huella registrada en el [acta §3](ATHENA-ERS-v0.8-APPROVAL.md#3-huellas-sha-256), conservado íntegramente. N-02 permanece abierto; la adenda no autoriza AFF-001 ejecutable ni cierra DIK-09.

**Documentos derivados:** SAD (`THEMIS-SAD-v0.1.md`), modelo de datos (`DATA-MODEL.md`), contrato API (`API-SPEC.md`), seguridad (`SECURITY.md`), gobernanza de datos (`DATA-GOVERNANCE.md`), plan de pruebas (`TEST-PLAN.md`), trazabilidad (`TRACEABILITY-MATRIX.md`), metodología científica (`RESEARCH-METHODOLOGY.md`), riesgos (`RISK-REGISTER.md`), hoja de ruta (`ROADMAP.md`), backlog (`BACKLOG.md`) y ADR (`docs/adr/`). En caso de conflicto prevalece esta ERS, junto con la adenda para el dominio temporal de R2. **[v0.8]** La [propuesta de investigación MNEMOSYNE/HERMES](MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md) y la [planificación de dos líneas](ATHENA-v0.8-PLANNING.md) acompañan a la línea base como insumos de diseño; su publicación no autoriza incrementos.

## 1. Propósito y alcance
THEMIS será una aplicación web de inteligencia y transparencia laboral para Ecuador, centrada inicialmente en microempresas y pymes. Permitirá consultar empleadores mediante datos empresariales autorizados, realizar diagnósticos privados sobre pagos, afiliación y condiciones contractuales, y generar informes explicables. Incluirá una demostración experimental de computación neutrosófica y un módulo de mora patronal con certificados simulados. Posteriormente podrá incorporar análisis documental autorizado, investigación de campo voluntaria, participación ciudadana y colaboración institucional.

El objetivo del MVP es que un trabajador pueda identificar a un empleador, registrar su situación y obtener un diagnóstico privado reproducible, con información faltante explícita, y demostrar el análisis de mora patronal y evidencia incierta sin datos personales reales. No sustituye a autoridades ni certifica infracciones. La falta de registros o reseñas no demuestra incumplimiento.

**[v0.7 candidata]** La prioridad es investigar posibles irregularidades de afiliación: ausencia, inicio posterior, discontinuidades y contradicciones entre declaraciones y evidencias. Los indicios de dependencia y la mora patronal aportan contexto mediante sus dimensiones propias; la conciliación financiera es complementaria y sigue prevista. THEMIS apoya investigación privada y reproducible y no ejerce competencias institucionales ni determina infracciones automáticamente.

Durante 0.1 todos los modos, incluidas pruebas, operan con entradas sintéticas verificables en entorno local. Las cuentas se crean por invitación ligada a una identidad de prueba. La landing es anónima en loopback; no se publica en internet. La Puerta B no autoriza automáticamente el registro abierto ni ningún tratamiento.

**[v0.8] Dos dominios funcionales independientes.**

| Dominio | Objeto | Unidad | Naturaleza de la salida |
|---|---|---|---|
| **A — Evaluación de expedientes** | Períodos laborales, afiliación, pagos, evidencias, reglas deterministas | Expediente privado de un titular | Posibles discrepancias explicables por dimensión (RB-01, RB-13) |
| **B — Investigación científica** | Encuestas voluntarias, variables socioeconómicas, respuestas declarativas, muestras, estadística, incertidumbre | Respuesta sin identificación directa a un instrumento versionado | Estadísticas e indicadores agregados con limitaciones metodológicas (RB-17) |

Los dominios no comparten tablas, roles ni respaldos operativos y no se enlazan por identificador. Una respuesta de investigación nunca se convierte en evidencia de un expediente ni en hallazgo; una declaración de participante nunca se presenta como infracción confirmada (RB-12, RB-16). El dominio B aplica la misma independencia frente a instituciones y empleadores: no identifica ni agrega por empleador (RB-19).

**[024-A.4] Identificabilidad.** El dominio B recoge respuestas **sin identificación directa** (sin nombres, documentos, contactos ni datos de red o dispositivo); no se promete anonimato. La combinación de variables (por ejemplo, cantón, sector, remuneración y antigüedad) conserva un **riesgo residual de reidentificación**, y el código de retiro (RF-36), si se aprueba, permite reencontrar una respuesta, por lo que el corpus puede constituir un tratamiento de datos personales **seudonimizados**. Su calificación jurídica queda pendiente de la revisión de la Puerta B-R; la información al participante no afirmará anonimato mientras no exista esa valoración.

**[024-A.5] Organización empleadora en el dominio B (candidato, condicionado a D-35, D-38 y D-41).** El instrumento puede ofrecer un selector opcional de organizaciones (RF-43) apoyado en el directorio unificado de HERMES (RF-44). Por defecto se **propone** la **Modalidad 1**: la selección solo deriva, en el dispositivo del participante, la naturaleza jurídica y el grupo de actividad (RF-46); el identificador, el nombre y el establecimiento seleccionados no se envían con la respuesta ni se conservan. **[024-A.7]** Es una propuesta condicionada, no una garantía de privacidad demostrada: la consulta de búsqueda puede revelar información parcial durante su transmisión y su privacidad depende de los controles de RNF-24, que deberán verificarse antes de cualquier uso con personas. La búsqueda directa en el servidor queda excluida de la Modalidad 1. La **Modalidad 3** (sin identificar al empleador) está siempre disponible. La **Modalidad 2** (vínculo institucional conservado) no está habilitada (RB-22). Las exclusiones de §1.2 sobre empleadores, RUC y establecimientos siguen vigentes para el corpus y las respuestas (RNF-16).

### 1.1 Actores
- Visitante: consulta el directorio experimental autorizado.
- Trabajador: gestiona exclusivamente sus expedientes y exportaciones.
- Administrador de datos: registra fuentes, importa archivos y mantiene la procedencia; no accede por defecto a expedientes.
- Revisor jurídico: valida reglas y, únicamente con permiso específico, expedientes asignados (acceso a expedientes fuera de 0.1).
- **[v0.5]** Administrador de reglas: activa y retira versiones de reglas; no puede aprobar su propia revisión (separación de funciones).
- **[v0.5]** Auditor: consulta la bitácora de auditoría; no accede a contenido de expedientes.
- Investigador: utiliza datos sintéticos o agregados anonimizados; sin acceso a identidades (rol reservado; sin funciones en 0.1).
- **[v0.8]** Investigador (dominio B; precisa la línea anterior, que se conserva como texto de v0.7 y sigue vigente para el dominio A y la versión 0.1): gestiona instrumentos, diccionario, importaciones y análisis del corpus de investigación; sin acceso al dominio A. Activo en la línea R0 solo con respuestas sintéticas.
- **[v0.8]** Participante: persona que responde voluntariamente a un instrumento; no tiene cuenta, no es usuario del dominio A y solo existe en la línea R1, tras la Puerta B-R.
- Moderador y representante empresarial: roles futuros para gestión de reseñas y rectificaciones.
- IESS: destinatario potencial de una propuesta piloto; no es usuario integrado ni colaborador confirmado.

### 1.2 Frontera de versiones
| Versión | Entregable | Condición de avance |
|---|---|---|
| 0.1 MVP | Directorio, expedientes privados, reglas de pagos y afiliación, cuestionario contractual, informe, mora sintética y neutrosofía experimental | Pruebas funcionales, seguridad y demo local reproducible **[v0.5]** |
| 0.2 Evidence | Carga privada, extracción PDF/OCR, RAG jurídico (DIKE) **[v0.5]**, certificados autorizados | Validación documental, permisos, seguridad de archivos y RLS activo **[v0.5]** |
| 0.3 Research | Comparación de métodos, estudio de mora y entrevistas voluntarias | Protocolo reproducible, revisión ética, jurídica y científica independiente **[v0.5]** |
| 0.4 Community | Experiencias estructuradas y agregados por empresa | Evaluación jurídica, moderación y protección contra identificación |
| 0.5 Observatory | Estadísticas agregadas y análisis de patrones | Control de sesgo, anonimización y suficiencia de datos |
| 1.0 Pilot | Propuesta institucional, interoperabilidad autorizada | Convenio o autorización, auditoría y aceptación institucional |
| **[v0.8] R0 Research design** | Dominio B: protocolo, diccionario, instrumentos versionados, consentimiento, importación y validación, análisis y agregación reproducibles **solo con respuestas sintéticas** | Aprobación de esta revisión y autorización de implementación; independiente de la ruta D2 |
| **[v0.8] R1 Research pilot** | Recopilación voluntaria real acotada, análisis descriptivo y agregados internos | Puerta B-R (§15) completa, revisión jurídica y ética, PA-16 a PA-23 verdes |
| **[v0.8] OBS Observatory** (línea OBS; antes «R2», renombrada en 024-A.4 para no confundirla con el paquete probatorio R2) | Indicadores agregados publicables | Requisitos de 0.5 Observatory (RF-20, RF-21) y evaluación posterior; no se adelanta |

Fuera del MVP: calificaciones públicas, lista negra, scraping de portales restringidos, consultas individuales al IESS por terceros, denuncias automáticas, entrenamiento de modelos propios, fiscalización automatizada, predicciones de culpabilidad, integración gubernamental en tiempo real y comercialización de datos. No se incorporarán datos internos de empleadores sin autorización. Tampoco grabaciones encubiertas, perfiles por etnia/religión, vigilancia de entrevistadores, recopilación dirigida a adversarios personales ni publicación de expedientes identificables. Las consultas masivas no se habilitarán sin permiso expreso del proveedor. **[v0.5]** Tampoco forman parte de 0.1: registro abierto de usuarios, personas naturales en el directorio, cálculo de derechos laborales legalmente debidos, IA generativa, OCR, RAG, vectorización, transcripción de audio, despliegue en infraestructura contratada ni servicios externos de pago.

**[v0.7 candidata]** El incremento probatorio de 0.1 se limita a declaraciones y metadatos de escenarios documentales sintéticos, retrospectivas sobre información elegible actualmente disponible, instantáneas congeladas y reproducción de evaluaciones conservadas. Se difieren la reconstrucción histórica general, la baja protegida individual de evidencias, la autenticación institucional, el historial de aportaciones y las cargas privadas de documentos. Las extensiones futuras requieren decisiones y autorizaciones propias; no se reasignan a 0.2 por omisión. RF-17 sigue siendo experimental y su implementación se mantiene condicionada a APO-07.

**[v0.8]** La línea de investigación R0/R1 adelanta las **encuestas voluntarias** respecto de 0.3; las entrevistas (RF-25, RF-26), la comparación de métodos (RF-18) y las experiencias de comunidad (RF-19) conservan sus versiones. Fuera del dominio B en R0/R1: nombres, cédulas, contactos, empleadores, RUC, direcciones, parroquias, coordenadas, nombres de establecimientos, ubicaciones precisas, documentos laborales, audio, texto libre identificable, datos sensibles innecesarios, rastreadores de terceros, reclutamiento dirigido a personas concretas y cualquier uso de respuestas para evaluar expedientes o empleadores.

## 2. Requisitos funcionales
Prioridad M = obligatorio para MVP; P = posterior. Cada requisito tiene identificador estable y criterio de aceptación. Los valores operativos son propuestas, no obligaciones legales.

| ID | Prioridad | Requisito: el sistema deberá… | Criterio de aceptación |
|---|---|---|---|
| RF-01 | M | Permitir inicio y cierre de sesión del trabajador. **[v0.5]** El alta de cuentas se realiza mediante invitación de un solo uso; no existe registro abierto en 0.1. | Una cuenta autenticada accede a sus expedientes; otra cuenta no puede leerlos. Sin invitación válida y vigente no se crea cuenta. |
| RF-02 | M | Importar CSV empresariales con fuente, fecha y versión. En 0.1 solo se admite el catálogo sintético controlado y los campos verificables de DATA-GOVERNANCE §4. | CSV inválido estructuralmente no modifica el directorio; filas inválidas se reportan sin sus valores; confirmar nuevamente una versión aceptada con el mismo hash no duplica ni altera empresas. |
| RF-03 | M | Buscar por identificador `SYN` exacto y por subcadena literal normalizada de razón social en 0.1. La búsqueda por RUC se reserva para cuando se autoricen fuentes reales. | Exactitud, paginación estable, coincidencia sin tildes ni mayúsculas y ausencia explícita de coincidencias; ningún cálculo de dígito verificador en 0.1. |
| RF-04 | M | Mostrar ficha empresarial con campos autorizados, fuente y fecha de actualización. **[v0.5]** El directorio experimental excluye personas naturales. | No muestra nombres personales, domicilios particulares ni indicadores de infracción; estado desconocido se etiqueta; registros de persona natural o de tipo desconocido se rechazan en la importación. |
| RF-05 | M | Crear expediente privado con modalidad declarada, fechas y empleador opcional. En 0.1 el servidor deriva la procedencia sintética de opciones verificables, sin alias libre. | Se guarda y modifica un caso incompleto; se rechazan datos y referencias fuera del conjunto sintético. |
| RF-06 | M | Registrar importes acordados, vencimientos y abonos declarados. THEMIS no calcula derechos legales. El servidor asigna `declared` a aportes del trabajador; niveles documentales u oficiales simulados solo en escenarios controlados. | Valida importes USD y fechas, rechaza elevar la verificación por API y permite anular duplicados sin perder historial. |
| RF-07 | M | Conciliar obligaciones y pagos por período, considerando asignación explícita de abonos **[v0.5]** (un abono puede asignarse parcialmente a varias obligaciones) y una **fecha de corte explícita**. | Para obligación de $500 y abonos de $150 y $160, saldo $190; si no vence a la fecha de corte, no se marca atraso; la suma asignada no excede el abono; el excedente se muestra por separado. |
| RF-08 | M | Registrar períodos trabajados y períodos de afiliación aportados por el usuario. | Una fecha desconocida produce estado indeterminado; un período discrepante genera alerta preliminar, no infracción confirmada. |
| RF-09 | M | Capturar indicios de dependencia con respuestas sí/no/desconocido/no aplica, mediante cuestionario versionado **[v0.5]**. | Horario, supervisión, autonomía y prestación personal se registran sin concluir automáticamente una relación laboral. |
| RF-10 | M | Ejecutar reglas versionadas y devolver estado, explicación, entradas, fundamento, datos faltantes, limitaciones, **fecha de corte y madurez normativa [v0.5]**. | Misma entrada, misma fecha de corte y misma versión generan resultado idéntico; regla sin validación jurídica se etiqueta experimental. |
| RF-11 | M | Generar informe privado descargable en HTML imprimible, con fecha y alcance. | Incluye hallazgos, limitaciones, procedencia, fecha de corte y versión de reglas; no se publica ni remite automáticamente. |
| RF-12 | M | Permitir rectificar y eliminar expedientes propios, sujeto a retención legal aplicable. El acceso se corta al confirmar la eliminación y la purga operativa incluye las instantáneas. | La rectificación permite una nueva evaluación; el informe histórico se conserva mientras exista el caso. Restaurar una copia anterior, incluso antes de la purga, no reactiva el caso ni sesiones antiguas (PA-13). |
| RF-13 | M | Mantener bitácora de importaciones, cambios de reglas, cambios de rol, eliminaciones y accesos privilegiados. | Se registra actor, fecha, acción, objetivo y resultado, sin copiar contenido sensible a logs; la bitácora es de solo inserción. |
| RF-14 | M | Administrar reglas con **ciclo de vida** borrador, revisada, activa y retirada, **madurez normativa** experimental o validada **[v0.5]**, y vigencia temporal. | Solo una versión activa se ejecuta; solo una versión validada por un revisor distinto del activador produce conclusión normativa; las demás se etiquetan experimentales; cambios no alteran informes históricos; una versión publicada no se edita. |
| RF-15 | P 0.2 | Cargar documentos privados y extraer campos mediante PDF/OCR con revisión del usuario (ARTEMIS). | Extracción incierta se marca; el usuario confirma o corrige antes del análisis. |
| RF-16 | P 0.2 | Recuperar normativa desde corpus oficial versionado y generar explicaciones con referencias. **[v0.5]** Responsabilidad de DIKE (submódulo de corpus jurídico). | Cada cita se verifica contra fuente, artículo y vigencia; sin fundamento suficiente se abstiene. |
| RF-17 | M (experimental) | Representar apoyo, indeterminación y refutación mediante tripletas neutrosóficas. **[v0.5]** Solo sobre conjuntos sintéticos en 0.1; reporta por separado intensidad y equilibrio de la contradicción; método provisional sujeto a revisión científica. | Valores en [0,1], sin suma obligatoria; se conserva método, versión, rúbrica y parámetros; contradicciones relevantes no se eliminan por deduplicación; sin interpretarlos como probabilidad de infracción. |
| RF-18 | P 0.3 | Ejecutar experimentos reproducibles de comparación con métodos base. | Dataset, partición, parámetros, resultados y errores quedan registrados; no se exige superioridad del método. |
| RF-19 | P 0.4 | Recibir experiencias laborales voluntarias con verificación privada y moderación. | No publica identidad, documentos ni acusaciones no verificadas; admite rectificación y revisión de abuso. |
| RF-20 | P 0.4 | Mostrar agregados de experiencia laboral por dimensiones, separados de resoluciones oficiales. | Muestra tamaño de muestra, fecha, metodología y limitaciones; suprime grupos pequeños; no equipara opiniones a cumplimiento legal. |
| RF-21 | P 0.5 | Generar indicadores agregados por sector y provincia. | Excluye celdas con riesgo de reidentificación y distingue muestra voluntaria de estimación poblacional. |
| RF-22 | P 1.0 | Intercambiar información con instituciones solo bajo autorización específica. | Sin autorización no se habilita conector; registra finalidad, permisos y trazabilidad. |
| RF-23 | M | Registrar certificados de obligaciones patronales sintéticos mediante siembra local auditada, con fecha de emisión, fecha de corte, vigencia y alcance; en 0.1 no se vinculan a expedientes. | Distingue capital en mora, sin mora registrada, desconocido y desactualizado, con fechas y fuente. Un certificado no sintético o asociado a una empresa no autorizada se rechaza. |
| RF-24 | M | Mostrar el análisis patronal y el diagnóstico de afiliación como dimensiones independientes. **[v0.5]** Las dimensiones son D1 pagos, D2 afiliación, D3 mora patronal y D4 indicios contractuales. | Un certificado sin mora no cancela una alerta de afiliación; ninguna dimensión se combina con otra en una puntuación única; no genera ranking empresarial. |
| RF-25 | P 0.3 | Registrar entrevistas de investigación voluntarias con consentimiento específico y campos mínimos. | Sin consentimiento válido no se registra audio; la retirada bloquea usos futuros y activa procedimiento de eliminación aplicable. |
| RF-26 | P 0.3 | Extraer variables de entrevistas autorizadas y producir registros anonimizados sujetos a revisión. | No publica voces, nombres, RUC, detalles singulares ni citas identificables; diferencias entre oferta y hecho consumado se conservan. |
| RF-27 | P 0.2 | Incorporar certificados reales aportados legítimamente y verificados por un revisor. | Registra alcance, vigencia indicada y estado de comprobación; no altera el directorio público. |
| RF-28 | M | Proporcionar landing anónima local y modo demostración aislado con datos ficticios. | Solo web en loopback; no muestra casos reales ni solicita credenciales del IESS; informa que es un proyecto independiente, que los datos son sintéticos y que no es un sistema oficial. |

### 2.1 Ampliaciones candidatas, sin renumerar requisitos

Estos cambios complementan los RF vigentes indicados. «Futuro» no modifica las prioridades ya aprobadas.

| Requisito afectado | Ampliación propuesta | Criterio de aceptación candidato |
|---|---|---|
| RF-05/08 · MVP | Representar fuente, afirmación y comprobación por separado. Fijar sujeto, sociedad y relación originales y registrar revisiones. | Una corrección de sociedad no traslada evidencia, no hereda comprobación ni mezcla relaciones. Un registro legado sin vínculo demostrable permanece sin atribuir. `SYN-AFF-13`. |
| RF-06/08/13 · MVP | Declaraciones privadas con nivel impuesto por servidor y documentos simulados solo por siembra interna controlada; operador explícitamente autorizado, manifiesto cerrado y política versionada. Separar integridad, comprobación sintética y autenticidad institucional. | Rechazar elevación de nivel, manipulación de manifiesto y lectura ajena; una fuente pendiente no aporta respaldo apto. `SYN-AFF-03/11/18`. |
| RF-08/10/14 · MVP | AFF-001 en D2 compara períodos trabajados y cobertura por segmentos disjuntos; conserva todos los estados de RB-01 y trazas de apoyo, oposición, exclusión y faltantes. | Conflictos coincidentes y faltantes impiden afirmar un resultado concluyente sobre su tramo; la precedencia del resumen no oculta las discrepancias que sí se observan en otros tramos. Disjunción de períodos o empleadores no produce conflicto. `SYN-AFF-06/07/12/17`. |
| RF-10/11/12/14 · MVP | `as_of` inclusivo, fechas operativas separadas y reproducción de entradas conservadas. Congelar política, revisiones y versiones. Permitir evidencia retrospectiva posterior solo bajo política aprobada que demuestre alcance pasado. | Rectificación o comprobación tardía afecta nuevas retrospectivas, sin mutar la evaluación conservada. Misma instantánea más manifiesto producen los mismos bytes de cálculo. `SYN-AFF-09/10/20`. |
| RF-12/13 · MVP para caso/cuenta; individual futura | Proteger evidencia y derivados por las bajas existentes, con cierre ante incoherencia. La baja individual exigiría extender la marca independiente y suprimir o invalidar dependencias, incluso informes congelados. | Una copia anterior no reactiva el contenido bloqueado. Las evaluaciones suprimidas no se reproducen ni se reconstruyen. `SYN-AFF-15/19`. |
| RF-10/12 · Futuro | Reconstrucción general con corte de conocimiento distinto, historia completa y visibilidad confirmada; respetar bajas posteriores. | Ante una laguna de esa historia se informa indisponibilidad; no se usan datos vigentes para reconstruir el pasado. `SYN-AFF-21`. |
| RF-17 · Experimental, sujeto a APO-07 | El adaptador consume proposición por sujeto, sociedad, relación, tramo, corte y política. Mantener exclusiones y abstención cuando difiera la elegibilidad temporal frente a DIKE, sin cambiar el hallazgo. | Observación posterior al corte queda excluida de APOLLO incluso si DIKE la admite; no se altera su fecha, ni se genera salida inventada cuando falta una entrada válida. `SYN-AFF-16`. |

**Precisiones R2 para §2.1 (candidatas):**

- **RF-05/08/10/14:** derivar AFF-001 estrictamente de períodos trabajados y afirmaciones con identidad fija, fechas ciertas/posibles y comprobaciones efectivas. No atribuir automáticamente DIK-06 legado al empleador actual. Una comprobación parcial no prueba un inicio posterior. Dos comprobaciones efectivas incompatibles bloquean respaldo en su solape, sin borrar la afirmación. La precedencia de RB-01 conserva un desglose obligatorio e indicadores independientes de discrepancia, respaldo negativo, conflicto, insuficiencia e indeterminación temporal en API, ficha e informe.
- **RF-06/08/13:** la aprobación de manifiesto y la ejecución de siembra son capacidades separadas; autorización vigente ligada a instalación, perfil, expediente y alcance. La operación interna verifica visibilidad al escribir, es idempotente sin reactivar datos y no concede lectura privada general ni autoridad institucional.
- **RF-10/11/12/14:** una vista consistente y revalidada antes de persistir congela versiones, selección al corte y manifiesto; reproducir sin seleccionar revisiones nuevas. No admitir `knowledge_cutoff` general en 0.1. La entrega se protege hasta la última salida controlada de API, proxy, SSR o descarga; habilitar esos flujos probatorios solo después de verificar su cierre concurrente y no reaparición. Las bajas de cuenta/caso cubren todos los derivados; la excepción futura de baja individual a RF-12 y ADR-0006 queda sin activar.
- **RF-17:** diferenciar conjunto matemático válido vacío, abstención del método y valoración no disponible. Conservar fechas originales y conjuntos de elegibilidad separados, sin alterar la metodología. Rúbrica y adaptación ejecutables requieren APO-07 y autorización.

### 2.2 **[v0.8]** Requisitos del dominio B (investigación)
Prioridad: **R0** = diseño y validación sintética; **R1** = solo tras la Puerta B-R. Ninguno se ejecuta con datos reales antes de R1.

**[024-A.7] Requisitos condicionados.** RF-43 a RF-46, RNF-24, RNF-25, RB-22, RB-23 y PA-27 a PA-30, así como las precisiones de RB-19 y PA-23 relativas a la organización empleadora, quedan **inactivos** mientras no se aprueben las decisiones aplicables. Su prioridad «M» rige solo desde que se activan, según el nivel: inclusión del selector en el diseño de R0 (D-35, D-36), implementación sintética (además D-32, D-37, D-41 y autorización expresa) y uso con participantes reales (además D-33, D-34, D-38, D-40 y Puerta B-R con CP-19 a CP-22). Si no se activan, la línea R0 avanza sin selector.

| ID | Prioridad | Requisito | Criterio de aceptación |
|---|---|---|---|
| RF-29 | M R0 | Gestionar instrumentos de investigación (cuestionarios) con versiones inmutables, estado borrador/aprobado/retirado y vínculo exacto a un diccionario de variables. Distinto del cuestionario de expedientes de RF-09. | Una versión aprobada no se edita; toda respuesta conserva instrumento y versión; un cambio crea versión nueva. |
| RF-30 | M R0 | Mantener un diccionario de variables versionado: nombre, pregunta, tipo, categorías, opciones «no sé», «no aplica» y «prefiero no responder», justificación de necesidad, nivel de riesgo de reidentificación y regla de agregación. **[024-A.2]** Las variables territoriales usan un catálogo territorial oficial versionado (provincia, cantón y región derivada), con fuente, versión y fecha. | Ninguna variable sin justificación aprobada; las opciones de no respuesta existen y se codifican distinto de los valores; todo cantón pertenece a la provincia declarada según la versión del catálogo; la región se deriva y no se pregunta. |
| RF-31 | M R0 | Presentar información al participante y registrar el consentimiento informado versionado antes de aceptar respuestas; mostrar finalidad, responsable, tratamiento, conservación, retiro y voluntariedad. | Sin consentimiento afirmativo de la versión vigente no se guarda ninguna respuesta; el consentimiento se conserva separado del corpus. |
| RF-32 | P R1 | Recoger respuestas mediante un formulario propio de THEMIS, sin identificación directa **[024-A.4]**, sin cuenta, sin rastreadores y con protección contra envíos automatizados que no identifique personas ni use servicios de terceros. En R0 solo se admite un prototipo local con respuestas sintéticas, sin exposición a internet. | Envío reproducible a un instrumento aprobado; ningún dato de red o dispositivo entra al corpus. Aceptación: PA-24. |
| RF-33 | M R0 | Importar respuestas desde fuentes autorizadas: exportación CSV de un formulario externo autorizado o archivo estructurado conforme al diccionario, con manifiesto, versión, huella y simulación previa (HERMES). | Columnas y valores fuera del diccionario se rechazan con errores sin valores; reimportar el mismo archivo es idempotente; columnas identificativas provocan rechazo completo. |
| RF-34 | M R0 | Validar y normalizar respuestas; marcar estados de calidad y exclusión con motivo y protocolo versionado; no imputar silenciosamente. | Cada exclusión o limpieza es trazable a una regla del protocolo; respuestas incompletas conservan su estado. |
| RF-35 | M R0 | Separar el corpus de investigación del dominio A: almacenamiento, esquema, roles, respaldos y registros propios; sin claves compartidas ni enlaces con expedientes, usuarios o evidencias. | Pruebas negativas: ningún rol del dominio A lee el corpus ni viceversa; ninguna función convierte respuestas en evidencia. |
| RF-36 | M R0 (validación sintética) · P R1 (habilitación real) **[024-A.4]** | Gestionar el retiro de participación cuando sea aplicable, mediante un código aleatorio de retiro en poder del participante, hasta el congelamiento declarado del conjunto analítico. En la línea R0 se implementa y valida solo con códigos y respuestas sintéticas (PA-22); su habilitación con participantes reales exige la decisión D-19, la revisión jurídica y la Puerta B-R. | El retiro elimina la respuesta y sus derivados no agregados; los agregados ya publicados no se reescriben y se documenta el límite. |
| RF-37 | M R0 | Ejecutar análisis estadístico descriptivo reproducible sobre una instantánea congelada: frecuencias, proporciones y cruces predefinidos, con denominador declarado. **[024-A.4]** El análisis es descriptivo de la muestra alcanzada; no se calculan intervalos de confianza con interpretación poblacional. Cualquier intervalo o medida de precisión solo se admite si el preregistro fija su justificación, método y supuestos, y se rotula como condicionado a esos supuestos, no como estimación de la población. | Misma instantánea y versión de análisis producen los mismos bytes; ninguna salida rotula estimaciones poblacionales; ningún intervalo aparece sin su entrada en el preregistro. |
| RF-38 | M R0 | Generar resultados agregados con supresión de celdas pequeñas, supresión complementaria y control de combinaciones de cuasi-identificadores. | Ninguna celda bajo el umbral aprobado; exportación sin microdatos. |
| RF-39 | P R0 (experimental) | Integrar experimentalmente la computación neutrosófica sobre respuestas (incertidumbre y contradicción declarativa), separada de las estadísticas descriptivas. Condicionado a una revisión científica independiente específica (APO-08 propuesta). | Salidas rotuladas experimentales; no alteran estadísticas ni indicadores; no se presentan como probabilidades. Aceptación: PA-25, aplicable solo tras APO-07 y APO-08. |
| RF-40 | P R0 | Definir y calcular internamente indicadores candidatos para un futuro observatorio, con fórmula, denominador, versión y limitaciones. La publicación sigue regida por RF-20 y RF-21. | Cada indicador declara denominador muestral y fecha; sin publicación en las líneas R0 y R1. Aceptación: PA-26. |
| RF-41 | M R0 | Asegurar reproducibilidad científica: preregistro con huella antes de ver datos, instantánea del conjunto, manifiesto de instrumento, diccionario, protocolo y análisis. | Una corrida reproduce resultados a partir del manifiesto; desviaciones del preregistro se registran. |
| RF-42 | M R0 | Generar respuestas sintéticas para validar el flujo completo (instrumento, importación, limpieza, análisis, agregación y retiro). | Conjuntos rotulados `SYN`, sin coincidencia con personas; casos límite de no respuesta, contradicción, duplicado y celda pequeña. |
| **RF-43 [024-A.5]** | M R0 (sintético) · P R1 | Ofrecer en el instrumento un **selector opcional de la organización empleadora** del empleo de referencia: búsqueda por nombre, razón social, nombre comercial o RUC institucional, autocompletado literal y selección explícita, con las opciones «organización no encontrada», «una persona particular» (sin identificarla), «empleador desconocido», «prefiero no identificar a mi empleador» (Modalidad 3) y «prefiero no responder». Si no se encuentra, admite tipo de organización y actividad declarados en categorías cerradas; el nombre o RUC manual solo se admite con valores sintéticos en R0 y, en R1, tras revisión y autorización específicas. | La falta de RUC o de coincidencia nunca impide completar la encuesta; cada ruta termina en un estado codificado. Aceptación: PA-27. |
| **RF-44 [024-A.5]** | M R0 (sintético) · P (fuentes reales) | Mantener en HERMES un **directorio unificado de organizaciones empleadoras** (UED) que amplía RF-02 y RF-03 sin sustituirlos: organizaciones no naturales con RUC institucional, razón social y nombre comercial normalizados, naturaleza jurídica, grupo de actividad, estado, establecimientos, afirmaciones por fuente con procedencia, versión, fecha, huella y condiciones de reutilización, precedencia provisional por atributo y conflictos conservados. Organización, establecimiento y lugar de trabajo son entidades distintas. | Importación sintética reproducible e idempotente; personas naturales, campos personales e identificadores mal formados rechazados; conflictos y homónimos conservados sin fusión. Aceptación: PA-28. |
| **RF-45 [024-A.5]** | M R0 | Resolver coincidencias con estados explícitos (`exact`, `selected`, `ambiguous`, `none`, `provisional`, `not_provided`), solo por coincidencia literal normalizada o identificador exacto (ADR-0011), sin convertir una coincidencia aproximada en identidad verificada. Lo declarado por un participante se distingue de lo oficial y nunca se incorpora automáticamente al directorio. | Una ambigüedad exige selección explícita; ninguna organización provisional aparece como oficial. Aceptación: PA-29. |
| **RF-46 [024-A.5]** | M R0 (sintético) · P R1 | En la Modalidad 1, **derivar en el dispositivo** la naturaleza jurídica (V18) y el grupo de actividad registrada de la organización seleccionada y enviar solo esas categorías, con la procedencia de **cada** variable derivada (derivada, declarada o desconocida) y la versión del catálogo en el manifiesto. **[024-A.7]** La actividad registrada derivada y la actividad declarada (V03) son variables distintas. Un valor rotulado «derivado» es una afirmación del cliente, no un hecho verificado por el servidor. | El corpus y los registros técnicos no contienen identificador, nombre, establecimiento, consulta ni estado de coincidencia. Aceptación: PA-30. |

RF-19 (experiencias de comunidad), RF-20/21 (agregados públicos) y RF-25/26 (entrevistas) **no cambian**: las encuestas sin identificación directa de RF-29 a RF-42 son una funcionalidad distinta y su resultado solo podría alimentar RF-20/21 tras sus propias condiciones.

## 3. Reglas de negocio del MVP
- RB-01: las alertas representan discrepancias o indicios, nunca culpabilidad. Estados: sin discrepancia detectada, posible discrepancia, indeterminado, no aplica.
- RB-02: dinero USD exacto a dos decimales. Vincular abono y obligación del mismo caso; las sumas por abono se comprueban bajo bloqueo transaccional y no pueden superar el abono. Separar saldo pendiente, sobrepago y crédito no asignado; no compensarlos automáticamente.
- RB-03: corte explícito e inclusivo sobre la revisión registrada. Excluir abonos posteriores y separar los de fecha desconocida. Si un faltante impide decidir atraso, indicar indeterminación. Saldo vencido al corte y atraso histórico saldado son resultados distintos. Cálculo en DATA-MODEL §4.3.
- RB-04: comparar períodos de trabajo y cobertura aportados por el usuario; aplicar excepciones y plazos únicamente tras revisión jurídica. Facturar no demuestra por sí mismo relación de dependencia.
- RB-05: no inferir afiliación, salario, deuda ni relación de dependencia desde el RUC o la ausencia de datos públicos.
- RB-06: ninguna norma se activa como conclusión normativa sin fuente oficial, vigencia, jurisdicción, revisión y versión; registrar discrepancias interpretativas.
- RB-07: las evidencias declaradas, documentales y resoluciones oficiales se distinguen; no elevar automáticamente su nivel de verificación.
- RB-08: toda calificación pública futura requiere política de moderación, rectificación y umbrales de privacidad aprobados; no habrá ranking de presuntos infractores.
- RB-09: la mora patronal registrada, falta de afiliación y deuda salarial son conceptos distintos. El certificado no prueba que toda la plantilla esté afiliada ni representa necesariamente deuda total con accesorios.
- RB-10: conservar fecha de emisión, fecha de corte y alcance documental; no extrapolar certificados vencidos al presente. Los datos ausentes no se convierten en ceros.
- RB-11: las ofertas de contratación se registran como declaraciones, nunca como infracciones consumadas. El tamaño empresarial se determina por fuente y criterio documentados, no por percepción del entrevistador.
- RB-12: el diagnóstico privado y el corpus científico son independientes. No se usan expedientes personales en investigación sin fundamento jurídico, autorización pertinente y evaluación de conflicto de interés.
- **RB-13 [v0.5]:** las dimensiones D1 (pagos), D2 (afiliación), D3 (mora patronal) y D4 (indicios contractuales) se evalúan y presentan de forma independiente. Ninguna se compensa con otra ni se agrega en una puntuación, índice o ranking.
- **RB-14 [v0.5]:** los datos sintéticos usan identificadores y nombres inequívocamente ficticios (prefijo `SYN`, nombres con la palabra «SINTÉTICA») que no pueden coincidir con identificadores tributarios reales, y se etiquetan visiblemente como sintéticos.
- **RB-15 [v0.5]:** los resultados de APOLLO son experimentales, se muestran separados de los hallazgos de las reglas y nunca modifican el estado de un hallazgo.
- **RB-16 [v0.8]:** las respuestas de investigación son declaraciones de participantes: no son evidencia probatoria, no generan hallazgos ni se tratan como infracciones confirmadas.
- **RB-17 [v0.8]:** una muestra voluntaria o autoseleccionada no se presenta como representativa de la población laboral ecuatoriana; toda salida declara población alcanzada, tamaño, fechas y sesgos.
- **RB-18 [v0.8]:** «no sé», «no aplica», «prefiero no responder» y la omisión son estados distintos y no se convierten en valores sustantivos ni se imputan sin regla preregistrada.
- **RB-19 [v0.8]:** el dominio B no recoge, infiere ni agrega por empleador, RUC, establecimiento ni persona identificable; las salidas mínimas son agregados sobre el umbral aprobado. **[024-A.2]** Las comparaciones territoriales describen la muestra y no demuestran diferencias poblacionales; no se elaboran rankings ni perfiles. **[024-A.5, condicionado a D-35, D-38 y D-41]** La selección transitoria de la Modalidad 1 (RB-22), resuelta en el dispositivo sin enviar la identidad con la respuesta ni conservarla y con la búsqueda sujeta a RNF-24, no constituye recogida por empleador; ninguna modalidad habilita agregados, tasas ni rankings por organización.
- **RB-20 [v0.8]:** las afirmaciones empíricas descriptivas y las hipótesis o resultados experimentales (incluida la neutrosofía) se presentan separadas.
- **RB-21 [v0.8]:** el retiro de un participante produce eliminación de su respuesta y derivados no agregados hasta el congelamiento; después se documenta el límite sin reescribir agregados publicados.
- **RB-22 [024-A.5]:** la identificación institucional en el dominio B se rige por modalidades: **1** (clasificación derivada sin conservar la identidad), **3** (sin identificar al empleador, siempre disponible) y **2** (vínculo institucional conservado), que **no está habilitada** y solo podría habilitarse con justificación metodológica, evaluación de riesgos, revisión jurídica y ética, decisión D-39, consentimiento específico y autorización expresa. Nunca se recogen identificadores ni nombres de empleadores personas naturales ni de superiores, compañeros o representantes. No hay transferencia entre expedientes del dominio A y respuestas en ningún sentido.
- **RB-23 [024-A.5]:** entidad jurídica, organización declarada, nombre comercial, establecimiento, lugar efectivo de trabajo, entidad que contrata y entidad que recibe una factura son conceptos distintos y ninguno se infiere de otro. La ubicación registral no se usa como lugar de trabajo; el tipo de organización o su actividad no determinan el régimen laboral; una factura no prueba por sí sola una relación laboral; una coincidencia de identidad no valida las condiciones declaradas.

**[v0.7 candidata, precisiones de RB-01/04/05/07/09/13/15]** La ausencia respaldada exige afirmación explícita sobre afiliación, coincidencia de sujeto/sociedad/relación y tramo, procedencia verificable y comprobación apta. Un campo vacío, consulta incompleta, falta de aportaciones, declaración sin comprobar o certificado patronal no basta. Las observaciones (incluida la oposición declarativa y el conflicto entre respaldos aptos) no añaden estados a RB-01. Cuando coexisten estados por tramo, se conservan todos; si hay resumen, prevalece indeterminado sobre posible discrepancia, luego sin discrepancia y por último no aplica, con desglose obligatorio. El corte de hechos se interpreta en días civiles de `America/Guayaquil`, con marcas operativas UTC. La inmutabilidad no autoriza servir datos sujetos a eliminación protegida.

## 4. Casos de uso principales
**CU-01 · Consultar empresa:** visitante ingresa RUC (o identificador sintético) o nombre; el sistema normaliza, busca y muestra ficha con fuente. Alternativas: sin coincidencia, homónimos, fuente desactualizada. No se consulta afiliación individual.

**CU-02 · Diagnóstico privado:** trabajador autenticado crea expediente, registra obligaciones, abonos y sus asignaciones, períodos trabajados, períodos de afiliación y cuestionario; ejecuta análisis con una fecha de corte; revisa faltantes; corrige y exporta. Alternativas: datos incompletos, regla no validada o fuente indisponible; se muestra indeterminación o carácter experimental.

**[v0.7 candidata, extensión de CU-02]** En afiliación, distinguir declaración, respaldo simulado, oposición y faltantes por tramo; mostrar fundamento y límites del indicio. Antes de acceder a una evaluación conservada, volver a comprobar propiedad, visibilidad y eliminación aplicable.

**CU-03 · Actualizar directorio:** administrador de datos registra la fuente y su estado de licencia, carga archivo, previsualiza campos permitidos (simulación), valida, importa y recibe reporte de errores. Alternativas: archivo inválido o fuente sin licencia verificada; no modifica datos existentes.

**CU-04 · Administrar regla:** el administrador activa en 0.1 versiones experimentales con vigencia y manifiesto fijados. En el flujo normativo futuro, otra persona revisa y aprueba ese manifiesto antes de su activación; no se alteran informes históricos.

**CU-05 · Analizar mora simulada:** usuario de demo selecciona certificado ficticio y fecha de corte; el sistema presenta monto de capital, fechas, estado y limitaciones por separado de la afiliación. Si falta vigencia o verificación, se abstiene de afirmar el estado actual.

**CU-06 · Investigar condiciones ofertadas (futuro):** participante voluntario recibe información del estudio y decide participar; se registran variables mínimas; grabación solo con permiso separado; se revisa la transcripción, se anonimiza y se generan agregados. No se emplean entrevistas de selección como captación encubierta.

**CU-07 · Evaluación experimental de evidencia:** se muestran tripletas e indicadores WM/NC y salidas propias de las líneas base determinista y difusa. Conflicto, ambigüedad e insuficiencia tienen señales separadas. No produce decisiones.

## 5. Modelo lógico de datos
**[v0.5]** El detalle completo (tipos, restricciones e índices) está en `DATA-MODEL.md`.

| Entidad | Campos principales | Acceso |
|---|---|---|
| users, user_roles, sessions, invitations **[v0.5]** | identidad, roles, sesiones opacas, invitaciones de un solo uso | Propio / sistema |
| data_sources **[v0.5]** | código, nombre, estado de licencia | Administrador de datos |
| source_imports | id, fuente, versión, hash del archivo, simulación, resultado | Administrador de datos |
| import_row_errors **[v0.5]** | importación, fila, campo, código de error (sin valor) | Administrador de datos |
| companies | id, identificador tributario y su tipo **[v0.5]**, razón social autorizada, tipo de contribuyente, sector, fuente, fecha, sintético | Público limitado |
| cases | id, owner_id, company_id opcional, modalidad, fechas, tipo de conjunto **[v0.5]** | Propietario |
| work_periods **[v0.5]** | id, case_id, inicio, fin, nivel de verificación | Propietario |
| affiliation_periods | id, case_id, inicio, fin, origen declarado, nivel de verificación | Propietario |
| obligations | id, case_id, período, concepto, importe, vencimiento, nivel de verificación | Propietario |
| payments | id, case_id, importe, fecha, nivel de verificación, anulación | Propietario |
| payment_allocations **[v0.5]** | abono, obligación, importe asignado | Propietario |
| questionnaire_versions **[v0.5]** | versión, preguntas | Lectura pública |
| questionnaire_answers | case_id, versión, pregunta, respuesta | Propietario |
| legal_rules, legal_rule_versions **[v0.5]** | código, dimensión; versión, ciclo de vida, madurez, fuente, vigencia, referencia y hash de la lógica | Revisor/administrador de reglas; lectura controlada |
| rule_reviews **[v0.5]** | versión, revisor, decisión, observaciones, discrepancia interpretativa | Revisor |
| evaluations **[v0.5]** | case_id, fecha de corte, instantánea inmutable de entradas, hash, manifiesto de reglas | Propietario |
| findings | id, evaluation_id, regla/versión, dimensión, estado, madurez, explicación, entradas usadas, fundamento, faltantes, limitaciones | Propietario |
| audit_events | actor, rol, acción, objetivo, fecha, resultado, identificador de solicitud | Auditor |
| patronal_certificates | id, sintético (obligatorio en 0.1), empresa, capital_usd, emisión, fecha de corte, vigencia, alcance, fuente, verificación, estado **[v0.5]** | Demo |
| neutrosophic_assessments | hallazgo del expediente privado, proposición, T/I/F, indicadores, banderas, método, versión, rúbrica, parámetros, criterios y hash de entrada; la comparación anónima no se guarda | Propietario |
| Registro de eliminaciones independiente | tipo, UUID, fecha y secuencia desde la solicitud, sin contenido | Sistema de restauración |

Futuro: documents, evidence_reviews, community_reviews, moderation_events, aggregated_statistics, research_consents, research_observations. El consentimiento y los identificadores se guardan aparte del corpus; el dataset analítico contiene códigos aleatorios, categorías amplias y variables normalizadas. No usar datos reales de expedientes en repositorios Git, logs o entrenamiento sin base jurídica y autorización adecuadas. Separar identidades, documentos y agregados.

**[v0.7 candidata]** Añadir al modelo lógico de 0.1 fuentes sintéticas, afirmaciones y comprobaciones revisionadas, referencias exactas de procedencia, alcance original y trazas por segmento en la instantánea. Cada entidad pertenece al expediente y sus dependientes heredan su visibilidad. Esto no incorpora los documentos privados futuros ni modifica el esquema vigente.

**[v0.8] Modelo lógico del dominio B (almacenamiento separado, RF-35):** `research_instruments` y versiones; `research_variables` (diccionario versionado); `research_territorial_catalog` (versiones del catálogo oficial de provincias y cantones, con región derivada); `research_consent_texts` y registros de consentimiento separados del corpus; `research_imports` (manifiesto, huella, resultado, errores sin valores); `research_responses` (código aleatorio de respuesta, instrumento/versión, valores codificados, estado de calidad); `research_withdrawals` (huella del código de retiro, fecha); `research_snapshots` (conjunto congelado, manifiesto, huellas); `research_aggregates` (tablas con supresión aplicada). No contiene identidades, empleadores ni enlaces con el dominio A. Diseño físico pendiente de ADR. **[024-A.5]** Con el selector, `research_responses` solo añadiría V18, la actividad registrada derivada y la procedencia de cada una; el catálogo que consulta el dominio B es una instantánea mínima y versionada del UED (identificador, nombres normalizados, naturaleza jurídica y grupo de actividad). El modelo conceptual del UED (Organization, OrganizationEstablishment, OrganizationSource, OrganizationAttributeClaim y estados de coincidencia) está en la [especificación candidata](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md#7-modelo-conceptual-propuesta-no-tablas-autorizadas) y requiere el ADR HER-07.

## 6. Interfaces y fuentes externas
- Web responsive: directorio, ficha, acceso, expediente, pagos y asignaciones, períodos, cuestionario, resultados, exportación, demo y administración.
- API REST versionada. Rutas de referencia de v0.4 conservadas: GET /v1/companies; GET /v1/companies/{id}; POST /v1/cases; POST /v1/cases/{id}/payments; POST /v1/cases/{id}/evaluate; GET /v1/cases/{id}/report; DELETE /v1/cases/{id}. **[v0.5]** El contrato completo está en `API-SPEC.md`. Todas las rutas privadas verifican propiedad y permisos en servidor; los recursos ajenos responden como inexistentes. Los importes viajan como cadenas decimales, nunca como números de coma flotante.
- SRI y Supercias: importar únicamente campos y archivos cuya reutilización esté permitida; verificar condiciones, disponibilidad y actualización antes de conectar. Si no hay acceso autorizado, utilizar un directorio sintético para demo. No se presume que exista API pública. **[v0.5]** En 0.1 solo se usa el directorio sintético.
- IESS: enlaces a canales oficiales, registros proporcionados por el trabajador y simulación del certificado patronal; sin integración automática en MVP. El portal oficial ofrece un certificado que muestra capital en mora [1]. No se ha confirmado una API de reutilización masiva. Para investigación poblacional solicitar datos agregados o anonimizados al IESS.
- INEC: estadísticas públicas como contexto futuro, no como prueba individual.
- **[v0.8]** Fuentes de respuestas de investigación (HERMES, RF-33): exportación CSV de un formulario externo solo si su uso se autoriza tras evaluar tercero encargado, ubicación y transferencia de datos (decisión pendiente); archivos estructurados conformes al diccionario. El catálogo territorial oficial de provincias y cantones (clasificador geográfico del INEC; denominación, versión y acceso pendientes de verificación) se usa para RF-30. Las estadísticas oficiales de empleo (por ejemplo, la encuesta nacional de empleo del INEC; denominación y acceso pendientes de verificación) solo como referencia de comparación agregada, nunca para enlazar personas. **[024-A.5]** Fuentes candidatas del directorio de organizaciones (SRI como principal propuesta; Supercias, SEPS, ACESS, registro de organizaciones sociales y otras como complementarias; clasificación CIIU del INEC), todas **pendientes de verificación** de existencia, campos, versión y condiciones de reutilización; se obtienen solo como archivos oficiales aportados por el responsable o API oficial autorizada (RNF-25). Matriz en la [especificación del UED](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md#5-matriz-de-fuentes-institucionales-pendientes-de-verificación).

**[v0.7 candidata]** La evidencia privada se propone como contrato separado compatible con DIK-06; la siembra es interna y no ofrece carga documental por web. Las rutas, esquemas y tipos vigentes solo se podrían cambiar con autorización posterior.

## 7. Requisitos no funcionales
| ID | Requisito y criterio de aceptación propuesto |
|---|---|
| RNF-01 | 0.1: la API aplica rol y propiedad por método y recurso; PostgreSQL separa permisos de aplicación, migración y purga. RLS por propietario se exige antes de datos reales (RNF-13). Pruebas negativas para cada método privado, incluidos recursos hijos y casos borrados. |
| RNF-02 | HTTPS en despliegue, secretos fuera de repositorio, cifrado en almacenamiento según infraestructura; sin credenciales gubernamentales. |
| RNF-03 | Minimización, aviso de privacidad, finalidad explícita, mecanismo de acceso/rectificación/eliminación; revisión jurídica antes de datos reales. |
| RNF-04 | Objetivo de búsqueda p95 ≤ 2 s con 100.000 filas sintéticas y 10 usuarios concurrentes en entorno de prueba documentado. |
| RNF-05 | Evaluación determinista p95 ≤ 2 s para 100 pagos y 100 períodos, sin IA externa, en entorno documentado. |
| RNF-06 | Interfaz operable con teclado, etiquetas accesibles y contraste; objetivo WCAG 2.2 AA sujeto a auditoría. |
| RNF-07 | Cobertura de reglas críticas del 100% de ramas identificadas y ≥80% de cobertura de líneas del motor; CI bloquea regresiones. |
| RNF-08 | Instalación reproducible con configuración de ejemplo, migraciones y dataset sintético; instrucciones verificadas en entorno limpio. |
| RNF-09 | Copias de seguridad y restauración probada antes de piloto real; política de retención, RPO/RTO pendientes de aprobación. |
| RNF-10 | Cada hallazgo incluye versión de regla, datos usados y limitaciones; sin dependencias de LLM para cálculos financieros. |
| RNF-11 | Ante indisponibilidad de fuente, conservar última versión autorizada con fecha y aviso; no inventar resultados. |
| RNF-12 | MVP verificable localmente y sin dependencias externas en ejecución ni infraestructura contratada. Remoto y CI alojada son opciones de desarrollo con autorización independiente; no son condición de salida de ATLAS. |
| **RNF-13 [v0.5]** | Políticas de seguridad a nivel de fila (RLS) de PostgreSQL activas y probadas sobre todas las tablas de propietario antes de incorporar cualquier dato real (condición de Puerta B). Desde 0.1 la API fija el usuario de la transacción para permitir su activación sin rediseño. |
| RNF-14 | Purga operativa dentro de 30 días desde la solicitud confirmada (provisional), incluidas instantáneas, informes y resultados APOLLO. Copias retenidas hasta 30 días desde su creación (provisional); última copia con datos eliminados vence a más tardar 60 días desde la solicitud. Antes de reabrir, toda restauración reaplica el registro independiente y revoca todas las sesiones restauradas. |
| RNF-15 | Misma entrada canónica, fecha de corte, método y manifiesto fijado producen los mismos bytes de resultado de cálculo; UUID y fechas de registro quedan fuera del cálculo. DIKE usa dinero decimal exacto; APOLLO usa aritmética determinista sin `float`, con contrato de serialización propio. |
| **RNF-16 [v0.8]** | Minimización del dominio B: sin identificadores directos, contactos, empleadores, establecimientos, ubicaciones precisas ni texto libre en R1; cada variable con justificación aprobada (RF-30). **[024-A.7]** RNF-16 regula la minimización del **corpus científico y de las respuestas**; el catálogo institucional que consulta el selector se rige por RNF-25 y la privacidad de su consulta, por RNF-24. **[024-A.2]** La ubicación se limita al **lugar de trabajo**, nunca al domicilio: provincia y cantón opcionales; sin parroquia, dirección ni coordenadas. Una variable territorial que la evaluación de privacidad considere excesiva se reduce de granularidad antes del piloto. |
| **RNF-17 [v0.8]** | Control de divulgación: umbral mínimo de celda **k = 10** **[024-A.4, notación única]**: una celda se publica solo si n ≥ k y se suprime si n < k (equivale a la regla «n<10» de §14.1; valor inicial sujeto a D-23; no es garantía de anonimato), supresión complementaria y evaluación de combinaciones de cuasi-identificadores antes de cualquier exportación agregada. **[024-A.2]** La granularidad de publicación se decide aparte de la de recopilación (por defecto región o provincia; cantón solo si cumple los criterios territoriales). Solo se publican tablas preregistradas; sin consultas libres sobre microdatos; se impide reconstruir valores suprimidos por diferencia entre geografías anidadas, totales o publicaciones sucesivas. El acceso a respuestas individuales se restringe al investigador designado. |
| **RNF-18 [v0.8]** | Aislamiento del corpus: base o esquema, roles, respaldos y bitácora propios; RLS o separación de base equivalente activa antes de R1; ningún rol del dominio A con acceso. |
| **RNF-19 [v0.8]** | Conservación del dominio B definida y aprobada antes de R1 (respuestas, consentimientos, códigos de retiro, instantáneas, agregados), incluida purga verificable y su relación con respaldos. |
| **RNF-20 [v0.8]** | Reproducibilidad del análisis: misma instantánea, protocolo y versión de análisis producen los mismos bytes de resultado agregado. |
| **RNF-21 [v0.8]** | Instrumento accesible (objetivo WCAG 2.2 AA) y usable en móvil, con lenguaje claro y tiempo de respuesta estimado declarado. |
| **RNF-22 [v0.8]** | Sin analítica, rastreadores, fuentes ni scripts de terceros en el instrumento propio; sin registrar IP, agente de usuario o huella de dispositivo en el corpus. |
| **RNF-23 [v0.8]** | Protocolo de incidentes de seguridad y brechas del dominio B, con responsable, plazos y notificación según revisión jurídica, aprobado antes de R1. |
| **RNF-24 [024-A.5, precisado en 024-A.7]** | Privacidad de la búsqueda del selector: el texto consultado no se persiste ni se registra en el corpus, en los registros técnicos del servidor, del proxy o de la infraestructura (hosting, CDN) ni en servicios de terceros, y la derivación de categorías ocurre en el dispositivo. **La búsqueda directa en el servidor queda excluida de la Modalidad 1.** El mecanismo (búsqueda por bloques o descarga local completa, D-41, con ADR) debe acotar y documentar: la información observable durante la transmisión (por ejemplo, el prefijo de un bloque) con un tamaño mínimo de bloque; la imposibilidad de correlacionar consultas y respuestas por sesión, dirección, momento u otro identificador; la caché HTTP y del *service worker*; el autocompletado del navegador; cualquier persistencia accidental en el dispositivo, incluidos los informes de error; la ausencia de telemetría; y el riesgo en dispositivos compartidos. Eliminar cookies o registros de aplicación no demuestra por sí solo la privacidad de una búsqueda. |
| **RNF-25 [024-A.5]** | Fuentes y minimización del directorio: solo archivos oficiales obtenidos legítimamente o API oficial documentada y autorizada, con condiciones de reutilización verificadas antes de importar (D-40); sin scraping, ingeniería inversa, endpoints no documentados ni credenciales tributarias; sin personas naturales, representantes, teléfonos, correos ni domicilios. El dominio B usa una instantánea mínima y versionada del catálogo, sin acceso a tablas del dominio A. |

## 8. Arquitectura propuesta (decisión técnica revisable)
Monolito modular: Next.js + TypeScript; Python + FastAPI + Pydantic; PostgreSQL local sin Supabase; Docker Compose, Git y pruebas locales. `pg_trgm` es candidato con consumidor y prueba de rendimiento. Remoto privado y CI alojada requieren permiso independiente. Dinero con Decimal, autenticación propia con bibliotecas maduras y registro cerrado, demo aislada. APOLLO en Python puro, separado de reglas normativas. Sin Redis, microservicios, GPU, vectorización ni modelos generativos en 0.1. Las tecnologías documentales y experimentales posteriores se evaluarán en sus fases mediante ADR. Detalle en `THEMIS-SAD-v0.1.md`.

## 9. Plan científico: neutrosofía
Hipótesis: representar explícitamente apoyo, indeterminación y refutación podría mejorar la gestión de evidencia incompleta o contradictoria respecto de métodos base. No se presume superioridad.

La proposición analizada será un hallazgo concreto, no la reputación de una empresa. N(x) = (T,I,F), cada componente entre 0 y 1. T representa apoyo a la proposición; F, apoyo a su negación; I, incertidumbre operacionalizada mediante criterios predefinidos. Debe especificarse cómo se ponderan fuentes, se agregan evidencias y se gestionan dependencias y contradicciones. Los valores no son probabilidades ni determinaciones jurídicas. No fijar umbrales de producción hasta validación.

Comparar motor determinista, lógica difusa y método neutrosófico sobre los mismos casos sintéticos etiquetados por especialistas; si se dispone de datos reales autorizados, evaluar por separado. Separar desarrollo y prueba para evitar fuga de datos. Medir precisión, sensibilidad, F1, falsos positivos, abstención, cobertura de decisiones y concordancia entre revisores. Reportar limitaciones y resultados negativos. El artículo científico es un entregable de investigación independiente del lanzamiento del MVP.

### 9.1 Implementación experimental mínima
**Experimental.** `RESEARCH-METHODOLOGY.md` §§4–5 y ADR-0019 definen el método con `max`, aplazan `prob_sum` y fijan APO-07 antes de implementar APOLLO. No bloquea ATLAS ni implica validación científica.

- **Método de referencia `apollo.wm`:** instanciación restrictiva de la media de v0.4, no una restricción de la ERS original. Conserva la media ponderada independiente y `(0,1,0)` si falta evidencia; su reducción por criterio, alcance y pérdida de información se fijan en RESEARCH-METHODOLOGY §4.
- **Método candidato `apollo.nc` (v0.2, canales independientes):** T y F se obtienen de evidencias favorables y contrarias por separado; I se obtiene de canales propios (ausencia, ambigüedad, déficit de calidad); las evidencias de igual procedencia y polaridad no se cuentan dos veces, pero las de polaridad opuesta dentro de una misma procedencia se conservan como contradicción interna; se reportan por separado la intensidad absoluta de la contradicción y su equilibrio relativo.
- Conservar criterios, pesos, rúbrica y parámetros; no forzar suma unitaria. Una contradicción puede producir T y F elevados; no equivale a culpabilidad. No emitir decisiones automáticas ni umbrales jurídicos; los umbrales de la etiqueta epistémica son valores ilustrativos no calibrados. Comparar con reglas simples que también permitan abstención y con un método difuso; especialistas deben revisar la rúbrica antes de datos reales. Ninguna formulación se presenta como científicamente validada.

**[v0.7 candidata]** La retrospectiva de DIKE no modifica el dominio de APOLLO. Registrar exclusión de observaciones posteriores a `as_of` o abstención cuando no pueda producirse una entrada elegible, sin sustituir fechas ni alterar métodos y rúbricas. APO-07 precede al adaptador ejecutable; el resultado experimental permanece separado de AFF-001.

### 9.2 **[v0.8]** Neutrosofía sobre datos de investigación (experimental)
La proposición de §9 es un hallazgo de un expediente. RF-39 propone una proposición distinta: la consistencia de un conjunto de respuestas declarativas (por ejemplo, incertidumbre por «no sé» y contradicción entre ítems relacionados). Requiere especificar proposición, rúbrica, canales y líneas base propios y una revisión científica independiente específica (**APO-08 propuesta**), además de APO-07. No modifica los métodos `apollo.wm` ni `apollo.nc`, no altera estadísticas descriptivas y no se interpreta como probabilidad ni como veracidad del participante.

## 10. Pruebas de aceptación y trazabilidad
Detalle en `TEST-PLAN.md` y `TRACEABILITY-MATRIX.md`.

| Prueba | Requisitos | Resultado esperado |
|---|---|---|
| PA-01 | RF-02–04 | Importación repetible, búsqueda exacta y parcial, procedencia visible, sin exposición de datos personales; personas naturales y fuentes sin licencia rechazadas **[v0.5]**. |
| PA-02 | RF-01,05,12, RNF-01 | Usuario A no puede leer/modificar/eliminar el caso de B; eliminación propia funciona; sin invitación no hay alta **[v0.5]**. |
| PA-03 | RF-06–07 | USD 500 − 150 − 160 = 190; corte anterior al pago, vencimiento inclusivo, atraso histórico, fechas desconocidas, anulación, excedentes separados y dos escrituras concurrentes sin sobreasignación. |
| PA-04 | RF-08–10 | Datos faltantes producen indeterminado; discrepancia de fechas produce alerta preliminar. |
| PA-05 | RF-09–10 | Facturación sin más datos no produce conclusión de dependencia. |
| PA-06 | RF-10–11,14, RNF-10, RNF-15 | Repetición de evaluación idéntica; informe indica versión, fecha de corte y fundamentos; regla no validada marcada experimental; separación de funciones en activación **[v0.5]**. |
| PA-07 | RF-13, RNF-02–03 | Bitácora sin datos sensibles y de solo inserción; secretos ausentes; revisión de privacidad documentada. |
| PA-08 | RNF-04–08,11 | Pruebas de carga, accesibilidad, cobertura, instalación y fallo de fuente documentadas. |
| PA-09 | RF-17 | MVP: tripletas reproducibles, caso faltante, contradicción (intensidad y equilibrio), deduplicación por procedencia sin pérdida de contradicción, propiedades matemáticas verificadas y explicación de pesos; futura comparación experimental. |
| PA-10 | RF-19–22 | Futuro: moderación, rectificación, agregados seguros e integración autorizada. |
| PA-11 | RF-23–24,28 | Demo aislada: certificado con cero capital no implica afiliación completa; certificado vencido se etiqueta; sin datos reales; dimensiones independientes. |
| PA-12 | RF-15–16,18,25–27 | Futuro: extracción revisable, consentimiento, anonimización, verificación y evaluación científica documentadas. |
| PA-13 | RNF-09, RNF-14, RF-12 | Con reloj simulado, purga dentro de 30 días; restaurar copias anteriores antes y después de purgar no da acceso al objeto ni a sesiones antiguas. Ensayo operativo completo antes de Puerta B. |
| PA-14 | RNF-12 | Instalación y verificación local documentadas; ejecución y demo sin dependencias de red externa; remoto y CI alojada no bloquean la salida. |
| PA-15 | RNF-13 | Antes de B: con el rol real de aplicación y RLS activo, lecturas y escrituras ajenas se deniegan, incluido sobre hijos, sin contexto y tras reutilizar conexiones. |
| **PA-16 [v0.8]** | RF-29, RF-30, RF-42, RB-18 | Con respuestas sintéticas: instrumento y diccionario versionados; versión aprobada inmutable; NS, NA, PNR y omisión codificados distinto de valores y nunca imputados sin regla preregistrada. |
| **PA-17 [v0.8]** | RF-31, RNF-03 | Sin consentimiento de la versión vigente no se guarda respuesta; consentimiento separado del corpus. |
| **PA-18 [v0.8]** | RF-33, RF-34 | Importación sintética: columnas identificativas o fuera del diccionario rechazan el lote; reimportación idempotente; exclusiones trazadas al protocolo. |
| **PA-19 [v0.8]** | RF-35, RB-16, RNF-18, RNF-22 | Pruebas negativas de separación: roles del dominio A no leen el corpus y viceversa; no existe ruta que convierta respuestas en evidencia o hallazgos. El prototipo del instrumento no carga recursos de terceros ni guarda IP, agente de usuario o huella de dispositivo. |
| **PA-20 [v0.8]** | RF-38, RNF-17, RB-19 | Agregados sintéticos con celdas pequeñas suprimidas y supresión complementaria; ninguna salida por empleador. **[024-A.2]** Con cantones sintéticos pequeños, ningún valor suprimido se obtiene por diferencia entre cantón, provincia y región ni entre dos publicaciones. |
| **PA-21 [v0.8]** | RF-37, RF-41, RNF-20, RB-17, RB-20 | Misma instantánea y versión producen los mismos bytes; desviaciones del preregistro registradas; toda salida declara población alcanzada, tamaño, fechas y sesgos, y separa resultados empíricos de experimentales. |
| **PA-22 [v0.8]** | RF-36, RB-21 | Retiro con código sintético antes y después del congelamiento con el comportamiento documentado. |
| **PA-23 [v0.8]** | RNF-16, RNF-17 | Evaluación documentada de riesgo de reidentificación sobre combinaciones de variables del instrumento antes de R1. **[024-A.2]** Incluye cantón × sector × remuneración × antigüedad, cantones pequeños, trabajadores remotos (cuyo lugar de trabajo puede coincidir con el domicilio) y la decisión documentada de mantener o reducir cada variable territorial. **[024-A.5, corregido en 024-A.9]** Si se activa el selector, la evaluación considera las combinaciones pertinentes de: actividad económica **declarada** por el participante (V03); actividad económica **registrada** de la organización, derivada mediante el selector (variable distinta de V03, cuyo identificador definitivo asignará MNE-06); naturaleza jurídica (V18); procedencia individual de cada variable derivada (V19); provincia y cantón cuando corresponda (V02, V16); y las demás variables autorizadas pertinentes (por ejemplo, remuneración V09 y antigüedad V07). Incluye organizaciones únicas o pequeñas en su territorio, el riesgo de represalias, el riesgo de reconstrucción por diferencia y el riesgo residual. Se aplica el umbral inicial k = 10 con supresión complementaria, que **no** es garantía de anonimización ni autoriza por sí mismo ninguna publicación. |
| **PA-24 [024-A.4]** | RF-32, RNF-22 | Línea R0, prototipo local con respuestas sintéticas y sin exposición a internet: el envío a un instrumento aprobado es reproducible; el corpus no contiene IP, agente de usuario, huella de dispositivo ni marcas de tiempo más precisas que M02; el instrumento no carga recursos de terceros; la protección contra envíos automatizados no identifica personas ni usa servicios externos. La verificación en el canal real se exige en la Puerta B-R (CP-05, CP-17), no en R0. |
| **PA-25 [024-A.4]** | RF-39, RB-15, RB-20 | Solo ejecutable tras aprobarse APO-07 y APO-08; hasta entonces no aplica y no bloquea R0 ni R1. Con respuestas sintéticas: las salidas se rotulan experimentales y se presentan separadas; las estadísticas descriptivas e indicadores de la misma instantánea son idénticos en bytes con y sin la ejecución experimental; ninguna salida se expresa como probabilidad ni como veracidad del participante. |
| **PA-26 [024-A.4]** | RF-40, RF-38, RB-17 | Con respuestas sintéticas: cada indicador candidato declara fórmula, numerador, denominador muestral, versión, fecha de instantánea y limitaciones; se calcula de forma reproducible desde la instantánea con la supresión de RF-38 aplicada; no existe ruta de publicación en las líneas R0 y R1 (la publicación sigue RF-20/RF-21 y la línea OBS). |
| **PA-27 [024-A.5]** | RF-43, RB-22 | Con catálogo y participantes sintéticos: cada ruta del selector (encontrada, ambigua, no encontrada, persona particular, desconocido, prefiero no identificar, prefiero no responder) permite completar la encuesta sin RUC; la persona particular no se identifica; en configuración R1 no existen campos de nombre ni RUC manual. |
| **PA-28 [024-A.5]** | RF-44, RNF-25, RB-23 | Importación de un catálogo sintético UED: procedencia, versión, fecha y huella registradas; reimportación idempotente; identificadores fuera de `^SYN[0-9]{10}$`, personas naturales y campos personales rechazados sin registrar valores; homónimos y conflictos entre fuentes conservados sin fusión; varios establecimientos por organización; la ubicación registral no alimenta variables territoriales. |
| **PA-29 [024-A.5]** | RF-45, RB-23 | Estados de coincidencia correctos; la ambigüedad exige selección explícita; ninguna coincidencia se amplía por similitud ni se marca verificada automáticamente; lo declarado no entra en el catálogo oficial; la naturaleza y la actividad no se infieren del nombre. |
| **PA-30 [024-A.5, precisada en 024-A.7, corregida en 024-A.9]** | RF-46, RB-19, RB-22, RNF-24, RNF-25, RF-35 | Con datos sintéticos, se verifican por separado tres estructuras. **(A) Catálogo institucional versionado (UED, HERMES):** puede contener, cuando se autorice, identificadores institucionales, razón social, nombre comercial, clasificación económica, naturaleza jurídica, procedencia y versión, limitados a lo necesario según RNF-25; sin identificadores de personas naturales ni datos personales innecesarios; el catálogo no se vincula a respuestas. **(B) Corpus e instantánea científica (dominio B):** tras una respuesta en Modalidad 1 no contienen RUC, razón social, nombre comercial ni identificador interno que permita reconstruir el vínculo con una organización, ni identificadores de personas naturales; solo las variables científicas autorizadas y las categorías derivadas pertinentes, sujetas a PA-23. **(C) Registros técnicos:** se evalúan por separado la información observable en la transmisión, la correlación entre consultas y respuestas, los registros de aplicación, de infraestructura y de alojamiento, la caché, el autocompletado, la persistencia accidental, la telemetría, los informes de error y los dispositivos compartidos; ninguno debe permitir reconstruir el vínculo entre una respuesta y una organización. Eliminar cookies o registros de aplicación no basta como prueba. La búsqueda directa en el servidor no existe en la Modalidad 1; no existe ruta ni campo para la Modalidad 2 y un intento de configurarla se rechaza; la Modalidad 3 sigue disponible. |

**[v0.7 candidata R2]** Los [oráculos corregidos](AFFILIATION-EVIDENCE-ACCEPTANCE-v0.7-R2.md) separan derivación, segmentos, resumen/presentación, seguridad/restauración y controles científicos. Son criterios verificables de diseño, no pruebas de software ejecutadas. Amplían PA-02/04/06/07/13/15 sin sustituir sus criterios originales; PA-09 sigue condicionado a APO-07. El plan deberá medir el costo de segmentación, carga, trazas y purga sin rebajar RNF-04/05/07/15.

## 11. Backlog de ejecución (orden, no calendario comprometido)
**[v0.5]** El backlog priorizado y sus criterios de aceptación están en `BACKLOG.md`.
**[v0.7 candidata R2]** Una sola [ruta crítica D2](ATHENA-AFFILIATION-REMEDIATION-R2.md#3-ruta-crítica-d2): aprobación y autorización posterior → modelo privado sintético → controles DIK-02/12/13 → política y reglas DIK-08 → AFF-001 e instantáneas DIK-09 → entrega formal DIK-10. Puede prepararse DIK-08 en paralelo con el modelo y controles, sin adelantar la habilitación de DIK-09 ni exponer datos sin protección. Se reutiliza la base local declarativa de DIK-06, no se la presenta como evaluación formal.

**[v0.8]** Se proponen dos líneas: **Línea A** (motor computacional: N-01, N-02, DIK-09/AFF-001, OBS-02, informes, APOLLO) y **Línea B** (investigación R0 → R1). Backlog, dependencias y hoja de ruta en la [planificación v0.8](ATHENA-v0.8-PLANNING.md); los identificadores de backlog allí son propuestos hasta su aprobación.

La conciliación DIK-05/D1, el cuestionario DIK-07/D4 y la mora DIK-11/D3 conservan sus aceptaciones y son ramas complementarias del MVP completo, no prerrequisitos de esta demo. PA-04 no se cierra con D2. ARTEMIS requiere su etapa y Puerta B, DIONYSUS es posterior y opcional, y APOLLO conserva APO-07 como revisión independiente previa; MNEMOSYNE mantiene el corpus separado de los expedientes.

Definición de terminado: código revisado, pruebas aprobadas, documentación actualizada, sin defectos críticos abiertos, requisitos trazados y sin datos reales no autorizados. La demo interna puede usar reglas experimentales claramente identificadas. La apertura a usuarios reales exige validación jurídica y de privacidad; el MVP no equivale a una aprobación institucional.

## 12. Gestión de cambios y decisiones pendientes
Cada solicitud de cambio debe indicar motivo, requisito afectado, versión objetivo, impacto en datos/seguridad/costo, criterio de aceptación y aprobación del responsable. No añadir funciones fuera del MVP sin reemplazar alcance o moverlas a una versión posterior. Mantener historial de cambios y decisiones de arquitectura (ADR). **[v0.5]** Las revisiones publicadas de la ERS no se editan; cada cambio produce una nueva revisión.

**[Antecedente v0.7]** PROMPT 019 acepta las decisiones de requisitos y diseño en el alcance sintético indicado en el [registro de aprobación](ATHENA-ERS-v0.7-APPROVAL.md). Quedan pendientes de autorización el esquema y las migraciones, los contratos privados, la configuración de siembra y comprobación, las versiones y manifiestos ejecutables y el diseño operativo de entrega, con OBS-01 y OBS-02. La baja individual y la reconstrucción histórica general quedan diferidas; APO-07 y Puerta B conservan sus condiciones independientes. Aprobar la ERS no autoriza implementación ni activa una regla normativa.

**[v0.8] Estado de decisiones:** la [matriz del acta vigente](ATHENA-ERS-v0.8-APPROVAL.md#4-matriz-de-decisiones-d-14-a-d-41) registra las diez decisiones autorizadas y las dieciocho pendientes y sustituye a las matrices de 024-A y 024-A.1 como referencia de estado. Siguen pendientes la revisión jurídica de LOPDP aplicada al dominio B (responsable del tratamiento, base de licitud, transferencias, derechos), la ruta de revisión ética (comité aplicable pendiente de verificación) y APO-08 como propuesta. La activación no autoriza R1, formularios publicados ni contacto con participantes.

Pendientes antes del piloto: confirmar fuentes autorizadas y licencias de reutilización; validar Código del Trabajo, Ley de Seguridad Social, resoluciones IESS y LOPDP con textos oficiales vigentes; conseguir revisor laboralista; definir retención, capacidad y presupuesto; aprobar metodología neutrosófica (revisión científica independiente) y de calificaciones; comprobar disponibilidad de nombre comercial; **[v0.5]** confirmar algoritmo oficial del dígito verificador del RUC; validar jurídicamente el plazo de purga de 30 días y la política de respaldos; definir RPO/RTO. No hay acceso institucional ni colaboración confirmada. Este documento no constituye dictamen jurídico ni afirma cumplimiento formal con una norma de especificación.

Referencias de trabajo para verificación posterior: https://www.sri.gob.ec/ · https://www.supercias.gob.ec/ · https://www.iess.gob.ec/ · https://www.trabajo.gob.ec/ · https://www.ecuadorencifras.gob.ec/ . La estructura se inspira en prácticas de especificación de requisitos (ISO/IEC/IEEE 29148), sin declarar certificación ni conformidad.

## 13. Diseño de producción y nomenclatura
**[v0.5]** La nomenclatura completa queda aprobada por el responsable del proyecto. Los nombres son etiquetas de módulos o fases, no modelos entrenados ni servicios independientes obligatorios. THEMIS es el nombre del sistema completo.

| Nombre | Función aprobada | Versión |
|---|---|---|
| ATHENA | Arquitectura y planificación (exclusivamente fase; sin módulo de software) | Fase 00 |
| ATLAS | Infraestructura: repositorio, entornos, configuración y CI | Fase 01 / MVP |
| DIKE | Núcleo funcional: identidad, directorio, expedientes, conciliación, reglas, evaluaciones, informes, mora demo, auditoría; **recuperación jurídica (corpus normativo) en 0.2** | MVP |
| HERMES | Ingeniería de datos: importación autorizada, normalización, validación y procedencia | MVP parcial |
| APOLLO | Computación neutrosófica experimental y métodos de comparación | MVP parcial (experimental) |
| ARTEMIS | Inteligencia documental: extracción PDF/OCR con revisión | 0.2 |
| DIONYSUS | Explicaciones y generación de contenido sin datos sensibles; en 0.1 las explicaciones son plantillas deterministas de DIKE | Posterior, opcional |
| HEPHAESTUS | Ingeniería y calidad: herramientas de desarrollo y pruebas; no agente autónomo en producción | Transversal |
| MNEMOSYNE | Investigación científica: protocolos, datos sintéticos, experimentos y resultados | Transversal |
| ZEUS | Integración final y lanzamiento según las puertas | Fase 09 |

DIKE (Domain Intelligence & Knowledge Engine, expansión inglesa propuesta) centraliza la lógica de dominio. ATLAS proporciona los cimientos tecnológicos sobre los que se ejecutan los componentes.

Flujo: interfaz Next.js → API FastAPI → DIKE (servicios de identidad, directorio, casos, reglas y evaluación) → PostgreSQL. APOLLO recibe entradas estructuradas, no credenciales ni expedientes completos. HERMES importa archivos permitidos mediante validación previa. El API central aplica permisos; no hay agentes con acceso libre a internet, sistemas patronales o IESS.

ATLAS establece el esqueleto local, perfiles aislados, migración base y verificación reproducible. Contratos, migraciones y controles de dominio se introducen con sus consumidores. No se requiere remoto. Dependencias fijadas y secretos fuera del repositorio.

Endpoints adicionales: GET /v1/demo/patronal; POST /v1/cases/{id}/experimental-assessment (solo expedientes sintéticos en MVP); **[v0.5]** GET /v1/demo/apollo/scenarios y POST /v1/demo/apollo/scenarios/{id}/assess. El servicio de investigación futura será separado y sin rutas públicas de consulta individual. No se expone ningún endpoint de captura remota o consultas masivas.

## 14. Programa de investigación aplicada
| Línea | Pregunta de investigación | Fuente admisible |
|---|---|---|
| THM-R01 | ¿Cómo detectar posibles discrepancias de afiliación? | Casos sintéticos; registros propios aportados legítimamente |
| THM-R02 | ¿Qué modalidades se ofrecen a candidatos en pymes? | Ofertas públicas reutilizables; entrevistas y encuestas voluntarias |
| THM-R03 | ¿Cómo se distribuye y evoluciona la mora patronal? | Estadísticas institucionales agregadas; certificados autorizados |
| THM-R04 | ¿Qué discrepancias existen entre pagos y acuerdos? | Casos sintéticos y registros privados autorizados |
| THM-R05 | ¿Aporta valor la representación neutrosófica? | Corpus de evaluación con etiquetas y protocolo reproducible |
| **THM-R06 [v0.8]** | ¿Qué condiciones de afiliación, contratación, jornada y pago declaran trabajadores que responden voluntariamente en Ecuador? (exploratorio) | Encuesta voluntaria sin identificación directa tras Puerta B-R; respuestas sintéticas en la línea R0 |

Metodología detallada en `RESEARCH-METHODOLOGY.md`.

### 14.1 Protocolo de campo (fuera del MVP)
Estudio exploratorio propuesto: 30–50 entrevistas voluntarias con representantes o trabajadores de microempresas y pymes; no constituye muestra representativa nacional. Reclutar por invitación neutral separada de procesos de selección propios. Informar finalidad, responsable, tratamiento, retención y derechos; obtener autorización independiente para audio y uso científico. Permitir participar sin grabación. No registrar origen étnico, religión, contactos privados ni identidades innecesarias. Consultar marco SPDP [2–3] y revisión ética/jurídica antes de iniciar. No enviar grabaciones a servicios de IA externos sin evaluación y autorización apropiadas.

Variables: sector, provincia, tamaño según criterio documentado, cargo generalizado, rango salarial USD, modalidad ofrecida, jornada, presencialidad, afiliación declarada, periodicidad de pago y autonomía. Cada campo lleva fuente, fecha y estado de verificación. Categorías desconocidas permanecen desconocidas. Controlar sesgo de selección y duplicados; no publicar audios ni citas identificables. Política propuesta: eliminar audios tras transcripción revisada y como máximo 30 días, salvo obligación aplicable y justificación aprobada; no iniciar hasta aprobar la política completa. En publicaciones suprimir celdas pequeñas (umbral inicial n<10, no garantía de anonimato) y evaluar combinaciones reidentificables.

### 14.2 Mora patronal
MVP: registros ficticios sin consultas reales. Investigación posterior: solicitar al IESS series agregadas por sector, provincia, tamaño y período, con denominadores y definiciones. Si solo se dispone de certificados autorizados, tratar el conjunto como muestra no probabilística. Medir proporción con mora dentro de la muestra, capital registrado y cambios temporales comparables; distinguir conteo de empleadores y monto de deuda. Sin denominador válido no estimar tasa poblacional. No construir listas negras ni perfiles de personas; no automatizar capturas de portales ni eludir controles. Cualquier conexión requiere permiso, documentación de interfaz y revisión jurídica.

### 14.3 **[v0.8]** Encuesta exploratoria (líneas R0 y R1)
Estudio exploratorio, transversal y no probabilístico sobre condiciones laborales y afiliación declaradas. Preguntas, hipótesis exploratorias, población, muestreo, sesgos, diccionario de variables, limpieza, análisis y limitaciones en la [propuesta MNEMOSYNE](MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md). Las variables de §14.1 se reutilizan donde coinciden; las de la encuesta se justifican individualmente. No se usan expedientes del dominio A (RB-12). **[024-A.4]** Las condiciones vinculantes para diseñar el protocolo, el diccionario y el instrumento están en el [registro de observaciones vinculantes](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md).

## 15. Plan de entrega y paso a producción
**Cronograma histórico orientativo de v0.5/v0.6.** Se conserva como antecedente del MVP completo, sin compromiso de fechas ni efectos de precedencia. DIK-05 y DIK-07 no preceden al corte focalizado de D2; para ese corte rige exclusivamente §11 y la ruta R2 enlazada allí.

| Etapa | Semana | Resultado verificable |
|---|---|---|
| Arquitectura (ATHENA) **[v0.5]** | 0 | Documentos y ADR aprobados por el responsable |
| Fundamentos (ATLAS) | 1 | Git local, esqueleto, perfiles aislados, migración base y verificación local |
| Directorio y permisos (DIKE / HERMES) | 2 | Búsqueda e importación reproducible; aislamiento de cuentas |
| Expedientes y pagos (DIKE) | 3–4 | Conciliación exacta y cuestionario; pruebas de casos límite |
| Motor jurídico preliminar (DIKE) | 5 | Reglas versionadas, afiliación e informe explicable |
| Mora y APOLLO | 6 | Certificados ficticios y evaluación neutrosófica reproducible |
| QA y demo (HEPHAESTUS / ZEUS) | 7–8 | Pruebas de aceptación, landing, manual y presentación técnica |

### 15.1 Nomenclatura de fases de producción
| Fase | Nombre | Responsabilidad |
|---|---|---|
| 00 | ATHENA | Arquitectura y planificación |
| 01 | ATLAS | Infraestructura |
| 02 | DIKE | Núcleo funcional |
| 03 | HERMES | Ingeniería de datos |
| 04 | APOLLO | Computación neutrosófica |
| 05 | ARTEMIS | Inteligencia documental (0.2) |
| 06 | DIONYSUS | Explicaciones y generación de contenido (posterior, opcional) |
| 07 | HEPHAESTUS | Ingeniería y calidad (transversal) |
| 08 | MNEMOSYNE | Investigación científica (transversal) |
| 09 | ZEUS | Integración y lanzamiento según las puertas |

Las pruebas y la documentación comienzan desde la fase inicial; ARTEMIS y DIONYSUS no son condiciones para el MVP 0.1. Ninguna fase se inicia sin aprobación expresa del responsable.

**Puerta A, demo [v0.5]:** demostración local, solo datos ficticios, sin acceso a fuentes privadas, sin resultados normativos no revisados presentados como definitivos. **Puerta B, piloto con personas:** revisión jurídica y de privacidad, RLS activo y probado (RNF-13), consentimiento cuando corresponda, pruebas de seguridad, restauración, purga validada, atención de derechos, protocolo de incidentes, infraestructura con HTTPS y responsable definidos. **Puerta C, integración institucional:** autorización formal, acuerdo de datos, requisitos del IESS y auditoría. Ninguna puerta posterior es automática.

**[v0.8] Puerta B-R, piloto de investigación con personas:** criterios específicos del dominio B, adicionales a los de la Puerta B aplicables: revisión jurídica y ética documentadas; información al participante y consentimiento aprobados; mecanismo de retiro; política de conservación (RNF-19); control de acceso y separación de identidades operativas (B-07); seguridad del almacenamiento y aislamiento (RNF-18); protocolo de incidentes (RNF-23); minimización (RNF-16); evaluación de reidentificación y umbrales (RNF-17, PA-23); validación completa con respuestas sintéticas (PA-16 a PA-22 y PA-24). **[024-A.4]** Además: autorización específica de la fase cognitiva antes de involucrar a cualquier persona; decisiones que no pueden diferirse; separación entre operador y aprobador; gestión de conflictos de interés; invitaciones neutrales y voluntarias; accesibilidad verificada; prevención de abuso sin rastreadores ni servicios de terceros; y evaluación de impacto en protección de datos cuando la revisión jurídica la exija. **[024-A.5]** Si R1 incluye el selector de organizaciones: modalidad aprobada expresamente y Modalidad 2 excluida, catálogo con fuentes verificadas, privacidad de la búsqueda comprobada y evaluación de divulgación ampliada (CP-19 a CP-22). Detalle y criterios de aceptación del piloto (CP-01 a CP-22) en la [propuesta MNEMOSYNE](MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md#7-criterios-de-aceptación-de-la-recopilación-piloto). La Puerta B-R no se cierra con esta revisión ni con su aprobación.

Entregables: código fuente (repositorio público, propiedad reservada **[v0.8]**), README de instalación, ERS, SAD/ADR, diccionario de datos, contrato API OpenAPI, matriz de pruebas, guía de demo, protocolo científico y resumen ejecutivo. La presentación al IESS propondrá una evaluación técnica voluntaria; no afirmará respaldo institucional ni ofrecerá beneficios a funcionarios a cambio de actuaciones personales. Separar todo reclamo laboral propio del estudio y de la colaboración institucional.

## 16. Referencias verificadas y pendientes
[1] IESS, Certificado de obligaciones patronales: https://www.iess.gob.ec/es/web/empleador/certificado-de-obligaciones-patronales — confirma la existencia del servicio y que el certificado muestra capital de obligaciones en mora. No acredita permiso de extracción ni API.

[2] SPDP, Consentimiento: https://www.spdp.gob.ec/docs/proteccion-de-datos-personales/general/consentimiento/ — referencia de protección de datos; revisar aplicación concreta con especialista.

[3] SPDP, Marco normativo: https://www.spdp.gob.ec/marco-normativo/ — textos para revisión de LOPDP y su reglamento.

Consulta de fuentes web: 13 de diciembre de 2026 (heredada de la revisión 0.4; **[v0.5]** esta revisión no realizó nuevas consultas web). Quedan pendientes la revisión de normativa laboral vigente, el permiso de reutilización de fuentes, validación de rúbricas y presupuesto. La bibliografía científica sobre conjuntos neutrosóficos, lógica difusa y teoría de la evidencia está pendiente de localización y verificación (`RESEARCH-METHODOLOGY.md` §9). No se ha iniciado la implementación ni confirmado acuerdos, resultados científicos o acceso institucional mediante esta revisión documental.

## Anexo A. Registro de cambios 0.4 → 0.5
| ID | Decisión / hallazgo | Sección afectada | Cambio |
|---|---|---|---|
| C-01 | D-01, A-01, A-02 | §13, §15.1, RF-16 | Nomenclatura completa aprobada; ATHENA solo fase; recuperación jurídica asignada a DIKE. |
| C-02 | D-04, A-04 | RF-01, §1, §1.2 | Registro cerrado; alta por invitación de un solo uso; registro abierto condicionado a Puerta B. |
| C-03 | D-07, A-05 | RF-04, §1.2 | Exclusión de personas naturales del directorio experimental. |
| C-04 | D-11, A-21 | RF-03, RB-14 | Identificadores sintéticos inequívocos con prefijo `SYN` y nombres «SINTÉTICA». |
| C-05 | A-14 | RF-03, §12 | Validación de formato del RUC; dígito verificador solo como advertencia. |
| C-06 | A-15 | RF-06, §1.2 | Obligaciones declaradas; sin cálculo de derechos legales. |
| C-07 | A-06 | RF-07, RF-10, RB-03, RNF-15 | Fecha de corte explícita y conservada; determinismo. |
| C-08 | A-07 | RF-07, RB-02, §5 | Asignaciones explícitas y parciales de abonos; excedentes separados. |
| C-09 | A-08 | RF-08, §5 | Entidad de períodos trabajados. |
| C-10 | A-09, A-10 | RF-14, §1.1, CU-04 | Ciclo de vida y madurez normativa separados; rol de administrador de reglas; separación de funciones. |
| C-11 | A-11, A-12 | RF-23, §5 | Certificados solo sintéticos en 0.1; fecha de corte, alcance y estado; sin vínculo con expedientes. |
| C-12 | A-13 | RF-05, RF-17 | Tipo de conjunto en expedientes; APOLLO solo sobre sintéticos. |
| C-13 | D-08 | RF-17, §9.1, RB-15, CU-07 | Revisión del método neutrosófico; método de referencia y método candidato; contradicción en intensidad y equilibrio; aprobación provisional. |
| C-14 | D-12, A-16 | RF-12, RNF-14, PA-13 | Purga provisional a 30 días incluidos respaldos e instantáneas. |
| C-15 | D-05 | RNF-13, PA-15, §15.1 | RLS obligatorio antes de datos reales. |
| C-16 | A-20 | RF-24, RB-13 | Cuatro dimensiones independientes no agregables. |
| C-17 | A-17 | RF-09, §5 | Cuestionario versionado. |
| C-18 | A-18 | RF-10, §5 | Campos completos de hallazgos. |
| C-19 | A-19 | §10 | PA-13, PA-14 y PA-15; orden de PA-10 corregido. |
| C-20 | D-03, D-06 | §8, RNF-12, RF-28, §15.1 | Sin Supabase en 0.1; demo local; sin infraestructura contratada. |
| C-21 | D-09 | Encabezado | Repositorio privado; propiedad intelectual reservada. |
| C-22 | A-22 | §15 | ATHENA incluida como etapa previa; estimación de 8 semanas posterior a su cierre. |
| C-23 | — | §1.1 | Rol de auditor. |
| C-24 | — | §5, §6, §7 | Referencias a documentos derivados; importes como cadenas decimales en la API. |

La tabla precedente documenta el historial 0.4 → 0.5; no prevalece sobre las decisiones de 0.6.

## Anexo B. Cambios 0.5 → 0.6

- **C-01, A-01/02/03:** procedencia verificable, identidad de prueba, niveles de verificación no asignables por el trabajador y autorización local explícita.
- **C-02, A-04:** eliminación efectiva desde la confirmación, registro de restauración independiente, caducidad de copias y resultados históricos congelados.
- **C-03:** el contrato de conciliación de DATA-MODEL §4.3 y API-SPEC §§6–7 fija el corte inclusivo y el tratamiento de asignaciones y fechas desconocidas.
- **A-05/06, M-01…05, B-01:** registro local de certificados, demo anónima local, ATLAS verificable sin remoto y gobernanza coherente con ADR.
- **AP-01…06:** WM de referencia, NC experimental con `max`, dos líneas base y revisión científica obligatoria antes de implementar APOLLO.
- Se conservan los 18 RF obligatorios y los 15 RNF. Los criterios nuevos o precisados se detallan en [ATHENA-REVIEW-RESOLUTION.md](ATHENA-REVIEW-RESOLUTION.md).

## Anexo C. Cambios candidatos 0.6 → 0.7

| Delta | Requisitos o secciones | Diferencia verificable |
|---|---|---|
| Prioridad D2 | §§1, 4 y 11 | La primera demo focalizada prioriza afiliación. D1 conciliación, D3 mora y D4 dependencia siguen siendo dimensiones independientes y conservan sus requisitos. |
| Evidencia, identidad y autoridad | §§2.1, 3 y 5; RF-05/06/08/13 | Fuente, afirmación y comprobación independientes; alcance original; política negativa explícita y siembra restringida. No incorpora autenticación institucional en 0.1. |
| Evaluación e historia | §§2.1, 4 y 10; RF-08/10/11/14 | Segmentos trazables, estados de RB-01 y precedencia explícita; retrospectiva e instantáneas en 0.1, reconstrucción general futura. |
| Eliminación y API privada | §§2.1, 5 y 6; RF-12/13, RNF-01/13/14 | Herencia de baja de caso/cuenta; baja protegida individual condicionada a ampliación de DIK-12. Se proponen contratos candidatos sin adoptar rutas ni esquemas nuevos. |
| Interfaz experimental | §9; RF-17, RB-15 | Diferencias de elegibilidad con APOLLO documentadas; métodos y revisión APO-07 conservados. |

Los 18 RF obligatorios son RF-01 a RF-14, RF-17, RF-23, RF-24 y RF-28. Se conservan también los diez RF posteriores, los quince RNF, las quince RB y los quince criterios PA originales. No se asignan IDs oficiales nuevos. El [registro R2 de los 12 hallazgos](ATHENA-AFFILIATION-REMEDIATION-R2.md#1-resolución-de-prompt-016) conserva el mapeo de PROMPT 016, los riesgos, las condiciones de cierre y las aprobaciones pendientes.

## Anexo D. Cambios candidatos 0.7 → 0.8

| Delta | Secciones | Diferencia verificable |
|---|---|---|
| Dominio B de investigación | §§1, 1.1, 1.2, 2.2, 5, 6 | Dos dominios separados; actores Investigador (activo en la línea R0) y Participante; líneas R0, R1 y OBS; RF-29 a RF-42. |
| Reglas, calidad y aceptación | §§3, 7, 10 | RB-16 a RB-23; RNF-16 a RNF-25; PA-16 a PA-30. |
| Neutrosofía sobre respuestas | §9.2 | Proposición distinta; APO-08 propuesta; métodos existentes intactos. |
| Puerta B-R | §15 | Criterios específicos para el piloto de investigación. |
| Identidad y repositorio | Encabezado, Naturaleza, §15 | B-03: repositorio público; identidad sin eslogan ni referencias comerciales. |
| Investigación aplicada | §14 | THM-R06 y §14.3. |
| Ámbito geográfico (024-A.2) | §§1.2, 5, 6; RF-30, RB-19, RNF-16, RNF-17, PA-20, PA-23 | Provincia y cantón opcionales del lugar de trabajo, región derivada del catálogo oficial, granularidad de publicación separada y control de reconstrucción. |
| Remediación HEPHAESTUS (024-A.4) | Encabezado, §§1, 1.2, 2.2, 7, 10, 12, 14, 15 | Sin identificación directa en lugar de anonimato y riesgo residual declarado (IR-A2); análisis descriptivo sin intervalos poblacionales (IR-M1); RF-36 validado en R0 y habilitado en R1 (IR-M6); PA-24 a PA-26 para RF-32, RF-39 y RF-40; notación única del umbral k = 10 (IR-B4); línea OBS y terminología R2 (IR-B3); §14.2 antes de §14.3 (IR-B1); criterios ampliados de la Puerta B-R. |
| Organización empleadora (024-A.5) | §§1, 2.2, 3, 5, 6, 7, 10, 15; RB-19, PA-23 | Selector opcional (RF-43), directorio unificado en HERMES (RF-44), coincidencias (RF-45), derivación en Modalidad 1 (RF-46); RB-22 y RB-23; RNF-24 y RNF-25; PA-27 a PA-30; CP-19 a CP-22. Conflictos CF-11 a CF-15 en la [especificación del UED](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md#2-conflictos-con-la-línea-base-y-su-tratamiento). |
| Consolidación (024-A.7) | §§1, 2.2, 5, 7, 10 | Requisitos del selector inactivos hasta sus decisiones; RNF-16 referido al corpus y las respuestas; RNF-24 con búsqueda directa en el servidor excluida y vectores de privacidad explícitos; procedencia por variable derivada en RF-46; PA-30 precisada; sin frases absolutas sobre privacidad. Sin identificadores nuevos. |
| Corrección (024-A.9) | Encabezado, §10 | PA-23 distingue actividad declarada (V03) y registrada derivada (identificador a definir en MNE-06), con V18, V19 y geografía; PA-30 separa catálogo institucional, corpus e instantánea científica, y registros técnicos. Sin identificadores nuevos. |

Se conservan sin cambios de texto los 28 RF (18 obligatorios), 15 RNF, 15 RB y 15 PA de v0.7. Detalle en el [registro de cambios](ATHENA-ERS-v0.8-CHANGELOG.md).

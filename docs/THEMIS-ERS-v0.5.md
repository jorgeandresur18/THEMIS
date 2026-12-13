# THEMIS
## Especificación de Requisitos de Software (ERS)
**Responsable del proyecto:** Ing. Jorge Andrés Urgilés  
**Afiliación:** iniciativa independiente de investigación y desarrollo, a título personal.  
**Identificador:** THM-SRS-001 | **Revisión:** 0.5 | **Fecha:** 13 de diciembre de 2026  
**Estado:** BORRADOR pendiente de revisión y aprobación del responsable del proyecto. Mientras no se apruebe, la línea base vigente es la revisión 0.4 (`docs/THEMIS-ERS-v0.4.md`, conservada sin modificaciones) junto con las decisiones D-01 a D-13 aprobadas en ATHENA.  
**Jurisdicción inicial:** Ecuador. **Idioma:** español. **Moneda:** USD.  
**Propiedad intelectual:** reservada. Repositorio privado; no se incorpora licencia abierta sin autorización expresa del responsable.

**Historial de revisión:** 0.2: identidad y responsabilidad del proyecto. 0.3: diagnóstico de mora patronal, investigación de condiciones ofertadas, neutrosofía experimental en la demostración, arquitectura y plan de producción. 0.4: aprueba ATLAS y DIKE; armoniza la nomenclatura. **0.5: consolida las decisiones D-01 a D-13 de la fase ATHENA; resuelve inconsistencias A-01 a A-22; aprueba la nomenclatura completa; incorpora fecha de corte explícita, asignación de abonos, períodos trabajados, ciclo de vida y madurez de reglas, dimensiones independientes, identificadores sintéticos, exclusión de personas naturales, registro cerrado, purga provisional y revisión provisional del método neutrosófico.** Las modificaciones se marcan con **[v0.5]** y se detallan en el Anexo A.

**Naturaleza:** especificación de producto y plan técnico; no acredita software implementado ni autorización institucional. THEMIS no pertenece a G7 Studio ni es un sistema oficial del IESS.

**Documentos derivados:** SAD (`THEMIS-SAD-v0.1.md`), modelo de datos (`DATA-MODEL.md`), contrato API (`API-SPEC.md`), seguridad (`SECURITY.md`), gobernanza de datos (`DATA-GOVERNANCE.md`), plan de pruebas (`TEST-PLAN.md`), trazabilidad (`TRACEABILITY-MATRIX.md`), metodología científica (`RESEARCH-METHODOLOGY.md`), riesgos (`RISK-REGISTER.md`), hoja de ruta (`ROADMAP.md`), backlog (`BACKLOG.md`) y ADR (`docs/adr/`). En caso de conflicto prevalece esta ERS una vez aprobada.

## 1. Propósito y alcance
THEMIS será una aplicación web de inteligencia y transparencia laboral para Ecuador, centrada inicialmente en microempresas y pymes. Permitirá consultar empleadores mediante datos empresariales autorizados, realizar diagnósticos privados sobre pagos, afiliación y condiciones contractuales, y generar informes explicables. Incluirá una demostración experimental de computación neutrosófica y un módulo de mora patronal con certificados simulados. Posteriormente podrá incorporar análisis documental autorizado, investigación de campo voluntaria, participación ciudadana y colaboración institucional.

El objetivo del MVP es que un trabajador pueda identificar a un empleador, registrar su situación y obtener un diagnóstico privado reproducible, con información faltante explícita, y demostrar el análisis de mora patronal y evidencia incierta sin datos personales reales. No sustituye a autoridades ni certifica infracciones. La falta de registros o reseñas no demuestra incumplimiento.

**[v0.5]** Durante la versión 0.1 todo el sistema opera exclusivamente con datos sintéticos, en entorno local y con cuentas creadas por invitación. El tratamiento de datos personales reales queda condicionado a la Puerta B (§15).

### 1.1 Actores
- Visitante: consulta el directorio experimental autorizado.
- Trabajador: gestiona exclusivamente sus expedientes y exportaciones.
- Administrador de datos: registra fuentes, importa archivos y mantiene la procedencia; no accede por defecto a expedientes.
- Revisor jurídico: valida reglas y, únicamente con permiso específico, expedientes asignados (acceso a expedientes fuera de 0.1).
- **[v0.5]** Administrador de reglas: activa y retira versiones de reglas; no puede aprobar su propia revisión (separación de funciones).
- **[v0.5]** Auditor: consulta la bitácora de auditoría; no accede a contenido de expedientes.
- Investigador: utiliza datos sintéticos o agregados anonimizados; sin acceso a identidades (rol reservado; sin funciones en 0.1).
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

Fuera del MVP: calificaciones públicas, lista negra, scraping de portales restringidos, consultas individuales al IESS por terceros, denuncias automáticas, entrenamiento de modelos propios, fiscalización automatizada, predicciones de culpabilidad, integración gubernamental en tiempo real y comercialización de datos. No se incorporarán datos internos de empleadores sin autorización. Tampoco grabaciones encubiertas, perfiles por etnia/religión, vigilancia de entrevistadores, recopilación dirigida a adversarios personales ni publicación de expedientes identificables. Las consultas masivas no se habilitarán sin permiso expreso del proveedor. **[v0.5]** Tampoco forman parte de 0.1: registro abierto de usuarios, personas naturales en el directorio, cálculo de derechos laborales legalmente debidos, IA generativa, OCR, RAG, vectorización, transcripción de audio, despliegue en infraestructura contratada ni servicios externos de pago.

## 2. Requisitos funcionales
Prioridad M = obligatorio para MVP; P = posterior. Cada requisito tiene identificador estable y criterio de aceptación. Los valores operativos son propuestas, no obligaciones legales.

| ID | Prioridad | Requisito: el sistema deberá… | Criterio de aceptación |
|---|---|---|---|
| RF-01 | M | Permitir inicio y cierre de sesión del trabajador. **[v0.5]** El alta de cuentas se realiza mediante invitación de un solo uso; no existe registro abierto en 0.1. | Una cuenta autenticada accede a sus expedientes; otra cuenta no puede leerlos. Sin invitación válida y vigente no se crea cuenta. |
| RF-02 | M | Importar archivos empresariales autorizados, registrando fuente, fecha y versión. **[v0.5]** Solo desde fuentes registradas con licencia verificada o declaradas sintéticas. | Un CSV válido se importa; filas inválidas se reportan; reimportar no duplica el identificador tributario; una fuente con licencia no verificada se rechaza; un archivo inválido no modifica datos existentes. |
| RF-03 | M | Buscar por RUC exacto (o identificador sintético en modo demo **[v0.5]**) y razón social parcial, sin distinguir mayúsculas ni tildes. | Identificador válido devuelve su ficha; búsqueda parcial devuelve coincidencias paginadas; sin resultados se indica explícitamente. **[v0.5]** La validación del RUC comprueba formato; el dígito verificador solo produce advertencia hasta confirmar el algoritmo con fuente oficial. |
| RF-04 | M | Mostrar ficha empresarial con campos autorizados, fuente y fecha de actualización. **[v0.5]** El directorio experimental excluye personas naturales. | No muestra nombres personales, domicilios particulares ni indicadores de infracción; estado desconocido se etiqueta; registros de persona natural o de tipo desconocido se rechazan en la importación. |
| RF-05 | M | Crear expediente privado con modalidad declarada, fechas y empleador opcional. **[v0.5]** Cada expediente declara su tipo de conjunto (sintético o real); en 0.1 solo se admite sintético. | Se guarda un caso incompleto sin inventar valores y se permite modificarlo; un expediente real se rechaza en 0.1. |
| RF-06 | M | Registrar obligaciones de pago **declaradas por el usuario [v0.5]** (importes acordados), vencimientos, abonos y nivel de verificación. **[v0.5]** THEMIS no calcula derechos laborales legalmente debidos. | Valida moneda y fechas, impide montos negativos y permite anular pagos duplicados conservando el historial. |
| RF-07 | M | Conciliar obligaciones y pagos por período, considerando asignación explícita de abonos **[v0.5]** (un abono puede asignarse parcialmente a varias obligaciones) y una **fecha de corte explícita**. | Para obligación de $500 y abonos de $150 y $160, saldo $190; si no vence a la fecha de corte, no se marca atraso; la suma asignada no excede el abono; el excedente se muestra por separado. |
| RF-08 | M | Registrar períodos trabajados y períodos de afiliación aportados por el usuario. | Una fecha desconocida produce estado indeterminado; un período discrepante genera alerta preliminar, no infracción confirmada. |
| RF-09 | M | Capturar indicios de dependencia con respuestas sí/no/desconocido/no aplica, mediante cuestionario versionado **[v0.5]**. | Horario, supervisión, autonomía y prestación personal se registran sin concluir automáticamente una relación laboral. |
| RF-10 | M | Ejecutar reglas versionadas y devolver estado, explicación, entradas, fundamento, datos faltantes, limitaciones, **fecha de corte y madurez normativa [v0.5]**. | Misma entrada, misma fecha de corte y misma versión generan resultado idéntico; regla sin validación jurídica se etiqueta experimental. |
| RF-11 | M | Generar informe privado descargable en HTML imprimible, con fecha y alcance. | Incluye hallazgos, limitaciones, procedencia, fecha de corte y versión de reglas; no se publica ni remite automáticamente. |
| RF-12 | M | Permitir rectificar y eliminar expedientes propios, sujeto a retención legal aplicable. **[v0.5]** La eliminación corta el acceso de inmediato y la purga definitiva se realiza en un plazo provisional de 30 días, incluidos instantáneas de evaluación; los respaldos siguen la política de ADR-0016. | La corrección recalcula resultados en una nueva evaluación; la eliminación impide acceso inmediato; la purga elimina el expediente y sus evaluaciones; una restauración de respaldo vuelve a aplicar las eliminaciones registradas. |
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
| RF-23 | M | Registrar certificados de obligaciones patronales sintéticos; en modo demo no aceptar registros reales. **[v0.5]** Incluye fecha de emisión, fecha de corte, vigencia y alcance; en 0.1 no se vinculan a expedientes. | Distingue capital en mora, sin mora registrada, desconocido y documento desactualizado respecto de la fecha de corte del análisis; muestra fechas y fuente; un certificado no sintético es rechazado por la base de datos. |
| RF-24 | M | Mostrar el análisis patronal y el diagnóstico de afiliación como dimensiones independientes. **[v0.5]** Las dimensiones son D1 pagos, D2 afiliación, D3 mora patronal y D4 indicios contractuales. | Un certificado sin mora no cancela una alerta de afiliación; ninguna dimensión se combina con otra en una puntuación única; no genera ranking empresarial. |
| RF-25 | P 0.3 | Registrar entrevistas de investigación voluntarias con consentimiento específico y campos mínimos. | Sin consentimiento válido no se registra audio; la retirada bloquea usos futuros y activa procedimiento de eliminación aplicable. |
| RF-26 | P 0.3 | Extraer variables de entrevistas autorizadas y producir registros anonimizados sujetos a revisión. | No publica voces, nombres, RUC, detalles singulares ni citas identificables; diferencias entre oferta y hecho consumado se conservan. |
| RF-27 | P 0.2 | Incorporar certificados reales aportados legítimamente y verificados por un revisor. | Registra alcance, vigencia indicada y estado de comprobación; no altera el directorio público. |
| RF-28 | M | Proporcionar landing pública y modo demostración aislado con datos ficticios. **[v0.5]** En 0.1 la demostración se ejecuta localmente. | No muestra casos reales ni solicita credenciales del IESS; informa que es un proyecto independiente, que los datos son sintéticos y que no es un sistema oficial. |

## 3. Reglas de negocio del MVP
- RB-01: las alertas representan discrepancias o indicios, nunca culpabilidad. Estados: sin discrepancia detectada, posible discrepancia, indeterminado, no aplica.
- RB-02: saldo por obligación = importe acordado menos abonos asignados; usar decimal exacto a dos posiciones. **[v0.5]** Un abono puede asignarse explícita y parcialmente a una o varias obligaciones; la suma de asignaciones no supera el abono. El excedente (abono no asignado o asignación superior al saldo) se muestra por separado y no se asigna automáticamente a otra obligación.
- RB-03: atraso se evalúa respecto de vencimiento y **fecha de corte explícita, suministrada y conservada en cada evaluación [v0.5]**; el sistema nunca usa implícitamente la fecha actual. Si faltan fechas, indeterminado. Los pagos posteriores al vencimiento conservan su historial.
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

## 4. Casos de uso principales
**CU-01 · Consultar empresa:** visitante ingresa RUC (o identificador sintético) o nombre; el sistema normaliza, busca y muestra ficha con fuente. Alternativas: sin coincidencia, homónimos, fuente desactualizada. No se consulta afiliación individual.

**CU-02 · Diagnóstico privado:** trabajador autenticado crea expediente, registra obligaciones, abonos y sus asignaciones, períodos trabajados, períodos de afiliación y cuestionario; ejecuta análisis con una fecha de corte; revisa faltantes; corrige y exporta. Alternativas: datos incompletos, regla no validada o fuente indisponible; se muestra indeterminación o carácter experimental.

**CU-03 · Actualizar directorio:** administrador de datos registra la fuente y su estado de licencia, carga archivo, previsualiza campos permitidos (simulación), valida, importa y recibe reporte de errores. Alternativas: archivo inválido o fuente sin licencia verificada; no modifica datos existentes.

**CU-04 · Validar regla:** revisor jurídico comprueba norma y vigencia, registra observaciones y aprobación; **[v0.5]** el administrador de reglas (persona distinta del revisor) activa la versión; informes anteriores conservan la versión original.

**CU-05 · Analizar mora simulada:** usuario de demo selecciona certificado ficticio y fecha de corte; el sistema presenta monto de capital, fechas, estado y limitaciones por separado de la afiliación. Si falta vigencia o verificación, se abstiene de afirmar el estado actual.

**CU-06 · Investigar condiciones ofertadas (futuro):** participante voluntario recibe información del estudio y decide participar; se registran variables mínimas; grabación solo con permiso separado; se revisa la transcripción, se anonimiza y se generan agregados. No se emplean entrevistas de selección como captación encubierta.

**CU-07 · Evaluación experimental de evidencia [v0.5]:** usuario de demo selecciona un escenario sintético; APOLLO calcula la tripleta, los indicadores de contradicción y la etiqueta epistémica con cada método disponible (neutrosófico, determinista y difuso) y muestra la tabla de criterios y pesos. No produce decisiones.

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
| neutrosophic_assessments | hallazgo o escenario, proposición, T, I, F, intensidad y equilibrio de contradicción, etiqueta epistémica, método, versión, rúbrica, parámetros, criterios, hash de entrada **[v0.5]** | Propietario / demo |
| deletion_tombstones **[v0.5]** | tipo e identificador de objeto purgado, fechas (sin contenido) | Sistema |

Futuro: documents, evidence_reviews, community_reviews, moderation_events, aggregated_statistics, research_consents, research_observations. El consentimiento y los identificadores se guardan aparte del corpus; el dataset analítico contiene códigos aleatorios, categorías amplias y variables normalizadas. No usar datos reales de expedientes en repositorios Git, logs o entrenamiento sin base jurídica y autorización adecuadas. Separar identidades, documentos y agregados.

## 6. Interfaces y fuentes externas
- Web responsive: directorio, ficha, acceso, expediente, pagos y asignaciones, períodos, cuestionario, resultados, exportación, demo y administración.
- API REST versionada. Rutas de referencia de v0.4 conservadas: GET /v1/companies; GET /v1/companies/{id}; POST /v1/cases; POST /v1/cases/{id}/payments; POST /v1/cases/{id}/evaluate; GET /v1/cases/{id}/report; DELETE /v1/cases/{id}. **[v0.5]** El contrato completo está en `API-SPEC.md`. Todas las rutas privadas verifican propiedad y permisos en servidor; los recursos ajenos responden como inexistentes. Los importes viajan como cadenas decimales, nunca como números de coma flotante.
- SRI y Supercias: importar únicamente campos y archivos cuya reutilización esté permitida; verificar condiciones, disponibilidad y actualización antes de conectar. Si no hay acceso autorizado, utilizar un directorio sintético para demo. No se presume que exista API pública. **[v0.5]** En 0.1 solo se usa el directorio sintético.
- IESS: enlaces a canales oficiales, registros proporcionados por el trabajador y simulación del certificado patronal; sin integración automática en MVP. El portal oficial ofrece un certificado que muestra capital en mora [1]. No se ha confirmado una API de reutilización masiva. Para investigación poblacional solicitar datos agregados o anonimizados al IESS.
- INEC: estadísticas públicas como contexto futuro, no como prueba individual.

## 7. Requisitos no funcionales
| ID | Requisito y criterio de aceptación propuesto |
|---|---|
| RNF-01 | Autorización por propietario y rol en API y BD; pruebas negativas para cada ruta privada. |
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
| RNF-12 | MVP sin APIs pagadas obligatorias; costos de producción, alojamiento y revisión profesional pendientes de presupuesto. **[v0.5]** 0.1 no contrata infraestructura ni servicios externos. |
| **RNF-13 [v0.5]** | Políticas de seguridad a nivel de fila (RLS) de PostgreSQL activas y probadas sobre todas las tablas de propietario antes de incorporar cualquier dato real (condición de Puerta B). Desde 0.1 la API fija el usuario de la transacción para permitir su activación sin rediseño. |
| **RNF-14 [v0.5]** | Purga definitiva de expedientes eliminados en un plazo provisional de 30 días, incluidas instantáneas de evaluación y evaluaciones neutrosóficas; los respaldos se rotan con retención máxima documentada y toda restauración reaplica las eliminaciones registradas. Plazo sujeto a validación jurídica. |
| **RNF-15 [v0.5]** | Determinismo: los cálculos de DIKE y APOLLO usan aritmética decimal, no dependen de la hora del sistema y producen resultados idénticos byte a byte para la misma entrada, versión y fecha de corte. |

## 8. Arquitectura propuesta (decisión técnica revisable)
Monolito modular: Next.js + TypeScript para interfaz; Python + FastAPI + Pydantic para API y reglas; PostgreSQL con pg_trgm para búsqueda; Docker Compose para desarrollo local; Pytest y Playwright para pruebas; GitHub para versionado y CI. Usar Decimal para dinero. No introducir Redis, microservicios, GPU ni vectorización en 0.1. Implementar el cálculo neutrosófico como paquete Python puro, sin LLM, aislado de las reglas normativas y de la infraestructura. **[v0.5]** Supabase no se utiliza en 0.1 (PostgreSQL local); autenticación propia con bibliotecas maduras, sesiones opacas en servidor y registro cerrado; la demostración es local; no se contrata infraestructura. En 0.2 evaluar PyMuPDF/OCR, pgvector y un LLM local o autorizado; en 0.3 NumPy/SciPy y scikit-learn para experimentos; Whisper local como opción de transcripción de entrevistas expresamente autorizadas, previa revisión de privacidad. Las tecnologías no son requisitos funcionales y pueden cambiar mediante ADR (`docs/adr/`). Detalle en `THEMIS-SAD-v0.1.md`.

## 9. Plan científico: neutrosofía
Hipótesis: representar explícitamente apoyo, indeterminación y refutación podría mejorar la gestión de evidencia incompleta o contradictoria respecto de métodos base. No se presume superioridad.

La proposición analizada será un hallazgo concreto, no la reputación de una empresa. N(x) = (T,I,F), cada componente entre 0 y 1. T representa apoyo a la proposición; F, apoyo a su negación; I, incertidumbre operacionalizada mediante criterios predefinidos. Debe especificarse cómo se ponderan fuentes, se agregan evidencias y se gestionan dependencias y contradicciones. Los valores no son probabilidades ni determinaciones jurídicas. No fijar umbrales de producción hasta validación.

Comparar motor determinista, lógica difusa y método neutrosófico sobre los mismos casos sintéticos etiquetados por especialistas; si se dispone de datos reales autorizados, evaluar por separado. Separar desarrollo y prueba para evitar fuga de datos. Medir precisión, sensibilidad, F1, falsos positivos, abstención, cobertura de decisiones y concordancia entre revisores. Reportar limitaciones y resultados negativos. El artículo científico es un entregable de investigación independiente del lanzamiento del MVP.

### 9.1 Implementación experimental mínima
**[v0.5] Revisada; aprobada provisionalmente (D-08) y sujeta a revisión científica adicional.** La especificación matemática completa está en `RESEARCH-METHODOLOGY.md` §4 y ADR-0015.

- **Método de referencia `apollo.wm` (v0.1, literal de la revisión 0.4):** pesos no negativos normalizados; por criterio, apoyo t, refutación f e indeterminación i en [0,1] según rúbrica; criterio sin evidencia = (0,1,0); agregación por media ponderada independiente de cada componente. Se conserva como método de comparación. Limitación identificada en ATHENA: con la rúbrica inicial cada criterio cumple t+i+f = 1 y t·f = 0, por lo que el método no representa contradicción dentro de un criterio y restringe la independencia de los componentes.
- **Método candidato `apollo.nc` (v0.2, canales independientes):** T y F se obtienen de evidencias favorables y contrarias por separado; I se obtiene de canales propios (ausencia, ambigüedad, déficit de calidad); las evidencias de igual procedencia y polaridad no se cuentan dos veces, pero las de polaridad opuesta dentro de una misma procedencia se conservan como contradicción interna; se reportan por separado la intensidad absoluta de la contradicción y su equilibrio relativo.
- Conservar criterios, pesos, rúbrica y parámetros; no forzar suma unitaria. Una contradicción puede producir T y F elevados; no equivale a culpabilidad. No emitir decisiones automáticas ni umbrales jurídicos; los umbrales de la etiqueta epistémica son valores ilustrativos no calibrados. Comparar con reglas simples que también permitan abstención y con un método difuso; especialistas deben revisar la rúbrica antes de datos reales. Ninguna formulación se presenta como científicamente validada.

## 10. Pruebas de aceptación y trazabilidad
Detalle en `TEST-PLAN.md` y `TRACEABILITY-MATRIX.md`.

| Prueba | Requisitos | Resultado esperado |
|---|---|---|
| PA-01 | RF-02–04 | Importación repetible, búsqueda exacta y parcial, procedencia visible, sin exposición de datos personales; personas naturales y fuentes sin licencia rechazadas **[v0.5]**. |
| PA-02 | RF-01,05,12, RNF-01 | Usuario A no puede leer/modificar/eliminar el caso de B; eliminación propia funciona; sin invitación no hay alta **[v0.5]**. |
| PA-03 | RF-06–07 | $500 - $150 - $160 = $190; antes del vencimiento (respecto de la fecha de corte) no hay atraso; abono duplicado se anula; asignaciones parciales y excedentes correctos **[v0.5]**. |
| PA-04 | RF-08–10 | Datos faltantes producen indeterminado; discrepancia de fechas produce alerta preliminar. |
| PA-05 | RF-09–10 | Facturación sin más datos no produce conclusión de dependencia. |
| PA-06 | RF-10–11,14, RNF-10, RNF-15 | Repetición de evaluación idéntica; informe indica versión, fecha de corte y fundamentos; regla no validada marcada experimental; separación de funciones en activación **[v0.5]**. |
| PA-07 | RF-13, RNF-02–03 | Bitácora sin datos sensibles y de solo inserción; secretos ausentes; revisión de privacidad documentada. |
| PA-08 | RNF-04–08,11 | Pruebas de carga, accesibilidad, cobertura, instalación y fallo de fuente documentadas. |
| PA-09 | RF-17 | MVP: tripletas reproducibles, caso faltante, contradicción (intensidad y equilibrio), deduplicación por procedencia sin pérdida de contradicción, propiedades matemáticas verificadas y explicación de pesos; futura comparación experimental. |
| PA-10 | RF-19–22 | Futuro: moderación, rectificación, agregados seguros e integración autorizada. |
| PA-11 | RF-23–24,28 | Demo aislada: certificado con cero capital no implica afiliación completa; certificado vencido se etiqueta; sin datos reales; dimensiones independientes. |
| PA-12 | RF-15–16,18,25–27 | Futuro: extracción revisable, consentimiento, anonimización, verificación y evaluación científica documentadas. |
| **PA-13 [v0.5]** | RNF-09, RNF-14, RF-12 | Purga a los 30 días (con reloj simulado) elimina expediente y evaluaciones; restauración de respaldo reaplica eliminaciones; restauración probada antes de Puerta B. |
| **PA-14 [v0.5]** | RNF-12 | Inventario verificado: ninguna API de pago obligatoria ni servicio externo en 0.1. |
| **PA-15 [v0.5]** | RNF-13 | Antes de Puerta B: con RLS activo, consultas directas a BD con el usuario de otra cuenta no devuelven filas. |

## 11. Backlog de ejecución (orden, no calendario comprometido)
**[v0.5]** El backlog priorizado y sus criterios de aceptación están en `BACKLOG.md`.
1. Aprobar esta línea base y los documentos de ATHENA; definir política de fuentes y crear repositorio privado independiente.
2. Diseñar esquema, migraciones y datos sintéticos; implementar autenticación y autorización.
3. Implementar importador y buscador empresarial.
4. Implementar expediente, obligaciones, abonos, asignaciones y conciliación.
5. Implementar períodos trabajados, períodos de afiliación y cuestionario contractual.
6. Implementar catálogo de reglas, explicación y exportación.
7. Implementar módulo patronal sintético y núcleo neutrosófico experimental.
8. Ejecutar pruebas de seguridad, aceptación y revisión jurídica; preparar demo local con datos sintéticos y landing.

Definición de terminado: código revisado, pruebas aprobadas, documentación actualizada, sin defectos críticos abiertos, requisitos trazados y sin datos reales no autorizados. La demo interna puede usar reglas experimentales claramente identificadas. La apertura a usuarios reales exige validación jurídica y de privacidad; el MVP no equivale a una aprobación institucional.

## 12. Gestión de cambios y decisiones pendientes
Cada solicitud de cambio debe indicar motivo, requisito afectado, versión objetivo, impacto en datos/seguridad/costo, criterio de aceptación y aprobación del responsable. No añadir funciones fuera del MVP sin reemplazar alcance o moverlas a una versión posterior. Mantener historial de cambios y decisiones de arquitectura (ADR). **[v0.5]** Las revisiones publicadas de la ERS no se editan; cada cambio produce una nueva revisión.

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

ATLAS define la estructura inicial del repositorio privado: apps/web, apps/api, packages/contracts, infra, tests, research/synthetic, docs/adr. Separar configuración local, pruebas y demo. CI: lint, tipos, pruebas unitarias e integración, migraciones y pruebas E2E. Mantener dependencias fijadas y secretos en gestor de entorno. Usar cuentas y equipos propios o expresamente autorizados.

Endpoints adicionales: GET /v1/demo/patronal; POST /v1/cases/{id}/experimental-assessment (solo expedientes sintéticos en MVP); **[v0.5]** GET /v1/demo/apollo/scenarios y POST /v1/demo/apollo/scenarios/{id}/assess. El servicio de investigación futura será separado y sin rutas públicas de consulta individual. No se expone ningún endpoint de captura remota o consultas masivas.

## 14. Programa de investigación aplicada
| Línea | Pregunta de investigación | Fuente admisible |
|---|---|---|
| THM-R01 | ¿Cómo detectar posibles discrepancias de afiliación? | Casos sintéticos; registros propios aportados legítimamente |
| THM-R02 | ¿Qué modalidades se ofrecen a candidatos en pymes? | Ofertas públicas reutilizables; entrevistas y encuestas voluntarias |
| THM-R03 | ¿Cómo se distribuye y evoluciona la mora patronal? | Estadísticas institucionales agregadas; certificados autorizados |
| THM-R04 | ¿Qué discrepancias existen entre pagos y acuerdos? | Casos sintéticos y registros privados autorizados |
| THM-R05 | ¿Aporta valor la representación neutrosófica? | Corpus de evaluación con etiquetas y protocolo reproducible |

Metodología detallada en `RESEARCH-METHODOLOGY.md`.

### 14.1 Protocolo de campo (fuera del MVP)
Estudio exploratorio propuesto: 30–50 entrevistas voluntarias con representantes o trabajadores de microempresas y pymes; no constituye muestra representativa nacional. Reclutar por invitación neutral separada de procesos de selección propios. Informar finalidad, responsable, tratamiento, retención y derechos; obtener autorización independiente para audio y uso científico. Permitir participar sin grabación. No registrar origen étnico, religión, contactos privados ni identidades innecesarias. Consultar marco SPDP [2–3] y revisión ética/jurídica antes de iniciar. No enviar grabaciones a servicios de IA externos sin evaluación y autorización apropiadas.

Variables: sector, provincia, tamaño según criterio documentado, cargo generalizado, rango salarial USD, modalidad ofrecida, jornada, presencialidad, afiliación declarada, periodicidad de pago y autonomía. Cada campo lleva fuente, fecha y estado de verificación. Categorías desconocidas permanecen desconocidas. Controlar sesgo de selección y duplicados; no publicar audios ni citas identificables. Política propuesta: eliminar audios tras transcripción revisada y como máximo 30 días, salvo obligación aplicable y justificación aprobada; no iniciar hasta aprobar la política completa. En publicaciones suprimir celdas pequeñas (umbral inicial n<10, no garantía de anonimato) y evaluar combinaciones reidentificables.

### 14.2 Mora patronal
MVP: registros ficticios sin consultas reales. Investigación posterior: solicitar al IESS series agregadas por sector, provincia, tamaño y período, con denominadores y definiciones. Si solo se dispone de certificados autorizados, tratar el conjunto como muestra no probabilística. Medir proporción con mora dentro de la muestra, capital registrado y cambios temporales comparables; distinguir conteo de empleadores y monto de deuda. Sin denominador válido no estimar tasa poblacional. No construir listas negras ni perfiles de personas; no automatizar capturas de portales ni eludir controles. Cualquier conexión requiere permiso, documentación de interfaz y revisión jurídica.

## 15. Plan de entrega y paso a producción
Estimación orientativa para un desarrollador, dedicación y recursos pendientes: 8 semanas de ejecución del MVP posteriores al cierre de ATHENA **[v0.5]**, no compromiso de fecha. Detalle en `ROADMAP.md`.

| Etapa | Semana | Resultado verificable |
|---|---|---|
| Arquitectura (ATHENA) **[v0.5]** | 0 | Documentos y ADR aprobados por el responsable |
| Fundamentos (ATLAS) | 1 | Repo, esquema base y datos sintéticos; CI activo |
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

Entregables: código privado, README de instalación, ERS, SAD/ADR, diccionario de datos, contrato API OpenAPI, matriz de pruebas, guía de demo, protocolo científico y resumen ejecutivo. La presentación al IESS propondrá una evaluación técnica voluntaria; no afirmará respaldo institucional ni ofrecerá beneficios a funcionarios a cambio de actuaciones personales. Separar todo reclamo laboral propio del estudio y de la colaboración institucional.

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

Ningún requisito obligatorio de la revisión 0.4 fue eliminado ni degradado de prioridad. Los objetivos y el alcance funcional se conservan; las modificaciones precisan, completan o restringen conforme a decisiones aprobadas por el responsable.

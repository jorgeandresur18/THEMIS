# THEMIS
## Especificación de Requisitos de Software (ERS)
**Responsable del proyecto:** Ing. Jorge Andrés Urgilés  
**Afiliación:** iniciativa independiente de investigación y desarrollo, a título personal.  
**Identificador:** THM-SRS-001 | **Revisión:** 0.4 | **Fecha:** 13 de diciembre de 2026  
**Estado:** borrador de línea base para aprobación del responsable del proyecto.  
**Jurisdicción inicial:** Ecuador. **Idioma:** español. **Moneda:** USD.
**Historial de revisión:** 0.2 — identidad y responsabilidad del proyecto. 0.3 — incorpora diagnóstico de mora patronal, investigación de condiciones ofertadas, neutrosofía experimental en la demostración, arquitectura y plan de producción. Sin eslogan obligatorio; identidad sobria. 0.4 — aprueba ATLAS para infraestructura y DIKE para el núcleo funcional; armoniza la nomenclatura de producción sin modificar los requisitos ni las versiones del producto.

**Naturaleza:** especificación de producto y plan técnico; no acredita software implementado ni autorización institucional.

## 1. Propósito y alcance
THEMIS será una aplicación web de inteligencia y transparencia laboral para Ecuador, centrada inicialmente en microempresas y pymes. Permitirá consultar empleadores mediante datos empresariales autorizados, realizar diagnósticos privados sobre pagos, afiliación y condiciones contractuales, y generar informes explicables. Incluirá una demostración experimental de computación neutrosófica y un módulo de mora patronal con certificados simulados. Posteriormente podrá incorporar análisis documental autorizado, investigación de campo voluntaria, participación ciudadana y colaboración institucional.

El objetivo del MVP es que un trabajador pueda identificar a un empleador, registrar su situación y obtener un diagnóstico privado reproducible, con información faltante explícita, y demostrar el análisis de mora patronal y evidencia incierta sin datos personales reales. No sustituye a autoridades ni certifica infracciones. La falta de registros o reseñas no demuestra incumplimiento.

### 1.1 Actores
- Visitante: consulta directorio público autorizado.
- Trabajador: gestiona exclusivamente sus expedientes y exportaciones.
- Administrador de datos: importa fuentes y mantiene procedencia; no accede por defecto a expedientes.
- Revisor jurídico: valida reglas y, únicamente con permiso específico, expedientes asignados.
- Investigador: utiliza datos sintéticos o agregados anonimizados; sin acceso a identidades.
- Moderador y representante empresarial: roles futuros para gestión de reseñas y rectificaciones.
- IESS: destinatario potencial de una propuesta piloto; no es usuario integrado ni colaborador confirmado.

### 1.2 Frontera de versiones
| Versión | Entregable | Condición de avance |
|---|---|---|
| 0.1 MVP | Directorio, expedientes privados, reglas de pagos y afiliación, cuestionario contractual, informe, mora sintética y neutrosofía experimental | Pruebas funcionales, seguridad y demo reproducible |
| 0.2 Evidence | Carga privada, extracción PDF/OCR, RAG jurídico, certificados autorizados | Validación documental, permisos y seguridad de archivos |
| 0.3 Research | Comparación de métodos, estudio de mora y entrevistas voluntarias | Protocolo reproducible, revisión ética y jurídica independiente |
| 0.4 Community | Experiencias estructuradas y agregados por empresa | Evaluación jurídica, moderación y protección contra identificación |
| 0.5 Observatory | Estadísticas agregadas y análisis de patrones | Control de sesgo, anonimización y suficiencia de datos |
| 1.0 Pilot | Propuesta institucional, interoperabilidad autorizada | Convenio o autorización, auditoría y aceptación institucional |

Fuera del MVP: calificaciones públicas, lista negra, scraping de portales restringidos, consultas individuales al IESS por terceros, denuncias automáticas, entrenamiento de modelos propios, fiscalización automatizada, predicciones de culpabilidad, integración gubernamental en tiempo real y comercialización de datos. No se incorporarán datos internos de empleadores sin autorización. Tampoco grabaciones encubiertas, perfiles por etnia/religión, vigilancia de entrevistadores, recopilación dirigida a adversarios personales ni publicación de expedientes identificables. Las consultas masivas no se habilitarán sin permiso expreso del proveedor.

## 2. Requisitos funcionales
Prioridad M = obligatorio para MVP; P = posterior. Cada requisito tiene identificador estable y criterio de aceptación. Los valores operativos son propuestas, no obligaciones legales.

| ID | Prioridad | Requisito: el sistema deberá… | Criterio de aceptación |
|---|---|---|---|
| RF-01 | M | Permitir registro, inicio y cierre de sesión del trabajador. | Una cuenta autenticada accede a sus expedientes; otra cuenta no puede leerlos. |
| RF-02 | M | Importar archivos empresariales autorizados, registrando fuente, fecha y versión. | Un CSV válido se importa; filas inválidas se reportan; reimportar no duplica RUC. |
| RF-03 | M | Buscar por RUC exacto y razón social parcial, sin distinguir mayúsculas ni tildes. | RUC válido devuelve su ficha; búsqueda parcial devuelve coincidencias paginadas; sin resultados se indica explícitamente. |
| RF-04 | M | Mostrar ficha empresarial con campos autorizados, fuente y fecha de actualización. | No muestra nombres personales, domicilios particulares ni indicadores de infracción; estado desconocido se etiqueta. |
| RF-05 | M | Crear expediente privado con modalidad declarada, fechas y empleador opcional. | Se guarda un caso incompleto sin inventar valores y se permite modificarlo. |
| RF-06 | M | Registrar obligaciones de pago, vencimientos, abonos y comprobación declarada. | Valida moneda y fechas, impide montos negativos y permite corregir pagos duplicados. |
| RF-07 | M | Conciliar obligaciones y pagos por período, considerando asignación explícita de abonos. | Para obligación de $500 y abonos de $150 y $160, saldo $190; si no vence, no se marca mora. |
| RF-08 | M | Registrar períodos trabajados y períodos de afiliación aportados por el usuario. | Una fecha desconocida produce estado indeterminado; un período discrepante genera alerta preliminar, no infracción confirmada. |
| RF-09 | M | Capturar indicios de dependencia con respuestas sí/no/desconocido/no aplica. | Horario, supervisión, autonomía y prestación personal se registran sin concluir automáticamente una relación laboral. |
| RF-10 | M | Ejecutar reglas versionadas y devolver estado, explicación, entradas, fundamento y datos faltantes. | Misma entrada y misma versión generan resultado idéntico; regla sin validación jurídica se etiqueta experimental. |
| RF-11 | M | Generar informe privado descargable en HTML imprimible, con fecha y alcance. | Incluye hallazgos, limitaciones, procedencia y versión de reglas; no se publica ni remite automáticamente. |
| RF-12 | M | Permitir rectificar y eliminar expedientes propios, sujeto a retención legal aplicable. | La corrección recalcula resultados; la eliminación impide acceso y sigue política de respaldo. |
| RF-13 | M | Mantener bitácora de importaciones, cambios de reglas y accesos privilegiados. | Se registra actor, fecha, acción y resultado, sin copiar contenido sensible a logs. |
| RF-14 | M | Administrar reglas con estados borrador, revisada y activa, y vigencia temporal. | Una regla no revisada no se usa como conclusión normativa; cambios no alteran informes históricos. |
| RF-15 | P 0.2 | Cargar documentos privados y extraer campos mediante PDF/OCR con revisión del usuario. | Extracción incierta se marca; el usuario confirma o corrige antes del análisis. |
| RF-16 | P 0.2 | Recuperar normativa desde corpus oficial versionado y generar explicaciones con referencias. | Cada cita se verifica contra fuente, artículo y vigencia; sin fundamento suficiente se abstiene. |
| RF-17 | M (experimental) | Representar apoyo, indeterminación y refutación mediante tripletas neutrosóficas. | Valores en [0,1], sin suma obligatoria; se conserva método y versión, sin interpretarlos como probabilidad de infracción. |
| RF-18 | P 0.3 | Ejecutar experimentos reproducibles de comparación con métodos base. | Dataset, partición, parámetros, resultados y errores quedan registrados; no se exige superioridad del método. |
| RF-19 | P 0.4 | Recibir experiencias laborales voluntarias con verificación privada y moderación. | No publica identidad, documentos ni acusaciones no verificadas; admite rectificación y revisión de abuso. |
| RF-20 | P 0.4 | Mostrar agregados de experiencia laboral por dimensiones, separados de resoluciones oficiales. | Muestra tamaño de muestra, fecha, metodología y limitaciones; suprime grupos pequeños; no equipara opiniones a cumplimiento legal. |
| RF-21 | P 0.5 | Generar indicadores agregados por sector y provincia. | Excluye celdas con riesgo de reidentificación y distingue muestra voluntaria de estimación poblacional. |
| RF-22 | P 1.0 | Intercambiar información con instituciones solo bajo autorización específica. | Sin autorización no se habilita conector; registra finalidad, permisos y trazabilidad. |
| RF-23 | M | Registrar certificados de obligaciones patronales sintéticos; en modo demo no aceptar registros reales. | Distingue capital en mora, sin mora registrada, desconocido y documento desactualizado; muestra fecha y fuente. |
| RF-24 | M | Mostrar el análisis patronal y el diagnóstico de afiliación como dimensiones independientes. | Un certificado sin mora no cancela una alerta de afiliación; no genera ranking empresarial. |
| RF-25 | P 0.3 | Registrar entrevistas de investigación voluntarias con consentimiento específico y campos mínimos. | Sin consentimiento válido no se registra audio; la retirada bloquea usos futuros y activa procedimiento de eliminación aplicable. |
| RF-26 | P 0.3 | Extraer variables de entrevistas autorizadas y producir registros anonimizados sujetos a revisión. | No publica voces, nombres, RUC, detalles singulares ni citas identificables; diferencias entre oferta y hecho consumado se conservan. |
| RF-27 | P 0.2 | Incorporar certificados reales aportados legítimamente y verificados por un revisor. | Registra alcance, vigencia indicada y estado de comprobación; no altera el directorio público. |
| RF-28 | M | Proporcionar landing pública y modo demostración aislado con datos ficticios. | No muestra casos reales ni solicita credenciales del IESS; informa que es un proyecto independiente. |

## 3. Reglas de negocio del MVP
- RB-01: las alertas representan discrepancias o indicios, nunca culpabilidad. Estados: sin discrepancia detectada, posible discrepancia, indeterminado, no aplica.
- RB-02: saldo por obligación = importe acordado menos abonos asignados; usar decimal exacto a dos posiciones. Excedentes se muestran por separado; no se asignan automáticamente a otra obligación.
- RB-03: atraso se evalúa respecto de vencimiento y fecha de corte; si faltan fechas, indeterminado. Los pagos posteriores al vencimiento conservan su historial.
- RB-04: comparar períodos de trabajo y cobertura aportados por el usuario; aplicar excepciones y plazos únicamente tras revisión jurídica. Facturar no demuestra por sí mismo relación de dependencia.
- RB-05: no inferir afiliación, salario, deuda ni relación de dependencia desde el RUC o la ausencia de datos públicos.
- RB-06: ninguna norma se activa sin fuente oficial, vigencia, jurisdicción, revisión y versión; registrar discrepancias interpretativas.
- RB-07: las evidencias declaradas, documentales y resoluciones oficiales se distinguen; no elevar automáticamente su nivel de verificación.
- RB-08: toda calificación pública futura requiere política de moderación, rectificación y umbrales de privacidad aprobados; no habrá ranking de presuntos infractores.

- RB-09: la mora patronal registrada, falta de afiliación y deuda salarial son conceptos distintos. El certificado no prueba que toda la plantilla esté afiliada ni representa necesariamente deuda total con accesorios.
- RB-10: conservar fecha de emisión, fecha de corte y alcance documental; no extrapolar certificados vencidos al presente. Los datos ausentes no se convierten en ceros.
- RB-11: las ofertas de contratación se registran como declaraciones, nunca como infracciones consumadas. El tamaño empresarial se determina por fuente y criterio documentados, no por percepción del entrevistador.
- RB-12: el diagnóstico privado y el corpus científico son independientes. No se usan expedientes personales en investigación sin fundamento jurídico, autorización pertinente y evaluación de conflicto de interés.

## 4. Casos de uso principales
**CU-01 · Consultar empresa:** visitante ingresa RUC o nombre; el sistema normaliza, busca y muestra ficha con fuente. Alternativas: sin coincidencia, homónimos, fuente desactualizada. No se consulta afiliación individual.

**CU-02 · Diagnóstico privado:** trabajador autenticado crea expediente, registra obligaciones, abonos, períodos y cuestionario; ejecuta análisis; revisa faltantes; corrige y exporta. Alternativas: datos incompletos, regla no revisada o fuente indisponible; se muestra indeterminación.

**CU-03 · Actualizar directorio:** administrador autorizado carga archivo, previsualiza campos permitidos, valida, importa y recibe reporte de errores. Alternativa: archivo inválido; no modifica datos existentes.

**CU-04 · Validar regla:** revisor comprueba norma y vigencia, registra observaciones y aprobación; administrador activa versión revisada; informes anteriores conservan versión original.

**CU-05 · Analizar mora simulada:** usuario de demo selecciona certificado ficticio; el sistema presenta monto de capital, fecha, estado y limitaciones por separado de la afiliación. Si falta vigencia o verificación, se abstiene de afirmar el estado actual.

**CU-06 · Investigar condiciones ofertadas (futuro):** participante voluntario recibe información del estudio y decide participar; se registran variables mínimas; grabación solo con permiso separado; se revisa la transcripción, se anonimiza y se generan agregados. No se emplean entrevistas de selección como captación encubierta.

## 5. Modelo lógico de datos
| Entidad | Campos principales | Acceso |
|---|---|---|
| companies | id, RUC, razón social autorizada, sector, fuente, fecha | Público limitado |
| source_imports | id, fuente, versión, fecha, resultado | Administrador |
| cases | id, owner_id, company_id opcional, modalidad, fechas | Propietario |
| obligations | id, case_id, período, importe, vencimiento | Propietario |
| payments | id, case_id, importe, fecha, obligación asignada | Propietario |
| affiliation_periods | id, case_id, inicio, fin, origen declarado | Propietario |
| questionnaire_answers | case_id, pregunta, respuesta | Propietario |
| legal_rules | id, versión, fuente, vigencia, estado, lógica | Revisor/admin; lectura controlada |
| findings | id, case_id, regla/versión, estado, explicación, faltantes | Propietario |
| audit_events | actor, acción, fecha, resultado | Administrador autorizado |
| patronal_certificates | id, synthetic, case_id opcional, capital_usd, issued_at, valid_until, source, verification_state | Demo o expediente privado autorizado |
| neutrosophic_assessments | finding_id, T, I, F, method_version, explanation | Propietario / demo |

Futuro: documents, evidence_reviews, community_reviews, moderation_events, aggregated_statistics, research_consents, research_observations. El consentimiento y los identificadores se guardan aparte del corpus; el dataset analítico contiene códigos aleatorios, categorías amplias y variables normalizadas. No usar datos reales de expedientes en repositorios Git, logs o entrenamiento sin base jurídica y autorización adecuadas. Separar identidades, documentos y agregados.

## 6. Interfaces y fuentes externas
- Web responsive: directorio, ficha, acceso, expediente, pagos, afiliación, cuestionario, resultados, exportación y administración.
- API REST versionada: GET /v1/companies; GET /v1/companies/{id}; POST /v1/cases; POST /v1/cases/{id}/payments; POST /v1/cases/{id}/evaluate; GET /v1/cases/{id}/report; DELETE /v1/cases/{id}. Todas las rutas privadas verifican propiedad y permisos en servidor.
- SRI y Supercias: importar únicamente campos y archivos cuya reutilización esté permitida; verificar condiciones, disponibilidad y actualización antes de conectar. Si no hay acceso autorizado, utilizar un directorio sintético para demo. No se presume que exista API pública.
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
| RNF-12 | MVP sin APIs pagadas obligatorias; costos de producción, alojamiento y revisión profesional pendientes de presupuesto. |

## 8. Arquitectura propuesta (decisión técnica revisable)
Monolito modular: Next.js + TypeScript para interfaz; Python + FastAPI + Pydantic para API y reglas; PostgreSQL con pg_trgm para búsqueda; Supabase opcional para autenticación y base de datos con RLS; Docker Compose para desarrollo local; Pytest y Playwright para pruebas; GitHub para versionado y CI. Usar Decimal para dinero. No introducir Redis, microservicios, GPU ni vectorización en 0.1. Implementar el cálculo neutrosófico como módulo Python puro, sin LLM, aislado de las reglas normativas. En 0.2 evaluar PyMuPDF/OCR, pgvector y un LLM local o autorizado; en 0.3 NumPy/SciPy y scikit-learn para experimentos; Whisper local como opción de transcripción de entrevistas expresamente autorizadas, previa revisión de privacidad. Las tecnologías no son requisitos funcionales y pueden cambiar mediante decisión documentada.

## 9. Plan científico: neutrosofía
Hipótesis: representar explícitamente apoyo, indeterminación y refutación podría mejorar la gestión de evidencia incompleta o contradictoria respecto de métodos base. No se presume superioridad.

La proposición analizada será un hallazgo concreto, no la reputación de una empresa. N(x) = (T,I,F), cada componente entre 0 y 1. T representa apoyo a la proposición; F, apoyo a su negación; I, incertidumbre operacionalizada mediante criterios predefinidos. Debe especificarse cómo se ponderan fuentes, se agregan evidencias y se gestionan dependencias y contradicciones. Los valores no son probabilidades ni determinaciones jurídicas. No fijar umbrales de producción hasta validación.

Comparar motor determinista, lógica difusa y método neutrosófico sobre los mismos casos sintéticos etiquetados por especialistas; si se dispone de datos reales autorizados, evaluar por separado. Separar desarrollo y prueba para evitar fuga de datos. Medir precisión, sensibilidad, F1, falsos positivos, abstención, cobertura de decisiones y concordancia entre revisores. Reportar limitaciones y resultados negativos. El artículo científico es un entregable de investigación independiente del lanzamiento del MVP.

### 9.1 Implementación experimental mínima
Propuesta metodológica para la demo, no validada: para un conjunto predefinido de criterios de evidencia, asignar pesos no negativos normalizados. Cada criterio tiene apoyo t, refutación f e indeterminación i en [0,1], con rúbrica documentada; si falta, usar (0,1,0). Agregar por media ponderada independiente de cada componente. Conservar criterios y pesos, no forzar suma unitaria. Una contradicción puede producir T y F elevados; no equivale a culpabilidad. No emitir decisiones automáticas ni umbrales jurídicos. Comparar con reglas simples que también permitan abstención; especialistas deben revisar la rúbrica antes de datos reales.

## 10. Pruebas de aceptación y trazabilidad
| Prueba | Requisitos | Resultado esperado |
|---|---|---|
| PA-01 | RF-02–04 | Importación repetible, búsqueda exacta y parcial, procedencia visible, sin exposición de datos personales. |
| PA-02 | RF-01,05,12, RNF-01 | Usuario A no puede leer/modificar/eliminar el caso de B; eliminación propia funciona. |
| PA-03 | RF-06–07 | $500 - $150 - $160 = $190; antes del vencimiento no hay mora; abono duplicado se corrige. |
| PA-04 | RF-08–10 | Datos faltantes producen indeterminado; discrepancia de fechas produce alerta preliminar. |
| PA-05 | RF-09–10 | Facturación sin más datos no produce conclusión de dependencia. |
| PA-06 | RF-10–11,14 | Repetición de evaluación idéntica; informe indica versión y fundamentos; regla no revisada marcada experimental. |
| PA-07 | RF-13, RNF-02–03 | Bitácora sin datos sensibles; secretos ausentes; revisión de privacidad documentada. |
| PA-08 | RNF-04–08,11 | Pruebas de carga, accesibilidad, cobertura, instalación y fallo de fuente documentadas. |
| PA-09 | RF-17 | MVP: tripletas reproducibles, caso faltante, contradicción y explicación de pesos; futura comparación experimental. |
| PA-11 | RF-23–24,28 | Demo aislada: certificado con cero capital no implica afiliación completa; certificado vencido se etiqueta; sin datos reales. |
| PA-12 | RF-15–16,18,25–27 | Futuro: extracción revisable, consentimiento, anonimización, verificación y evaluación científica documentadas. |
| PA-10 | RF-19–22 | Futuro: moderación, rectificación, agregados seguros e integración autorizada. |

## 11. Backlog de ejecución (orden, no calendario comprometido)
1. Aprobar esta línea base, definir política de fuentes y crear repositorio independiente.
2. Diseñar esquema, migraciones y datos sintéticos; implementar autenticación y autorización.
3. Implementar importador y buscador empresarial.
4. Implementar expediente, obligaciones, abonos y conciliación.
5. Implementar períodos de afiliación y cuestionario contractual.
6. Implementar catálogo de reglas, explicación y exportación.
7. Implementar módulo patronal sintético y núcleo neutrosófico experimental.
8. Ejecutar pruebas de seguridad, aceptación y revisión jurídica; preparar demo con datos sintéticos y landing pública.

Definición de terminado: código revisado, pruebas aprobadas, documentación actualizada, sin defectos críticos abiertos, requisitos trazados y sin datos reales no autorizados. La demo interna puede usar reglas experimentales claramente identificadas. La apertura a usuarios reales exige validación jurídica y de privacidad; el MVP no equivale a una aprobación institucional.

## 12. Gestión de cambios y decisiones pendientes
Cada solicitud de cambio debe indicar motivo, requisito afectado, versión objetivo, impacto en datos/seguridad/costo, criterio de aceptación y aprobación del responsable. No añadir funciones fuera del MVP sin reemplazar alcance o moverlas a una versión posterior. Mantener historial de cambios y decisiones de arquitectura.

Pendientes antes del piloto: confirmar fuentes autorizadas y licencias de reutilización; validar Código del Trabajo, Ley de Seguridad Social, resoluciones IESS y LOPDP con textos oficiales vigentes; conseguir revisor laboralista; definir retención, capacidad y presupuesto; aprobar metodología neutrosófica y de calificaciones; comprobar disponibilidad de nombre comercial. No hay acceso institucional ni colaboración confirmada. Este documento no constituye dictamen jurídico ni afirma cumplimiento formal con una norma de especificación.

Referencias de trabajo para verificación posterior: https://www.sri.gob.ec/ · https://www.supercias.gob.ec/ · https://www.iess.gob.ec/ · https://www.trabajo.gob.ec/ · https://www.ecuadorencifras.gob.ec/ . La estructura se inspira en prácticas de especificación de requisitos (ISO/IEC/IEEE 29148), sin declarar certificación ni conformidad.


## 13. Diseño de producción y nomenclatura
ATLAS y DIKE son nombres aprobados por el responsable del proyecto. Los demás nombres y sus especializaciones se mantienen como propuestas de trabajo. Son etiquetas de módulos o fases, no modelos entrenados ni servicios independientes obligatorios. THEMIS es el nombre del sistema completo.

| Nombre | Función propuesta | Versión |
|---|---|---|
| ATLAS | Infraestructura, repositorio, entornos, configuración y CI | Fase inicial / MVP |
| DIKE | Núcleo funcional: expedientes, conciliación, reglas, informes y trazabilidad | MVP |
| APOLLO | Núcleo experimental de razonamiento y evaluación de evidencia | MVP parcial |
| HERMES | Importación autorizada, normalización y procedencia | MVP parcial |
| HEPHAESTUS | Herramientas de desarrollo y pruebas; no agente autónomo en producción | Interno |
| ATHENA | Recuperación jurídica y revisión de referencias | 0.2 |
| ARTEMIS | Extracción documental y revisión OCR | 0.2 |
| DIONYSUS | Generación de explicaciones y material divulgativo sin datos sensibles | Posterior, opcional |

DIKE (Domain Intelligence & Knowledge Engine, expansión inglesa propuesta) centraliza la lógica de dominio. ATLAS proporciona los cimientos tecnológicos sobre los que se ejecutan los componentes.

Flujo: interfaz Next.js → API FastAPI → DIKE (servicios de casos, directorio y reglas) → PostgreSQL. APOLLO recibe entradas estructuradas, no credenciales ni expedientes completos. HERMES importa archivos permitidos mediante validación previa. El API central aplica permisos; no hay agentes con acceso libre a internet, sistemas patronales o IESS.

ATLAS define la estructura inicial del repositorio privado: apps/web, apps/api, packages/contracts, infra, tests, research/synthetic, docs/adr. Separar configuración local, pruebas y demo pública. CI: lint, tipos, pruebas unitarias e integración, migraciones y pruebas E2E. Mantener dependencias fijadas y secretos en gestor de entorno. Usar cuentas y equipos propios o expresamente autorizados.

Endpoints adicionales propuestos: GET /v1/demo/patronal; POST /v1/cases/{id}/experimental-assessment (solo entradas sintéticas en MVP). El servicio de investigación futura será separado y sin rutas públicas de consulta individual. No se expone ningún endpoint de captura remota o consultas masivas.

## 14. Programa de investigación aplicada
| Línea | Pregunta de investigación | Fuente admisible |
|---|---|---|
| THM-R01 | ¿Cómo detectar posibles discrepancias de afiliación? | Casos sintéticos; registros propios aportados legítimamente |
| THM-R02 | ¿Qué modalidades se ofrecen a candidatos en pymes? | Ofertas públicas reutilizables; entrevistas y encuestas voluntarias |
| THM-R03 | ¿Cómo se distribuye y evoluciona la mora patronal? | Estadísticas institucionales agregadas; certificados autorizados |
| THM-R04 | ¿Qué discrepancias existen entre pagos y acuerdos? | Casos sintéticos y registros privados autorizados |
| THM-R05 | ¿Aporta valor la representación neutrosófica? | Corpus de evaluación con etiquetas y protocolo reproducible |

### 14.1 Protocolo de campo (fuera del MVP)
Estudio exploratorio propuesto: 30–50 entrevistas voluntarias con representantes o trabajadores de microempresas y pymes; no constituye muestra representativa nacional. Reclutar por invitación neutral separada de procesos de selección propios. Informar finalidad, responsable, tratamiento, retención y derechos; obtener autorización independiente para audio y uso científico. Permitir participar sin grabación. No registrar origen étnico, religión, contactos privados ni identidades innecesarias. Consultar marco SPDP [2–3] y revisión ética/jurídica antes de iniciar. No enviar grabaciones a servicios de IA externos sin evaluación y autorización apropiadas.

Variables: sector, provincia, tamaño según criterio documentado, cargo generalizado, rango salarial USD, modalidad ofrecida, jornada, presencialidad, afiliación declarada, periodicidad de pago y autonomía. Cada campo lleva fuente, fecha y estado de verificación. Categorías desconocidas permanecen desconocidas. Controlar sesgo de selección y duplicados; no publicar audios ni citas identificables. Política propuesta: eliminar audios tras transcripción revisada y como máximo 30 días, salvo obligación aplicable y justificación aprobada; no iniciar hasta aprobar la política completa. En publicaciones suprimir celdas pequeñas (umbral inicial n<10, no garantía de anonimato) y evaluar combinaciones reidentificables.

### 14.2 Mora patronal
MVP: registros ficticios sin consultas reales. Investigación posterior: solicitar al IESS series agregadas por sector, provincia, tamaño y período, con denominadores y definiciones. Si solo se dispone de certificados autorizados, tratar el conjunto como muestra no probabilística. Medir proporción con mora dentro de la muestra, capital registrado y cambios temporales comparables; distinguir conteo de empleadores y monto de deuda. Sin denominador válido no estimar tasa poblacional. No construir listas negras ni perfiles de personas; no automatizar capturas de portales ni eludir controles. Cualquier conexión requiere permiso, documentación de interfaz y revisión jurídica.

## 15. Plan de entrega y paso a producción
Estimación orientativa para un desarrollador, dedicación y recursos pendientes: 8 semanas de ejecución del MVP, no compromiso de fecha.

| Etapa | Semana | Resultado verificable |
|---|---|---|
| Fundamentos (ATHENA / ATLAS) | 1 | Repo, ADR, esquema y datos sintéticos; CI activo |
| Directorio y permisos (DIKE / HERMES) | 2 | Búsqueda e importación reproducible; aislamiento de cuentas |
| Expedientes y pagos (DIKE) | 3–4 | Conciliación exacta y cuestionario; pruebas de casos límite |
| Motor jurídico preliminar (DIKE) | 5 | Reglas versionadas, afiliación e informe explicable |
| Mora y APOLLO | 6 | Certificados ficticios y evaluación neutrosófica reproducible |
| QA y demo (HEPHAESTUS / ZEUS) | 7–8 | Pruebas de aceptación, landing, manual y presentación técnica |

### 15.1 Nomenclatura de fases de producción

Las fases son identificadores de trabajo, no versiones del producto ni un compromiso de calendario. ATLAS y DIKE están aprobados; el resto conserva carácter propuesto. Las fases posteriores al MVP se ejecutan únicamente cuando se satisfacen sus dependencias y condiciones de avance.

| Fase | Nombre | Responsabilidad |
|---|---|---|
| 00 | ATHENA | Arquitectura y planificación |
| 01 | ATLAS | Infraestructura y cimientos tecnológicos |
| 02 | DIKE | Núcleo funcional del sistema |
| 03 | HERMES | Adquisición autorizada y procesamiento de datos |
| 04 | APOLLO | Inteligencia y computación neutrosófica experimental |
| 05 | ARTEMIS | Reconocimiento y procesamiento documental (0.2) |
| 06 | DIONYSUS | Generación de explicaciones (posterior, opcional) |
| 07 | HEPHAESTUS | Ingeniería, integración y pruebas transversales |
| 08 | MNEMOSYNE | Investigación y documentación científica |
| 09 | ZEUS | Integración final y lanzamiento según las puertas de entrega |

Las pruebas y la documentación comienzan desde la fase inicial; ARTEMIS y DIONYSUS no son condiciones para el MVP 0.1.

**Puerta A, demo pública:** solo datos ficticios, sin acceso a fuentes privadas, sin resultados normativos no revisados presentados como definitivos. **Puerta B, piloto con personas:** revisión jurídica y de privacidad, consentimiento cuando corresponda, pruebas de seguridad, restauración, atención de derechos, protocolo de incidentes y responsable definidos. **Puerta C, integración institucional:** autorización formal, acuerdo de datos, requisitos del IESS y auditoría. Ninguna puerta posterior es automática.

Entregables: código privado, README de instalación, ERS, SAD/ADR, diccionario de datos, contrato API OpenAPI, matriz de pruebas, guía de demo, protocolo científico y resumen ejecutivo. La presentación al IESS propondrá una evaluación técnica voluntaria; no afirmará respaldo institucional ni ofrecerá beneficios a funcionarios a cambio de actuaciones personales. Separar todo reclamo laboral propio del estudio y de la colaboración institucional.

## 16. Referencias verificadas y pendientes
[1] IESS, Certificado de obligaciones patronales: https://www.iess.gob.ec/es/web/empleador/certificado-de-obligaciones-patronales — confirma la existencia del servicio y que el certificado muestra capital de obligaciones en mora. No acredita permiso de extracción ni API.

[2] SPDP, Consentimiento: https://www.spdp.gob.ec/docs/proteccion-de-datos-personales/general/consentimiento/ — referencia de protección de datos; revisar aplicación concreta con especialista.

[3] SPDP, Marco normativo: https://www.spdp.gob.ec/marco-normativo/ — textos para revisión de LOPDP y su reglamento.

Consulta de fuentes web: 13 de diciembre de 2026. Quedan pendientes la revisión de normativa laboral vigente, el permiso de reutilización de fuentes, validación de rúbricas y presupuesto. No se ha iniciado la implementación ni confirmado acuerdos, resultados científicos o acceso institucional mediante esta revisión documental.

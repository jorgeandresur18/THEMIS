# THEMIS — Directorio Unificado de Organizaciones Empleadoras (UED), especificación conceptual candidata

**Estado: CANDIDATO, PENDIENTE DE APROBACIÓN.** Preparado en PROMPT 024-A.5 y consolidado en 024-A.7 tras la ratificación 024-A.6-R (fase ATHENA, entorno TRABAJO). Los requisitos que lo desarrollan están **inactivos** hasta sus decisiones (ERS §2.2). **[024-A.9]** El responsable autorizó D-35 y D-36 **solo como diseño documental** (registro en el [acta](ATHENA-ERS-v0.8-APPROVAL.md)); no se autoriza implementar el UED ni el selector, ni usarlos con participantes reales. PA-23 y PA-30 corregidos tras el dictamen 024-A.8. Es **diseño documental con ejemplos sintéticos**: no autoriza código, tablas, endpoints, migraciones, importadores, descargas ni importación de catastros reales, consultas a portales institucionales, formularios publicados ni recopilación real. La preferencia del responsable por un selector de organizaciones es **autorización de diseño**, no de tratamiento real ni de vinculación permanente. Todas las referencias institucionales y sus campos están **pendientes de verificación** (§5). Acompaña a la [ERS v0.8 candidata](THEMIS-ERS-v0.8-CANDIDATE.md) y al [acta preparada](ATHENA-ERS-v0.8-APPROVAL.md).

**Nombre técnico provisional:** UED (Unified Employer Directory). No es un agente ni un módulo arquitectónico nuevo: es una evolución del directorio de **HERMES** (HER-01, HER-02) y de la consulta de **DIK-03**, bajo el monolito modular (ADR-0001).

## 1. Propósito y alcance

Cuando se autorice su implementación, el UED permitiría identificar organizaciones empleadoras de Ecuador por RUC institucional, razón social o nombre comercial; normalizar identidades; clasificar actividad económica y naturaleza jurídica; gestionar coincidencias ambiguas y representar organizaciones ausentes de los catálogos. Cubre empresas privadas, instituciones públicas, fundaciones, clínicas, hospitales, cooperativas y otras organizaciones, sin limitarse a las compañías mercantiles.

**Usos previstos, separados por dominio (§10):**

| Dominio | Uso | Horizonte |
|---|---|---|
| A — DIKE | Directorio de consulta y empleador opcional del expediente (RF-03 a RF-05) | En 0.1 solo `SYN-DIRECTORY`; fuentes reales tras autorización y Puerta B |
| B — MNEMOSYNE | Selector opcional del instrumento para **derivar** naturaleza jurídica y actividad (Modalidad 1) o participar sin identificar al empleador (Modalidad 3) | Línea R0 solo sintética; R1 tras Puerta B-R y decisiones D-35, D-38 y D-41 |

**Reutilización de DIK-03 / HERMES.** Se reutilizan el registro de fuentes con estado de licencia (HER-01), la importación CSV con simulación, confirmación idempotente por huella y errores sin valores (HER-02), la columna normalizada y la búsqueda literal (ADR-0011), el patrón sintético `SYN` (ADR-0010) y la ficha con procedencia (DIK-03). El UED añade: naturaleza jurídica, nombre comercial, establecimientos, varias fuentes por organización con precedencia por atributo, conflictos conservados y estados de coincidencia.

## 2. Conflictos con la línea base y su tratamiento

| ID | Conflicto | Tratamiento propuesto | Decisión |
|---|---|---|---|
| CF-11 | RB-19 y RNF-16 (v0.8) excluyen del dominio B empleadores, RUC y establecimientos; el selector los usa | Modalidad 1 con **derivación en el dispositivo**: la identidad seleccionada no se envía con la respuesta ni se persiste; el corpus solo recibe categorías amplias (RB-22). RB-19 se precisa de forma condicionada, sin eliminar la prohibición de recoger, conservar o agregar por empleador. **[024-A.7]** RNF-16 se refiere al corpus y a las respuestas; el catálogo se rige por RNF-25 y su consulta por RNF-24, que excluye la búsqueda directa en el servidor. Es una propuesta condicionada, no una privacidad demostrada | D-35, D-38, D-41 |
| CF-12 | ADR-0010 (aceptado) exige `taxpayer_type = 'company'` y el patrón `^SYN[0-9]{10}$`; el UED necesita naturaleza jurídica distinta de «compañía» | ADR nuevo (HER-07) que **amplíe** el tipo de contribuyente a organizaciones no naturales y mantenga la exclusión de personas naturales y el patrón sintético. ADR-0010 no se modifica | D-32 |
| CF-13 | ADR-0011 (aceptado) prohíbe ampliar coincidencias por similitud | El UED usa solo coincidencia literal normalizada y RUC exacto; la ambigüedad se resuelve por **selección explícita**, nunca por similitud automática. Cualquier coincidencia aproximada requeriría un ADR que sustituya a ADR-0011. **[024-A.7]** La búsqueda por bloques solo encuentra coincidencias al inicio de una palabra y no reproduce la subcadena de ADR-0011 (3 a 100 caracteres); esa diferencia, la construcción de los bloques y el tamaño del catálogo deben resolverse en un ADR antes de implementar | D-41, HER-07 (ADR) |
| CF-14 | RF-03 reserva la búsqueda por RUC para cuando se autoricen fuentes reales | En R0 la búsqueda por identificador opera solo sobre `SYN…`; el RUC real queda para después de D-40 y la autorización de fuentes | D-40 |
| CF-15 | AGENTS.md §4.6 prohíbe scraping y consultas automatizadas a portales (SRI, Supercias, IESS) | Solo archivos oficiales obtenidos legítimamente por el responsable (alternativa A) o una API oficial documentada y autorizada (B). Nada de ingeniería inversa del facturador ni endpoints no documentados | D-40 |

## 3. Cobertura y dimensiones independientes

**Tipos de organización candidatos:** empresa privada; institución pública; empresa pública; ministerio; municipio o gobierno autónomo descentralizado; hospital; clínica; centro médico; fundación; ONG; cooperativa; asociación; universidad; institución educativa; organización internacional; empleador persona natural; otra organización; empleador desconocido.

Estos tipos **mezclan** tres dimensiones que el UED mantiene independientes:

| Dimensión | Ejemplos de categoría | Fuente | Uso en el dominio B |
|---|---|---|---|
| 1. Naturaleza jurídica | Compañía mercantil; entidad pública; empresa pública; GAD; organización de economía popular y solidaria; sin fines de lucro; organismo internacional; persona natural; otra | Fuente con competencia (§8) | Variable V18 (grupo amplio) |
| 2. Actividad económica | Grupos amplios de CIIU (salud, educación, comercio…) | Clasificación oficial (INEC, versión pendiente) | Actividad **registrada** derivada (grupo amplio), variable distinta de la actividad **declarada** V03 (definición en MNE-06) |
| 3. Modalidad contractual o régimen declarado | Dependencia, servicios con factura, verbal… | **Solo declaración del participante** | V04 |

«Hospital», «clínica», «centro médico», «universidad» e «institución educativa» son **actividad o tipo de establecimiento**, no naturaleza jurídica: un hospital puede pertenecer a una entidad pública, a una compañía privada o a una fundación. **El tipo de organización nunca se usa para inferir el régimen laboral** (RB-23).

**Empleadores personas naturales.** El UED **no** los incorpora (RF-04, ADR-0010): su RUC contiene la cédula y su razón social es un nombre personal. El selector ofrece la categoría «una persona particular» sin pedir nombre ni identificador.

## 4. Organización frente a establecimiento

| Concepto | Definición | Ejemplo sintético |
|---|---|---|
| Entidad jurídica | Titular del RUC institucional | `SYN0000000401` FUNDACIÓN SINTÉTICA SALUD COMUNITARIA |
| Organización empleadora declarada | La que el participante dice que le emplea | Puede no coincidir con la entidad jurídica |
| Nombre comercial | Denominación de uso público, opcional | «Centro médico SINTÉTICO La Ribera» |
| Establecimiento | Local registrado de la entidad | Establecimiento 001 y 002 del mismo RUC |
| Sucursal | Establecimiento secundario | Establecimiento 002 |
| Lugar efectivo de trabajo | Donde la persona trabaja (V17, V02, V16) | Puede no ser ningún establecimiento registrado |
| Entidad que contrata | La que firma o acuerda la relación | Puede ser una intermediaria |
| Entidad que recibe una factura | Destinataria de facturas del participante | **No prueba por sí sola una relación laboral** (RB-04, RB-23) |

Una organización puede tener varios establecimientos bajo un mismo RUC; un hospital puede pertenecer jurídicamente a otra institución. **La ubicación registral no se asume como lugar de trabajo**: el territorio del dominio B procede solo de V17, V02 y V16, nunca del catálogo.

## 5. Matriz de fuentes institucionales (pendientes de verificación)

Ninguna fuente está integrada ni verificada. **Que exista un portal público no implica que una fuente esté disponible, completa ni autorizada para reutilización.** El responsable aporta manualmente los datos de las columnas «a verificar»; ningún agente consulta portales.

| Fuente candidata | Cobertura esperada | Campos esperados (a verificar) | Uso propuesto | A verificar por el responsable |
|---|---|---|---|---|
| **SRI — catastro RUC de sociedades y catastros provinciales; datos abiertos** (referencias aportadas: `https://www.sri.gob.ec/catastros`, `https://www.sri.gob.ec/datos-abiertos`) | Contribuyentes sociedades; cobertura tributaria más amplia que el registro mercantil | RUC, razón social, nombre comercial, estado, actividad, tipo de contribuyente, establecimientos | **Fuente principal propuesta** para identidad tributaria (D-33) | Existencia y formato del archivo, versión y fecha, campos efectivos, inclusión de personas naturales (deben excluirse), condiciones de reutilización, frecuencia |
| **Supercias — directorio de compañías** | Compañías mercantiles bajo su control | Identificación societaria, situación legal, actividad | Complementaria: información societaria de su competencia (D-34) | Igual que arriba |
| **SEPS** | Cooperativas, asociaciones y organizaciones de economía popular y solidaria | Identificación, tipo, estado | Complementaria (D-34) | Igual; denominación exacta del registro |
| **ACESS** | Establecimientos de salud públicos y privados | Establecimiento, tipología, entidad titular | Complementaria: establecimientos sanitarios (D-34) | Igual; relación establecimiento–titular disponible |
| **Registro oficial de organizaciones sociales** (fundaciones, corporaciones, asociaciones) | Organizaciones sin fines de lucro | Identificación, tipo, estado | Complementaria (D-34) | Institución competente y denominación del registro |
| **Registros del sector público y de educación** (entidades públicas, universidades e instituciones educativas) | Entidades públicas e instituciones educativas | Identificación, tipo | Complementaria, si existe una fuente oficial reutilizable | Institución competente, existencia de un catálogo |
| **INEC — clasificación CIIU** | Clasificación de actividades | Códigos y descripciones | Grupos amplios de V03 | Revisión vigente adoptada en Ecuador |
| **INEC — catálogo territorial** | Provincias y cantones | Códigos y nombres | V02 y V16 (no deriva del UED) | Ver OV-06-04 |
| Organizaciones internacionales | Sin registro previsto | — | Categoría declarada | — |

**Excluido:** registros individuales protegidos del INEC, IESS u otras instituciones; datos internos de empleadores; credenciales tributarias personales o empresariales; servicios internos del facturador del SRI, cuya experiencia de autocompletado es solo referencia funcional de interfaz.

## 6. Estrategia de integración

| Alternativa | Descripción | Evaluación |
|---|---|---|
| **A. Catálogo local autorizado** (preferente) | Importación de archivos oficiales (CSV, Excel u otros) obtenidos legítimamente por el responsable, con manifiesto, versión, fecha de publicación, huella SHA-256 y condiciones de reutilización registradas (HER-01/HER-02) | Encaja con RNF-12 y con el flujo existente; sin dependencias en ejecución |
| B. API institucional oficial | Solo si existe una API documentada, autorizada y compatible con la finalidad | Introduce una dependencia externa (RNF-12) y requiere ADR y autorización; no se evalúa como disponible |
| C. Registro manual | Representar organizaciones no encontradas sin incorporarlas al directorio oficial | Solo como **información declarada provisional**; nunca se promueve automáticamente a registro oficial |

## 7. Modelo conceptual (propuesta, no tablas autorizadas)

| Estructura | Atributos | Notas |
|---|---|---|
| **Organization** | Identificador interno; RUC institucional (`SYN…` en 0.1); razón social y su forma normalizada; nombre comercial opcional y su forma normalizada; naturaleza jurídica; grupo de actividad; estado registral; estado de validación; procedencia; versión del catálogo | Sin personas naturales |
| **OrganizationEstablishment** | Identificador interno; organización; tipo de establecimiento; ubicación registral general (provincia y cantón, sin dirección); procedencia | La ubicación registral **no** alimenta V02/V16 |
| **OrganizationSource** | Fuente; versión; fecha de publicación; fecha de importación; huella SHA-256; condiciones de reutilización; estado de validación | Extiende `data_sources` y `source_imports` |
| **OrganizationAttributeClaim** | Organización; atributo; valor; fuente; versión | Conserva valores discrepantes entre fuentes (§8) |
| **OrganizationMatch** (estado, no tabla del corpus) | `exact`, `selected`, `ambiguous`, `none`, `provisional`, `not_provided` | En el dominio B solo existe en el dispositivo; nunca se persiste en el corpus |

**No se importan:** representantes legales, teléfonos, correos, domicilios particulares, nombres de personas ni campos sin justificación.

## 8. Normalización y calidad (HERMES)

- **Normalización** de razón social y nombre comercial con la misma rutina en escritura y consulta (ADR-0011): recorte, NFD, eliminación de marcas, `casefold`; tratamiento documentado de formas societarias (S.A., CÍA. LTDA.) sin eliminarlas del valor original.
- **Validación estructural del identificador:** en 0.1 solo `^SYN[0-9]{10}$` (ADR-0010). La estructura y el dígito verificador del RUC real quedan pendientes del algoritmo oficial (ERS §12; RF-03).
- **Procedencia y versionado:** cada valor conserva fuente y versión; una versión importada no se edita.
- **Duplicados:** mismo identificador en una fuente → idempotencia por huella; misma organización en varias fuentes → una sola Organization con varias afirmaciones.
- **Homónimos:** nombres iguales o parecidos con identificadores distintos se muestran como opciones distintas con su identificador y naturaleza; nunca se fusionan por nombre.
- **Conflictos entre fuentes:** se conservan todas las afirmaciones; la vista aplica una **precedencia provisional por atributo** y marca el conflicto. Precedencia propuesta, **no definitiva hasta comprobar las fuentes**: SRI para identidad tributaria; Supercias para información societaria de su competencia; SEPS para entidades de su competencia; ACESS para información registral de establecimientos sanitarios.
- **Oficial frente a declarado:** la información aportada por un participante o un usuario nunca se mezcla con el catálogo oficial.
- **Una coincidencia de identidad no valida** las condiciones laborales declaradas (RB-16, RB-23).

## 9. Selector de organización (prototipo conceptual)

**Pregunta:** «¿En qué empresa, institución u organización trabaja o trabajó?» — **opcional**; se aplica al empleo de referencia definido por OV-07-01.

**Primera pantalla (sin buscar):** «Buscar la organización» · «Trabajo o trabajé para una persona particular» · «No sé quién es mi empleador» · «Prefiero no identificar a mi empleador» (Modalidad 3) · «Prefiero no responder».

**Búsqueda:** por nombre, razón social, nombre comercial o RUC institucional; autocompletado literal (sin similitud automática); **selección explícita** entre coincidencias, mostrando razón social, nombre comercial, naturaleza jurídica y provincia registral. Una sola coincidencia exacta por RUC también exige confirmación.

**Organización no encontrada:**

| Campo | Línea R0 (sintético) | Línea R1 |
|---|---|---|
| Tipo de organización (naturaleza jurídica, categoría cerrada) | Sí | Sí |
| Actividad económica declarada (grupo cerrado) | Sí | Sí |
| Nombre institucional (texto) | Solo para probar el flujo con valores `SINTÉTICA` | **No se recoge** salvo revisión específica y autorización previa |
| RUC societario o institucional | Solo `SYN…` | **No se recoge** salvo revisión específica y autorización previa |

**La falta de RUC o de coincidencia nunca impide completar la encuesta.**

**Privacidad de la búsqueda (RNF-24, D-41; revisado en 024-A.7).** El texto tecleado revela al empleador aunque no se guarde la respuesta. No eliminar el RUC del formulario ni suprimir cookies o registros de aplicación demuestra, por sí solo, que la búsqueda sea privada. Alternativas:

- (a) **Descarga local completa** del catálogo mínimo y búsqueda en el dispositivo: el servidor no conoce la consulta. Alternativa futura, condicionada a su viabilidad (tamaño del catálogo, memoria y datos en teléfonos), autorización y pruebas sintéticas.
- (b) **Búsqueda por bloques:** el dispositivo solicita el bloque de un prefijo o palabra normalizada y filtra localmente. El servidor **sí observa** el bloque solicitado, por lo que se exige un tamaño mínimo de bloque y que las peticiones no puedan correlacionarse con el envío de la respuesta.
- (c) Búsqueda directa en el servidor: **excluida de la Modalidad 1** del dominio científico (incompatible con RNF-24 y con la precisión de RB-19).

**Condiciones vinculantes de D-41, del ADR y de HER-10 (no implementadas):** información observable durante la transmisión; correlación entre consultas y respuestas (sesión, dirección, momento, identificadores); registros de infraestructura (hosting, CDN, proxy); caché HTTP y de *service worker*; autocompletado del navegador; persistencia accidental en el dispositivo, incluidos los informes de error; ausencia de telemetría; y riesgo en dispositivos compartidos. En todos los casos **la derivación de categorías se hace en el dispositivo** y la respuesta solo lleva categorías.

## 10. Separación de dominios y modalidades

| Modalidad | Descripción | Propuesta |
|---|---|---|
| **1 — Clasificación derivada** | La selección deriva V18 (naturaleza jurídica) y la actividad registrada en el dispositivo; el corpus recibe solo esas categorías y la procedencia de cada una (derivada, declarada o desconocida). El identificador, el nombre, el establecimiento y el estado de coincidencia no se envían con la respuesta ni se conservan; la búsqueda puede revelar información parcial y se rige por RNF-24. Propuesta condicionada, no privacidad demostrada | **Inicial para el piloto R1** (D-38), condicionada a CP-19 a CP-22 |
| **2 — Vinculación institucional restringida** | Conservar un vínculo identificable con la organización para una futura ampliación científica | **No habilitada.** Requiere justificación metodológica, evaluación de riesgos, revisión jurídica y ética, decisión D-39 y autorización específica; nunca para salidas por organización ni rankings |
| **3 — Sin identificación del empleador** | El participante responde sin seleccionar organización; puede declarar tipo y actividad | **Alternativa permanente**, siempre disponible y presentada sin penalización |

**Dominio A.** El empleador de un expediente puede identificarse con el directorio cuando se autorice conforme a sus controles y la Puerta B. **No hay transferencia entre expedientes y respuestas** en ningún sentido (RF-35, RB-12): el dominio B usa una **copia mínima y versionada** del catálogo (identificador, nombres normalizados, naturaleza jurídica y grupo de actividad), publicada como instantánea con huella, sin acceso a tablas del dominio A. No hay rankings, tasas ni agregados por organización en ningún dominio a partir de declaraciones voluntarias (RB-08, RB-19, AGENTS.md §4.8).

## 11. Impacto científico

| Aspecto | Efecto |
|---|---|
| PI-1 a PI-5 | Permite describir afiliación declarada por **naturaleza jurídica** (pública, privada, economía popular y solidaria, sin fines de lucro) dentro de PI-2, relevante porque los regímenes laborales difieren (sin inferirlos). Ninguna PI por organización |
| MNE-05 | El protocolo fija modalidad, regla de prioridad entre clasificación derivada y declarada, y el análisis de V19 como posible fuente de sesgo |
| MNE-06 | Variables nuevas V18 y V19 y actividad registrada derivada separada de V03 declarada; procedencia individual por variable derivada; categorías de naturaleza jurídica amplias (024-A.7) |
| MNE-07 | Bloque del selector, información al participante sobre la Modalidad 1 y orden del ítem (opcional, después de los bloques centrales, con la opción de no identificar en primer plano) |
| Cobertura del directorio | Los empleadores personas naturales y la informalidad quedan fuera del catálogo: la clasificación derivada estará sesgada hacia organizaciones formales. Las clasificaciones derivadas y declaradas tienen calidad distinta y se analizan por separado o con regla preregistrada |
| Muestreo y autoselección | El ítem puede disuadir la participación o provocar abandono por temor a represalias; la fase cognitiva lo mide (CP-10) |
| Clasificación económica | La derivada del catálogo refleja la actividad registrada de la entidad, no necesariamente la del establecimiento donde trabaja la persona |
| Representatividad | Sin cambios: muestra voluntaria no probabilística (RB-17) |
| Reproducibilidad | Cada derivación registra la versión del catálogo en el manifiesto de la instantánea (RF-41), sin la identidad |
| Interpretación | Se distinguen: respuesta declarada; identidad institucional contrastada; hecho documentado; posible discrepancia laboral; infracción determinada por autoridad competente. **No se estiman tasas de incumplimiento de ninguna organización** sin denominador ni diseño muestral; nada se generaliza a todos los trabajadores de Ecuador |

## 12. Privacidad y seguridad

| Riesgo | Control |
|---|---|
| Reidentificación indirecta y represalias (organizaciones pequeñas, únicas en su cantón) | Modalidad 1 sin identidad; V18 en grupos amplios; PA-23 ampliada a las combinaciones de actividad declarada (V03), actividad registrada derivada (identificador a definir en MNE-06), V18, V19, V02/V16 y demás variables autorizadas (024-A.9); publicación de V18 por defecto a nivel región o nacional; k = 10 con supresión complementaria, **sin garantía de anonimización** |
| Texto tecleado en la búsqueda | RNF-24; búsqueda por bloques o local; registros técnicos sin consultas |
| Texto libre (nombre de organización no encontrada) | No se recoge en R1 sin autorización específica |
| Personas naturales | Ni RUC ni nombre en el catálogo ni en el corpus; tampoco nombres de superiores, compañeros o representantes |
| Seudonimización residual | La Modalidad 1 no añade identificadores; la Modalidad 2 lo haría y por eso queda bloqueada |
| Minimización, retención y eliminación | Catálogo sin campos personales; el corpus no contiene datos del selector salvo V18, la actividad registrada derivada y sus procedencias; retención según D-24 |
| Consentimiento diferenciado | La información al participante explica el selector, la Modalidad 1 y la Modalidad 3; la Modalidad 2 exigiría consentimiento específico separado |
| Acceso y conflictos de interés | CP-12 y CP-13; el catálogo no se usa con datos del lugar de trabajo actual del investigador ni de sus compañeros, ni con información empresarial interna |
| Evaluación de impacto | CP-18, considerando el selector |

## 13. Requisitos candidatos (consolidación)

Los ocho identificadores propuestos se **consolidan** para no duplicar DIK-03 y HERMES:

| Propuesto | Resultado en la ERS v0.8 candidata |
|---|---|
| RF-43 selector · RF-49 participación sin identificación | **RF-43** (selector con Modalidad 3) |
| RF-46 normalización e identidad · RF-47 organización/establecimiento · RF-48 procedencia y versionado | **RF-44** (UED en HERMES, extiende RF-02/RF-03) |
| RF-45 no encontradas y ambiguas | **RF-45** (estados de coincidencia y selección explícita) |
| RF-44 clasificación derivada | **RF-46** (derivación en Modalidad 1) |
| RF-50 control de modalidades | **RB-22** (modalidades) |
| Distinciones conceptuales y no inferencias | **RB-23** |
| Privacidad de la búsqueda; fuentes y minimización del catálogo | **RNF-24**, **RNF-25** |
| Aceptación | **PA-27 a PA-30**; **PA-23** ampliada |

Precisiones de requisitos existentes: **RB-19** (selección transitoria de RB-22, condicionada) y **PA-23** (combinaciones con V18).

## 14. Arquitectura y ADR

- **ADR propuesto (HER-07):** modelo del UED; ampliación de tipos de contribuyente a organizaciones no naturales manteniendo la exclusión de personas naturales y el patrón `SYN` (sin modificar ADR-0010); precedencia por atributo; copia mínima para el dominio B; búsqueda literal (ADR-0011). Necesario antes de implementar.
- **Compatibilidad:** monolito modular; sin servicios externos en ejecución (alternativa A); el catálogo de 0.1 sigue siendo `SYN-DIRECTORY`.
- **Planificación HERMES propuesta** (no incorporada): HER-07 (ADR), HER-08 (contratos de importación y adaptadores por fuente sobre HER-02), HER-09 (catálogo sintético UED con naturalezas, establecimientos, homónimos y conflictos), HER-10 (instantánea mínima versionada para el dominio B y selector local sintético).

## 15. Casos de aceptación sintéticos

Todos los nombres e identificadores son ficticios (RB-14, ADR-0010): identificadores `SYN` + 10 dígitos y nombres con «SINTÉTICA».

| # | Caso | Datos sintéticos | Resultado esperado | Criterio |
|---|---|---|---|---|
| 1 | Compañía privada encontrada por identificador | `SYN0000000101` COMERCIAL SINTÉTICA DEL VALLE S.A. | Coincidencia `exact`; confirmación explícita; V18 = compañía mercantil derivada | PA-27, PA-29 |
| 2 | Fundación presente en el catálogo tributario ficticio y ausente del societario | `SYN0000000401` FUNDACIÓN SINTÉTICA SALUD COMUNITARIA; fuente `SYN-TAX` sí, `SYN-SOC` no | Una organización con afirmación de una sola fuente; sin error | PA-28 |
| 3 | Clínica privada constituida como compañía | `SYN0000000102` CLÍNICA SINTÉTICA LOS ÁLAMOS S.A. | V18 = compañía mercantil; actividad = salud; no se infiere régimen | PA-29, RB-23 |
| 4 | Hospital público de una institución | Establecimiento «HOSPITAL SINTÉTICO GENERAL NORTE» de `SYN0000000201` ENTIDAD PÚBLICA SINTÉTICA DE SALUD | V18 = entidad pública (de la titular), actividad = salud | PA-28 |
| 5 | Cooperativa | `SYN0000000301` COOPERATIVA SINTÉTICA DE AHORRO EL PROGRESO | V18 = economía popular y solidaria (fuente `SYN-EPS`) | PA-28 |
| 6 | Universidad | `SYN0000000501` UNIVERSIDAD SINTÉTICA DEL LITORAL | Actividad = educación; la naturaleza (pública o privada) procede de su fuente, no del nombre | PA-29, RB-23 |
| 7 | Varios establecimientos | `SYN0000000101` con establecimientos 001 y 002 en provincias sintéticas distintas | Una organización; la ubicación registral no alimenta V02/V16 | PA-28, RB-23 |
| 8 | Nombres similares | COMERCIAL SINTÉTICA DEL VALLE S.A. (`…0101`) y COMERCIAL SINTÉTICA DEL VALLE CÍA. LTDA. (`…0103`) | `ambiguous`; se muestran ambas con identificador; sin fusión ni selección automática | PA-29 |
| 9 | Organización ausente | Búsqueda «TALLER SINTÉTICO SIN REGISTRO» sin resultados | `none` → tipo y actividad declarados; V19 = declarada; encuesta completable | PA-27 |
| 10 | Identificador inválido | `SYN00001`, `SYNABCDEFGHIJ` y un valor de 13 dígitos sin prefijo | Rechazo estructural en R0 (solo `^SYN[0-9]{10}$`); el valor no se registra en logs | PA-28 |
| 11 | Empleador persona natural | Opción «una persona particular» | Sin nombre ni identificador; V18 = persona natural; no se busca en el catálogo | PA-27, PA-30 |
| 12 | No desea identificar al empleador | Opción «prefiero no identificar» (Modalidad 3) | Encuesta completa; V18/V19 desconocidas o declaradas | PA-27 |
| 13 | Conflicto entre fuentes | `SYN0000000102`: actividad «salud» en `SYN-TAX`, «comercio» en `SYN-SOC` | Ambas afirmaciones conservadas; vista con precedencia provisional y marca de conflicto | PA-28 |
| 14 | Catálogo desactualizado | Versión `SYN-UED 1.0.0` frente a `1.1.0` con una organización dada de baja | La versión usada queda en el manifiesto; las respuestas no se reescriben | PA-28, RF-41 |
| 15 | Selección sin persistencia | Selección del caso 1 en Modalidad 1 | Se verifican por separado (PA-30, 024-A.9): el corpus y la instantánea no contienen RUC, razón social, nombre comercial ni identificador interno que reconstruya el vínculo, solo variables científicas y categorías derivadas autorizadas; los registros técnicos (transmisión, correlación, aplicación, infraestructura, caché, autocompletado, persistencia, telemetría, errores) no permiten reconstruir el vínculo; el catálogo no se vincula a respuestas | PA-30 |
| 16 | Vinculación sin autorización | Configuración que intenta conservar el identificador (Modalidad 2) | Rechazada: no existe ruta ni campo para persistirlo sin la autorización de D-39 | PA-30, RB-22 |
| 17 | Divulgación por combinación | Cantón sintético con una sola entidad pública de salud y 12 respuestas | La combinación de V18, actividad registrada derivada y V16 no se publica; supresión primaria y complementaria; publicación a nivel superior | PA-23, PA-20 |

## 16. Decisiones pendientes (D-32 a D-41)

| ID | Decisión | Recomendación | Bloquea |
|---|---|---|---|
| D-32 | Directorio unificado de organizaciones empleadoras (UED) como evolución de HERMES/DIK-03, con ADR HER-07 | Aprobar el diseño; implementación con autorización aparte | Implementación del UED |
| D-33 | SRI como fuente principal propuesta para identidad tributaria | Aprobar como propuesta, condicionada a D-40 | Importación real |
| D-34 | Supercias, SEPS, ACESS, registro de organizaciones sociales y otros como complementarios | Evaluar una a una (§5) | Importación real |
| D-35 | Selector institucional opcional en el instrumento | Aprobar el diseño (preferencia del responsable) con RB-22 y RNF-24 | Inclusión en MNE-07 |
| D-36 | Organizaciones no encontradas | Tipo y actividad declarados; sin nombre ni RUC en R1 sin autorización específica | MNE-07 |
| D-37 | Diferenciar organización, establecimiento y lugar de trabajo | Aprobar (RB-23) | HER-07 |
| D-38 | Modalidad de identificación en R1 | Modalidad 1 inicial y Modalidad 3 permanente; Modalidad 2 no habilitada | R1 |
| D-39 | Conservación futura de vínculos institucionales (Modalidad 2) | Diferir; exigiría justificación metodológica, revisiones jurídica y ética y autorización específica | Ninguno (diferible) |
| D-40 | Condiciones de acceso, reutilización y actualización de fuentes | Verificar fuente por fuente (§5) antes de cualquier importación real | Importación real; R1 con selector |
| D-41 | Mecanismo de búsqueda del selector | Búsqueda por bloques con tamaño mínimo y sin correlación con el envío, o descarga local completa si es viable; búsqueda directa en el servidor excluida; derivación en el dispositivo; con ADR | Implementación sintética (HER-10, PA-30); R1 con selector |

**Estado [024-A.9]:** D-35 (solo diseño documental del selector) y D-36 (organizaciones no encontradas con categorías alternativas y participación opcional) **autorizadas** por el responsable el 15 de diciembre de 2026, condicionadas a la verificación de 024-A.9. D-32 a D-34 y D-37 a D-41 siguen **pendientes**. El estado vigente está en el [acta](ATHENA-ERS-v0.8-APPROVAL.md#4-matriz-de-decisiones-d-14-a-d-41).

## 17. Criterios adicionales de la Puerta B-R (propuestos)

Se mantienen CP-01 a CP-18 y se proponen, solo para R1 **con selector**, revisión y autorización diferenciadas por actividad:

| Actividad | Riesgo | Criterio |
|---|---|---|
| Selección de una organización | Revelación por consulta | CP-21 |
| Clasificación derivada | Reidentificación por combinación | CP-22 |
| Persistencia de identificadores institucionales | Seudonimización y represalias | Prohibida sin D-39 (CP-19) |
| Vinculación con respuestas | Modalidad 2 | Prohibida sin D-39 (CP-19) |
| Divulgación estadística | Reconstrucción y salidas por organización | CP-22, RB-19 |

- **CP-19:** modalidad aprobada expresamente (1 y 3); la Modalidad 2 requiere su propia revisión jurídica y ética, consentimiento específico y autorización separada, fuera de la Puerta B-R.
- **CP-20:** catálogo del selector con fuente, versión, huella y condiciones de reutilización verificadas (D-40), sin personas naturales ni campos personales.
- **CP-21 [revisado en 024-A.7]:** privacidad de la búsqueda verificada en el canal real conforme a RNF-24 y PA-30: búsqueda directa en el servidor excluida; información observable en tránsito acotada (tamaño mínimo de bloque o descarga local); consultas no correlacionables con las respuestas; registros de infraestructura, caché, autocompletado, persistencia accidental, telemetría y dispositivos compartidos evaluados; ninguna consulta ni identidad en el corpus ni en registros técnicos. La ausencia de cookies o registros de aplicación no basta como prueba.
- **CP-22:** PA-23 ampliada con V18 y el riesgo de represalias en organizaciones pequeñas, e información al participante que explique el selector y las modalidades.

## 18. Limitaciones

- Ninguna fuente, campo, formato, licencia ni denominación institucional fue verificada; no se consultó ningún portal.
- La cobertura real de cada catálogo (por ejemplo, entidades públicas o educativas) es desconocida.
- El tamaño del catálogo condiciona la viabilidad de la búsqueda local (D-41).
- Las categorías de naturaleza jurídica requieren revisión jurídica.
- El diseño no reduce el riesgo de que el participante perciba vigilancia; solo la fase cognitiva lo medirá.

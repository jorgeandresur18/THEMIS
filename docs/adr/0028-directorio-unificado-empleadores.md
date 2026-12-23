# ADR-0028: Directorio Unificado de Empleadores (UED) en HERMES y selector local para MNEMOSYNE (HER-07)

- **Estado:** **Aceptado parcialmente, exclusivamente para R0/S0** (aceptación del responsable tras la [verificación focalizada de HER-08](../HERMES-HER-08-VERIFICATION.md)).
  - **Aceptadas:** D28-01 a D28-06 y D28-11 a D28-14, incluida la exigencia de fuentes previamente minimizadas de D28-04.
  - **Siguen *Propuestas*, sin aceptar:** D28-07 (selector), D28-08 (mecanismo de búsqueda, D-41), D28-09 (fuentes) y D28-10 (una instantánea por campaña).
  - La aceptación **no** habilita fuentes reales, red externa, el selector, HER-10, R1 ni la Puerta B o B-R.
  - Las propuestas DU-01 a DU-13 solo quedan aceptadas en la medida en que forman parte del texto de una decisión aceptada.
  - Antes: *Propuesto* (HER-07, revisión 2).
- **Ámbito:** diseño para R0 con datos exclusivamente sintéticos. R1 no autorizado; Puertas B y B-R cerradas.
- **Decisiones ratificadas (verificación focalizada de HER-08):** el responsable ratificó para R0/S0, como decisiones de diseño, **D-32** (directorio unificado de empleadores gestionado por HERMES) y **D-37** (separación conceptual entre organización, establecimiento y lugar de trabajo). La ratificación no acepta este ADR, que sigue *Propuesto* ([verificación](../HERMES-HER-08-VERIFICATION.md)).
- **Numeración:** ADR-0027 existe en la rama `work/r1-preparation-e0` (E2, sin integrar en `main`). Para evitar una colisión al integrar, este ADR usa el 0028.
- **Fecha:** 2026-12-23.
- **Decisores:** Ing. Jorge Andrés Urgilés (responsable). Redactado con asistencia de IA.
- **Requisitos relacionados:**
  - ERS v0.8: RF-02 a RF-04, RF-41, RF-43 a RF-46; RB-19, RB-22, RB-23; RNF-16, RNF-24, RNF-25; PA-23, PA-27 a PA-30; CP-19 a CP-22;
  - decisiones D-32 a D-41;
  - observaciones OV-05-10, OV-05-11, OV-06-12 a OV-06-14, OV-07-14 a OV-07-18;
  - conflictos CF-11 a CF-15 de la [especificación candidata](../THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md).
- **Documentos:** [diseño de HER-07](../HERMES-HER-07-UED-DESIGN.md), [evaluación de fuentes](../HERMES-HER-07-SOURCES-ASSESSMENT.md) y [borrador de solicitud al SRI](../HERMES-HER-07-SRI-REQUEST-DRAFT.md) (sin enviar).

## Contexto

- La ERS v0.8 prevé un selector opcional de la organización empleadora (RF-43) apoyado en un directorio de HERMES (RF-44). Ambos están **inactivos** hasta sus decisiones. D-35 y D-36 están autorizadas solo como diseño.
- ADR-0010 limita el directorio a `taxpayer_type = 'company'` y al patrón `^SYN[0-9]{10}$`. El UED necesita otras naturalezas no naturales (CF-12).
- ADR-0011 fija la búsqueda literal normalizada, sin similitud (CF-13).
- RNF-24 excluye la búsqueda directa en el servidor en la Modalidad 1. RNF-25 exige fuentes oficiales autorizadas y prohíbe el scraping.
- **La evaluación de fuentes no encontró ninguna API oficial, gratuita y autorizada** para consultar empleadores en tiempo real. Las fuentes útiles son descargas periódicas de datos abiertos, con licencias desiguales y con datos de personas naturales en el mismo conjunto.
- S0 no tiene selector (PP-09, ratificada). El selector solo se aplicaría a una variante S1 futura.

## Estado por decisión

| Decisión | Estado |
|---|---|
| D28-01 a D28-06 | **Aceptadas exclusivamente para R0/S0** |
| D28-07 Selector con derivación en el dispositivo | *Propuesta*: pendiente de HER-10, D-38 y D-41 |
| D28-08 Mecanismo de búsqueda | *Propuesta*: pendiente de D-41 |
| D28-09 Fuentes | *Propuesta*: pendiente de D-33, D-34 y D-40 |
| D28-10 Una instantánea por campaña | *Propuesta*: pendiente de HER-10 |
| D28-11 a D28-14 | **Aceptadas exclusivamente para R0/S0** |

## Decisión
### D28-01. Dos artefactos en dominios distintos — **Aceptada (R0/S0)**

- **UED en HERMES (dominio A):** catálogo institucional versionado, con fuentes, versiones de fuente, organizaciones, establecimientos, afirmaciones por atributo, recuentos de rechazo, conjunto de precedencia y versiones del catálogo ([diseño §4](../HERMES-HER-07-UED-DESIGN.md#4-modelo-conceptual-del-ued-hermes-dominio-a)).
- **Instantánea del selector:** archivo estático y mínimo, derivado de una versión del UED, igual para todas las personas. No lleva identificadores internos, establecimientos, cantón, fechas ni fuentes, y su orden es aleatorio por versión.
- **El dominio B solo guarda el código y la huella de la instantánea** en el manifiesto de la campaña. No lee el UED; la instantánea entra como archivo con huella, nunca por conexión de base de datos (ADR-0021).

### D28-02. Clase de organización no natural, sin modificar ADR-0010 — **Aceptada (R0/S0)**

- El UED tiene su propia clase: `company`, `public_entity`, `eps_organization`, `nonprofit` u `other_non_natural`.
- `natural_person` y `unknown` se rechazan.
- La tabla `companies` de DIK-03 y su restricción no cambian.
- Las fuentes reales siguen bloqueadas: solo `license_status = 'synthetic'` hasta D-40 y la Puerta B.

### D28-03. Identidad solo por identificador exacto — **Aceptada (R0/S0)**

- La clave es (tipo de identificador, identificador canónico). En R0 solo existe `SYN` + 10 dígitos, sin significado en los dígitos (DU-01).
- **Nunca se fusiona por nombre ni por similitud.** Los homónimos se mantienen separados.
- Una fuente sin identificador no se enlaza automáticamente.
- Lo declarado por un participante nunca entra en el catálogo.

### D28-04. Importación con contrato cerrado y minimización — **Aceptada (R0/S0)**

- Cada fuente tiene un contrato con columnas **admitidas** y **descartadas sin leer**. Una columna fuera de ambas listas rechaza el archivo.
- Las filas de personas naturales se rechazan antes de cualquier otro tratamiento.
- Los rechazos solo se cuentan, sin valores.
- THEMIS no conserva el archivo original de una fuente real, solo su huella.
- **Fuente previamente minimizada (requisito para cualquier importación real):**
  - el lector CSV procesa cada línea completa en memoria antes de descartar columnas;
  - por eso, una fuente real solo puede entregarse a THEMIS **ya minimizada**: solo con las columnas admitidas por su contrato y sin filas de personas naturales;
  - la minimización la hace la propia institución o un procedimiento aprobado fuera de THEMIS (D-26, D-40);
  - el contrato de una fuente real no tiene columnas descartadas, de modo que una columna personal hace fallar la entrega;
  - una fila de persona natural en una fuente real rechaza toda la entrega, en lugar de contarse.

  Estos controles se implementan antes de habilitar cualquier fuente real.
- Atributos admitidos y excluidos: [diseño §4](../HERMES-HER-07-UED-DESIGN.md#4-modelo-conceptual-del-ued-hermes-dominio-a).

### D28-05. Afirmaciones por atributo y precedencia provisional — **Aceptada (R0/S0)**

- Las afirmaciones son inmutables y los conflictos se conservan.
- La vista aplica una precedencia provisional por atributo (DU-08) y marca el conflicto.
- Los nombres anteriores y las bajas se conservan (DU-05).

### D28-06. Normalización compartida — **Aceptada (R0/S0)**

- La rutina de ADR-0011 se amplía con el colapso de espacios, la puntuación convertida en espacio y la forma societaria como atributo aparte.
- Es idéntica en HERMES y en el dispositivo, comprobada con un vector de pruebas compartido.
- Se mantiene la subcadena literal de 3 a 100 caracteres, sin similitud.

### D28-07. Selector con derivación en el dispositivo — **Propuesta (sin aceptar)**

- Rutas y estados del [diseño §6.1](../HERMES-HER-07-UED-DESIGN.md#61-flujo-y-estados), con la Modalidad 3 siempre visible.
- La respuesta solo lleva V18, V20, P18 y PAR.
- El servidor valida listas cerradas y combinaciones, y rechaza cualquier otro campo sin registrar su valor.
- La Modalidad 2 no tiene ruta ni campo.

### D28-08. Mecanismo de búsqueda (propuesta para D-41) — **Propuesta (sin aceptar)**

- **Opción L, preferente:** descarga completa de la instantánea al mostrar el ítem, para todas las personas que llegan a él, y búsqueda local.
- **Opción K**, solo si L no es viable por tamaño (DU-02): bloques estáticos por huella del prefijo, de tamaño uniforme, sin bloques basados en dígitos con significado territorial (DU-03).
- **Excluidas:**
  - la búsqueda directa en el servidor;
  - cualquier API externa consultada con el texto del participante.
- Controles comunes del [diseño §6.3](../HERMES-HER-07-UED-DESIGN.md#63-mecanismo-de-búsqueda-d-41):
  - petición sin cookies, sin referer y sin identificadores;
  - sin registros por petición;
  - sin *service worker* ni almacenamiento;
  - autocompletado y corrector desactivados;
  - sin telemetría.

### D28-09. Fuentes — **Propuesta (sin aceptar)**

- **Preferente:** archivos oficiales de datos abiertos obtenidos legítimamente por el responsable, tras D-40 (alternativa A, proveedor P1).
- Una distribución con descarga automatizada autorizada (P2) o un servicio oficial (P3) solo servirían para actualizar el catálogo fuera de línea (D28-12).
- **Siempre disponible:** el selector con categorías declaradas, sin catálogo (alternativa D).
- **Rechazados:** scraping, servicios internos de portales, ingeniería inversa y agregadores no oficiales.

### D28-10. Una instantánea por campaña — **Propuesta (sin aceptar)**

La campaña fija una sola instantánea (DU-06). Las respuestas no llevan la versión del catálogo, y una versión nueva solo se usa en campañas nuevas.

### D28-11. Sin salidas por organización — **Aceptada (R0/S0)**

- Ningún análisis, tasa, ranking ni clasificación individual de organizaciones, en ningún dominio (RB-08, RB-19, AGENTS.md §4.8).
- V18 y V20 se someten a PA-23 y, por defecto, se publican a nivel nacional o de región.

### D28-12. Proveedores intercambiables con interfaz y proceso comunes — **Aceptada (R0/S0)**

- **Tres modalidades** de proveedor:
  - **P1:** archivo obtenido legítimamente;
  - **P2:** sincronización con una distribución oficial que autorice ese mecanismo;
  - **P3:** servicio oficial autorizado en tiempo real.
- Todos cumplen la misma interfaz conceptual (`describe`, `acquire`, `map`) y solo entregan registros del modelo canónico `UED-CANON v1` o rechazos.
- Validación, minimización, canonicalización, correspondencia, procedencia, versionado y liberación están en **un único proceso común**. Ningún adaptador escribe en el UED.
- Los proveedores solo se ejecutan como comandos locales de HERMES. Nunca desde `api`, `web` ni `themis.research`.
- **P3 nunca recibe texto de búsqueda** y solo consulta lotes del catálogo completo iniciados por el operador.
- En R0 y en HER-08 a HER-10 solo hay proveedores sintéticos, con P2 y P3 simulados en local.
- Activar un P2 o un P3 real exige:
  - la autorización escrita de la fuente;
  - D-40 y la revisión jurídica;
  - la autorización de red externa;
  - una revisión de este ADR.
- Detalle en el [diseño §13](../HERMES-HER-07-UED-DESIGN.md#13-arquitectura-de-proveedores-intercambiables-revisión-2).

### D28-13. Transición entre proveedores sin cambiar MNEMOSYNE — **Aceptada (R0/S0)**

- MNEMOSYNE solo depende del **formato versionado de la instantánea** y de **sus propias listas de códigos** de V18 y V20.
- La correspondencia de los códigos de cada fuente con esas listas es una tabla versionada de HERMES.
- Un proveedor nuevo pasa por importación en sombra, comparación con recuentos agregados, nuevo conjunto de precedencia y nueva versión del catálogo, que **solo usan campañas nuevas**.
- Las instantáneas anteriores son inmutables y conservan su huella. La vuelta atrás reproduce la versión anterior.
- Detalle en el [diseño §14](../HERMES-HER-07-UED-DESIGN.md#14-transición-entre-proveedores-sin-cambiar-mnemosyne-revisión-2).

### D28-14. Niveles de API de HERMES — **Aceptada (R0/S0)**

- **Servicios internos en proceso**, como hasta ahora.
- **Rutas de administración autenticadas**, como las de HER-01 y HER-02. El UED solo podría añadir rutas de este tipo, con autorización.
- **La búsqueda de DIK-03 para usuarios del dominio A**, con sesión y sin registros de consulta.
- **La instantánea estática del selector**, la única salida pública.
- **Sin API pública de consulta del directorio.** Proponerla exigiría:
  - un ADR propio;
  - autorización de redistribución de las fuentes;
  - revisión jurídica y de privacidad;
  - ninguna clasificación de organizaciones;
  - autorización expresa.
- Detalle en el [diseño §15](../HERMES-HER-07-UED-DESIGN.md#15-evaluación-de-una-futura-api-propia-de-hermes-revisión-2).

## Implementación parcial en HER-08

- El responsable autorizó expresamente implementar el alcance mínimo de HER-08 cuando este ADR aún estaba *Propuesto*. La aceptación parcial llegó después, tras la verificación focalizada.
- **Implementado** con datos exclusivamente sintéticos en `themis.hermes.ued`, en la rama `work/her-07-design`, sin integrar en `main`:
  - D28-02 a D28-06;
  - la parte de D28-12 que corresponde a P1 y al proceso común.
- **Sin implementar:**
  - el almacenamiento de D28-01;
  - P2 y P3, que solo están declarados y desactivados;
  - D28-07, D28-08, D28-10, D28-13 y D28-14.
- Detalle en el [registro de HER-08](../HERMES-HER-08-RECORD.md).

## Alternativas consideradas

| Alternativa | Motivo del rechazo o de su aplazamiento |
|---|---|
| API externa en tiempo real desde el dispositivo o el servidor | No existe una oficial y autorizada. Aunque existiera, entregaría la consulta a un tercero (RNF-24) |
| Búsqueda directa en el servidor de THEMIS | Excluida por RNF-24 para la Modalidad 1 |
| Coincidencia aproximada o por similitud | Contraria a ADR-0011 y a RF-45; convertiría parecidos en identidades |
| Modificar ADR-0010 para admitir otras clases en `companies` | Innecesario: el UED tiene su propia clase |
| Conservar el identificador con la respuesta (Modalidad 2) | No habilitada (RB-22, D-39) |
| Acceso del dominio B a las tablas del UED | Rompería la separación de ADR-0021 |
| Codificar provincia, clase o establecimiento en los dígitos de `SYN` | Las pruebas dependerían de una estructura inventada del RUC (DU-01) |
| Scraping o servicios internos de portales | Prohibidos (RNF-25, AGENTS.md §4.6) |
| Un importador específico por fuente, sin interfaz común | Cada cambio de fuente obligaría a revisar validación, minimización y procedencia, y podría llegar a MNEMOSYNE |
| P3 consultado en la ruta de una petición (consulta por empleador de un expediente o de un participante) | Revelaría a la fuente qué empleador interesa a una persona concreta |
| Regenerar las instantáneas de campañas anteriores con el proveedor nuevo | Rompería la reproducibilidad (RF-41) y la huella registrada |
| API pública de consulta del directorio | Redistribución sin licencia clara, privacidad de quien consulta, abuso y riesgo de clasificaciones de empresas |

## Consecuencias

- (+) El selector puede probarse completo con datos sintéticos sin depender de ningún servicio externo.
- (+) Con la opción L, nada de lo tecleado sale del dispositivo, y la descarga no revela si se usó el selector.
- (+) El UED sirve también al dominio A (DIK-03), con sus propios controles y sin transferencia de datos al dominio B.
- (+) Cambiar de proveedor o de modalidad no exige tocar MNEMOSYNE ni invalida instantáneas anteriores.
- (−) La interfaz común añade un nivel de abstracción que hay que probar con proveedores simulados antes de tener uno real.
- (−) P2 y P3 dependen de condiciones institucionales que hoy no constan (evaluación de fuentes).
- (−) La viabilidad de la opción L depende del tamaño real del catálogo, todavía desconocido.
- (−) La cobertura se sesga hacia organizaciones formales; los empleadores personas naturales y la informalidad quedan fuera.
- (−) Los valores derivados son afirmaciones del cliente que el servidor no puede verificar (OV-05-11).
- (−) Varias fuentes complementarias no tienen licencia abierta declarada, de modo que la cobertura de cooperativas, fundaciones y entidades públicas puede quedar incompleta.

## Validación pendiente

- Aceptación del responsable, con decisiones sobre D-32 y D-37, y sobre DU-01 a DU-13.
- D-41, con las mediciones sintéticas de HER-09 y HER-10.
- D-33, D-34 y D-40, con la [lista de comprobación](../HERMES-HER-07-SOURCES-ASSESSMENT.md#4-lista-de-comprobación-para-d-40-por-fuente-ninguna-completada) y la revisión jurídica (D-26).
- Definición de V18, V20, P18 y PAR en MNE-06 (OV-06-12 a OV-06-14), con revisión jurídica de las categorías.
- Pruebas AC28-01 a AC28-42 en HER-08 a HER-10, cada uno con autorización propia.
- Respuesta escrita de la institución a la [solicitud](../HERMES-HER-07-SRI-REQUEST-DRAFT.md), si el responsable decide enviarla, antes de cualquier P2 o P3 real.
- CP-21 en el canal real, antes de cualquier uso con personas.

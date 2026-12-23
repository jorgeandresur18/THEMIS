# HERMES HER-07 — Evaluación documental de fuentes oficiales para el UED

**Estado:** **evaluación documental preliminar**, sin aprobación. Insumo de D-33, D-34 y D-40, que siguen **pendientes**. Acompaña al [diseño de HER-07](HERMES-HER-07-UED-DESIGN.md) y a [ADR-0028](adr/0028-directorio-unificado-empleadores.md) (aceptado parcialmente solo para R0/S0; D28-07 a D28-10 *Propuestas*).

## 1. Método y límites

- **Fecha de lectura:** 23-12-2026, por un agente de programación, con autorización expresa del responsable en HER-07 para investigar «mediante documentación pública oficial».
- **Solo se leyeron páginas descriptivas:** sitios oficiales, fichas de catálogos de datos abiertos y páginas de trámites. Las búsquedas usaron términos genéricos.
- **No se descargó ningún conjunto de datos**, catastro ni archivo, y no se abrió ninguno.
- **No se consultó ningún registro:** ni RUC, ni cédula, ni nombre de empresa. No se llamó a ninguna API ni servicio web, y no se inspeccionaron las llamadas internas de los portales.
- Algunos PDF no se pudieron leer. Lo que depende de ellos queda **pendiente de verificación**.
- **Todo dato de esta evaluación es lo que mostraban las páginas en esa fecha.** Las cifras son orientativas. El responsable debe confirmar cada fuente antes de cualquier decisión (D-40). Este documento no interpreta normas: las referencias jurídicas son **pendientes de verificación** por el revisor jurídico (D-26).

**Incidente registrado.** La página de presentación del directorio de compañías de la Superintendencia de Compañías, Valores y Seguros mostró, **sin ninguna búsqueda**, un primer bloque de filas con datos reales, entre ellos nombres de representantes legales. El agente solo tomó de él los **nombres de las columnas**. No copió, guardó ni transcribió ningún dato, y este documento no contiene ninguno. El hecho se registra porque confirma que esa fuente expone datos personales en su presentación pública.

**Relación con AGENTS.md §4.6.** Esa regla prohíbe acceder a sistemas empresariales o gubernamentales y hacer consultas automatizadas a portales. Hasta ahora la práctica del proyecto era que el responsable aportara la información de las fuentes y que ningún agente consultara portales (especificación candidata del UED, §5). En HER-07, el responsable autorizó expresamente leer documentación pública, y esta evaluación se limitó a eso. **Se propone que el responsable confirme si esa lectura cabe dentro de §4.6** o si prefiere repetir las comprobaciones por su cuenta antes de usar esta evaluación.

## 2. Fichas por fuente

Estado: **V** = verificado en una página oficial en la fecha de lectura; **P** = pendiente de verificación.

| Fuente | Cobertura | Mecanismo | Gratuidad | Actualización | Licencia y condiciones | Personas naturales | Estado |
|---|---|---|---|---|---|---|---|
| **SRI: catastro del RUC, datos abiertos** | Contribuyentes con RUC, por provincia: sociedades (compañías, entidades públicas, fundaciones, cooperativas…) y personas naturales | Descarga masiva por provincia: ZIP en el portal del SRI; CSV y XLSX en el portal nacional de datos abiertos. Diccionario oficial de variables (no leído). **Sin API** | Sí | Periódica; una ficha provincial mostraba la actualización del 7-8-2026. Frecuencia formal: P | CC BY según el SRI, que remite a la política de datos abiertos de la Función Ejecutiva | **Sí**, en el mismo conjunto | V (campos: P) |
| **SRI: consulta de RUC en línea** | Contribuyentes | Formulario web manual; fuentes no oficiales indican captcha | Sí | — | Términos de uso: P | Sí | P |
| **SRI: servicios web de comprobantes electrónicos** | Recepción y autorización de comprobantes | SOAP para **emisores**; no es una API de directorio | — | — | Ficha técnica no leída | — | P; **no aplicable** |
| **Supercias: directorio de compañías** | Compañías bajo su control (anónimas, limitadas, SAS, sucursales extranjeras…); excluye las canceladas. No cubre cooperativas, fundaciones ni entidades públicas que no sean compañías | Reporte web con archivo Excel descargable. **Sin API documentada** | Sí | Muy frecuente; la página mostraba fecha y hora del día de lectura. Frecuencia formal: P | **No declarada** en la página: P. La copia del portal nacional es de 2021 y no muestra licencia | **Sí**: representantes legales, además de teléfonos y direcciones | V (licencia: P) |
| **Supercias: ranking empresarial y portal de información** | Compañías con estados financieros | Portal interactivo. Posibles archivos anuales: P | Sí | Anual | P | P | P |
| **SEPS: catastro de organizaciones** | Cooperativas y asociaciones del sector no financiero; catastros aparte del sector financiero | Consulta web manual; bases estadísticas descargables (contenido por organización o agregado: P). **Sin API** | Sí | Mensual o trimestral | El portal estadístico dice «todos los derechos reservados»: **sin licencia abierta visible** | Sí, en las consultas de integrantes y directivos | V (licencia y contenido: P) |
| **INEC: Registro Estadístico de Empresas** | Unidades económicas públicas y privadas | Tabulados y archivos de datos abiertos. **Sin API** | Sí | Anual, con un año de desfase | CC BY 4.0 en el pie de página | Operación estadística; sujeción al sigilo estadístico: P | V; **no nominativo**, no sirve como directorio |
| **INEC: clasificación CIIU** | Clasificación de actividades | El responsable ya aportó la CIIU 4.1 V2 en MNE-06 | — | — | — | No | Usable para V20 |
| **Ministerio del Trabajo: contratos en el SUT** | Contratos vigentes | CSV mensual con ficha y diccionario. **Sin API** | Sí | Mensual | No visible: P | Nivel de detalle: P | P; no es un registro de empleadores |
| **IESS: registro patronal** | Empleadores afiliados | Servicios autenticados para el propio empleador. Sin directorio público ni datos abiertos encontrados | — | — | — | — | P; **excluido** (registros protegidos, especificación §5) |
| **SERCOP: contrataciones abiertas (OCDS)** | Procesos de contratación pública: entidades contratantes y proveedores | **API oficial de datos abiertos documentada en el catálogo**, más descargas JSON, CSV y XLSX | Sí | P | CC BY según la ficha | Proveedores personas naturales: P | V; **no es un registro de empleadores** |
| **Catálogo de entidades públicas** (Ministerio de Economía y Finanzas o su sucesor) | Entidades del sector público; catálogos anteriores tenían sector, código, nombre, RUC y provincia | Descarga en PDF o XLS. **Sin API** | Sí | Mensual, según la página | P; la página indica que está previsto para el sistema financiero | No esperado | V (formato y licencia: P) |
| **Registro de organizaciones sociales (SUIOS)** | Fundaciones, corporaciones y otras sin fines de lucro | Consulta web; el portal no respondió | — | — | P | P | **P** |
| **DINARP: interoperabilidad de registros públicos** | Datos de registros públicos | Servicio web con credenciales, **solo para instituciones públicas**, con oficio, acuerdo de confidencialidad y justificación por campo. El acceso del sector privado espera aranceles y procedimiento | Trámite sin costo | — | Acuerdo de uso y confidencialidad | Sí | V; **no accesible** a una investigación independiente |
| **Portal nacional de datos abiertos** | Catálogo agregador | Fichas por conjunto; API de metadatos: P | Sí | Por conjunto | La licencia varía por ficha; varias no la muestran | Según el conjunto | V |

## 3. Dictamen

### 3.1 API oficial, gratuita y autorizada en tiempo real

**No se encontró ninguna** que sirva para consultar empleadores y que pueda usar una investigación independiente.

| Categoría | Fuentes | Uso posible en THEMIS |
|---|---|---|
| API pública oficial documentada | Solo SERCOP OCDS. Es de contratación pública, no de empleadores | Ninguno para el selector. Como mucho, una fuente complementaria futura de entidades públicas contratantes, tras D-34 y D-40 |
| Interoperabilidad restringida | DINARP, solo instituciones públicas con convenio | No accesible |
| Descarga masiva periódica | Catastro del RUC (SRI), directorio de compañías (Supercias), bases de la SEPS, catálogo de entidades públicas, REEM (INEC), SUT | **Alternativa A** del diseño, fuera de línea, tras D-40 |
| Solo consulta web manual | Consulta de RUC, búsqueda de compañías, catastro de la SEPS, SUIOS, IESS | **Ninguno.** Automatizarla sería extracción no autorizada (RNF-25, AGENTS.md §4.6) |

**Los servicios internos de los portales no son API públicas autorizadas** y quedan excluidos, aunque sean técnicamente alcanzables.

Además, **aunque existiera una API en tiempo real, el selector de MNEMOSYNE no podría usarla con la consulta del participante**: entregaría a un tercero el texto que identifica al empleador, contra RNF-24 (diseño §2, principio 2). Una API solo serviría para actualizar el catálogo fuera de línea.

### 3.2 Valoración por fuente para el UED

| Fuente | Valoración | Condiciones antes de usarla |
|---|---|---|
| Catastro del RUC (SRI) | **Mejor candidata como fuente principal** (D-33): cobertura más amplia (sociedades de todas las naturalezas), licencia abierta declarada y formato descargable | Filtrar **antes de cualquier tratamiento** las filas de personas naturales, por la columna de tipo de contribuyente. Verificar el diccionario de variables, la frecuencia de actualización, el alcance de la licencia y su compatibilidad con la protección de datos (D-26). Medir el tamaño de las sociedades activas, del que depende la opción L del selector |
| Directorio de compañías (Supercias) | Complementaria para la información societaria. **Sin licencia declarada** | Confirmar la licencia y las condiciones de reutilización. Descartar sin leer las columnas de representante, cargo, teléfono y dirección |
| Catastro de la SEPS | Complementaria para cooperativas y asociaciones. **«Todos los derechos reservados»** | Autorización o licencia expresa; confirmar el contenido de las bases |
| Catálogo de entidades públicas | Complementaria para el sector público, si su licencia lo permite | Formato vigente, licencia y finalidad declarada |
| SUIOS | Necesaria para fundaciones, si el catastro del RUC no basta | Verificar existencia, acceso y condiciones |
| Registro de establecimientos de salud (ACESS, en la especificación candidata) | No se evaluó en esta lectura | Pendiente |
| INEC REEM y SUT | **No aptas** como directorio: estadísticas o agregadas | Solo como referencia agregada, nunca para enlazar personas |
| IESS y DINARP | **Excluidas** | — |
| SERCOP OCDS | Fuera del alcance del selector | Evaluar en D-34 solo si se justifica |

### 3.3 Riesgos

1. **Personas naturales.** El catastro tributario las incluye en el mismo conjunto, a menudo con el nombre del negocio igual al personal. Supercias y la SEPS publican nombres de representantes, directivos o integrantes. El filtrado previo y la lista de columnas descartadas sin leer son obligatorios (diseño §4 y §5.3).
2. **Licencias.** Solo el SRI, SERCOP y el INEC declaran una licencia abierta. Supercias no la declara y la SEPS se reserva los derechos. El alcance de la licencia del SRI frente a la normativa de protección de datos está **pendiente de verificación jurídica** (D-26). Que una fuente sea pública no implica que pueda tratarse sin límites.
3. **Cobertura.** Ninguna fuente indica si una entidad tiene trabajadores. Las entidades públicas y las fundaciones dependen de fuentes cuyo acceso o licencia no están verificados.
4. **Desactualización.** Todas las descargas son instantáneas fechadas, con frecuencias distintas. El catálogo usado por una campaña queda fijado (diseño DU-06).
5. **Cambios institucionales.** Algunos organismos han cambiado de nombre; la denominación vigente de cada fuente debe confirmarse.

## 4. Lista de comprobación para D-40 (por fuente; ninguna completada)

| N.º | Comprobación | Quién |
|---|---|---|
| 40-1 | Denominación oficial del conjunto, institución responsable y URL de la ficha | Responsable |
| 40-2 | Licencia y condiciones de reutilización, con su texto y su fecha | Responsable; revisor jurídico (D-26) |
| 40-3 | Diccionario de variables: columnas admitidas y descartadas sin leer | Responsable, para el contrato de HER-08 |
| 40-4 | Cómo se distinguen las personas naturales, y si el filtrado es completo | Responsable |
| 40-5 | Frecuencia de actualización y fecha de la versión usada | Responsable |
| 40-6 | Compatibilidad de la finalidad (directorio de apoyo y selector de investigación) con las condiciones de la fuente y con la protección de datos | Revisor jurídico |
| 40-7 | Obtención legítima y manual del archivo por el responsable, con su huella SHA-256 | Responsable |
| 40-8 | Tamaño de la proyección mínima (sociedades activas e inactivas recientes) para decidir entre las opciones L y K | HER-09 con un volumen sintético equivalente |
| 40-9 | Si la fuente autoriza la descarga automatizada (proveedor P2) o un servicio oficial (P3), y con qué condiciones. Para el SRI hay un [borrador de solicitud](HERMES-HER-07-SRI-REQUEST-DRAFT.md), **sin enviar** | Responsable |
| 40-10 | Que la entrega llegue **previamente minimizada**: solo columnas admitidas y sin personas naturales, publicada así por la institución o minimizada fuera de THEMIS con un procedimiento aprobado (ADR-0028 D28-04) | Responsable; revisor jurídico |

## 5. Páginas consultadas

**Leídas (oficiales):**

- https://www.sri.gob.ec/en/datasets
- https://www.sri.gob.ec/datos-abiertos
- https://datosabiertos.gob.ec/dataset/registro-unico-de-contribuyentes-ruc-los-rios
- https://datosabiertos.gob.ec/dataset/directorio-de-companias
- https://mercadodevalores.supercias.gob.ec/reportes/directorioCompanias.jsf (ver el incidente en §1)
- https://www.supercias.gob.ec/portalscvs/Noticias/Noticias.php?seccion=noticia-130520261
- https://www.datosabiertos.gob.ec/centro-de-aprendizaje/preguntas-frecuentes
- https://www.seps.gob.ec/catastro-de-organizaciones-de-la-economia-popular-y-solidaria-del-ecuador/
- https://estadisticas.seps.gob.ec/index.php/estadisticas-eps/
- https://www.ecuadorencifras.gob.ec/directoriodeempresas/
- https://www.finanzas.gob.ec/informacion-para-la-banca/
- https://www.datosabiertos.gob.ec/dataset/contrataciones-abiertas-ecuador
- https://datosabiertos.gob.ec/dataset/contratos-en-el-sistema-unico-de-trabajo
- https://www.gob.ec/dinarp/tramites/acceso-informacion-registros-publicos-traves-interoperabilidad

**Sin respuesta o no legibles:** el portal de interoperabilidad de registros públicos, el portal del SUIOS y un PDF de normas técnicas de interoperabilidad.

**Vistas solo como resultados de búsqueda**, sin abrir: fichas técnicas de comprobantes electrónicos del SRI, la página de empleadores del IESS, la política de publicación OCDS de SERCOP, catálogos anteriores de instituciones, la Ley Orgánica de Protección de Datos Personales y su reglamento, y el decreto que regula el registro de organizaciones sociales. Su contenido no se usa en este dictamen salvo como pendiente de verificación. Las fuentes no oficiales consultadas en los resultados de búsqueda solo sirvieron de contexto y no sostienen ninguna conclusión.

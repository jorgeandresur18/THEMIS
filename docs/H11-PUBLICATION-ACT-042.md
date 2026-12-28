# THEMIS: acta de publicación del catálogo H11 y aviso de fuentes (L-1)

**Estado: VERSIÓN FINAL PARA LA FIRMA DEL RESPONSABLE (046, 28-12-2026). NO FIRMADA Y SIN EFECTO.** Incorpora las decisiones P-1 a P-4 del responsable en 046 (§5 y §7). Solo falta la firma. Preparada en 042 (26-12-2026). Sustituye al [borrador de 041](H11-PUBLICATION-ACT-DRAFT.md), que se conserva como registro. Corrige su descripción del flujo de información (§2) y su condición de que el catálogo solo se servía a participantes (§6).

Mientras el responsable no la firme y no asigne un código:
- `THEMIS_H11_PUBLICATION_ACT` no se declara;
- `up.sh` se detiene;
- la web sirve la instantánea H11 solo a peticiones de `localhost`.

El agente no firma ni aprueba esta acta. Las licencias y condiciones marcadas como **pendientes de verificación** no se dan por verificadas. En 042-A (26-12-2026) se completaron las comprobaciones de la fuente F-2 a F-7 (§4); las reservas de §4.2 siguen abiertas.

## 1. Objeto

Autorizar que el servidor del piloto entregue al navegador de quien abra el formulario la instantánea del directorio de organizaciones fijada en la campaña S1, por la ruta `/research-selector-h11/`. Sirve para que la persona busque a su empleador en su propio dispositivo (ADR-0030 y ADR-0031, aceptados en 042).

El alcance es el **piloto con respuestas sintéticas**. Con datos reales (R1), la publicación necesita además la confirmación de la revisión jurídica (§6.5).

## 2. Flujo de información (corregido)

| Elemento | Qué ocurre | Qué sale del dispositivo | Qué guarda THEMIS |
|---|---|---|---|
| **a. Descarga del catálogo** | Al empezar el formulario, el navegador descarga **completa** la instantánea (unos 29 MB comprimidos), aunque la persona no la use | Nada de la persona: es una petición de un archivo igual para todas | Nada. La respuesta lleva `Cache-Control: no-store` y `X-Robots-Tag: noindex, nofollow`, y Caddy no guarda registros de acceso (028 y 040) |
| **b. Búsqueda local** | La búsqueda por nombre o RUC se hace en el navegador, sobre la copia descargada | **Nada.** El texto escrito y los resultados no salen del navegador: no existe ninguna ruta del servidor que reciba el texto de búsqueda | Nada |
| **c. Selección confirmada** (S1 v0.2 y posteriores) | Si la persona confirma una organización, su envío incluye el tipo (V18), el grupo de actividad (V20) y el **RUC institucional** de la organización (13 dígitos, solo de sociedades) | El RUC, el tipo y la actividad, dentro del envío, por HTTPS y por el proxy de la web hacia la API del mismo origen. **El nombre de la organización no se envía** | La API comprueba que el RUC pertenece al catálogo fijado y calcula de inmediato la referencia (fila d). **No guarda, no registra y no devuelve el RUC** (`admission/organisations.py`) |
| **d. Referencia interna** | `ORG-` más 128 bits de HMAC-SHA-256 con la clave `RESEARCH_FORM_ORG_KEY` (D31-04) | — | La referencia, en `corpus.responses.organisation_ref`, aparte de las respuestas. Ningún rol de la aplicación ni del análisis puede leerla |

**Alcance de la protección de la fila d.** La referencia es un **seudónimo**, no un dato anónimo. El catálogo es público, así que quien tenga la clave puede calcular la referencia de cada RUC y saber a qué organización corresponde. Por eso la clave se custodia sin conexión (R-14) y la referencia no se publica.

**Lo que esta acta no promete.** El catálogo se entrega completo a cada dispositivo. Quien lo descargue puede **guardarlo, copiarlo y extraer su contenido**, y THEMIS no puede impedirlo. Las medidas de la fila a evitan copias en cachés intermedias, la indexación por buscadores y los registros de acceso; no hacen el catálogo inaccesible ni imposible de extraer. Su contenido ya es público por su origen (§3).

## 3. Qué se publica

| Elemento | Valor |
|---|---|
| Instantánea | `H11-UED-SEL-1.0.0`, formato `UED-SEL v1` |
| SHA-256 | `a28c224d489c0a2f89fd213f03c44f447f528f245a578cf3232bf735d581e4ee` (anclada en `up.sh`) |
| Entradas | 576 201 organizaciones, todas sociedades: 302 425 activas, 86 127 suspendidas y 187 649 inactivas (`PASIVO`) |
| Campos por entrada | RUC; razón social; nombre comercial (si no hay más de uno); nombres anteriores (si existen); provincia; estado; tipo derivado (V18); grupo de actividad derivado (V20); y las formas normalizadas del nombre y del nombre comercial para la búsqueda |
| Fuente | Catastro del Registro Único de Contribuyentes (RUC) del Servicio de Rentas Internas (SRI), 24 fichas provinciales de `datosabiertos.gob.ec` |
| Descarga | Manual, por el responsable, el 25-12-2026. Huellas de los 24 ZIP en el [runbook §5 ter](HERMES-HER-11-H11-RUNBOOK.md) |
| Actualización en la fuente | 07-08-2026 en 22 provincias; 04-08-2025 en Guayas y Pichincha (versión `SRI-2025-08-04_2026-08-07`) |
| Licencia de la fuente | CC BY 4.0 según el metadato oficial PM-08-2022-V01; las 24 fichas web dicen «Creative Commons Attribution», sin versión (L-2; F-2, comprobado el 26-12-2026) |
| Tamaño | 145,7 MB; unos 29 MB comprimidos por descarga |

**Modificaciones respecto de la fuente** (runbook §5 ter y ADR-0029 D29-11):
1. Se descartaron todas las personas naturales (7 751 100 filas) por la etiqueta de tipo del propio archivo.
2. De las 21 columnas se conservaron seis: RUC, razón social, tipo, estado, CIIU y nombre comercial. La provincia es la de la ficha.
3. Se consolidó una entrada por RUC. Si un RUC tenía actividades distintas, su actividad queda «no determinada». Si tenía nombres comerciales distintos, se descartan (21 466 casos).
4. El estado se tradujo a cuatro categorías; `PASIVO` se asigna a «inactiva» (025-H).
5. El tipo (V18) y el grupo de actividad (V20) los deriva THEMIS a partir del registro. **No son clasificaciones del SRI.**
6. Se añadieron formas normalizadas del nombre para la búsqueda.

**Datos personales (L-3).** El metadato oficial declara «Anonimización: No». Aunque se publican solo sociedades, una razón social o un nombre comercial puede contener el nombre de una persona. La licencia regula la reutilización del conjunto y no sustituye a la normativa de protección de datos personales (pendiente de verificación, V-02).

## 4. Verificación de la fuente

F-1 y F-5 proceden de los registros de 025-A y 025-H, hechos por el responsable a mano. F-2, F-3, F-4, F-6 y F-7 los comprobó el agente el **26-12-2026**, con la autorización excepcional del responsable en 042-A para consultar **solo en lectura** las 24 fichas oficiales (excepción puntual a AGENTS.md §4.6):
- se leyeron la búsqueda del catálogo, la ficha web de Los Ríos y los metadatos de las 24 fichas mediante la API de lectura del propio portal (`/api/3/action/package_search`, organización `sri-servicio-de-rentas-internas`, 24 resultados);
- **no se descargó ningún recurso del catálogo** (ni ZIP, ni DD, ni PM) y la instantánea H11 no cambió;
- se leyeron la sección «Normativa» y las preguntas frecuentes del portal, y los dos documentos que enlaza (§4.2).

| # | Comprobación | Estado | Constancia |
|---|---|---|---|
| F-1 | Licencia del metadato PM-08-2022-V01: «CC-BY-4.0» | **Verificado** el 25-12-2026 (acta H11-0 §2) | `SRI_RUC_PM.xlsx`, SHA-256 `d329413e…95f7` |
| F-2 | Licencia que muestra hoy cada ficha web | **Verificado** el 26-12-2026. Las 24 fichas: `license_id = cc-by`, «Creative Commons Attribution», con enlace a `http://www.opendefinition.org/licenses/cc-by`. **Ninguna** usa la licencia no comercial (`cc-nc`) que aparece en el filtro del portal. La ficha **no indica la versión**: la versión 4.0 consta solo en el metadato PM (F-1) | §4.1 |
| F-3 | Enlace (URL) de cada una de las 24 fichas | **Verificado** el 26-12-2026. Son 24 fichas, una por provincia, sin ficha común | §4.1 |
| F-4 | Fecha de actualización de cada ficha | **Verificado** el 26-12-2026: **sin cambios** respecto de lo registrado el 25-12-2026. 07-08-2026 en 22 provincias y 04-08-2025 en Guayas y Pichincha | §4.1 (campo `metadata_modified`; la ficha web muestra «Fecha de actualización») |
| F-5 | Campos publicados en la fuente: 21 columnas del diccionario DD-08-2022-V01; la columna 3 se llama ahora `CODIGO_JURISDICCION` | **Verificado** en 025-A y 025-H | `SRI_RUC_DD.xlsx`, SHA-256 `b3440164…4a717` |
| F-6 | Nombre del titular que exige la ficha para la atribución y si pide una forma de cita | **Verificado** el 26-12-2026. Las 24 fichas indican «Fuente: SRI-Servicio de Rentas Internas» y «Autor: Servicio de Rentas Internas»; mantenedor: «Catastro Tributario». **Ninguna ficha pide una forma de cita concreta.** La atribución de §5 usa «Servicio de Rentas Internas (SRI)» | Ficha web de Los Ríos y metadatos de las 24 |
| F-7 | Condiciones de uso generales del portal `datosabiertos.gob.ec`, si las hay, y si añaden algo a la licencia | **Verificado** el 26-12-2026, con la reserva de §4.2. El portal **no publica términos de uso propios**; la licencia de cada ficha es la única condición expresa de reutilización que se encontró | §4.2 |

### 4.1 Las 24 fichas (comprobadas el 26-12-2026)

Todas tienen la misma organización (`sri-servicio-de-rentas-internas`), la misma licencia (`cc-by`) y el mismo autor (Servicio de Rentas Internas). Cada una tiene tres recursos: el ZIP provincial `SRI_RUC_<Provincia>.zip` (en `descargas.sri.gob.ec`), `SRI_RUC_DD.xlsx` y `SRI_RUC_PM.xlsx`. Prefijo común de los enlaces: `https://www.datosabiertos.gob.ec/dataset/registro-unico-de-contribuyentes-ruc-`.

| Provincia | Final del enlace | Actualización |
|---|---|---|
| Azuay | `azuay` | 07-08-2026 |
| Bolívar | `bolivar` | 07-08-2026 |
| Cañar | `canar` | 07-08-2026 |
| Carchi | `carchi` | 07-08-2026 |
| Chimborazo | `chimborazo` | 07-08-2026 |
| Cotopaxi | `cotopaxi` | 07-08-2026 |
| El Oro | `el-oro` | 07-08-2026 |
| Esmeraldas | `esmeraldas` | 07-08-2026 |
| Galápagos | `galapagos` | 07-08-2026 |
| Guayas | `guayas` | **04-08-2025** |
| Imbabura | `imbabura` | 07-08-2026 |
| Loja | `loja` | 07-08-2026 |
| Los Ríos | `los-rios` | 07-08-2026 |
| Manabí | `manabi` | 07-08-2026 |
| Morona Santiago | `morona-santiago` | 07-08-2026 |
| Napo | `napo` | 07-08-2026 |
| Orellana | `orellana` | 07-08-2026 |
| Pastaza | `pastaza` | 07-08-2026 |
| Pichincha | `pichincha` | **04-08-2025** |
| Santa Elena | `santa-elena` | 07-08-2026 |
| Santo Domingo de los Tsáchilas | `santo-domingo` | 07-08-2026 |
| Sucumbíos | `sucumbios` | 07-08-2026 |
| Tungurahua | `tungurahua` | 07-08-2026 |
| Zamora Chinchipe | `zamora-chinchipe` | 07-08-2026 |

Enlace a la búsqueda que reúne las 24: `https://www.datosabiertos.gob.ec/dataset/?q=Registro+%C3%9Anico+de+Contribuyentes` (devuelve además otros conjuntos que no son estas fichas).

### 4.2 Condiciones del portal (F-7) y lo que no se pudo verificar

- **Normativa del portal** (`/normativa`): enlaza, entre otros, la «Política de Datos Abiertos», que es el Acuerdo Ministerial MINTEL-MINTEL-2022-0021 de 12-07-2022 (PDF en `planificacion.presidencia.gob.ec`, SHA-256 `570b235b…430a7`), y la «Guía de Datos Abiertos» (PDF en `gobiernoelectronico.gob.ec`, SHA-256 `be6eb20e…c552c`). La Política define los datos abiertos como datos que pueden ser «usados, reutilizados y redistribuidos libremente por cualquier persona» (art. 5), y exige respetar la Ley Orgánica de Protección de Datos Personales (art. 4.2.1). **No fija una forma de atribución ni añade restricciones** a la licencia de las fichas. La Guía se registró por su huella, pero **el agente no la analizó en detalle**.
- **Preguntas frecuentes** (`/centro-de-aprendizaje/preguntas-frecuentes`): describen los datos abiertos como utilizables «sin restricciones». No son condiciones de uso.
- **No se encontró** una página de términos o condiciones de uso del portal.

**Lo que no se pudo verificar** (queda para el responsable o para la revisión jurídica V-02):
1. **La versión de la licencia en la ficha.** La ficha dice «Creative Commons Attribution» sin versión y enlaza a una definición genérica. La versión 4.0 se apoya solo en el metadato PM (F-1). La atribución de §5 cita CC BY 4.0 por ese metadato.
2. **La lectura jurídica** de la Política y de la Guía: el agente no interpreta normativa. En particular, el considerando de la Política que cita el art. 3 de la Ley Orgánica del Sistema de Registros Públicos («sin licencia alrededor de los mismos») y la relación entre la licencia y la protección de datos personales (L-3) quedan en V-02.
3. **La consulta es del 26-12-2026.** Si el SRI cambia las fichas, la constancia deja de valer para la versión nueva (runbook §4).

**Licencia CC BY 4.0** (texto oficial en `https://creativecommons.org/licenses/by/4.0/legalcode.es`; la ficha enlaza solo a la definición genérica, véase §4.2). La atribución propuesta en §5 sigue lo que pide su §3(a):
- identificar a quien creó el material;
- incluir el aviso de licencia y el enlace a ella;
- indicar las modificaciones;
- indicar el enlace al material cuando sea razonablemente posible.

Su §2(a)(6) impide sugerir que el licenciante respalda el uso. La lectura de la licencia por un profesional queda en V-02.

## 5. Aviso de fuentes (atribución completa)

**Ubicación (R-04).** El texto completo va en un **aviso de fuentes** accesible desde la portada y desde la pregunta de la organización, **fuera de los textos versionados del cuestionario**. Por eso no cambia la huella P-v0.8 ni exige otra fase cognitiva.

En la pregunta de la organización, la interfaz sigue mostrando el texto corto, que forma parte del texto versionado:

> Fuente del listado: Servicio de Rentas Internas (SRI), Catastro RUC, datos abiertos, licencia CC BY 4.0.

**046:** el aviso está implementado en la página estática `/fuentes` (C-03, autorizado en P-4). Se enlaza desde el pie de la portada, del cuestionario y del retiro, y Caddy lo sirve. El enlace no se colocó dentro de la pregunta de la organización, para no tocar el componente del cuestionario. La página no tiene efecto mientras el piloto no esté desplegado.

**Texto aprobado por el responsable en 046 (P-3), con sus precisiones** (el de 042 se conserva en el historial de Git):

> **Fuentes de datos**
>
> **Listado de organizaciones.** Elaborado por THEMIS a partir del «Catastro del Registro Único de Contribuyentes (RUC)» del Servicio de Rentas Internas (SRI) del Ecuador, publicado como datos abiertos en el Portal de Datos Abiertos del Ecuador en 24 fichas, una por provincia (por ejemplo, https://www.datosabiertos.gob.ec/dataset/registro-unico-de-contribuyentes-ruc-azuay; las demás tienen el mismo prefijo seguido del nombre de la provincia). Fechas de actualización en la fuente: 4 de agosto de 2025 (Guayas y Pichincha) y 7 de agosto de 2026 (demás provincias). Descargado el 25 de diciembre de 2026.
>
> **Licencia.** Según el metadato oficial del conjunto (PM-08-2022-V01), Creative Commons Atribución 4.0 Internacional (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/deed.es. Las fichas del portal indican «Creative Commons Attribution», sin precisar la versión.
>
> **Cambios hechos por THEMIS.** Se conservaron solo los contribuyentes registrados como sociedades y se descartaron todos los registrados como personas naturales. Aun así, la razón social o el nombre comercial de una sociedad puede contener el nombre de una persona. Se reunió una entrada por RUC, con su razón social, su nombre comercial, sus nombres anteriores, su provincia y su estado, y los estados se agruparon en cuatro categorías. Si un RUC tenía actividades distintas, su actividad figura como «no determinada»; si tenía nombres comerciales distintos, no se muestra ninguno. A partir de los datos registrados, THEMIS derivó un tipo de organización y un grupo de actividad, y añadió formas del nombre que facilitan la búsqueda. Esas categorías son de THEMIS y no del SRI.
>
> **Territorio, actividades y ocupaciones.** Las provincias y los cantones, las actividades económicas y las ocupaciones proceden de clasificaciones publicadas por el Instituto Nacional de Estadística y Censos (INEC): la División Político-Administrativa 2026, la CIIU 4.1 y la CIUO 08. Su atribución definitiva y sus condiciones de reutilización están pendientes de confirmación con el INEC.
>
> **Sin respaldo institucional.** El SRI y el INEC no participan en THEMIS y no respaldan este estudio, sus métodos ni sus resultados. Los listados se ofrecen tal como están, sin garantía de que estén completos o actualizados, y pueden contener errores de la fuente o de su transformación.
>
> THEMIS es una iniciativa independiente de investigación del Ing. Jorge Andrés Urgilés. No es un sistema oficial del IESS ni de ninguna institución.

Con cada instantánea nueva se actualizan las fechas y el enlace (runbook §4).

## 6. Condiciones de la publicación (corregidas)

1. **A quién se entrega.** El catálogo lo recibe **cualquier persona que abra el formulario** mientras el despliegue tenga el acta declarada. La ruta no comprueba si hay una campaña abierta ni quién la pide (`apps/web/app/research-selector-h11/[code]/route.ts`): el borrador de 041 decía erróneamente «solo a participantes de una campaña S1 abierta».
2. **Cómo se entrega.** Sin caché pública ni indexación (`no-store`, `noindex, nofollow`) y sin registros de acceso (verificado en 028 y 040). Estas medidas no impiden que se copie (§2).
3. **Qué no se ofrece.** Ni descarga masiva aparte, ni API de consulta, ni copia en otros servicios.
4. **Retiro.** Se retira al cerrar el piloto y se destruye según D-24, con constancia por huellas. Las copias que hayan guardado terceros no se pueden retirar.
5. **R1.** Con datos reales, la revisión jurídica (V-02) confirma además la publicación, la licencia y el tratamiento del RUC en tránsito.

## 7. Firma

| Campo | Valor |
|---|---|
| Comprobaciones F-2, F-3, F-4, F-6 y F-7 completadas | Sí, por el agente el 26-12-2026 (042-A, §4). **Aceptadas por el responsable en 046 (P-1)**, con las reservas de §4.2 y sin repetirlas salvo que haya evidencia de cambios |
| Código del acta (formato `^[A-Z0-9][A-Z0-9.-]{1,31}$`) | `H11-PUB-042`, asignado por el responsable en 046 (P-2). Es único en el repositorio |
| Alcance | Piloto con respuestas sintéticas. R1, solo tras V-02 |
| Aviso de fuentes aprobado (§5) | **Sí, con las precisiones del responsable en 046 (P-3)**. Implementado en `/fuentes` (P-4) |
| Acta de uso de H11 en la campaña (`THEMIS_H11_ACT`, ADR-0030) | Es distinta de esta acta: `H11-CAMP-045` (046, P-5) |
| Fecha y firma del responsable | **Firmada** por el responsable el 28-12-2026 (PROMPT 049: «Firmo el acta H11-PUB-042 con fecha 28/12/2026 y autorizo el despliegue público del piloto RC1»). Registrada por el agente a su orden expresa |

Una vez firmada:
1. `THEMIS_H11_PUBLICATION_ACT=H11-PUB-042` en el archivo de variables del servidor (`~/themis-pilot.env`), antes de `up.sh up`.
2. Registrar un evento en la memoria con la huella del acta firmada.

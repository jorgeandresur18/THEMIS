# THEMIS: acta de publicación del catálogo H11 y aviso de fuentes (L-1)

**Estado: PREPARADA PARA LA FIRMA DEL RESPONSABLE. NO FIRMADA Y SIN EFECTO.** Preparada en 042 (26-12-2026). Sustituye al [borrador de 041](H11-PUBLICATION-ACT-DRAFT.md), que se conserva como registro. Corrige su descripción del flujo de información (§2) y su condición de que el catálogo solo se servía a participantes (§6).

Mientras el responsable no la firme y no asigne un código:
- `THEMIS_H11_PUBLICATION_ACT` no se declara;
- `up.sh` se detiene;
- la web sirve la instantánea H11 solo a peticiones de `localhost`.

El agente no firma ni aprueba esta acta. Las licencias y condiciones marcadas como **pendientes de verificación** no se dan por verificadas.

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
| Licencia de la fuente | CC BY 4.0 según el metadato oficial PM-08-2022-V01; la ficha web dice «Creative Commons Attribution» (L-2) |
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

El agente **no consulta el portal**, porque AGENTS.md §4.6 prohíbe las consultas automatizadas a portales públicos. Lo que consta procede de los registros de 025-A y 025-H, hechos por el responsable a mano. Lo demás lo comprueba el responsable antes de firmar.

| # | Comprobación | Estado | Constancia |
|---|---|---|---|
| F-1 | Licencia del metadato PM-08-2022-V01: «CC-BY-4.0» | **Verificado** el 25-12-2026 (acta H11-0 §2) | `SRI_RUC_PM.xlsx`, SHA-256 `d329413e…95f7` |
| F-2 | Licencia que muestra hoy cada ficha web | **Pendiente.** Constaba «Creative Commons Attribution» en la ficha de Los Ríos | ‹anotar el texto exacto y la fecha› |
| F-3 | Enlace (URL) de cada una de las 24 fichas | **Pendiente.** No se registraron las URL, solo el nombre del conjunto | ‹pegar las 24 URL, o la del conjunto si es una sola› |
| F-4 | Fecha de actualización de cada ficha | Registrada el 25-12-2026 (runbook §5 ter). **Pendiente** confirmar que no cambió | ‹fecha de la comprobación› |
| F-5 | Campos publicados en la fuente: 21 columnas del diccionario DD-08-2022-V01; la columna 3 se llama ahora `CODIGO_JURISDICCION` | **Verificado** en 025-A y 025-H | `SRI_RUC_DD.xlsx`, SHA-256 `b3440164…4a717` |
| F-6 | Nombre del titular que exige la ficha para la atribución (por ejemplo, «Servicio de Rentas Internas») y si pide una forma de cita | **Pendiente** | ‹texto de la ficha› |
| F-7 | Condiciones de uso generales del portal `datosabiertos.gob.ec`, si las hay, y si añaden algo a la licencia | **Pendiente** | ‹enlace y fecha› |

**Licencia CC BY 4.0** (texto oficial en `https://creativecommons.org/licenses/by/4.0/legalcode.es`, por confirmar el enlace en la ficha). La atribución propuesta en §5 sigue lo que pide su §3(a):
- identificar a quien creó el material;
- incluir el aviso de licencia y el enlace a ella;
- indicar las modificaciones;
- indicar el enlace al material cuando sea razonablemente posible.

Su §2(a)(6) impide sugerir que el licenciante respalda el uso. La lectura de la licencia por un profesional queda en V-02.

## 5. Aviso de fuentes (atribución completa)

**Ubicación (R-04).** El texto completo va en un **aviso de fuentes** accesible desde la portada y desde la pregunta de la organización, **fuera de los textos versionados del cuestionario**. Por eso no cambia la huella P-v0.8 ni exige otra fase cognitiva.

En la pregunta de la organización, la interfaz sigue mostrando el texto corto, que forma parte del texto versionado:

> Fuente del listado: Servicio de Rentas Internas (SRI), Catastro RUC, datos abiertos, licencia CC BY 4.0.

Hoy el aviso de fuentes **no existe** en la web. Añadirlo es un cambio pequeño y estático (una página y un enlace, sin datos), que se hará al firmar esta acta y una vez completados F-2, F-3 y F-6. Requiere la autorización del responsable.

**Texto propuesto:**

> **Fuentes de datos**
>
> **Listado de organizaciones.** Elaborado a partir del «Catastro del Registro Único de Contribuyentes (RUC)» del Servicio de Rentas Internas (SRI) del Ecuador, publicado como datos abiertos en el Portal de Datos Abiertos del Ecuador ‹enlace F-3›. Fechas de actualización en la fuente: 4 de agosto de 2025 (Guayas y Pichincha) y 7 de agosto de 2026 (demás provincias); descargado el 25 de diciembre de 2026. Licencia: Creative Commons Atribución 4.0 Internacional (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/deed.es.
>
> **Cambios hechos por THEMIS.** Se conservaron solo los contribuyentes registrados como sociedades: no se incluye ninguna persona natural. Se reunió una entrada por RUC, con su razón social, su nombre comercial, su provincia y su estado. Los estados se agruparon en cuatro categorías. A partir de los datos registrados, THEMIS derivó un tipo de organización y un grupo de actividad, y añadió formas del nombre que facilitan la búsqueda. Esas categorías son de THEMIS y no del SRI.
>
> **Sin respaldo institucional.** El SRI no participa en THEMIS y no respalda este estudio, sus métodos ni sus resultados. El listado se ofrece tal como está, sin garantía de que esté completo o actualizado, y puede contener errores de la fuente o de su transformación.
>
> **Catálogos territorial y de ocupaciones.** ‹Texto del INEC para la DPA 2026, la CIUO 08 y la cartografía, cuando se confirmen sus condiciones de reutilización (V-03, PIL-18). Hasta entonces, no se publica ninguna atribución del INEC como definitiva.›
>
> THEMIS es una iniciativa independiente de investigación del Ing. Jorge Andrés Urgilés.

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
| Comprobaciones F-2, F-3, F-4, F-6 y F-7 completadas | ‹sí o no, con fecha› |
| Código del acta (formato `^[A-Z0-9][A-Z0-9.-]{1,31}$`) | ‹por asignar; propuesta: `H11-PUB-042`› |
| Alcance | Piloto con respuestas sintéticas. R1, solo tras V-02 |
| Aviso de fuentes aprobado (§5) | ‹sí, con cambios o no› |
| Fecha y firma del responsable | ‹pendiente› |

Una vez firmada:
1. `THEMIS_H11_PUBLICATION_ACT=<código>` en el archivo de variables del servidor (`pilot.env.example`), antes de `up.sh up`.
2. Registrar un evento en la memoria con la huella del acta firmada.

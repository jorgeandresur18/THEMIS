# Organizaciones sociales en el observatorio laboral (HERMES, PROMPT 039-A)

- **Estado:** prototipo local en la rama `work/hermes-open-data`, sin integrar en `main` ni publicar. Solo en `http://127.0.0.1:13252/observatory`.
- **Amplía:** [HERMES-OPEN-DATA-OBSERVATORY.md](HERMES-OPEN-DATA-OBSERVATORY.md) (039) y [ADR-0033](adr/0033-observatorio-datos-abiertos.md) (Propuesto).
- **No modifica:** S1 v0.4, P-v0.8, el consentimiento, la API ni la base científica de RC1, el envío y el retiro, ni el ranking. No añade condiciones al piloto.

## 1. Registro de la autorización

En el PROMPT 039-A, el responsable autorizó, **solo para ese prompt**, la descarga directa de los datos del SUIOS y de conjuntos gubernamentales relacionados con organizaciones sin fines de lucro. Es una ampliación de la excepción limitada a AGENTS.md §4.6 registrada en la §1 del documento de 039. Condiciones:

- sin eludir autenticación, CAPTCHA ni límites de uso;
- sin servicios de pago ni automatización recurrente; el presupuesto es de USD 0;
- custodia fuera del repositorio;
- sin datos personales;
- enlace solo por identificadores oficiales exactos.

**Uso realizado:**

- Directorio público del SUIOS (`sociedadcivil.gob.ec`):
  - una consulta de recuento (`POST /organizaciones/loadOrgDirectory`, `start=0`, `limit=1`; la fila de muestra se descarta);
  - un uso del botón oficial «Descargar» por institución (44 instituciones del selector);
  - la página del directorio.
  - `robots.txt` solo excluye `/img/`, `/js/`, `/css/` y `/ajax/`.
- Portal de datos abiertos (API CKAN pública): conjuntos de la SDH y de la SGDPN.
- Sin inicio de sesión, sin formularios protegidos y sin tareas programadas. Cada manifiesto registra la autorización `PROMPT-039-A`.

## 2. Custodia

`D:\H11-CUSTODIA\fuentes-abiertas\SUIOS\`, fuera del repositorio:

| Carpeta | Contenido |
|---|---|
| `original\` | Archivos tal como se descargaron (XLSX, XLS, CSV y la página del directorio), con su SHA-256 |
| `manifests\` | Copia de los manifiestos SUIOS, SDH-OS y SGDPN, `acquisition-log.jsonl` y `changes-log.jsonl` |
| `processed\<construcción>\` | Instantánea normalizada (JSONL) por fuente, `current.json`; se conservan las tres últimas |

Los manifiestos principales siguen en `fuentes-abiertas\manifests\` (mismo mecanismo que en 039). La integridad del archivo (SHA-256, tipo y estructura) se distingue de la **validez sustantiva** del contenido: THEMIS no verifica que lo registrado por las instituciones sea correcto.

## 3. Fuentes investigadas

| Código | Institución | Conjunto | Licencia | Exposición | Uso |
|---|---|---|---|---|---|
| `SUIOS` | Ministerio de Gobierno | Directorio público del SUIOS, exportación oficial por institución (XLSX) | **No declarada** (`public_export`) | Local (ver §8, DV-039A-01) | Fuente principal |
| `SDH-OS` | Secretaría de Derechos Humanos | Registros de organizaciones sociales, extracto de agosto de 2022 (CSV) | CC BY (CKAN) | Local | Histórico, solo por código SUIOS exacto |
| `SGDPN` | Secretaría de Gestión y Desarrollo de Pueblos y Nacionalidades | Personería jurídica y certificación de existencia legal, 2025 y 2026 (CSV mensual acumulado) | CC BY (CKAN) | Local | Actos; coincidencia solo candidata |

**Investigadas y no incorporadas:**

| Conjunto o fuente | Motivo |
|---|---|
| Directivas, socios y comunas (datos abiertos) | Datos personales |
| Personalidad jurídica 2024 | Fuera de alcance |
| Catastro 2023 de la SGDPN | Sin añadir en este incremento |
| Página del MIES (`inclusion.gob.ec`) | Error TLS (`SEC_E_ILLEGAL_MESSAGE`) desde el equipo. No se forzó |

## 4. Cobertura real

**SUIOS** (exportación del 2026-12-26):

| Concepto | Valor |
|---|---|
| Recuento oficial del directorio sin filtros | **50 991** |
| Filas exportadas | 50 989 |
| Diferencia sin explicar por la fuente, no completada | 2 |
| Códigos únicos (un código repetido entre dos instituciones, marcado `conflict`) | **50 988** |
| Instituciones con organizaciones | 14 |
| Instituciones con exportación vacía (respuesta oficial «No se encontraron organizaciones…», registrada como `no_records`) | 30 |

**Tipos** (clasificación oficial del SUIOS; no se deduce del nombre):

| Tipo | Organizaciones |
|---|---|
| Fundaciones | 9454 |
| Corporaciones de primer grado | 26 743 |
| Corporaciones de segundo grado | 912 |
| Corporaciones de tercer grado | 107 |
| Otras formas de organización social | 2153 |
| No determinado | 11 619 |

**Estado registral:**

| Estado | Organizaciones |
|---|---|
| Registrada | 42 906 |
| En proceso de registro | 6258 |
| Disuelta | 1557 |
| Liquidada | 267 |

**Instituciones con más registros:**

| Institución | Organizaciones |
|---|---|
| Ministerio de Trabajo y Desarrollo Humano | 28 518 |
| Ministerio de Desarrollo Económico y Productivo | 7535 |
| Ministerio de Infraestructura y Tecnología | 6379 |
| Ministerio de Ambiente y Energía | 3104 |
| Ministerio de Salud Pública | 2154 |
| Ministerio de Educación, Deporte y Cultura | 2130 |

**Calidad del RUC y de los campos:**

| Concepto | Valor |
|---|---|
| RUC con forma de RUC institucional | 10 227 |
| Sin RUC | 40 667 |
| Forma de RUC de persona natural (descartado y no guardado) | 89 |
| Mal formado | 6 |
| RUC compartido por varios códigos | 70 RUC |
| Fechas no válidas (p. ej. año 0031), mostradas tal cual y nunca corregidas | 1517 |
| Sin provincia («NO DEFINIDO»), no repartidas en los mapas | 1133 |

**Complementos:**

- **SDH 2022:** 45 296 organizaciones (2836 con RUC válido; 4818 con el RUC en notación científica, inutilizable). 26 257 códigos coinciden con el SUIOS vigente y 19 039 no figuran en él.
- **SGDPN:** 363 actos (176 personerías y 187 certificaciones), de 2025-01 a 2026-06.

## 5. Normalización y exclusiones

- **Columnas descartadas al leer:**
  - SUIOS: Parroquia, Calle Principal y Referencia;
  - SDH: Dirección y Representante Legal;
  - SGDPN: Asunto.
- **Datos personales:** no se lee ningún dato de fundadores, socios, directivos, cédulas, domicilios ni contactos.
- **RUC:** se acepta con 13 dígitos, provincia de 01 a 24 o 30, tercer dígito 6 o 9 y terminación 001. El dígito verificador no se comprueba. Un número de persona natural (tercer dígito de 0 a 5) se descarta sin guardarse.
- **Codificación:** el texto se decodifica en cp1252 o CP850 según el archivo. La fecha de corte inválida «31-02-2026» de la SGDPN no se corrige.
- **Territorio:** provincia y cantón por el catálogo DPA anclado, con cuatro alias locales de cantón. Puyo y San José de Chimbo quedan sin código y no se asignan.

## 6. Vinculación con el SRI y la SCVS

| Base | Regla | Resultado |
|---|---|---|
| `ruc_suios` | RUC del SUIOS exacto y único en el SUIOS, presente en el SRI o, una sola vez, en la SCVS | 10 072 |
| `ruc_sdh2022` | Sin RUC en el SUIOS vigente; RUC exacto del extracto SDH 2022 para el mismo código SUIOS | 6 |
| No enlazadas | RUC compartido en el SUIOS (147 organizaciones), RUC no encontrado (9) o sin RUC (40 754) | Registros separados |

- 10 078 organizaciones enlazadas están en el SRI y 13 también en la SCVS.
- **Coincidencias por denominación:** solo con la denominación normalizada idéntica. Se excluyen las de RUC distinto y las entidades ya enlazadas con otra organización. Se señalan como «Coincidencia pendiente de confirmación», hasta 5 por registro, y **nunca se fusionan** (26 928 filas marcadas en el índice).
- **SGDPN:** los actos no tienen RUC ni código. Se muestran solo como coincidencias por denominación, pendientes.
- **Estados separados:** el estado tributario (SRI), la situación societaria (SCVS) y el estado registral (SUIOS) son registros distintos y nunca se combinan.

**Comprobación funcional** (dos casos citados en el prompt; se omiten los RUC):

- **Caso A, la fundación:** SRI y SUIOS enlazados por RUC exacto (código SUIOS presente, Corporación Nivel 1, Registrada, Ministerio de Salud Pública), con registro SDH 2022 por el mismo código. No figura en la SCVS, que no registra fundaciones.
- **Caso B, la sociedad anónima:** SCVS y SRI enlazados por RUC. No figura en el SUIOS, que no registra compañías.
- **Resultado:** siguen siendo **dos entidades distintas**, sin coincidencia candidata entre ellas (la forma jurídica forma parte de la denominación normalizada) y sin actos de la SGDPN. No se infiere nada sobre ninguna de las dos.

## 7. Observatorio

- **Explorador:** se añaden los filtros de tipo de organización (mercantil, fundación, corporación de primer a tercer grado, otras formas, no determinado), estado registral, institución de registro, fuente (en el SUIOS, solo en el SUIOS) y cobertura de datos (una fuente, varias fuentes, coincidencia pendiente). El índice tiene 621 080 filas; se consulta en el servidor y se pagina. El límite de lectura sube a 160 MiB.
- **Ficha:**
  - **«Información jurídica y registral»:** el estado de cada fuente (registrado, no encontrado, sin cobertura, no disponible, coincidencia pendiente), los campos del SUIOS, el histórico SDH, los actos de la SGDPN y las coincidencias pendientes, que se pueden abrir.
  - **«Estado de la información» por campo:** confirmada, ausente, contradictoria, no comparable o pendiente de validación.
  - **Una sola fuente:** se muestra «Comparación no disponible: una sola fuente consultada».
- **Mapas y panorama:**
  - **Indicadores:** organizaciones totales, registradas, fundaciones, corporaciones y porcentaje enlazado (derivado por THEMIS; es cobertura del enlace, no cumplimiento).
  - **Ficha del territorio:** desglose por tipo y por institución.
  - **Sin registros:** un territorio sin registros es «Sin dato», nunca cero.
- **Preparación neutrosófica:** clasificación descriptiva, sin fórmula T/I/F, sin puntuaciones ni rankings y sin vincular respuestas del estudio.

## 8. Limitaciones y decisiones pendientes

- **DV-039A-01 (requiere decisión del responsable):** el SUIOS no declara licencia. ADR-0033 §3 (Propuesto) envía las fuentes de licencia pendiente a `custody-only`, como el MDT. Como el PROMPT 039-A pide expresamente el explorador, las fichas y los mapas con datos del SUIOS, se sirve **solo en 127.0.0.1**, con el estado `public_export`, sin publicar. Si el responsable prefiere aplicar ADR-0033 estrictamente, basta con cambiar `exposure="custody"` en `catalog.py` y reconstruir. Publicar requiere verificar la licencia.
- La exportación no incluye el objeto social ni la fecha de actualización por registro. Los fines y la fecha de 2022 proceden del extracto SDH y se rotulan como históricos.
- Hay una diferencia de 2 organizaciones entre el recuento oficial y las exportaciones, sin explicación de la fuente.
- 30 exportaciones institucionales están vacías: puede tratarse de instituciones históricas.
- El 80 % de las organizaciones del SUIOS no informa el RUC, así que su vínculo con el SRI no es posible. La ausencia no indica irregularidad.
- La página del MIES no fue accesible por un error TLS.
- Ruff y mypy no están instalados en el equipo (igual que en 039).

**Borrador de solicitud de información al Ministerio de Gobierno (no enviado):**

> Solicito, con fines de investigación académica independiente, (1) la licencia o las condiciones de reutilización del directorio público del SUIOS y de sus exportaciones; (2) la explicación de la diferencia entre el recuento del directorio y la suma de las exportaciones por institución; y (3) si es posible, la fecha de última actualización de cada registro y el campo de objeto social, sin datos personales.

## 9. Actualización

Es manual y no hay tareas programadas:

- `scripts/observatory/update-data.ps1`: descarga con reutilización por SHA-256 y procesamiento.
- `scripts/observatory/update-data.ps1 -SkipDownload`: solo procesamiento.

Cada construcción detecta las versiones nuevas por la huella del contenido, deduplica por código SUIOS, conserva las tres últimas instantáneas y registra en `changes-log.jsonl` las altas, las bajas y los campos modificados frente a la instantánea anterior. La importación inicial quedó registrada en la construcción `20261226T192719Z`.

## Apéndice: archivos descargados (SHA-256)

**SUIOS** (2026-12-26). Las 30 exportaciones vacías son idénticas: 71 bytes, `41acd144bc50ac363133504c0c06e0ba7ef050d1a7d83b0aeec42c6a7e935801`.

| Institución | Bytes | SHA-256 |
|---|---|---|
| Directorio (HTML) | 52 976 | `976a6dc0f1235329d6e8216ab79df7717d8de4c8e184101ab83e56ed351bd819` |
| Gobiernos Autónomos Descentralizados | 20 715 | `3d83b61640b8073773b765d5663f9219b00e135a96d8bd106b8751262d8e738e` |
| Ministerio de Ambiente y Energía | 289 226 | `3d850d0ad1d40b5e81b863c763a8bd1d0e06e666345146f392f24fc8b2b23275` |
| Ministerio de Desarrollo Económico y Productivo | 786 219 | `90aac738eaf4b2fd1bc1102d76ab2334065c63a9f8a1cfa4a292add990be92c6` |
| Ministerio de Educación, Deporte y Cultura | 224 894 | `8adb22a103c1b3cfe70ff4d2e3402b7334d7a1376d39304ab2608ca1af4e8a29` |
| Ministerio de Gobierno | 77 692 | `6174df88469546e4561b7fbbe1d65dde652d4a709646eae6ec1c79df6216a8c9` |
| Ministerio de Infraestructura y Tecnología | 593 443 | `8062b9bdd84336d92f4d340aab24a171e183c93f360536cd4455de0a57f03de0` |
| Ministerio del Interior | 10 485 | `6337dd0301f351d825e3558e2c5e4f808d92e16b19eb11286a302885731f5389` |
| Ministerio de Relaciones Exteriores y Movilidad Humana | 26 268 | `61af80213c91fa249a2c06dc38bccd4e117425b723c82dba71b49aa9247427cb` |
| Ministerio de Relaciones Exteriores y Movilidad Humana (ONG) | 20 253 | `c2805cea4950378894ada9c20990b761687db3d4622f0af9dfd836df44e83fd3` |
| Ministerio de Salud Pública | 207 801 | `b362ea03bc4601bd8dd59145a85841bb9e1463826ac7a5da2789ac3ec7deab3b` |
| Ministerio de Trabajo y Desarrollo Humano | 2 702 741 | `e2656091987dc604f05360fad0bbb65ff6d207cbc138aae769a561b71d4a04ef` |
| Secretaría Nacional de Planificación | 9227 | `fe2f921544fd8f0c7a54a0b5d27c83af6f051cce42b1efb7fd1d1ce86a729bf5` |
| Servicio Nacional de Gestión de Riesgos y Emergencias | 10 200 | `890c3e40bc985c54da893cb1572aef98a0b82e7e09e8baefd88acbd8e4ecad8c` |
| Superintendencia de Economía Popular y Solidaria | 8955 | `73d5809220574a14eb8471f54c7d7f3ee58cc5e772bfdb45152989ab2d4868eb` |

**SDH-OS:**

| Archivo | Bytes | SHA-256 |
|---|---|---|
| `sdh_registroorganizaciones_2022_agosto.csv` | 26 853 524 | `49e3c7a59e3d22e4c49b46019d1d4636ba6e88528b364645faf3bd11c82d33e6` |
| `sdh_registroorganizaciones_dd_2022_agosto.xls` | 23 040 | `f2dc7f70429984ec7be32e277d8997110bd8e6193cf0d511c2b15138fb64f6ea` |
| `sdh_registroorganizaciones_pm_2022_agosto.xls` | 22 528 | `ff6ffbe4a75201b646e8f339a671f7eead749aa9a6b3ab473b57b5ee6c81c8ce` |

**SGDPN** (datos; también se custodian los diccionarios y las metodologías de cada paquete):

| Archivo | Bytes | SHA-256 |
|---|---|---|
| `personeria-juridica-organizaciones-sin-fines-de-lucro_diciembre.csv` (2025) | 39 371 | `7aed371e79e20a493b305cc19e76ba7183c07d274713cc7507cc819f92baf69d` |
| `personeria-juridica-organizaciones-sin-fines-de-lucro_junio.csv` (2026) | 22 346 | `362e6c9baa10e4cd3aebb3a087f7cb7b9978e75c0201d5af201ef9baa724cde8` |
| `certificacion-de-existencia-legal_diciembre.csv` (2025) | 27 829 | `d251710ff2804ec688111745325cbd248f987aa5906e6e4011f31f0b9ef1f23b` |
| `certificacion-de-existencia-legal_junio.csv` (2026) | 9305 | `ca1efdf731df6d7071757efa37304da4d43f98ba204097aa8ec0ab39981d4d50` |

## 10. Refinamiento visual de las fichas (PROMPT 039-B)

El responsable aceptó provisionalmente DV-039A-01 solo para la investigación interna local: datos del SUIOS en custodia, observatorio solo en 127.0.0.1, sin publicar ni redistribuir hasta aclarar las condiciones de reutilización. La excepción a ADR-0033 sigue documentada. No hubo descargas nuevas ni fuentes nuevas.

- **Cabecera compacta:** razón social, RUC, código SUIOS y expediente SCVS cuando existen. Debajo, solo los campos con dato: tipo de organización, ubicación (una línea si las fuentes coinciden y, si no, cada una con su concepto), actividad económica, estado tributario, estado registral, segmento y establecimientos. El borde superior distingue sociedad mercantil, organización social y sociedad solo tributaria.
- **Fuentes:** SRI, SCVS, SUIOS y «Otras instituciones» (SDH 2022 por código exacto; SGDPN solo por denominación), con los cinco estados.
- **Textos de la fuente:** el ámbito de acción y el objeto social o fines van en secciones de ancho completo. Los largos se muestran en un desplegable con el texto completo; los fines llevan la marca «Registro histórico SDH · agosto de 2022». El procesador ya no recorta a 600 caracteres: conserva el texto completo y solo un texto anómalo de más de 8000 caracteres se recorta, con la marca « […]». Versión de los constructores SUIOS y SDH-OS: `039B.1`.
- **Cronología institucional:** solo fechas publicadas por las fuentes, en cuatro tipos (acontecimiento, actualización registral, corte o versión de la fuente y descarga por THEMIS). Una fecha publicada no válida no entra en la cronología.
- **Cobertura:** sin tabla financiera si la SCVS no cubre a la organización. En las compañías se distinguen un 0 declarado, «Sin dato» y la ausencia de estados financieros.
- **Evidencia y estado de la información:** etiquetas breves con el detalle en desplegables. Los indicadores laborales siguen «Pendiente de datos del estudio». Sin puntuaciones, rankings ni fórmulas neutrosóficas.

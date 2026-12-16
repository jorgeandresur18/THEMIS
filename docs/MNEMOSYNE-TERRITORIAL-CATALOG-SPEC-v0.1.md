# THEMIS — Especificación del catálogo territorial de MNEMOSYNE (v0.1, MNE-06)

**Estado: CERRADO DOCUMENTALMENTE PARA R0, VARIANTE S0 (PROMPT 024-B.2.6), tras la verificación focalizada favorable 024-B.2.5.** El cierre no incorpora el catálogo oficial ni los derivados al repositorio ni verifica sus condiciones de reutilización; la verificación del manifiesto por un revisor distinto (CP-12) sigue pendiente. Redactado en PROMPT 024-B.2, consolidado en PROMPT 024-B.2.2 con las fuentes oficiales aportadas por el responsable y verificadas en 024-B.2.1, y **corregido en PROMPT 024-B.2.4** (16 de diciembre de 2026, entorno TRABAJO) tras la revisión independiente 024-B.2.3 (APROBADO CON CORRECCIONES; informe no versionado). Define el esquema, las reglas de validación y derivación, el manifiesto y los casos sintéticos del catálogo territorial que usarán V02, V16 y V01 del [diccionario de variables](MNEMOSYNE-DATA-DICTIONARY-v0.1.md). **El repositorio no reproduce el catálogo oficial ni los catálogos derivados** (las condiciones de reutilización no están verificadas): aquí solo constan recuentos, reglas, procedencia y huellas; los ejemplos de §8 siguen siendo sintéticos (`SYN`, «SINTÉTICA»). La consolidación está en §9.

## 1. Fuentes

| Campo | Contenido |
|---|---|
| Fuente estructurada principal | **División Político-Administrativa 2026 (DPA 2026), INEC**, archivo `cdpa2026.xlsx` (hojas CODIGOS, PROVINCIAS, CANTONES, PARROQUIAS; códigos como texto) |
| Fuente documental complementaria | **Clasificador Geográfico Estadístico 2026 (CGE 2026), INEC**, `cge2026.pdf` (49 páginas); declara «Actualizado al 31 de diciembre de 2025», que se registra como **fecha de referencia, no como inicio de vigencia** |
| Fuente pendiente de cotejo completo | `cge2026.xls` (formato BIFF, no procesado); su cotejo integral con la DPA 2026 queda pendiente. **[024-B.2.4]** El cotejo nominal de las unidades 90, de Sinaí-Cuchaentza y de `160167` se hizo por lectura del `cge2026.pdf` (§9.2) |
| Excluida como referencia normativa **[024-B.2.4]** | `202101_SIEH_Marco-Maestro-de-Muestreo.pdf`: según su título, marco maestro de muestreo del Sistema Integrado de Encuestas de Hogares (INEC, 2021), aportado por el responsable. **No** se usa como fuente del catálogo, de las regiones, de los códigos ni de ninguna variable, y no fundamenta afirmaciones de representatividad (el estudio es no probabilístico; protocolo §10–§11). Se conserva solo como contexto, con su huella (§9.1, §9.7) |
| Fuente de regiones | INEC, *Panorama sociodemográfico del Ecuador. Censo 2022* (Boletín Técnico Nacional, última actualización febrero de 2026), §4.1.4 y glosario; complementada por la *Presentación de resultados GAD Provinciales 2025* (sin tabla regional) |
| Referencias oficiales (sin parámetros de seguimiento) | `https://aplicaciones2.ecuadorencifras.gob.ec/SIN/descargas/cdpa2026.xlsx`; `…/cge2026.pdf`; `…/cge2026.xls`; `https://www.ecuadorencifras.gob.ec/documentos/web-inec/Censo2022/Boletin_Nacional_Censo2022.html`; `https://www.ecuadorencifras.gob.ec/documentos/web-inec/Encuestas_Ambientales/GAD_Provinciales/2025/Presentacion_GAD_Provinciales.pdf` |
| Obtención | Descarga manual por el responsable (16-12-2026); THEMIS no consultó portales (AGENTS.md §4.6). Huellas en §9.1 |
| Condiciones de reutilización | **No declaradas por ninguna fuente; pendientes de verificación.** El acceso público no equivale a licencia de redistribución |
| Sustitución | La referencia inicial a un «CGE 2025» queda sustituida por DPA 2026 + CGE 2026 |

## 2. Modelo de datos de referencia

Esquema conceptual; no son tablas autorizadas ni migraciones. Nombres técnicos en inglés.

### 2.1 `territorial_catalog_version` (manifiesto de versión)

| Campo | Tipo | Regla |
|---|---|---|
| `catalog_version` | Texto | Identificador interno único (por ejemplo, `SYN-CAT-v1` en los ejemplos) |
| `source_entity` | Texto | Entidad emisora, según la fuente |
| `source_product` | Texto | Denominación del producto, según la fuente |
| `source_edition` | Texto | Edición o versión declarada por la fuente |
| `valid_from` | Fecha | Vigencia o fecha de corte declarada por la fuente; **no se infiere** |
| `source_reference` | Texto | Referencia de obtención |
| `retrieved_on` | Fecha | Fecha de obtención por el responsable |
| `reuse_conditions` | Texto | Condiciones de uso y reutilización verificadas, con su evidencia |
| `original_sha256` | Texto (64 hex) | Huella del archivo original sin modificar |
| `normalized_sha256` | Texto (64 hex) | Huella de cada archivo normalizado |
| `declared_totals` | Texto | Totales que la propia fuente declara por nivel, si los declara; **nunca** se suponen |
| `status` | Código | `draft`, `verified`, `retired` |

### 2.2 `territorial_unit`

| Campo | Tipo | Regla |
|---|---|---|
| `catalog_version` | Texto | Clave hacia §2.1 |
| `unit_code` | **Texto** | Código oficial exacto, con ceros a la izquierda; único por versión |
| `official_name` | Texto | Nombre oficial, en Unicode NFC, sin abreviar |
| `level` | Código | `province`, `canton` o `special` |
| `parent_code` | Texto o vacío | Para `canton`: código de su provincia en la misma versión; para `province`: vacío; para `special`: según la fuente |
| `unit_type` | Código | Tipo según la fuente (por ejemplo, unidad regular o zona no delimitada) |
| `valid_from`, `valid_to` | Fecha | Vigencia de la unidad, si la fuente la declara |
| `selectable` | Booleano | Si puede elegirse en el instrumento. **[024-B.2.4]** Las unidades `special` son siempre `false`: el instrumento ofrece en su lugar la categoría `special_or_undetermined` de V02, que no es una unidad del catálogo (§9.2) |

### 2.3 `region_mapping`

| Campo | Tipo | Regla |
|---|---|---|
| `mapping_version` | Texto | Versión de la tabla |
| `catalog_version` | Texto | Versión del catálogo a la que se aplica |
| `province_code` | Texto | Provincia existente en la versión |
| `region_code` | Código | `R1` Costa, `R2` Sierra, `R3` Amazonía, `R4` Insular (región natural de residencia según el INEC; §9.3) |
| `mapping_source` | Texto | Fuente oficial verificada de la asignación. El catálogo DPA/CGE no define regiones; la tabla se toma del Boletín Censo 2022 (§9.3), autorizado por el responsable |

### 2.4 `territorial_correspondence`

| Campo | Tipo | Regla |
|---|---|---|
| `from_version`, `to_version` | Texto | Versiones de origen y destino |
| `from_code`, `to_code` | Texto | Unidades relacionadas |
| `change_type` | Código | `creation`, `merge`, `split`, `rename`, `recode` |
| `effective_date` | Fecha | Según la fuente |
| `allocation_rule` | Texto | Para `split`: regla documentada; sin asignación automática de respuestas antiguas |

### 2.5 `territorial_equivalence`

| Campo | Tipo | Regla |
|---|---|---|
| `catalog_version`, `mapping_version` | Texto | Versiones |
| `upper_level`, `upper_code` | Texto | Unidad superior (región o provincia) |
| `lower_level`, `lower_code` | Texto | Única unidad inferior |
| `kind` | Código | `structural` (derivada del catálogo) |

### 2.6 `canton_search_alias` (ayuda de búsqueda, OV-06-06)

| Campo | Tipo | Regla |
|---|---|---|
| `catalog_version` | Texto | Versión |
| `alias_name` | Texto | Cabecera cantonal o localidad asociada, según la fuente |
| `canton_code` | Texto | Cantón que la contiene |
| `alias_source` | Texto | Fuente verificada del alias (por ejemplo, «DPA 2026, cabecera cantonal»), sin códigos de parroquia |

**Procedencia parroquial del alias (H-05, 024-B.2.4).** El derivado local `dpa2026_cabeceras_alias.csv` contiene la columna `cabecera_parish_code` (código `xx…50` de la cabecera cantonal) solo para trazar y verificar de qué fila de la DPA procede cada alias. Esa columna es **procedencia local**: no forma parte de `canton_search_alias`, no se entrega al instrumento, no se muestra, no se almacena en el corpus ni en registros técnicos, y no se usa como variable. La tabla que reciba el instrumento es una **proyección** con exactamente `catalog_version`, `alias_name`, `canton_code` y `alias_source` (TC-11), y solo de cantones regulares.

La localidad elegida **no se almacena** con la respuesta; solo se guarda el código de cantón. No se incorporan parroquias como variable. **Alcance autorizado (024-B.2.2):** nombres oficiales de provincias y cantones, y cabeceras cantonales oficiales como alias (en la DPA 2026, la parroquia `xx…50` de cada cantón); normalización de mayúsculas, tildes y espacios **solo para buscar**, conservando el nombre oficial para mostrar. Nunca se almacenan en el corpus alias, direcciones, parroquias, coordenadas ni consultas individuales.

## 3. Reglas de validación del catálogo

| ID | Regla |
|---|---|
| TC-01 | `unit_code` se conserva como texto exacto; ninguna conversión numérica, recorte ni relleno distinto del original |
| TC-02 | `unit_code` es único dentro de `catalog_version` |
| TC-03 | Todo `canton` tiene `parent_code` de una `province` existente en la misma versión |
| TC-04 | Ninguna provincia queda sin cantones si la fuente declara cantones para ella; ningún cantón huérfano |
| TC-05 | Los recuentos por nivel coinciden con `declared_totals` cuando la fuente los declara; si no los declara, se registra «sin totales declarados» y la transcripción se verifica con doble lectura |
| TC-06 | Las unidades `special` se marcan y su tratamiento (seleccionable o no; región) se aprueba expresamente; nunca se asignan por defecto a una provincia o región |
| TC-07 | Toda provincia `selectable` tiene exactamente una fila en `region_mapping`, o una regla explícita de `region_unknown` aprobada |
| TC-08 | Los nombres se normalizan a NFC sin alterar su ortografía oficial |
| TC-09 | Ningún campo contiene datos personales, direcciones, coordenadas ni parroquias |
| TC-10 | Ninguna respuesta se reescribe por un cambio de versión; las correspondencias se aplican en el análisis |
| TC-11 **[024-B.2.4]** | La tabla de alias entregada al instrumento contiene solo `catalog_version`, `alias_name`, `canton_code` y `alias_source`, y solo cantones regulares; cualquier código o columna parroquial adicional provoca el rechazo de la versión |
| TC-12 **[024-B.2.4]** | `parent_code` se deriva del **código** de la unidad (prefijo de provincia), nunca de su nombre ni del nombre provincial que acompañe a la fila; una discrepancia entre ambos se registra como inconsistencia de la fuente. Los nombres homónimos se admiten solo si sus códigos son distintos; la búsqueda se filtra siempre por la provincia elegida |
| TC-13 **[024-B.2.4]** | Toda inconsistencia entre hojas de una fuente o entre fuentes (código, nombre, jerarquía, presencia) se registra con su procedencia literal y **no** se resuelve con una asignación territorial automática; la unidad afectada no se vuelve seleccionable ni se reasigna sin decisión documentada |

## 4. Derivación territorial para V01

| Valor de V02 | V01 |
|---|---|
| Provincia regular con fila en `region_mapping` | `region_code` de esa fila |
| Provincia regular sin fila en `region_mapping` | **Imposible**: la versión del catálogo se rechaza (TC-07) |
| `special_or_undetermined` **[024-B.2.4]** | `region_unknown` |
| Código de unidad especial (zona 90) | **Imposible** en una respuesta válida: rechazo por RL-04 (h) del diccionario |
| `multi_province` | `region_multi` (sin asignación por defecto, aunque las provincias pudieran ser de una misma región) |
| NS, PNR, OM, AB o SE | `region_unknown` |

La tabla no deja casos indefinidos (OV-06-02). Una respuesta se deriva con la `mapping_version` vinculada a su versión de catálogo, registrada en el manifiesto del análisis.

**Pertenencia de V16.** Un cantón es válido solo si `parent_code` coincide con V02 en la versión de catálogo vinculada a M01a (RL-04 (e)).

## 5. Geografías equivalentes (OV-06-05)

- **Estructurales:** se calculan del catálogo y de la tabla regional y se guardan versionadas en `territorial_equivalence`: región con una sola provincia; provincia con un solo cantón. Verificado (§9.4): región Insular ↔ provincia de Galápagos; ninguna provincia regular tiene un solo cantón.
- **Dinámicas:** en cada tabla, si un nivel contiene una sola unidad inferior **divulgable** tras la supresión, ambos niveles se tratan como la misma celda. Se calculan al agregar (MNE-09, PA-20) y no se almacenan en el catálogo.
- En ambos casos, la supresión y la prevención de reconstrucción por diferencia tratan los dos niveles como una sola celda.

La **lista concreta** de equivalencias estructurales para DPA 2026 consta en §9.4.

## 6. Manifiesto de procedencia (plantilla)

| Campo | Valor esperado |
|---|---|
| Catálogo | `catalog_version` asignado |
| Fuente | Entidad, producto, edición y referencia, según el documento obtenido |
| Obtención | Fecha, método manual y persona responsable (por rol; sin datos de contacto) |
| Condiciones de reutilización | Texto o enlace verificado y fecha de verificación |
| Archivo original | Nombre, tamaño en bytes, formato y SHA-256; conservado sin modificar fuera del corpus |
| Transformaciones | Pasos numerados: extracción, normalización NFC, construcción de `parent_code`, marcado de unidades especiales, tabla regional, equivalencias; método de extracción y verificación (doble lectura o cotejo con totales declarados) |
| Archivos normalizados | Nombre, filas por nivel y SHA-256 de cada uno (`territorial_unit`, `region_mapping`, `territorial_equivalence`, `canton_search_alias`) |
| Validación | Resultado de TC-01 a TC-10 |
| Verificación | Revisor distinto del transcriptor (CP-12), fecha y resultado |
| Estado | `draft` hasta la verificación; `verified` después |

**Formato normalizado deseable:** CSV UTF-8 con LF; códigos entre comillas como texto; columnas `province_code`, `province_name`, `canton_code`, `canton_name`, `catalog_version`, `valid_from` para la vista plana, y una tabla aparte `province_code` → `region`.

## 7. Dependencias pendientes

| Dependencia | Bloquea | Responsable | Estado (024-B.2.2) |
|---|---|---|---|
| Archivo oficial aportado y verificado, con huella del original | OV-06-04; validación de V02 y V16 | Responsable del proyecto | **Aportado** (DPA 2026, CGE 2026); verificado por esta sesión; falta la verificación independiente (CP-12) |
| Condiciones de reutilización verificadas | Uso del catálogo; registro de la fuente según [DATA-GOVERNANCE §3](DATA-GOVERNANCE.md#3-registro-de-fuentes) | Responsable | **Pendiente**; catálogos derivados solo locales, fuera del repositorio |
| Fuente verificada de la asignación provincia → región | OV-06-02 (tabla completa) | Responsable | **Atendida** (§9.3) |
| Regla para unidades especiales | TC-06; V01 | Responsable, con aprobación expresa | **Atendida** (§9.2): opción «ubicación especial o no determinada», sin región; armonizada en 024-B.2.4 (unidades especiales nunca seleccionables; DD-19, TS-05) |
| Inconsistencias de la DPA y del CGE (Sinaí-Cuchaentza, `160167`, homonimia «MORONA») | TC-12, TC-13 | MNE-06 (documentación); fuente oficial (resolución) | **Documentadas** (§9.2), sin resolver ni reasignar |
| Lista de equivalencias estructurales | OV-06-05; OV-05-04 (traspaso) | MNE-06 tras el catálogo | **Atendida** (§9.4) |
| Fuente de alias de búsqueda | OV-06-06 (contenido de la ayuda) | Responsable | **Atendida**: cabeceras cantonales DPA 2026 (§2.6, §9.1) |
| Cotejo integral DPA 2026 ↔ `cge2026.xls` | Confirmación de nombres de las 1 049 parroquias y de los cantones | MNE-08 o verificación posterior | Pendiente (BIFF no procesado sin dependencias nuevas). Las unidades 90, Sinaí-Cuchaentza y `160167` ya se cotejaron con el `cge2026.pdf` (§9.2) |
| Casos sintéticos ejecutables de equivalencias | OV-06-05 («casos sintéticos en MNE-08») | MNE-08 | Pendiente (MNE-08) |

## 8. Catálogo sintético de ejemplo (`SYN-CAT-v1` y `SYN-CAT-v2`)

**Datos ficticios.** No corresponden a unidades reales ni reproducen la estructura de ningún código oficial.

| `unit_code` | `official_name` | `level` | `parent_code` | `unit_type` |
|---|---|---|---|---|
| `SYN-P01` | PROVINCIA SINTÉTICA A | province | — | regular |
| `SYN-P01-C01` | CANTÓN SINTÉTICA A1 | canton | `SYN-P01` | regular |
| `SYN-P01-C02` | CANTÓN SINTÉTICA A2 | canton | `SYN-P01` | regular |
| `SYN-P01-C03` | CANTÓN SINTÉTICA A3 | canton | `SYN-P01` | regular |
| `SYN-P02` | PROVINCIA SINTÉTICA B | province | — | regular |
| `SYN-P02-C01` | CANTÓN SINTÉTICA B1 | canton | `SYN-P02` | regular |
| `SYN-P05` | PROVINCIA SINTÉTICA E | province | — | regular |
| `SYN-P05-C01` | CANTÓN SINTÉTICA E1 | canton | `SYN-P05` | regular |
| `SYN-ZND-01` | ZONA SINTÉTICA NO DELIMITADA | special | — | zona no delimitada (`selectable` = false) |

| `province_code` | `region_code` |
|---|---|
| `SYN-P01` | `SYN-R1` |
| `SYN-P02` | `SYN-R2` |
| `SYN-P05` | `SYN-R4` |

`SYN-ZND-01` no tiene región, no es seleccionable y nunca se almacena en V02 ni en V16: quien trabaje en una ubicación especial declara `special_or_undetermined`. En `SYN-CAT-v2`, `SYN-P01-C02` se fusiona en `SYN-P01-C01` (`merge`).

**Equivalencias estructurales sintéticas:** `SYN-R4` = `SYN-P05` (región con una provincia); `SYN-P02` = `SYN-P02-C01` y `SYN-P05` = `SYN-P05-C01` (provincias con un cantón).

### 8.1 Comprobaciones documentales

| ID | Entradas sintéticas | Regla | Esperado | Estado |
|---|---|---|---|---|
| TS-01 | `SYN-P01-C02` con `parent_code` `SYN-P01` | TC-03 | Válido | Conforme |
| TS-02 | Cantón `SYN-P03-C01` cuyo padre `SYN-P03` no existe | TC-03 | Rechazo del catálogo | Conforme |
| TS-03 | Dos filas `SYN-P01-C01` en la misma versión | TC-02 | Rechazo | Conforme |
| TS-04 | `SYN-P01` sin fila en `region_mapping` ni regla aprobada | TC-07 | Rechazo de la versión | Conforme |
| TS-05 **[armonizado 024-B.2.4]** | `SYN-ZND-01` asignada por defecto a `SYN-R1`, o a `SYN-P01` como padre | TC-06, TC-13 | Rechazo de la versión; la unidad sigue sin región, sin padre regular y no seleccionable (coherente con DD-19 y TS-13) | Conforme |
| TS-06 | Código guardado sin su texto exacto | TC-01 | Rechazo | Conforme |
| TS-07 | V02 = `SYN-P05` | §4 | V01 = `SYN-R4`; equivalencia `SYN-R4` = `SYN-P05` | Conforme |
| TS-08 | V02 = `multi_province` | §4 | V01 = `region_multi` | Conforme |
| TS-09 | Respuesta v1 con `SYN-P01-C02` analizada tras v2 | TC-10; §2.4 | Código original conservado; correspondencia `merge` aplicada en el análisis | Conforme |
| TS-10 **[completado 024-B.2.4]** | T-13 (V05 × V16) en `SYN-CAT-v1`, bases por cantón: `SYN-P01-C01` = 25, `SYN-P01-C02` = 4, `SYN-P01-C03` = 7; total de `SYN-P01` = 36 en T-12 | §5; protocolo §15.2 | (1) Supresión primaria de C02 y C03 (`n < 10`). (2) C01 queda como única unidad inferior divulgable: equivalencia dinámica `SYN-P01` = `SYN-P01-C01`. (3) Publicar C01 (25) y la provincia (36) revelaría por diferencia el agregado suprimido (11): se suprime también C01 en T-13 y la provincia se informa solo en T-12, sujeta a sus propias reglas. (4) La decisión depende de las bases, no de los valores de V05 | Conforme |
| TS-11 | Alias «LOCALIDAD SINTÉTICA A2» → `SYN-P01-C02` elegido en la búsqueda | §2.6 | Solo se guarda V16 = `SYN-P01-C02` | Conforme |
| TS-12 | Fila con una dirección o una parroquia | TC-09 | Rechazo | Conforme |
| TS-13 **[024-B.2.2]** | V02 = `special_or_undetermined` | §9.2 | V16 = SE; V01 = `region_unknown`; sin provincia ni región por defecto | Conforme |
| TS-14 **[024-B.2.2]** | Búsqueda «canton sintetica a1» sin tilde ni mayúsculas | §2.6 | Coincide con «CANTÓN SINTÉTICA A1»; se muestra el nombre oficial y se guarda solo `SYN-P01-C01` | Conforme |
| TS-15 **[024-B.2.4]** | Una hoja de la fuente sintética codifica la unidad «ZONA SINTÉTICA B» como hija de `SYN-ZND-01`; otra hoja la codifica como hija de `SYN-P01` | TC-12, TC-13 | Se registran ambas procedencias; la unidad no se asigna a `SYN-P01` ni se vuelve seleccionable; las respuestas no cambian | Conforme |
| TS-16 **[024-B.2.4]** | Homonimia: `SYN-P01-C01` «CANTÓN SINTÉTICA A1» y una unidad especial `SYN-ZND-02` con el mismo nombre y nombre provincial «PROVINCIA SINTÉTICA A» | TC-12; §2.6 | `SYN-ZND-02` conserva su padre por código (zona especial), no por nombre; con V02 = `SYN-P01`, la búsqueda «canton sintetica a1» devuelve solo `SYN-P01-C01` | Conforme |
| TS-17 **[024-B.2.4]** | Tabla de alias entregada al instrumento con la columna `cabecera_parish_code` | TC-11; §2.6 | Rechazo de la versión; la columna solo existe en la procedencia local | Conforme |
| TS-18 **[024-B.2.4]** | Versión de catálogo con `SYN-ZND-01` marcada `selectable` = true | §2.2; TC-06 | Rechazo de la versión | Conforme |
| TS-19 **[024-B.2.4]** | Parroquia sintética presente en la hoja de parroquias y ausente en la hoja de códigos de la misma fuente | TC-13; TC-09 | Discrepancia registrada; sin efecto en provincias, cantones ni cabeceras; ninguna parroquia entra en el corpus | Conforme |

Son cotejos de escritorio, no pruebas de software. Total: 19 casos (TS-01 a TS-19); TS-05 y TS-10 corregidos y TS-15 a TS-19 nuevos en 024-B.2.4.

## 9. Consolidación con fuentes oficiales (PROMPT 024-B.2.2)

### 9.1 Procedencia, catálogos locales y huellas

Los originales están en la carpeta local de fuentes del responsable, designada aquí como `<FUENTES_LOCALES>`, y **no se modificaron** (huellas idénticas a 024-B.2.1, comprobadas de nuevo en 024-B.2.4). Los catálogos derivados se generaron por lectura de solo lectura del XLSX (sin transcripción manual; códigos como texto) en `<FUENTES_LOCALES>/derivados-MNE-06/`, **fuera del repositorio** (decisión 8 de 024-B.2.4), con su manifiesto `MANIFIESTO_hashes.csv`. La documentación pública no registra rutas personales absolutas.

**Las diez fuentes aportadas (huellas completas, 024-B.2.4):**

| Archivo original | Papel | Formato y naturaleza | Bytes | SHA-256 |
|---|---|---|---|---|
| `cdpa2026.xlsx` | Catálogo territorial: fuente principal | XLSX, original electrónico | 129 401 | `0D0AE33A0A0023ED44ABCAA6B38A1C173FBDA423E368A8F12BEDDA59D65D8F3A` |
| `cge2026.pdf` | Catálogo territorial: complementaria | PDF, original electrónico (49 págs.) | 1 093 763 | `D77A2216AD976D84DFA1A9CE0D42ABBAEA47F9D11EF3897F40EEA05B80F3DFE5` |
| `cge2026.xls` | Catálogo territorial: complementaria, no procesada | XLS (BIFF), original electrónico | 339 968 | `6E547717403A0B3894E3FF09CBCF2F0257EC7416CCA2E6FB1B87E8885DC90C4E` |
| `INEC-Boletin-Nacional-Censo2022.pdf` | Regiones (§9.3) | **Impresión a PDF** (navegador) de la publicación HTML oficial, 228 págs., impresa el 16-12-2026 | 4 570 997 | `3BB001CF64BDC1CF14C98CA25C7223FF9D408F7860AFB01CA27E678A360E1FFB` |
| `Presentacion_GAD_Provinciales.pdf` | Regiones: consultada, sin tabla regional | PDF, original electrónico (exportado de presentación) | 3 043 338 | `ABD188D5F4F750CF32F271FA77647BC427455C16D502DF87816E8318585F0214` |
| `ciiu 4.1 v2.xlsx` | V03: clasificación de actividades | XLSX, original electrónico | 224 665 | `F5E6C7DDB03DDE33ADEB05537783277A3F9366FE8B0F4DDE4E71A85FFA2B582C` |
| `ciiu 4.1 v2.pdf` | V03: documento acompañante | PDF, original electrónico | 3 493 420 | `C4859E7695012CCE3B526D06058A4ACD0449C8327F356DEAEDC334F671304916` |
| `ACUERDO-MINISTERIAL-MDT-2025-195.pdf` | V09: SBU 2026 (referencia sintética R0) | PDF | 283 766 | `A81B86D162697847E6FE00B55606490EC4AAF0165172D21B85393DDF1E5B0A5F` |
| `Decreto_Ejecutivo_No._538_20261023221211.pdf` | V09: antecedente del SBU 2027, no definitivo | PDF | 1 739 402 | `459837451BBA8BD6694D17919CD72EC96067C7F171D76813826C30F59F261F99` |
| `202101_SIEH_Marco-Maestro-de-Muestreo.pdf` | **Excluida** como referencia normativa (§9.7) | PDF | 1 372 490 | `B692830E61D5F8493BF106F42405EE1E301CB1E3503579890AA225EA00A3F63D` |

**Derivados locales:**

| Archivo derivado (local) | Contenido | Filas | SHA-256 |
|---|---|---|---|
| `dpa2026_provincias_regiones.csv` | Provincias DPA 2026 con región y fuente | 25 (24 regulares + 90) | `A7AED6EC08A5188B10E309633818B94CFFC72A5FB63DE80AC4CE2ADACFFBA8B4` |
| `dpa2026_cantones.csv` | Cantones con provincia y tipo | 224 (222 regulares + 2 especiales) | `8A0531CE88878FF851AD95C07A0ACB51261746F775B57A36EAF3DE2FC28A92DE` |
| `dpa2026_cabeceras_alias.csv` | Cabecera cantonal por cantón regular, solo para búsqueda; columnas `canton_code`, `cabecera_parish_code` (procedencia local, §2.6), `cabecera_name_dpa`, `use` | 222 | `FF24579752B21CB887DA06DB37EB1E24CB74EB7EFC4DEBBBC89B19C2CEEBB06A` |
| `dpa2026_unidades_especiales_90.csv` | Unidades con prefijo 90 | 4 | `9160622F9727EABA6F4CF236EBF4B74C33F4AD91D237019ACC9566D38EA15CBB` |
| `dpa2026_notas_fuente.csv` | Notas textuales de la fuente | 2 | `FEFB81E03C4409809867C399858CF7B25ABA7AF71D9518CAD266911535984C50` |
| `ciiu41v2_secciones_grupos_v03.csv` | Secciones CIIU 4.1 V2 → grupo V03 | 21 | `8905CD53886E3F282F4C929E1A03D7697805A9DDF9CB307E12E6D8239825F960` |
| `transform_build.ps1` | Transformación (lectura ZIP/XML, filtrado, normalización solo para cotejo) | — | `22791116EF501A1A78658327A826061DA07112AFF3BEC7E014B1EF9BA1945230` |
| `transform_check.ps1` | Verificaciones y manifiesto | — | `24C1717A5189D6BF43D2CF238E30B5125CF08FDB82D0B7E19DD545492EEF648E` |
| `MANIFIESTO_hashes.csv` **[024-B.2.4]** | Huellas y bytes de las 10 fuentes y de los 8 derivados anteriores (18 filas); no se incluye a sí mismo ni a `verificaciones.csv` | 18 | `7502CD40BF4C205A04F8EAA38ECE55E790BA458ED85E74733808701EFCF4E2AD` |
| `verificaciones.csv` **[024-B.2.4]** | Resultado de CHK-T01 a CHK-T14 y CHK-C01 a CHK-C04 | 18 | `2BF7B8D4C9B4D85F108D305D3FDCAE34E4616ACBEB384CD7FD5C87C1D264F825` |

Las huellas de los diez originales y de los ocho derivados de `MANIFIESTO_hashes.csv` coinciden con las recalculadas en 024-B.2.4. Los derivados no se regeneraron en 024-B.2.4.

**Manifiesto de la versión local (plantilla de §6 completada, estado `draft`):**

| Campo | Valor |
|---|---|
| Catálogo | `DPA2026-INEC-LOCAL-v1` (identificador interno propuesto; asignación definitiva al aprobar la versión) |
| Fuente | INEC; División Político-Administrativa 2026 (`cdpa2026.xlsx`); complementaria: Clasificador Geográfico Estadístico 2026 (`cge2026.pdf`); referencias de §1 |
| `valid_from` | **No declarada** en el XLSX; el CGE 2026 declara «Actualizado al 31 de diciembre de 2025», registrado como fecha de referencia y no como inicio de vigencia |
| Obtención | 16-12-2026; descarga manual por el responsable del proyecto (rol); THEMIS no consultó portales |
| Condiciones de reutilización | **No declaradas; pendientes de verificación** (bloquean la incorporación al repositorio, no el cierre documental) |
| Archivos originales | Tabla de las diez fuentes anterior; conservados sin modificar fuera del corpus y del repositorio |
| Transformaciones | Pasos (1) a (7) siguientes; método: lectura programática del XLSX y cotejo con recuentos independientes de 024-B.2.1 |
| Archivos normalizados | Tabla de derivados anterior (provincias 25 filas, cantones 224, alias 222, especiales 4, notas 2) |
| `declared_totals` | «Sin totales declarados» en el XLSX (TC-05) |
| Validación | TC-01 a TC-10 en §9.5; TC-11 a TC-13 documentadas en 024-B.2.4 (§9.2); CHK 18 de 18 |
| Verificación | Pendiente de revisor distinto del transcriptor (CP-12) |
| Estado | `draft` |

**Transformaciones:** (1) lectura del XLSX sin modificarlo; (2) detección de la fila de encabezado; (3) exclusión de filas no codificadas (notas), conservadas literalmente en `dpa2026_notas_fuente.csv`; (4) parroquias desde la hoja CODIGOS sin duplicados (la hoja PARROQUIAS repite filas por parroquia urbana); (5) marcado de unidades 90 como `special`; (6) cabecera = parroquia `xx…50`; (7) región por coincidencia de nombre normalizado con la lista del Boletín (la normalización solo sirve para cotejar; se guarda el nombre oficial). Salida CSV UTF-8, códigos entre comillas.

### 9.2 Unidades especiales (código 90)

**Hechos de las fuentes (cotejo de 024-B.2.4; lectura de solo lectura de las hojas del XLSX y del PDF):**

| Unidad | DPA 2026, hojas CODIGOS y CANTONES | DPA 2026, hoja PARROQUIAS | CGE 2026 (`cge2026.pdf`) | Tratamiento |
|---|---|---|---|---|
| Provincia 90 «ZONA EN ESTUDIO» | Presente | Presente (solo Juval) | «90 ZONAS EN ESTUDIO», pág. 49 | No es provincia regular; sin región; no seleccionable |
| Juval | Cantón `9006` «JUVAL», provincia `90` «ZONA EN ESTUDIO»; parroquia `900651` «JUVAL (CAÑAR-CHIMBORAZO)» | `900651` bajo `9006` | `90 06 51` JUVAL (CAÑAR-CHIMBORAZO), sin asterisco | No seleccionable; sin padre regular |
| Otras zonas 90 del CGE | **Ausentes** | Ausentes | `90 01 51`, `90 03 51`, `90 04 51`, `90 05 51`, `90 07 51`, `90 08 51`, todas con asterisco (jurisdicciones con cambios) | Sin efecto en el catálogo DPA; registradas como diferencia entre fuentes |
| Sinaí-Cuchaentza | Fila con código de provincia `90` pero **nombre provincial «MORONA SANTIAGO»**, cantón `9009` con **nombre «MORONA»** y parroquia `900951` «SINAÍ-CUCHAENTZA» | **`140190`** «SINAÍ-CUCHAENTZA» bajo el cantón regular `1401` MORONA (provincia `14`); `900951` no figura en esta hoja | **`14 01 90`** SINAÍ-CUCHAENTZA, listada bajo el encabezado «90 ZONAS EN ESTUDIO» | Discrepancia **dentro de la DPA** (hojas con códigos distintos: `900951` frente a `140190`) y **entre DPA y CGE** (`9009`/`900951` frente a `14 01 90`). **Sin resolver**. La nota de la fuente («territorialmente forma parte de la provincia Morona Santiago y del cantón Morona y que la indefinición territorial es interparroquial») **no** se usa para reasignar |
| `160167` SHUAR PASTAZA | **Ausente** de la hoja CODIGOS | Presente bajo el cantón regular `1601` PASTAZA | `16 01 67` SHUAR PASTAZA, pág. 37, bajo el cantón Pastaza, sin asterisco | Discrepancia entre hojas de la DPA; **sin efecto** en provincias, cantones ni cabeceras (la cabecera de `1601` es `160150` PUYO); las parroquias no son variables (TC-09) |
| Homonimia «MORONA» | `1401` MORONA (regular, provincia `14`) y `9009` MORONA (especial, provincia `90`) | Solo `1401` | Solo el cantón `14 01` MORONA | `parent_code` por código (TC-12): `9009` → `90`, nunca `14`. `9009` no es seleccionable ni tiene alias; la búsqueda filtrada por V02 = `14` devuelve solo `1401` |

**Recuentos de parroquias (DPA 2026).** Hoja CODIGOS: 1 048 códigos parroquiales distintos; hoja PARROQUIAS: 1 049. Diferencias exactas: `140190` y `160167` solo en PARROQUIAS; `900951` solo en CODIGOS. Los derivados de 024-B.2.2 toman las parroquias de CODIGOS: los alias solo usan las cabeceras `xx…50` (ninguna de las tres diferencias es una cabecera) y `dpa2026_unidades_especiales_90.csv` registra `900651` y `900951` como especiales; `140190` y `160167` no aparecen en ningún derivado.

**Regla (TC-06, TC-12, TC-13), armonizada en 024-B.2.4:**

1. Las unidades 90 (`90`, `9006`, `9009`, `900651`, `900951`) son `special`, `selectable` = false y sin región.
2. V02 ofrece la opción `special_or_undetermined` («ubicación especial o no determinada»), distinta de NS, NA y PNR, que **no** es una unidad del catálogo. Si se elige: V16 = SE y V01 = `region_unknown`; nunca se asigna a una provincia, cantón o región por defecto.
3. Ningún código especial se almacena en V02 ni en V16 (RL-04 (h) del diccionario; DD-19, DD-55).
4. Una persona cuyo lugar de trabajo se encuentre, según su propia declaración, en el cantón regular `1401` puede elegir V02 = `14` y V16 = `1401`: es una **declaración del participante**, no una reasignación del catálogo. THEMIS no convierte `9009` ni `140190` en `1401`.
5. Las discrepancias se conservan con su procedencia literal; su resolución corresponde a la fuente oficial o a una decisión documentada del responsable en una versión nueva del catálogo.

### 9.3 Correspondencia provincia → región

Fuente: Boletín Censo 2022, pág. 21 de la impresión (texto: «La región costa, compuesta por…»; tabla «Región natural»), y glosario («costa, sierra, amazonía e insular»). Resultado sobre las 24 provincias regulares DPA 2026: **Costa 7, Sierra 10, Amazonía 6, Insular 1**; **Santo Domingo de los Tsáchilas = Costa**; Galápagos = Insular (la tabla del Boletín la rotula «Galápagos»; el texto, «región insular»). Las 24 provincias quedan asignadas por coincidencia exacta de nombre normalizado; ninguna sin región y ninguna asignada por defecto. La presentación GAD Provinciales 2025 menciona regiones, pero no contiene la tabla.

### 9.4 Equivalencias estructurales (DPA 2026)

| Tipo | Resultado |
|---|---|
| Región con una sola provincia | **Insular ↔ Galápagos (20)**: se tratan como una sola celda en supresión y diferencias |
| Provincia con un solo cantón | **Ninguna** (mínimo: 2 cantones) |

### 9.5 Resultado de TC-01 a TC-10 sobre DPA 2026

| ID | Resultado |
|---|---|
| TC-01, TC-02 | Conforme: códigos como texto (2 y 4 dígitos), únicos |
| TC-03, TC-04 | Conforme: prefijo de cantón = provincia; 24 provincias con cantones; recuento por provincia igual al verificado en 024-B.2.1 |
| TC-05 | La fuente no declara totales en el XLSX; cotejo con el recuento independiente de 024-B.2.1 (24 / 222) |
| TC-06 | Conforme (§9.2) |
| TC-07 | Conforme (§9.3) |
| TC-08 | Nombres oficiales conservados; normalización solo para búsqueda y cotejo |
| TC-09 | Conforme en el corpus: no se almacenan parroquias; las cabeceras solo existen en la ayuda de búsqueda local |
| TC-10 | Sin respuestas; no aplica |
| TC-11 **[024-B.2.4]** | El derivado local contiene `cabecera_parish_code` como procedencia; la proyección para el instrumento la excluye (§2.6). Conforme como regla; la proyección no se ha generado |
| TC-12 **[024-B.2.4]** | `9009` tiene nombre provincial «MORONA SANTIAGO» y código `90`: `parent_code` = `90` por código; homonimia con `1401` registrada (§9.2) |
| TC-13 **[024-B.2.4]** | Tres discrepancias registradas sin reasignación (§9.2) |

Verificaciones locales: 18 de 18 conformes (`verificaciones.csv`). Están hechas por la misma sesión que redactó: **no sustituyen la verificación independiente**.

### 9.6 Correspondencia entre códigos de fuente, derivados y códigos analíticos **[024-B.2.4]**

| Elemento | Fuente oficial | Derivado local | Código analítico del diccionario | Regla |
|---|---|---|---|---|
| Provincia (V02) | DPA 2026: `01` … `24` (texto, 2 dígitos) | `province_code` | El mismo código como texto | Sin transformación; ceros a la izquierda conservados |
| Cantón (V16) | DPA 2026: `0101` … `2403` (texto, 4 dígitos) | `canton_code` | El mismo código como texto | Sin transformación; `parent_code` = dos primeros dígitos (TC-12) |
| Códigos CGE | Separados por espacios (`14 01 90`) | — | — | Solo para cotejo: se comparan quitando espacios (`140190`); nunca se almacenan |
| Unidades especiales | DPA 2026: `90`, `9006`, `9009`, `900651`, `900951` | `dpa2026_unidades_especiales_90.csv` | Ninguno: `special_or_undetermined` en V02 | Nunca se almacenan en respuestas |
| Varias provincias | — | — | `multi_province` (V02) | Categoría del diccionario, no del catálogo |
| Región (V01) | Boletín Censo 2022: Costa, Sierra, Amazonía, Insular | `region_id` `R1`, `R2`, `R3`, `R4` | `region_coast`, `region_highlands`, `region_amazon`, `region_insular` | `R1` ↔ `region_coast`; `R2` ↔ `region_highlands`; `R3` ↔ `region_amazon`; `R4` ↔ `region_insular` |
| Región no asignable | — | Sin región (unidades 90) | `region_unknown`, `region_multi` | Derivación de §4 |
| Actividad (V03) | CIIU 4.1 V2: secciones `A` … `U` | `v03_group_id` `V03_G01` … `V03_G12` | `act_g01` … `act_g12` | `V03_Gnn` ↔ `act_gnn` con el mismo `nn` (diccionario §11.2) |

### 9.7 Papel del Marco Maestro SIEH 2021 **[024-B.2.4]**

El archivo `202101_SIEH_Marco-Maestro-de-Muestreo.pdf` (huella en §9.1) figura entre las fuentes aportadas y en `MANIFIESTO_hashes.csv`, pero **no** se usó en 024-B.2.2 ni en 024-B.2.4 para el catálogo territorial, la tabla regional, V03, V09 ni ninguna regla. Queda **excluido como referencia normativa** de MNE-06: un marco de muestreo probabilístico no es aplicable a una muestra voluntaria no probabilística y su uso podría sugerir una representatividad que el estudio no tiene (protocolo §11). Se conserva localmente solo como contexto. Cualquier uso futuro (por ejemplo, para comparar marginales en un SA-05 activado) requeriría la decisión prevista en PP-08 y su verificación.

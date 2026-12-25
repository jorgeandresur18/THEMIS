# HERMES HER-09 — Verificación focalizada sobre `65c1009`

**Dictamen: NO CONFORME PARA EL CIERRE TÉCNICO.** Hay dos defectos que bloquean el cierre (V-01 y V-02): la corrección de L-H9-1 no cumple dos de las condiciones que fijó el responsable. Ninguno afecta a fuentes reales, que hoy no pueden importarse porque toda licencia no sintética exige un contrato minimizado. Con datos sintéticos se puede seguir trabajando, salvo en la instantánea de HER-10, que depende de corregirlos.

**Independencia y alcance.** El autor de la implementación hizo la verificación con su propia evidencia: sondas en ejecución y una sonda de privilegios en PostgreSQL. Para reducir el sesgo, un subagente sin contexto previo revisó el código en solo lectura. Sus hallazgos se contrastaron uno a uno; los n.º 1, 2, 6, 7, 8 y 12 se reprodujeron en ejecución. Sigue haciendo falta una revisión humana o de otro agente para el cierre.

**Condiciones de la verificación:**

- Sin cambios de código y sin datos reales.
- Sin red externa: los contenedores se ejecutaron con `--network none` o en una red Docker interna. El repositorio se montó en solo lectura y las sondas se guardaron fuera de él.
- No se repitieron las mediciones ni la batería completa de PostgreSQL.
- `test-dike.ps1 -Build` queda pendiente para CASA, porque construir la imagen requiere red externa.

## 1. Evidencia obtenida

| Ensayo | Resultado |
|---|---|
| Sonda de clasificación: cinco combinaciones construidas con archivos inexistentes, para comprobar que la regla actúa antes de leer | `no_classifier` para SYN-TAX2 con SYN-SOC, para SYN-SOC sola y para SYN-SOC2 por delante de SYN-TAX. SYN-TAX sola y `SYN-PREC-0.3` pasan la regla y fallan después al leer (`provider_unreadable`). La regla actúa antes de cualquier adquisición |
| Sonda V-01 | `SYN0000000099,PERSONA NATURAL SINTÉTICA S.A.` solo en SYN-SOC, sin mención en SYN-TAX: **se publica como sociedad** |
| Sonda V-02 | La fila `PNA` de SYN-TAX con un identificador ilegible no excluye a nadie; la misma persona entra por SYN-SOC: **se publica** |
| P2, goteo lento | Con un tiempo agotado de 0,5 s, una descarga de 4 s **se acepta**. Sin `.sha256` (404), se acepta **sin huella** |
| P3, omisión | El servicio omite 3 de las 25 filas pedidas: la versión se construye con 22 organizaciones y **sin ningún recuento** de lo omitido |
| P3, identificadores | Se envían al servicio identificadores que no están en ninguna versión del directorio |
| `assemble()` con una precedencia que no cubre las fuentes | `KeyError` sin tratar, en lugar de `ImportRejected` |
| PostgreSQL 17 desechable, cabeza `0012` | Fuera de `ued_*`, `themis_ued_importer` no tiene privilegios sobre tablas ni vistas, no puede ejecutar ninguna función de `atlas` (ni `SECURITY DEFINER` ni otra), no usa secuencias y no puede crear en `atlas` ni en `public`. Dentro, solo `SELECT` e `INSERT`, más `UPDATE` de `license_status` y `revoked_at`. `themis_app` no tiene ningún privilegio. Las diez tablas tienen sus disparadores. Una fuente revocada no puede volver a `synthetic` (`ued_immutable`). El propietario (`themis_migrator`) **puede desactivar** los disparadores |

También se tienen en cuenta, sin repetirlos, los resultados de `65c1009`: 83 pruebas sin base de datos, 5 en PostgreSQL desechable, el ciclo de migraciones y el rechazo de la degradación con datos.

## 2. Hallazgos

| ID | Prioridad | Hallazgo | Corrección propuesta |
|---|---|---|---|
| **V-01** | **Bloqueante para el cierre** | **L-H9-1 incompleto: no se exige clasificación positiva por una fuente de confianza.** Un identificador que solo declara una fuente no minimizada que no es clasificador (SYN-SOC, con clase fija «sociedad» en `map_soc`) se admite. El silencio del clasificador funciona como prueba de que es una organización, contra la condición del responsable y contra el propio docstring de `classification()`. `test_every_organisation_is_positively_classified` no lo detecta, porque SYN-SOC siempre afirma una clase. El §2 del registro de HER-09 lo daba por cumplido | En una versión con alguna fuente no minimizada, admitir un identificador solo si lo clasifica positivamente el clasificador declarado (está entre sus registros admitidos) o una fuente minimizada. Si no, excluirlo en memoria con un motivo nuevo (`unclassified_identifier`), que solo se cuenta. **Cambia el comportamiento de HER-08:** `SYN0000000106` («solo en el registro societario») deja de publicarse, y hace falta una nueva huella de referencia y añadir el motivo a `0012` |
| **V-02** | **Bloqueante para el cierre** | Una fila de persona natural o de clase desconocida cuyo identificador no puede canonicalizarse se cuenta, pero no excluye a nadie y no rechaza la entrega | En una fuente no minimizada, rechazar la entrega completa (`unidentified_exclusion`). Con V-01 corregido, ese identificador tampoco entraría por otra fuente |
| V-03 | Media | `persist()` acepta cualquier `CatalogRelease`: no vuelve a aplicar la clasificación, la exclusión ni la cobertura. `verify_stored` solo coteja los archivos y la huella del manifiesto; las secciones `sources`, `previous` y `counts` no se comparan con la base | Repetir en `persist` la regla de clasificación sobre los descriptores. Comparar el manifiesto con lo almacenado: fuentes, `previous_code` y recuentos |
| V-04 | Media | Reutilizar una entrega por (fuente, entrada, contrato, registros) descarta en silencio modalidad, origen, `published_version` y `obtained_on` distintos. La base conserva los de la primera entrega y el manifiesto declara otros | Rechazar la reutilización si difieren los metadatos de obtención, o modelar «obtención» aparte de «contenido» |
| V-05 | Media | Las versiones solo admiten añadir filas: se pueden **insertar** afirmaciones, recuentos y composición en versiones ya registradas. `verify_stored` detecta casi todo después, salvo `ued_rejection_counts` | Disparadores que rechacen insertar en una versión de fuente o de catálogo ya cerrada (por ejemplo, un estado sellado en la misma transacción), y verificar los recuentos |
| V-06 | Media | **P3 no detecta filas pedidas que faltan.** En la versión siguiente, esas organizaciones pasan a `absent_from_sources` y se publican como cerradas: un resultado parcial cambia el catálogo (AC28-34). Tampoco comprueba que los identificadores estén en el UED (AC28-33), aunque el docstring lo diga | Exigir que el servicio responda por cada identificador pedido (fila o «sin datos» explícito). Si no, rechazar la entrega o contar las omisiones sin cerrar organizaciones. `ServiceBatchRequest` solo debe construirse a partir de una versión verificada del directorio |
| V-07 | Media | En P2 la huella publicada es opcional (un 404 se acepta). Sin `Content-Length`, un cuerpo truncado por cierre de conexión no se distingue de uno completo | Para P2 real, que el descriptor declare la huella como obligatoria. Rechazar respuestas sin longitud declarada ni codificación por fragmentos completa |
| V-08 | Baja (Media antes de P2 o P3 real) | El tiempo agotado es por operación del socket: no hay plazo total. Con P3 se multiplica por lote | Plazo total por solicitud y por entrega |
| V-09 | Baja | gzip: los miembros adicionales y los datos sobrantes se descartan sin aviso | Rechazar si `unused_data` no está vacío |
| V-10 | Baja | Carrera entre revocar y una importación en curso: la comprobación de licencia no bloquea la fila | `SELECT … FOR SHARE` sobre `ued_sources` en `ued_licensed` |
| V-11 | Baja (Media con datos reales) | `persist` deja propagar `DBAPIError`, cuyo DETAIL de PostgreSQL puede incluir valores, y `KeyError` con identificadores en casos improbables | Traducir a `StoreRefused` con código cerrado y sin encadenar la excepción; usar `refused_by_database` |
| V-12 | Baja | `assemble()` llamado directamente no valida el código de versión, las fuentes duplicadas ni la cobertura (`KeyError`) | Mover esas comprobaciones a `assemble` o hacerlo privado |
| V-13 | Baja | Pruebas débiles: la inmutabilidad acepta `database_error`; la inserción de `natural_person` choca antes con la clave primaria que con el CHECK; no se prueban el disparador de `ued_catalog_sources` ni los privilegios exactos del importador (cubiertos ahora por la sonda §1) | Endurecer las aserciones y añadir la sonda de privilegios a `test-ued.ps1` |
| V-15 | Documental | En `65c1009` falta la fila de HER-09 en `BACKLOG.md`, aunque la fila de HER-08 remite a ella | Corregido en esta verificación (solo documentación) |
| V-14 | Residual | El propietario de las tablas (`themis_migrator`) puede desactivar los disparadores, igual que en el resto del dominio A | Aceptar como residual de ATLAS o separar propietario y migrador |

**Informativas:**

- `not_minimized` solo actúa como defensa en profundidad, porque hoy toda licencia no sintética ya se rechaza.
- `SIMULATED_ORIGIN` admite puertos de hasta cinco dígitos y `..` en la ruta; es inocuo con el host fijo.
- La degradación solo comprueba `ued_sources`.

## 3. Valoración por prioridad del encargo

1. **L-H9-1:** la regla de autoridad funciona y actúa antes de cualquier lectura. La exclusión no deja rastro entre versiones (confirmado). **Faltan V-01 y V-02.**
2. **Minimización:** correcta. Un contrato minimizado no tiene columnas descartadas, una fila de persona natural rechaza la entrega y las licencias no sintéticas exigen minimización. La garantía de una fuente minimizada sigue dependiendo del proveedor (limitación 2 del registro).
3. **Inmutabilidad, reconstrucción y reversión:**
   - No se pueden modificar ni borrar filas.
   - `persist` reconstruye y compara byte a byte.
   - La degradación con datos se rechaza.
   - Lagunas: inserción en versiones cerradas (V-05), procedencia del manifiesto sin cotejar (V-03) y metadatos reutilizados (V-04).
4. **Permisos:** conformes, confirmados en la base (§1). Queda el residual V-14.
5. **Simuladores:**
   - Cumplen: host fijo, redirecciones, tipo, tamaño, expansión, filas no pedidas y frecuencia.
   - Lagunas: V-06, V-07, V-08 y V-09. Ninguna afecta a la red externa, que sigue cerrada.
6. **AC28-33** sigue **parcial**:
   - (a) el proveedor no comprueba que los identificadores estén en el UED;
   - (b) las filas omitidas no se detectan (V-06);
   - (c) no se ha probado en la base el almacenamiento de una entrega P3.

   Se propone resolverlo con V-06 y una prueba de almacén con P3 contra el simulador.
7. **Rendimiento:** ver §4.

## 4. Rendimiento y procesamiento por flujo

Las mediciones de `65c1009` bastan; no se repitieron. Se extrae lo siguiente:

- **Memoria:** unos 10 KiB por organización (954 MiB con 94 124). El proceso mantiene en memoria a la vez la entrega completa, el texto decodificado, los grupos por identificador, las vistas y la versión renderizada.
- **Límites de contrato:** con los límites por defecto, la propia medición de 100 000 organizaciones **se rechazaría**: SYN-TAX ocupa 21,75 MB, por encima de 20 MiB, y el rechazo empezaría hacia las 96 000 organizaciones. El límite de 200 000 filas se alcanzaría hacia las 155 000. La medición eleva ambos solo para sí misma.
- **Persistencia:** la velocidad de escritura no está medida; el almacén solo se probó con 300 organizaciones. Además, `persist` reconstruye la versión, lo que duplica la lectura.
- **Conclusión:**
  - Para el catálogo sintético de HER-10, de hasta unas 100 000 organizaciones, el proceso en memoria es suficiente si se elevan los límites de forma explícita y registrada.
  - **Antes de cualquier fuente real es obligatorio procesar por flujo:**
    - lectura por filas sin decodificar el archivo entero;
    - agrupación por identificador con ordenación externa o en la base;
    - escritura por lotes y reconstrucción con presupuesto de memoria;
    - medición de persistencia y reconstrucción.
  - El tamaño de los catálogos reales queda **pendiente de verificación**.
  - La instantánea sintética estimada (1,08 MB comprimida con 100 000 organizaciones) mantiene viable la opción L. Los nombres reales serán más largos y DU-02 sigue sin decidirse.

## 5. Condiciones para formalizar el cierre de HER-08

1. El bloque 0 está verificado y es conforme ([acta de HER-08 §8](HERMES-HER-08-VERIFICATION.md#8-verificación-de-las-correcciones-bloque-0)).
2. **V-01 y V-02 ya existían en HER-08:** en `1f697f3`, `SYN0000000106` se admite solo por SYN-SOC, y SYN-SOC podía publicarse sola, cosa que HER-09 ya rechaza. Se recomienda formalizar el cierre de HER-08 **sobre el commit que corrija V-01 y V-02**, con su nueva huella de referencia, y no sobre `1f697f3`.
3. Actualizar en el acta de cierre los textos desfasados del registro de HER-08: «solo P1 habilitado», la limitación 11 (exclusión entre versiones) y «§5 pendiente de autorización».
4. Decidir el tratamiento de O-9 y O-13 (aceptar como no bloqueantes) y de O-11 (ajustar el §4 del diseño). O-15 pasa a ser condición de entrada de HER-10.
5. La decisión es del responsable.

## 6. Condiciones para el cierre técnico de HER-09

1. Corregir V-01 y V-02, con autorización, y volver a verificarlos con una sonda focalizada y una sola ejecución de `test-ued.ps1`.
2. Corregir V-03 a V-06 (recomendado para el cierre) o aceptarlos expresamente como residuales R0/S0.
3. Corregir los errores del §2 del registro de HER-09.
4. Ejecutar `test-dike.ps1 -Build` en CASA con la cabeza `0012`.
5. Revisión independiente de la corrección y aceptación del responsable.

## 7. Propuesta de alcance definitivo de HER-10 (pendiente de aprobación)

El plan del diseño (§10) junta en HER-10 dos cosas de naturaleza distinta:

- un artefacto de HERMES (la instantánea);
- un cambio del instrumento en el dominio B y en `web` (el selector de una variante S1).

El segundo depende de decisiones que siguen abiertas: D-35, D-36 y D-41, D28-07, D28-08 y D28-10 *Propuestas*, y OV-06-12 a OV-06-14 condicionadas a S1. Además, S0 no tiene selector (PP-09). Se propone dividirlo.

### HER-10a — Instantánea `SYN-UED-SEL` (solo HERMES, dominio A, sin `web` ni dominio B)

| Elemento | Contenido |
|---|---|
| Entrada de condiciones | V-01 y V-02 corregidos y verificados. O-15 resuelta: definición común de marca combinante entre HERMES y el dispositivo en el vector compartido. Formato de la instantánea con versión propia (DU-10) y aceptación, solo para R0/S0, de la parte de D28-07 y D28-10 que define el contenido de la instantánea (§6.2) |
| Alcance | Proyección pura desde una versión verificada del catálogo. Campos exactos del §6.2: nombres con sus formas normalizadas, identificador `SYN`, grupos V18 y V20, provincia registral y rótulo de estado. Sin identificador interno, establecimientos, cantón, fechas, fuentes ni conflictos. Orden aleatorio por versión con semilla registrada, manifiesto con versión de formato, huella y versión de origen, comprobación de tamaño frente a un umbral configurable (DU-02, sin fijarlo) y comando local `snapshot`. Las organizaciones inactivas y los nombres anteriores van rotulados (DU-05) |
| Pruebas | AC28-13, AC28-10 (parte de la instantánea), AC28-26 y AC28-36 (arquitectura), AC28-42 (OpenAPI sin rutas nuevas) y AC28-40 (fallo cerrado ante una versión de formato desconocida, en una función de verificación pura de HERMES; la integración con la apertura de campañas queda para HER-10b) |
| Fuera de alcance | Selector, `web`, dominio B, campaña, D-41, red, fuentes reales, DEV y DEMO |

### HER-10b — Selector local sintético (variante S1; requiere autorización independiente)

| Elemento | Contenido |
|---|---|
| Entrada de condiciones | HER-10a cerrado. D-35 y D-36 (inclusión del selector en el diseño de R0). D-41 (opción L o K; la medición sintética favorece L). Aceptación de D28-07, D28-08 y D28-10. Definición de V18, V20, P18 y PAR en MNE-06 (OV-06-12 a OV-06-14). Autorización de una variante S1 sintética del instrumento, que no congela el de R1 |
| Alcance | Componente en `/research` con las rutas del §6.1, derivación en el dispositivo y validación en el servidor de listas cerradas y combinaciones. Registro en la campaña sintética de una sola instantánea (código y huella). Controles de RNF-24 del §6.3 y recorrido en navegador |
| Pruebas | AC28-14 a AC28-25, AC28-27 (solo con la opción K), AC28-28 y AC28-40 (apertura de campaña). PA-27 a PA-30 en sintético |
| Fuera de alcance | R1, textos definitivos, uso con personas, CP-21 en el canal real y la Modalidad 2 |

**Recomendación:**

- Autorizar primero la corrección de V-01 y V-02 (y, si se quiere, la de V-03 a V-07) como cierre de HER-09.
- Después, HER-10a.
- HER-10b, solo cuando estén resueltas sus decisiones de entrada.
## 8. Verificación de las correcciones V-01, V-02, V-03 y V-05

El responsable autorizó corregir V-01, V-02, V-03 y V-05, con una única verificación focalizada, y registrar el resto. Se aplicaron sobre `7d12e4c`. Solo datos sintéticos y red Docker interna.

| ID | Corrección | Comprobación |
|---|---|---|
| **V-01** | Si hay alguna fuente no minimizada, un identificador solo se admite si lo clasifica positivamente el clasificador declarado o una fuente minimizada. Los demás se excluyen en memoria con el motivo nuevo `unclassified_identifier`, que solo se cuenta | El caso de la sonda (`SYN0000000099` solo en SYN-SOC) ya no se publica, y ningún archivo contiene su identificador ni el marcador. En HER-08, `SYN0000000106` deja de publicarse |
| **V-02** | En una fuente no minimizada, una fila excluyente con un identificador ilegible o ausente rechaza la entrega completa (`unidentified_exclusion`) | Pruebas con un identificador mal formado y con uno vacío |
| **V-03** | `check_release()`, que `persist()` llama antes de escribir, vuelve a comprobar el código, las fuentes, la cobertura de precedencia, la regla de clasificación, la clasificación positiva de cada identificador, los arrastrados y que las vistas coinciden con los registros. Si algo falla, devuelve `StoreRefused("release_<código>")` | Una versión forjada con un identificador sin clasificar se rechaza y las tablas no cambian. Las versiones forjadas con vistas incoherentes, sin cobertura o sin clasificador se rechazan |
| **V-05** | `0012` añade `created_xact` (sello que fija un disparador, nunca quien llama) a las versiones de fuente y de catálogo. Desde otra transacción, las inserciones en `ued_claims`, `ued_rejection_counts`, `ued_catalog_sources` y `ued_catalog_carried` se rechazan (`ued_sealed`) | Cuatro inserciones sobre versiones ya registradas: las cuatro se rechazan con `ued_sealed` |

**Resultados:**

- Ruff y mypy estricto sin errores en 18 archivos.
- 86 pruebas sin base de datos aprobadas y 6 omitidas.
- `scripts/test-ued.ps1`: **6 de 6 aprobadas**; migraciones 0011 → 0012 → 0011 → 0012; degradación con datos rechazada y 10 942 afirmaciones intactas.
- **Nueva huella de referencia de HER-08:** `51447a48fdc52c12658b2f8a06852a4c23a60e6c040321b44242221f1db47354`. Las anteriores (`f903fea5…ed7f` y `ea150fad…a535`) quedan como historia. Las huellas fijadas de HER-09 (generador y versión 1.0.0 de 200 organizaciones) no cambian, porque el generador no produce identificadores que solo estén en SYN-SOC.
- `0012` se modificó en la rama antes de integrarse. Solo se ha aplicado en perfiles desechables.

**Límite de V-03:** `check_release` no puede volver a leer las entregas, así que confía en que los registros son los que produjo el proceso. Tampoco coteja con la base las secciones `sources`, `previous` y `counts` del manifiesto (V-03b, pendiente).

**Pendientes registrados (sin corregir en esta sesión):**

- V-03b, V-04, V-06, V-07, V-08, V-09, V-10, V-11, V-12, V-13 y V-14 (§2).
- AC28-33 parcial.
- `test-dike.ps1 -Build` en CASA.
- O-9, O-11, O-13 y O-15.

**Dictamen tras las correcciones:** los bloqueantes V-01 y V-02 están resueltos para R0/S0, y V-03 y V-05 también. **HER-09 sigue sin cierre técnico.** Faltan:

1. corregir V-04 y V-06, o aceptarlos como residuales;
2. `test-dike.ps1 -Build` con la cabeza `0012`;
3. una revisión independiente de estas correcciones, que no es la de su autor;
4. la aceptación del responsable.

## 9. Revisión independiente en CPU-A (024-F.12)

Sobre `f0ead14` (código `d79e83c`), hecha por un agente distinto del autor, en una sesión nueva desde el repositorio. Solo datos sintéticos: contenedores con `--network none` o PostgreSQL 17 desechable en una red Docker interna, con el repositorio montado en solo lectura. Las sondas se guardaron fuera del repositorio.

**Resultado:** V-01, V-02, V-03 y V-05 son **conformes para R0/S0**.

| ID | Comprobación independiente |
|---|---|
| V-01 | Un identificador que solo declara SYN-SOC se excluye. Un duplicado en conflicto dentro del clasificador tampoco se admite por SYN-SOC (fallo cerrado) |
| V-02 | Los mapeadores leen la clase antes que el identificador: una fila de persona natural o de clase desconocida con un identificador ilegible siempre rechaza la entrega (`unidentified_exclusion`) |
| V-03 | Rechaza un código inválido, la falta de clasificador o de cobertura y los identificadores sin clasificar. Huecos confirmados: V-03b (recuentos falsificados aceptados) y V-16 |
| V-05 | El sello lo fija el disparador y sustituye un `created_xact` falsificado. La inserción en una versión sellada da `ued_sealed`, y `created_xact` no puede modificarse. El orden de los disparadores es correcto |

**Hallazgos nuevos:**

| ID | Prioridad | Hallazgo |
|---|---|---|
| V-16 | Media | `persist()` comprobaba el código y la huella de `release.previous`, pero no sus organizaciones. Una versión anterior falsificada se almacenó, y una organización desaparecida se perdió en lugar de conservarse como cerrada. Como el resultado era coherente consigo mismo, `verify_stored` no lo detectaba |
| V-17 | Media | Un identificador que el clasificador deja de declarar, mientras SYN-SOC sigue declarándolo activo, se publicaba como `closed` con `absent_from_sources`. La etiqueta era falsa |
| V-18 | Baja | Con datos almacenados que ya no forman registros válidos, `verify_stored` y `rebuild` lanzaban `CanonicalError` o `KeyError` sin traducir. No exponía valores |
| D-01 | Media | `scripts/test-dike.ps1` no pasaba con la imagen. Desde HER-04 y HER-06, cinco pruebas del dominio B localizan la raíz del repositorio con `parents[3]`, que no existe en `/app/tests`. No era un efecto de HER-09 |

**Otras comprobaciones:**

- Con una variante desechable del guion, que monta el repositorio en solo lectura: **307 pruebas aprobadas**, 6 omitidas (las del almacén UED) y 175 subpruebas. Cobertura del 86,1 %. El ciclo 0011 > 0010 > 0009 > 0008 > 0012 no pierde datos, y el rollback con datos diarios se rechaza.
- **Separación de dominios:**
  - `themis_app` no tiene ningún privilegio sobre `ued_*`;
  - el importador no tiene privilegios fuera de `ued_*` ni pertenece a ningún rol;
  - no hay disparadores desactivados;
  - `themis.hermes.ued` no importa `research`, `dike`, `core`, `apollo`, FastAPI ni SQLAlchemy, y nada lo importa desde fuera;
  - no hay rutas UED ni contrato OpenAPI.

## 10. Correcciones D-01, V-03b, V-16, V-17 y V-18 (024-F.13)

Autorizadas por el responsable en 024-F.13 y aplicadas sobre `f0ead14`. Sin cambios de esquema ni de migración.

| ID | Corrección | Comprobación |
|---|---|---|
| D-01 | La etapa de pytest de `test-dike.ps1` monta el repositorio en solo lectura en `/src` y ejecuta desde allí la batería completa. La imagen aporta Python y las dependencias fijadas. No se omite ninguna prueba ([ATLAS-ENVIRONMENTS §5](ATLAS-ENVIRONMENTS.md#5-pruebas-desechables)) | Ejecución única del guion oficial (§11) |
| V-16 | `persist()` compara la versión anterior completa con `previous_from_store()`, que la reconstruye y verifica desde la base: `previous_mismatch` | Una versión anterior con la huella correcta, pero sin una organización, se rechaza y las tablas no cambian |
| V-03b | `check_release()` comprueba que, en cada fuente, `organizations` coincide con sus registros, que `rows_admitted = rows_read − rechazos` y que `organizations ≤ rows_admitted`. `persist()` exige que los archivos sean los de la propia versión (`files_mismatch`). `verify_stored()` coteja **todas** las secciones del manifiesto con la base: archivos, `counts` (función común `release.counts`), precedencia, `previous` con la huella almacenada, recuentos de la versión del catálogo y, por fuente, descriptor fijo, contrato, entrada, filas, organizaciones y rechazos | Tres falsificaciones de recuentos dan `release_inconsistent`. Archivos de otra versión dan `files_mismatch`. Copias manipuladas de un manifiesto almacenado (fuentes, `counts` y `previous`) dan `rebuild_mismatch`, y la copia sin manipular, que actúa como control, se verifica |
| V-17 | Un identificador que alguna fuente sigue declarando, pero sin clasificación de confianza, no se arrastra como cerrado: queda fuera de la versión nueva y solo se cuenta como `unclassified_identifier`. Solo se arrastra como cerrada una organización que ya no declara ninguna fuente. Las versiones anteriores no cambian | La organización que el clasificador deja de declarar no aparece en la versión siguiente; la que desaparece de todas las fuentes se arrastra con `absent_from_sources`; la versión anterior queda intacta |
| V-18 | `rebuild()` y `verify_stored()` traducen los errores de reconstrucción y de un manifiesto mal formado a `StoreRefused("rebuild_mismatch")`, sin encadenar la excepción | Un arrastre inconsistente da `rebuild_mismatch`, sin `__cause__` ni `__context__` |

**Límites que se mantienen:**

- `check_release` sigue sin poder volver a leer las entregas: los motivos de rechazo de cada fila no se pueden verificar.
- El cotejo del manifiesto excluye la modalidad, el origen, la versión publicada y la fecha de obtención, que una entrega reutilizada conserva de su primera importación (V-04, pendiente). Excluye también el estado de la licencia, para que una revocación posterior no invalide las versiones ya almacenadas (AC28-41).
- Con V-03b, una entrega reutilizada en otra versión debe conservar también sus recuentos de rechazo. Si la misma entrega cambiara solo el reparto entre `excluded_identifier` y `unclassified_identifier`, `persist` la rechazaría (fallo cerrado; se registra junto con V-04).

## 11. Resultados de 024-F.13

| Ejecución | Resultado |
|---|---|
| Ruff (`check` y `format --check`) y mypy estricto en `apps/api` | Sin errores (150 archivos; 132 con mypy) |
| `test_hermes_ued.py`, `test_hermes_ued_her09.py` y `test_hermes_ued_store.py`, sin base de datos | **80 aprobadas**, 7 omitidas (las del almacén). Huellas fijadas sin cambios: HER-08 `51447a48…7354`, generador `6990e98b…8707` y versión 1.0.0 `427dc8ff…fd2f` |
| `scripts/test-ued.ps1` (PostgreSQL 17 desechable, red interna) | **7 de 7 aprobadas**. Migraciones 0011 > 0012 > 0011 > 0012; con datos, la degradación se rechaza y las 10 942 afirmaciones quedan intactas |
| `scripts/test-dike.ps1` oficial, con `themis-*:testher09` construidas en 024-F.12 a partir de `f0ead14`, sin reconstruir (no cambian dependencias ni migraciones) | Ciclo de migraciones hasta `0012` sin pérdida. **309 aprobadas**, 7 omitidas (las del almacén) y 175 subpruebas; rollback con datos diarios rechazado. Cobertura del 85,8 % ([acta de cierre propuesta §4](HERMES-HER-09-CLOSURE.md#4-evidencia)) |

No se repitieron las baterías matemáticas de MNEMOSYNE.
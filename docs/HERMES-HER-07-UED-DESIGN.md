# HERMES HER-07 — Diseño del Directorio Unificado de Empleadores (UED) y del selector de MNEMOSYNE

**Estado:** **diseño documental en revisión**, sin aprobación. Lo autorizó el responsable en HER-07, con alcance documental y exclusivamente sintético, en la rama `work/her-07-design` creada desde `main` (`8849947`). **Revisión 2 (HER-07):** se añaden la arquitectura de proveedores intercambiables (§13), la transición entre proveedores (§14), la evaluación de una API propia de HERMES (§15) y el [borrador de solicitud al SRI](HERMES-HER-07-SRI-REQUEST-DRAFT.md), sin enviar. Acompaña a [ADR-0028](adr/0028-directorio-unificado-empleadores.md) (aceptado parcialmente solo para R0/S0; D28-07 a D28-10 *Propuestas*) y a la [evaluación de fuentes](HERMES-HER-07-SOURCES-ASSESSMENT.md).

**Límites:**

- No autoriza código, tablas, migraciones, rutas, importadores, descargas ni importación de catastros reales.
- No consulta registros de empleadores ni habilita el selector con personas.
- No genera clasificaciones individuales de empresas. Ninguna salida, tasa ni ranking por organización (RB-08, RB-19, AGENTS.md §4.8).
- No habilita R1 ni abre las Puertas B y B-R.
- No modifica la ERS v0.8, ADR-0010, ADR-0011 ni la [especificación candidata del UED](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md), que se conserva como antecedente. Este documento la desarrolla y, donde la precisa, lo indica.

## 1. Fuentes normativas revisadas

| Fuente | Contenido aplicable | Estado |
|---|---|---|
| ERS v0.8, RF-43 a RF-46 | Selector, UED, coincidencias, derivación en el dispositivo | **Inactivos** hasta sus decisiones (ERS §2.2) |
| ERS v0.8, RB-19, RB-22, RB-23 | Sin recogida por empleador; modalidades 1, 2 y 3; conceptos distintos | RB-22 y RB-23 inactivos; RB-19 vigente con su precisión condicionada |
| ERS v0.8, RNF-16, RNF-24, RNF-25 | Minimización del corpus; privacidad de la búsqueda; fuentes y minimización del catálogo | RNF-24 y RNF-25 inactivos |
| ERS v0.8, PA-23, PA-27 a PA-30; CP-19 a CP-22 | Aceptación y Puerta B-R con selector | Inactivos |
| [Acta de la ERS v0.8](ATHENA-ERS-v0.8-APPROVAL.md) | D-35 y D-36 autorizadas solo como diseño; D-32 a D-34 y D-37 a D-41 **pendientes** | Vigente |
| ADR-0010 | `^SYN[0-9]{10}$`, nombres «SINTÉTICA», `taxpayer_type = 'company'`, fuentes reales bloqueadas | Aceptado; no se modifica |
| ADR-0011 | Columna normalizada, subcadena literal de 3 a 100 caracteres, sin similitud | Aceptado como candidato; no se modifica |
| ADR-0021 | Dominio B separado, sin enlaces con el dominio A | Aceptado solo para R0/S0 |
| Protocolo v0.1 §10.5 y diccionario v0.1 | S0 solo con Modalidad 3 (PP-09, ratificada); S1 con V18, V20 (alias `ACT`), P18 y PAR; T-16 solo en S1 | Vigente |
| Observaciones OV-05-10, OV-05-11, OV-06-12 a OV-06-14, OV-07-14 a OV-07-18 | Condiciones del selector en el instrumento | Vinculantes si se activa el selector |
| Planificación v0.8 | HER-07 (ADR), HER-08 (contratos), HER-09 (catálogo sintético), HER-10 (instantánea y selector local) | Propuestos |

**Observación de nomenclatura.** TEST-PLAN y DATA-GOVERNANCE dicen «inactiva por C-02» para PA-27 a PA-30, pero la tabla de condiciones de la ERS v0.8 usa C-02 para el registro cerrado (RF-01). La condición real es la de la ERS §2.2 («requisitos condicionados»). No se corrige aquí; se propone aclararlo en la próxima revisión documental.

## 2. Principios de diseño

1. **Dos artefactos distintos, en dominios distintos.**
   - El **UED**, en HERMES (dominio A): catálogo institucional versionado con procedencia por atributo.
   - La **instantánea del selector**, un archivo estático mínimo, derivado de una versión del UED y entregado al dispositivo. No contiene identificadores internos ni enlaces con tablas.
   - El dominio B no lee el UED; solo registra el código y la huella de la instantánea usada por la campaña.
2. **El texto tecleado nunca sale del dispositivo.** La búsqueda directa en el servidor queda excluida (RNF-24). **Tampoco se admite una API externa consultada en tiempo real** con el texto del participante, aunque fuera oficial y gratuita: entregaría la consulta a un tercero. Una API oficial solo serviría para actualizar el catálogo fuera de línea (§8).
3. **La respuesta solo lleva categorías amplias** (V18, V20) y sus procedencias (P18, PAR). Nunca el identificador, el nombre, el establecimiento, la consulta ni el estado de coincidencia.
4. **Identidad solo por identificador exacto.** Nunca se fusiona por nombre ni por similitud (ADR-0011). La ambigüedad se resuelve por selección explícita.
5. **Sin personas naturales** en el UED ni en la instantánea, aunque una fuente las incluya (RF-04, RNF-25).
6. **Lo declarado nunca se convierte en oficial** (RF-45).
7. **Fallo cerrado:** una fuente sin condiciones verificadas, una columna no prevista o una fila con identificador mal formado no entran.
8. **Proveedores intercambiables:** cualquier modo de obtención (archivo, distribución oficial o servicio en tiempo real) entrega lo mismo, registros canónicos o rechazos, a un único proceso de validación, minimización, procedencia y versionado (§13). MNEMOSYNE solo conoce la instantánea, nunca al proveedor (§14).

## 3. Cobertura de modalidades de empleador

Tres dimensiones independientes (RB-23). El tipo de organización nunca determina el régimen laboral.

**Cobertura del UED:** organizaciones privadas, instituciones públicas, fundaciones, cooperativas y asociaciones. Una asociación puede ser de economía popular y solidaria o civil sin fines de lucro; la clase la fija su fuente, nunca el nombre. **Los empleadores particulares o personas naturales no tienen registro en el UED**: se representan solo con la categoría declarada `V18-PNAT`, sin nombre ni identificador.

### 3.1 Naturaleza jurídica (V18, grupos amplios)

Propuesta para la revisión jurídica de OV-06-12. Ninguna categoría está aprobada.

| Grupo V18 (código propuesto) | Incluye | Fuente con competencia prevista (pendiente de verificación) | En el UED |
|---|---|---|---|
| `V18-PRIV` Sociedad privada | Compañías mercantiles y demás sociedades con fines de lucro | Registro tributario; registro societario para las de su control | Sí |
| `V18-PUB` Entidad del sector público | Organismos del Estado, GAD, empresas públicas, universidades públicas | Registro tributario; catálogo oficial de entidades públicas, si existe y es reutilizable | Sí |
| `V18-EPS` Economía popular y solidaria | Cooperativas, asociaciones y organizaciones del sector | Registro del organismo de control del sector | Sí |
| `V18-NFL` Sin fines de lucro | Fundaciones, corporaciones, organizaciones sociales | Registro tributario; registro oficial de organizaciones sociales | Sí |
| `V18-INT` Organismo internacional | Organismos y misiones internacionales | Sin registro previsto | No; solo declarado |
| `V18-PNAT` Persona natural | Empleador persona particular | — | **Nunca**; solo declarado, sin nombre ni identificador |
| `V18-OTR` Otra | Lo no clasificable | — | Solo declarado |
| NS y PNR | No sabe; prefiere no responder | — | Códigos del diccionario |

«Hospital», «clínica», «centro médico», «universidad» e «institución educativa» son **actividad o establecimiento**, no naturaleza jurídica (§3.2 de la especificación candidata). Una universidad puede ser `V18-PUB` o `V18-PRIV`, y eso procede de su fuente, nunca del nombre (PA-29).

### 3.2 Actividad registrada (V20, alias `ACT`)

- Grupo amplio derivado de la clasificación CIIU que publique la fuente (secciones de la CIIU 4.1 adoptada por el INEC, que el responsable aportó en MNE-06). El agrupamiento definitivo y su correspondencia con las categorías de V03 son tarea de MNE-06 al habilitar S1.
- Es la actividad **registrada de la entidad**, no la del lugar donde trabaja la persona; V03 (declarada) se conserva aparte y nunca se copia (OV-06-14).

### 3.3 Modalidad contractual

Solo la declara el participante (V04). El UED no la contiene ni la infiere.

## 4. Modelo conceptual del UED (HERMES, dominio A)

Propuesta conceptual. **No son tablas autorizadas**; su esquema y su migración serán objeto de HER-08 y HER-09, con su propia autorización. Extiende `data_sources`, `source_imports` y la normalización de DIK-03 sin sustituir `companies` ni el catálogo `SYN-DIRECTORY`.

```mermaid
erDiagram
    SOURCE ||--o{ SOURCE_RELEASE : publica
    SOURCE_RELEASE ||--o{ ATTRIBUTE_CLAIM : afirma
    ORGANIZATION ||--o{ ATTRIBUTE_CLAIM : recibe
    ORGANIZATION ||--o{ ESTABLISHMENT : tiene
    ESTABLISHMENT ||--o{ ATTRIBUTE_CLAIM : recibe
    SOURCE_RELEASE ||--o{ REJECTION_COUNT : rechaza
    CATALOG_RELEASE }o--o{ SOURCE_RELEASE : incluye
    CATALOG_RELEASE }o--|| PRECEDENCE_SET : aplica
    CATALOG_RELEASE ||--o{ SELECTOR_SNAPSHOT : proyecta
```

| Entidad | Atributos principales | Reglas |
|---|---|---|
| **Source** | Código; institución; conjunto de datos; mecanismo (archivo oficial o API oficial); estado de licencia (`unverified`, `permitted`, `synthetic`, `revoked`); referencia de las condiciones; fecha y autor de la verificación | Solo `synthetic` hasta D-40 y la Puerta B |
| **SourceRelease** | Fuente; versión o fecha de publicación; fecha de obtención; SHA-256 del archivo original; versión del contrato de importación; filas leídas, admitidas y rechazadas | Inmutable; reimportar la misma huella no cambia nada |
| **Organization** | Identificador interno; tipo de identificador (`synthetic` o, tras autorización, `ruc`); identificador canónico; clase no natural | Única por (tipo, identificador). Sin atributos descriptivos propios: todo llega por afirmaciones |
| **Establishment** | Organización; código de establecimiento de 3 dígitos; tipo | Única por (organización, código) |
| **AttributeClaim** | Sujeto (organización o establecimiento); atributo; valor original; valor normalizado; versión de fuente | Inmutable; las afirmaciones discrepantes se conservan |
| **RejectionCount** | Versión de fuente; motivo; número de filas | **Nunca guarda valores** |
| **PrecedenceSet** | Versión; orden de fuentes por atributo | Provisional hasta verificar las fuentes |
| **CatalogRelease** | Código (`SYN-UED x.y.z`); versiones de fuente incluidas; conjunto de precedencia; huella | Inmutable; las respuestas no se reescriben con una versión nueva |
| **SelectorSnapshot** | Versión del catálogo; código (`SYN-UED-SEL x.y.z`); formato; huella; tamaño | Ver §6.2 |

**Atributos admitidos** (lista cerrada; una columna de origen fuera del contrato hace fallar la importación):

| Atributo | Sujeto | En la instantánea del selector |
|---|---|---|
| Razón social y forma normalizada | Organización | Sí (para buscar y mostrar) |
| Razones sociales anteriores | Organización | Sí, rotuladas «nombre anterior» (DU-05) |
| Nombre comercial y forma normalizada | Organización o establecimiento | Sí |
| Clase y naturaleza jurídica de origen | Organización | Solo el grupo V18 |
| Código de actividad de origen | Organización | Solo el grupo V20 |
| Estado registral | Organización o establecimiento | Rótulo «activa» o «inactiva» |
| Provincia registral | Organización o establecimiento | Sí, solo para distinguir homónimos; **nunca alimenta V02 ni V16** |
| Cantón registral | Establecimiento | No |
| Identificador | Organización | Sí, para buscar por identificador (DU-07) |

**Nunca se importan:** representantes legales, accionistas, socios, cédulas, teléfonos, correos, direcciones, domicilios, nombres de personas, patrimonio, número de trabajadores, ingresos ni campos sin justificación (RNF-25).

El contrato de cada fuente clasifica **todas** sus columnas conocidas en dos listas:

- **admitidas**, que se leen;
- **descartadas sin leer**, por ejemplo las de representante, teléfono o dirección que traen los archivos oficiales ([evaluación de fuentes](HERMES-HER-07-SOURCES-ASSESSMENT.md)). Su contenido nunca se procesa ni se registra.

Una columna que no esté en ninguna de las dos listas hace fallar el archivo, porque indica que la fuente cambió.

**THEMIS no conserva el archivo original** de una fuente real: solo su huella SHA-256 y la proyección admitida. El original queda bajo custodia del responsable, fuera del repositorio y de las bases, con el plazo que fije D-24.

**Fuente previamente minimizada.** Como el lector CSV procesa cada línea completa antes de descartar columnas ([HER-08 §4](HERMES-HER-08-RECORD.md#4-limitaciones)), las columnas descartadas solo se admiten en fuentes sintéticas. Una fuente real debe llegar ya minimizada (D28-04): solo con columnas admitidas y sin personas naturales. Si no es así, la entrega se rechaza entera.

**Ampliación del tipo de contribuyente (CF-12).** El UED tiene su propia clase de organización, con valores no naturales (`company`, `public_entity`, `eps_organization`, `nonprofit`, `other_non_natural`). `natural_person` y `unknown` se rechazan. La tabla `companies` de DIK-03 y su `CHECK (taxpayer_type = 'company')` no cambian (ADR-0010 intacto).

## 5. Normalización, duplicados y correspondencia

### 5.1 Identificadores sintéticos equivalentes al RUC

| Concepto real (estructura pendiente de verificación) | Equivalente sintético | Regla |
|---|---|---|
| RUC de la entidad | `SYN` + 10 dígitos (ADR-0010) | Clave de identidad exacta; un RUC real es numérico y no puede coincidir |
| Sufijo de establecimiento | Código `001`, `002`… asociado a la organización | Atributo del establecimiento, no parte de la clave de la organización |
| Clase de contribuyente (en el RUC real se asocia a un dígito; pendiente de verificación) | Campo explícito de clase en la fila sintética | Nunca se deduce de los dígitos de un `SYN` |
| Dígito verificador | No existe en `SYN` | Para el RUC real, solo advertencia (C-05) y tras verificar el algoritmo oficial |

**Decisión propuesta DU-01:** no codificar significado en los dígitos de `SYN` (ni provincia, ni clase, ni establecimiento). Las pruebas simulan las variantes de representación que traerían las fuentes, no una estructura inventada del RUC.

**Variantes de representación** que el contrato sintético ejercita: espacios y guiones intercalados; prefijo en minúsculas; identificador con sufijo de establecimiento en la misma columna; ceros iniciales perdidos (columna numérica); identificador ausente. Las cuatro primeras se canonicalizan; las dos últimas se rechazan.

### 5.2 Normalización de nombres

Misma rutina en escritura y en consulta, tanto en el UED como en el dispositivo (ADR-0011):

1. recorte y colapso de espacios internos;
2. NFD, eliminación de marcas combinantes y `casefold` (la «ñ» pasa a «n» en ambos lados);
3. signos de puntuación convertidos en espacio;
4. **forma societaria** (por ejemplo «S.A.», «CÍA. LTDA.», «S.A.S.», «EP»; lista pendiente de verificación jurídica) reconocida en un atributo aparte, sin borrarla del valor original.

Un **vector de pruebas compartido** (entrada y salida esperada) garantiza que la rutina de HERMES y la del dispositivo dan el mismo resultado (AC28-06).

### 5.3 Proceso de importación y correspondencia

| Paso | Regla | Resultado ante un fallo |
|---|---|---|
| 1. Manifiesto | Fuente con licencia verificada (`synthetic` en R0); huella SHA-256; versión del contrato | Rechazo del archivo |
| 2. Contrato de columnas | Admitidas y descartadas sin leer (§4) | Columna no prevista → rechazo del archivo, sin leer valores |
| 3. Clase | Persona natural, clase desconocida o ausente. Con fuentes reales que mezclan personas naturales y sociedades (el catastro tributario lo hace), la clase se toma de la columna de tipo de contribuyente de la fuente; un indicio derivado de los dígitos del RUC solo sería una comprobación adicional, tras verificar su estructura oficial | Fila rechazada; solo se cuenta. Sus demás columnas no se procesan |
| 4. Identificador | Canonicalización (§5.1) y patrón | Fila rechazada; solo se cuenta |
| 5. Duplicados en la misma versión | Filas idénticas → una; filas con el mismo identificador y valores distintos → ambas rechazadas | Recuento por motivo |
| 6. Correspondencia entre fuentes | Mismo identificador canónico → misma organización, con afirmaciones por fuente | — |
| 7. Fuente sin identificador (por ejemplo, un registro de establecimientos con solo el nombre del titular) | **Sin enlace automático**. El establecimiento queda «sin titular verificado» y no aparece en la instantánea. Un enlace solo puede venir de una afirmación de la propia fuente o de una curaduría registrada del responsable (DU-04) | — |
| 8. Homónimos | Identificadores distintos → organizaciones distintas, aunque el nombre normalizado coincida | — |
| 9. Cambios entre versiones | Nombre nuevo → afirmación nueva; el anterior se conserva como «nombre anterior». Baja → estado «inactiva»; la organización no se borra | — |
| 10. Conflictos | Se conservan todas las afirmaciones; la vista aplica la precedencia provisional y marca el conflicto | — |
| 11. Liberación | `CatalogRelease` con huella; proyección a la instantánea (§6.2) | — |

**Precedencia provisional por atributo** (no definitiva hasta comprobar las fuentes, D-40): registro tributario para identidad, nombre, clase y estado; registro societario para la información societaria de su competencia; organismo de control de la economía popular y solidaria para sus entidades; registro de establecimientos de salud para la información de sus establecimientos.

Una coincidencia de identidad **no valida** ninguna condición declarada (RB-16, RB-23).

## 6. Selector de MNEMOSYNE (variante S1, condicionada)

S0 sigue sin selector (PP-09). Lo que sigue solo se aplicaría a una variante S1 aprobada y a la Puerta B-R con CP-19 a CP-22.

### 6.1 Flujo y estados

**Pregunta** (borrador Q4a, pendiente de validación cognitiva): «¿En qué empresa, institución u organización trabaja o trabajó?». Es opcional, va después de los bloques centrales y se refiere al empleo de referencia (OV-07-16).

```mermaid
flowchart TD
    Q[Pregunta del selector] --> B[Buscar la organización]
    Q --> P[Trabajo o trabajé para una persona particular]
    Q --> U[No sé quién es mi empleador]
    Q --> M3[Prefiero no identificar a mi empleador]
    Q --> R[Prefiero no responder]
    B --> L{Resultados locales}
    L -->|una o varias coincidencias| S[Selección explícita]
    L -->|ninguna| N[Organización no encontrada]
    S --> C[Confirmar: solo se enviará tipo y actividad]
    C -->|confirma| D[Derivación en el dispositivo]
    C -->|no es esta| L
    N --> T[Tipo de organización declarado, opcional]
    M3 --> T
```

| Ruta | Estado en el dispositivo (RF-45) | V18 / P18 | V20 / PAR |
|---|---|---|---|
| Selección confirmada | `selected` o `exact` | Grupo de la organización / `derived` | Grupo de la organización / `derived` |
| Coincidencias sin elegir | `ambiguous` | No avanza hasta elegir o cambiar de ruta | — |
| Organización no encontrada | `none` | Declarada o NS / `declared` o `unknown` | NS / `unknown` |
| Persona particular | `not_provided` | `V18-PNAT` / `declared` | NS / `unknown` |
| No sé | `not_provided` | NS / `unknown` | NS / `unknown` |
| Prefiero no identificar (Modalidad 3) | `not_provided` | Declarada o NS / `declared` o `unknown` | NS / `unknown` |
| Prefiero no responder | `not_provided` | PNR / `unknown` | PNR / `unknown` |
| Organización provisional (solo R0, valores `SINTÉTICA`) | `provisional` | Declarada / `declared` | NS / `unknown` |

**Precisión respecto a RF-43:** cuando la organización no se encuentra, la actividad declarada es V03, que ya se pregunta; no se añade otra pregunta de actividad (protocolo §10.5). En R1 no hay campos de nombre ni de identificador manual (PA-27).

- **Una única coincidencia exacta por identificador también exige confirmación.**
- **La pantalla de confirmación muestra solo lo que se enviará**: «tipo de organización» y «actividad registrada», con la advertencia de que la derivación es una afirmación del dispositivo, no una comprobación (OV-05-11).
- **La falta de identificador o de coincidencia nunca impide completar la encuesta.**

### 6.2 Instantánea del selector

Archivo estático, igual para todas las personas, generado fuera de línea desde una `CatalogRelease`.

| Campo por entrada | Motivo |
|---|---|
| Razón social, nombres anteriores y nombre comercial, con sus formas normalizadas | Buscar y mostrar |
| Identificador (`SYN` en R0) | Búsqueda por identificador (DU-07) |
| Grupo V18 y grupo V20 | Derivación |
| Provincia registral y rótulo de estado | Distinguir homónimos |

- **Sin** identificador interno del UED, establecimientos, cantón, fechas, fuentes ni afirmaciones en conflicto.
- **Orden aleatorio por versión**, para que la posición de una entrada no sirva de identificador.
- La campaña fija **una sola instantánea** (código y huella) en su manifiesto (RF-41). Las respuestas no llevan la versión: si el catálogo se actualiza, solo lo usan campañas nuevas.
- El dominio B guarda el código y la huella de la instantánea, nunca su contenido.

### 6.3 Mecanismo de búsqueda (D-41)

| Opción | Qué observa la red o la infraestructura | Evaluación |
|---|---|---|
| **L. Descarga local completa** | Solo que se cargó la instantánea, igual para todos | **Recomendada** si el tamaño medido lo permite (DU-02) |
| **K. Bloques estáticos por huella de prefijo** | El bloque pedido, que agrupa muchos prefijos | Alternativa si L no es viable |
| D. Búsqueda directa en el servidor | La consulta completa | **Excluida** (RNF-24) |
| X. API externa en tiempo real | La consulta completa, en un tercero | **Excluida** (§2, principio 2) |

**Opción L.**

- Se descarga al **mostrar el ítem**, a todas las personas que llegan a él, antes de que elijan una ruta. Así la descarga no revela si se usó el selector.
- La búsqueda es local: subcadena literal sobre la forma normalizada, de 3 a 100 caracteres tras normalizar, como ADR-0011. Hasta 20 resultados en orden determinista (nombre normalizado y posición en el archivo).

**Opción K.**

- Cada nombre se indexa por el inicio normalizado de cada palabra, y el identificador por sus dígitos.
- El bloque es `H(prefijo) mod B`, donde H es una función pública fija. Cada bloque agrupa muchos prefijos y se rellena a un tamaño uniforme.
- Ningún bloque se basa en dígitos del identificador con posible significado territorial; en el RUC real, que los primeros dígitos indiquen la provincia está pendiente de verificación.
- B, el tamaño mínimo por bloque y el relleno se fijan con mediciones sintéticas en HER-10 (DU-03).
- Es más débil que L: el bloque pedido, la dirección IP y el momento siguen siendo observables por la infraestructura.

**Condiciones comunes** (RNF-24 y CP-21):

| Vector | Control propuesto |
|---|---|
| Transmisión | HTTPS. En K, el bloque es la información observable y debe agrupar muchos prefijos |
| Correlación con la respuesta | La petición de la instantánea o del bloque va sin cookies (`credentials: "omit"`), sin referer (`referrerPolicy: "no-referrer"`), sin K02 ni ningún identificador, a una ruta estática distinta de la de envío |
| Registros de aplicación e infraestructura | La ruta estática no se registra por petición, como las rutas científicas en ADR-0027 D27-01 (rama E2). Los registros del alojamiento y de cualquier CDN se evalúan en CP-21 |
| Caché HTTP y *service worker* | Sin *service worker*. Con L, la caché del navegador solo guarda el archivo común. Con K, `cache: "no-store"` para no dejar los bloques usados en un dispositivo compartido |
| Autocompletado y corrector | Campo fuera de cualquier `<form>` con nombre, `autocomplete="off"`, `spellcheck="false"`. Algunos correctores ortográficos mejorados envían el texto a un servicio externo |
| Persistencia en el dispositivo | Consulta, resultados y selección solo en memoria. Se borran al confirmar o al salir del ítem. `pending-submission.ts` (rama E2) sigue guardando solo `{k02, version, expires}` |
| Telemetría e informes de error | Ninguna. Un error del selector se muestra al participante y deja disponible la Modalidad 3, sin enviar nada |
| Dispositivos compartidos | La consulta no queda en el historial ni en el almacenamiento. Se advierte en la información al participante (texto pendiente de revisión jurídica y ética) |
| Afirmaciones absolutas | Ningún texto dice «nunca se transmite» o equivalentes (OV-07-17) |

### 6.4 Servidor

- Valida V18, V20, P18 y PAR como listas cerradas y sus combinaciones (RL-04): por ejemplo, `derived` exige un grupo concreto, y `V18-PNAT` exige `declared`.
- No puede verificar la derivación. El protocolo la trata como afirmación del cliente (OV-05-11).
- Cualquier otro campo, incluido uno con aspecto de identificador o nombre, se rechaza sin registrar su valor (Modalidad 2 inexistente, PA-30).

### 6.5 Divulgación

V18 y V20 entran en PA-23 combinados con V03, V02, V16 y las demás variables. Por defecto, V18 se publica a nivel nacional o de región (especificación candidata §12). T-16 sigue solo en S1. Ninguna salida por organización.

## 7. Separación de dominios

| Elemento | Dominio | Acceso |
|---|---|---|
| UED, fuentes, afirmaciones, versiones | A (HERMES, clúster del dominio A) | Comandos locales de HERMES |
| Instantánea del selector | Artefacto estático publicado por `web` | Lectura pública, sin datos personales |
| Código y huella de la instantánea | B (manifiesto de la campaña) | Registrados por el operador |
| V18, V20, P18, PAR | B (corpus) | Admisión científica |

- `themis.research` no importa `themis.hermes` ni lee tablas del dominio A, y ningún paquete del dominio A importa `themis.research` (ADR-0021). Se comprobará con pruebas de arquitectura.
- La instantánea pasa del dominio A al B como **archivo con huella**, del mismo modo que las anclas del instrumento, nunca por conexión de base de datos.
- Sin transferencia entre expedientes y respuestas en ningún sentido (RF-35, RB-12).

## 8. Fuentes y alternativas

El dictamen fuente por fuente está en la [evaluación de fuentes](HERMES-HER-07-SOURCES-ASSESSMENT.md). Para el diseño basta con esto:

| Alternativa | Uso | Recomendación |
|---|---|---|
| **A. Archivos oficiales de datos abiertos**, obtenidos legítimamente por el responsable, con licencia verificada | Alimentar el UED fuera de línea (proveedor de modalidad P1, §13) | **Preferente** cuando D-40 se resuelva |
| A′. Distribución oficial con descarga automatizada autorizada | Lo mismo que A, sin intervención manual (modalidad P2) | Solo si la fuente autoriza expresamente ese mecanismo |
| B. API oficial documentada y autorizada | Solo para actualizar el catálogo fuera de línea, nunca con la consulta del participante (modalidad P3) | Solo si existe y sus condiciones lo permiten; consulta pendiente ([borrador al SRI](HERMES-HER-07-SRI-REQUEST-DRAFT.md)) |
| C. Solicitud formal de información pública o convenio institucional | Obtener un conjunto que no esté publicado | Requiere revisión jurídica (D-26) y decisión del responsable |
| D. Selector solo con categorías declaradas, sin catálogo | Si ninguna fuente es reutilizable | **Línea de base siempre disponible**; equivale a la Modalidad 3 con tipo declarado |
| E. Catálogo exclusivamente sintético | R0, HER-09 y HER-10 | Obligatorio hasta D-40 y la Puerta B |
| Scraping, servicios internos de portales, ingeniería inversa, agregadores comerciales no oficiales | — | **Rechazadas** (RNF-25, AGENTS.md §4.6 y §4.7) |

## 9. Pruebas de aceptación propuestas (AC28)

Todas con datos sintéticos (`SYN` + 10 dígitos y nombres «SINTÉTICA»). Se suman a los casos 1 a 17 de la especificación candidata, que se conservan.

| ID | Prueba | Requisito |
|---|---|---|
| AC28-01 | Una fuente con licencia distinta de `synthetic` se rechaza en R0, sin leer sus filas | RNF-25, ADR-0010 |
| AC28-02 | Reimportar la misma huella no cambia nada; otra huella crea otra versión | RF-44, PA-28 |
| AC28-03 | Una columna descartada (por ejemplo, `representante_legal_SINTETICO`) no se procesa ni llega a ningún registro; una columna fuera de las dos listas rechaza el archivo sin registrar valores; el archivo original no queda almacenado, solo su huella | RNF-25, PA-28 |
| AC28-04 | Filas de persona natural, clase desconocida o ausente se rechazan y solo se cuentan | RF-04, PA-28 |
| AC28-05 | Las variantes de representación del identificador se canonicalizan; un identificador ausente o con ceros perdidos se rechaza | §5.1 |
| AC28-06 | Un vector compartido da la misma normalización en HERMES y en el dispositivo, incluidas «ñ», tildes, puntuación y formas societarias | ADR-0011 |
| AC28-07 | El mismo identificador en dos fuentes produce una organización con dos afirmaciones | RF-44 |
| AC28-08 | Dos filas con el mismo identificador y valores distintos en la misma versión se rechazan ambas | §5.3 |
| AC28-09 | Homónimos con identificadores distintos siguen siendo dos organizaciones | PA-29 |
| AC28-10 | Un establecimiento sin identificador de titular no se enlaza ni aparece en la instantánea | §5.3 paso 7 |
| AC28-11 | Un cambio de nombre conserva el anterior como «nombre anterior»; una baja deja la organización «inactiva» | §5.3 paso 9 |
| AC28-12 | Un conflicto entre fuentes conserva ambas afirmaciones y la vista marca el conflicto | PA-28 |
| AC28-13 | La instantánea contiene solo los campos de §6.2, en orden aleatorio por versión, sin identificadores internos ni personas naturales | PA-30 (A) |
| AC28-14 | La campaña registra una sola instantánea; una respuesta no lleva versión, identificador ni nombre | RF-41, PA-30 (B) |
| AC28-15 | Cada ruta de §6.1 termina en un estado codificado y permite completar la encuesta | PA-27 |
| AC28-16 | Una coincidencia única por identificador exige confirmación; una ambigüedad exige selección explícita | PA-29 |
| AC28-17 | La naturaleza y la actividad nunca se deducen del nombre («UNIVERSIDAD SINTÉTICA…» toma V18 de su fuente) | PA-29, RB-23 |
| AC28-18 | La petición de la instantánea no lleva cookies, referer, K02 ni identificador, y va a una ruta distinta de la de envío | RNF-24 |
| AC28-19 | Con la opción L, la instantánea se carga al mostrar el ítem, también si se elige la Modalidad 3 | RNF-24 |
| AC28-20 | El campo de búsqueda tiene `autocomplete="off"` y `spellcheck="false"`, y no está en ningún `<form>` con nombre; no hay *service worker* | RNF-24 |
| AC28-21 | Ningún almacenamiento del navegador contiene la consulta, los resultados ni la selección; tras confirmar, la memoria del componente queda vacía | RNF-24, PA-30 (C) |
| AC28-22 | Ningún registro de la API, de `web` ni del perfil desechable contiene la consulta, el bloque ni la selección | PA-30 (C) |
| AC28-23 | El servidor rechaza un campo con aspecto de identificador o nombre, y combinaciones incoherentes de V18, V20, P18 y PAR, sin registrar valores | PA-30, RL-04 |
| AC28-24 | Una configuración que intente conservar el identificador (Modalidad 2) no tiene ruta ni campo y se rechaza | RB-22, PA-30 |
| AC28-25 | Un error al cargar la instantánea deja disponibles todas las rutas sin catálogo y no envía nada | RF-43 |
| AC28-26 | `themis.research` no importa `themis.hermes` y viceversa; la instantánea solo entra por archivo con huella | ADR-0021 |
| AC28-27 | Con la opción K: todos los bloques tienen el mismo tamaño y cada uno agrupa al menos el mínimo fijado en DU-03 | RNF-24 |
| AC28-28 | La combinación de V18, V20 y la provincia de una entidad única con 12 respuestas sintéticas no se publica (caso 17) | PA-23 |

**Proveedores, transición y API (revisión 2):**

| ID | Prueba | Requisito |
|---|---|---|
| AC28-29 | **Equivalencia de modalidades:** el mismo contenido sintético entregado por un proveedor P1 (archivo), P2 (distribución simulada en local) y P3 (servicio simulado) produce los mismos registros canónicos, los mismos rechazos y la misma `CatalogRelease`, salvo los metadatos de obtención | §13 |
| AC28-30 | Ningún adaptador escribe en el UED: solo devuelve registros canónicos o rechazos al proceso común (prueba de arquitectura) | §13.2 |
| AC28-31 | Un proveedor sin condiciones verificadas, sin contrato o con un descriptor incompleto queda desactivado y no se ejecuta | §13.1, RNF-25 |
| AC28-32 | P2 solo descarga de la dirección declarada en su descriptor; comprueba tamaño máximo, tipo y huella publicada si existe; rechaza redirecciones a otros dominios y archivos comprimidos que superen el límite de expansión. Las pruebas usan un servidor local simulado, sin red externa | §13.3 |
| AC28-33 | P3 solo consulta por identificadores ya presentes en el UED, en lotes iniciados por el operador, con límite de frecuencia; no recibe nunca texto de búsqueda. Sus respuestas se guardan como una `SourceRelease` más | §13.3 |
| AC28-34 | Un fallo, tiempo agotado o resultado parcial de cualquier proveedor no produce ninguna versión parcial (todo o nada) | §13.2 |
| AC28-35 | Un campo no previsto en la respuesta de un proveedor (por ejemplo, un nombre de representante sintético) rechaza la entrega entera, según el contrato, y no llega a ningún registro. Solo un campo declarado como descartado, y solo en fuentes sintéticas, se elimina sin procesarse (redacción corregida en la verificación de HER-08, O-14) | D28-04 |
| AC28-36 | `themis.research`, `apps/web` y el proceso `api` en su ruta de petición no pueden importar ni invocar ningún proveedor (prueba de arquitectura) | §13.4, RNF-24 |
| AC28-37 | **Cambio de proveedor:** sustituir `SYN-TAX` por un `SYN-TAX2` con otros códigos de origen solo cambia el contrato y la tabla de correspondencia en HERMES. El código y las pruebas de MNEMOSYNE no cambian, y la instantánea de una campaña anterior conserva su huella y sigue cargándose | §14 |
| AC28-38 | La comparación en sombra entre proveedores solo produce recuentos agregados, nunca listados por organización | §14.2, D28-11 |
| AC28-39 | Volver al conjunto de precedencia anterior reproduce exactamente la `CatalogRelease` anterior | §14.2 |
| AC28-40 | Una instantánea con una versión de formato desconocida para MNEMOSYNE hace fallar la apertura de la campaña (fallo cerrado) | §14.1 |
| AC28-41 | Una licencia revocada impide nuevas importaciones de esa fuente; las versiones ya liberadas siguen la regla que fije D-24 y la revisión jurídica | §14.3 |
| AC28-42 | El UED no añade ninguna ruta pública: el contrato OpenAPI no contiene rutas nuevas de HERMES fuera de las internas autenticadas de administración (`/v1/admin`) | §15 |

## 10. Plan de HER-08 a HER-10

Cada incremento requiere **autorización expresa propia**. Ninguno usa fuentes reales ni red externa.

| Incremento | Alcance | Depende de | Entregables | Criterio de salida | Fuera de alcance |
|---|---|---|---|---|---|
| **HER-08** Núcleo de proveedores y proceso común | Interfaz de proveedor, modelo canónico `UED-CANON v1`, contratos de dos fuentes sintéticas (`SYN-TAX`, `SYN-SOC`), proveedor P1 de archivo local y proceso común de validación, minimización, canonicalización, correspondencia, rechazos y liberación. Salida como archivos versionados con huella, **sin base de datos** | ADR-0028 aceptado; D-32 y D-37 | Paquete Python puro bajo `themis.hermes.ued`, sin dependencias nuevas; pruebas AC28-01 a AC28-12, AC28-30, AC28-31, AC28-34 y AC28-35 | Pruebas unitarias aprobadas; Ruff y mypy estricto; sin red ni migraciones | Esquema y migración; P2 y P3; selector; fuentes reales. **Alcance mínimo detallado en §16** |
| **HER-09** Persistencia, catálogo sintético y proveedores simulados | Esquema y migración del UED en un perfil desechable del dominio A; fuentes `SYN-EPS`, `SYN-NFL`, `SYN-PUB` y `SYN-HEALTH`; generador `SYN-UED 1.0.0` y `1.1.0` con naturalezas, establecimientos, homónimos, conflictos, bajas, cambios de nombre y un volumen ajustable; **P2 y P3 simulados contra un servidor local**; transición entre proveedores | HER-08; autorización del esquema | Migración, generador, catálogo con huella, medición del tamaño de la instantánea (DU-02), pruebas AC28-07 a AC28-13, AC28-29, AC28-32, AC28-33 y AC28-37 a AC28-41 | Pruebas en PostgreSQL 17 desechable; sin DEV ni DEMO | Red externa real; fuentes reales |
| **HER-10** Instantánea y selector local sintético | Proyección a `SYN-UED-SEL` con formato versionado, selector en el prototipo `/research` en una variante S1 sintética, derivación en el dispositivo, validación en el servidor | HER-09; HER-04; MNE-07; D-41 decidida; definición de V18, V20, P18 y PAR en MNE-06 (OV-06-12 a OV-06-14) | Instantánea, componente, pruebas AC28-13 a AC28-28, AC28-36, AC28-40 y AC28-42, recorrido en navegador, evaluación de registros | PA-27 a PA-30 en sintético; CP-21 queda para el canal real | R1; textos definitivos; uso con personas |

**Prerrequisitos fuera de HERMES:** revisión jurídica de las categorías de V18 (OV-06-12; D-26); revisión cognitiva del ítem (CP-10); información al participante (OV-07-15, OV-07-17).

**Fuera de HER-08 a HER-10:** activar un proveedor P2 o P3 **real**. Exige la respuesta escrita de la institución ([borrador al SRI](HERMES-HER-07-SRI-REQUEST-DRAFT.md)), D-40, la revisión jurídica, la autorización expresa de red externa (AGENTS.md §10) y un ADR o una revisión de este.
## 11. Decisiones

### 11.1 Decisiones de la ERS v0.8 (siguen pendientes; este diseño solo recomienda)

| ID | Recomendación de HER-07 |
|---|---|
| D-32 | **Ratificada para R0/S0** por el responsable como decisión de diseño (verificación de HER-08): directorio unificado gestionado por HERMES |
| D-33 | Mantener el registro tributario como fuente principal **propuesta**, condicionada a D-40 y al dictamen de la evaluación de fuentes |
| D-34 | Evaluar una a una; ninguna complementaria está lista |
| D-37 | **Ratificada para R0/S0** por el responsable como decisión de diseño: separación entre organización, establecimiento y lugar de trabajo (§4, RB-23) |
| D-38 | Modalidades 1 y 3 en una S1 futura; Modalidad 2 deshabilitada |
| D-39 | Diferir |
| D-40 | Verificar fuente por fuente con la lista de la evaluación; ninguna importación real antes |
| D-41 | Opción L con descarga al mostrar el ítem; K solo si L no es viable tras medir; D y X excluidas |

### 11.2 Decisiones nuevas del diseño (propuestas en ADR-0028)

| ID | Pregunta | Propuesta |
|---|---|---|
| DU-01 | ¿Estructura con significado en `SYN`? | No (§5.1) |
| DU-02 | Tamaño máximo de la instantánea para la opción L | Fijarlo con la medición de HER-09; se propone como referencia de partida unos pocos megabytes comprimidos, a confirmar |
| DU-03 | Parámetros de la opción K (B, mínimo por bloque, relleno) | Fijarlos en HER-10 con mediciones sintéticas |
| DU-04 | Curaduría manual de enlaces sin identificador | No en R0; en el futuro, solo como afirmación registrada del responsable |
| DU-05 | Nombres anteriores y organizaciones inactivas en el selector | Sí, rotulados, porque la pregunta incluye «trabajó» |
| DU-06 | Una instantánea por campaña | Sí |
| DU-07 | Búsqueda por identificador en el selector | Sí con la opción L; con K, solo con bloques sin significado territorial |
| DU-08 | Precedencia provisional por atributo | La de §5.3, provisional hasta D-40 |
| DU-09 | Modelo canónico | `UED-CANON v1` (§13.2), versionado; un cambio incompatible exige versión nueva y contratos nuevos |
| DU-10 | Estabilidad del formato de la instantánea | Versión de formato propia; MNEMOSYNE solo admite las versiones que conoce (§14.1) |
| DU-11 | Red externa para P2 y P3 | Solo en un comando local de HERMES, nunca en el proceso `api` ni en `web`, con la dirección declarada y autorización expresa |
| DU-12 | P3 en la ruta de petición | Excluido: P3 solo actualiza el catálogo en lotes del operador |
| DU-13 | API pública de HERMES | No prevista (§15) |
## 12. Riesgos y limitaciones

- **Cobertura sesgada:** los empleadores personas naturales y la informalidad quedan fuera; la procedencia «derivada» se concentrará en organizaciones formales (T-16, SA-06).
- **Valores derivados no verificables** por el servidor (OV-05-11).
- **Opción K** reduce, pero no elimina, lo observable; solo L evita revelar algo sobre la consulta.
- **El tamaño del catálogo real es desconocido**, y de él depende la viabilidad de L.
- **Percepción de vigilancia** y abandono: solo la fase cognitiva puede medirlos (CP-10).
- **Organizaciones pequeñas o únicas** en su provincia: la combinación de V18 y V20 puede identificarlas; PA-23 decide qué se publica.
- **Fuentes:** estado y condiciones según la [evaluación](HERMES-HER-07-SOURCES-ASSESSMENT.md); todo lo no confirmado por el responsable sigue pendiente de verificación.
- **Proveedores (revisión 2):**
  - **Cambios en la fuente:** columnas nuevas o renombradas. El contrato cerrado hace fallar la importación en lugar de admitir datos nuevos sin revisar.
  - **Revocación o cambio de condiciones:** se suspenden las importaciones; el destino de las versiones ya liberadas depende de D-24 y de la revisión jurídica.
  - **Integridad de lo descargado (P2):** suplantación, archivos alterados o comprimidos maliciosos. Se mitiga con HTTPS, dirección fija, límites de tamaño y de expansión, y huella.
  - **Revelación por consulta (P3):** consultar un servicio externo por el identificador de un empleador revela a ese servicio qué organizaciones interesan. En el dominio A podría revelar que una persona tiene un expediente con ese empleador. Por eso P3 se limita a lotes del operador sobre todo el catálogo, nunca a consultas individuales vinculadas a un usuario o a un expediente.
  - **Comparabilidad entre campañas:** un cambio de proveedor o de correspondencia puede cambiar la distribución de V18 y V20. Cada campaña registra su instantánea y la versión de la correspondencia.
  - **Dependencia de un proveedor:** mitigada por la interfaz común y el modelo canónico.

## 13. Arquitectura de proveedores intercambiables (revisión 2)

### 13.1 Tres modalidades

| Modalidad | Cómo se obtiene | Quién la inicia | Condición para activarla con datos reales |
|---|---|---|---|
| **P1. Archivo obtenido legítimamente** | El responsable descarga u obtiene el archivo oficial a mano y lo entrega a un comando local | Operador | D-40 para esa fuente |
| **P2. Sincronización con una distribución oficial** | Un comando local descarga la distribución completa desde la dirección oficial declarada, con la periodicidad declarada | Operador o tarea programada local | Que la fuente **autorice expresamente** la descarga automatizada; D-40; autorización de red externa (AGENTS.md §10) |
| **P3. Servicio oficial en tiempo real** | Un comando local consulta un servicio oficial documentado, por lotes de identificadores ya presentes en el UED | Operador | Servicio documentado y autorizado para esta finalidad; respuesta escrita de la institución; D-40; revisión jurídica; autorización de red externa; ADR o revisión de este |

**En R0 y en HER-08 a HER-10 solo existen proveedores sintéticos.** P2 y P3 se simulan contra un servidor local, sin red externa.

**P3 no es una búsqueda en vivo.** No recibe nunca el texto de un participante ni la consulta de un usuario del dominio A, y no está en la ruta de ninguna petición web. Solo refresca el catálogo (DU-12).

### 13.2 Interfaz conceptual común

Todo proveedor, de cualquier modalidad, cumple el mismo contrato conceptual. No es código autorizado; su forma concreta la fija HER-08.

| Operación | Entrada | Salida |
|---|---|---|
| `describe()` | — | **Descriptor**: código de fuente; institución; conjunto de datos; modalidad; referencia y fecha de las condiciones verificadas; estado de licencia; versión del contrato; columnas admitidas y descartadas sin leer; dirección oficial (P2 y P3); límites de tamaño, frecuencia y lote |
| `acquire(solicitud)` | P1: archivo entregado. P2: ninguna (descarga la distribución declarada). P3: lote de identificadores del UED | **Entrega en bruto**: contenido, huella SHA-256, fecha de obtención, versión o fecha de publicación declarada por la fuente, referencia del origen |
| `map(entrega)` | Entrega en bruto | Secuencia de **registros canónicos** o **rechazos** con motivo, nunca con valores |

**Proceso común**, idéntico para las tres modalidades. Ningún adaptador lo omite ni escribe en el UED (AC28-30):

```mermaid
flowchart LR
    P1[P1 archivo] --> A[acquire]
    P2[P2 distribución] --> A
    P3[P3 servicio] --> A
    A --> M[map con el contrato]
    M --> V[validación y minimización]
    V --> C[canonicalización y normalización]
    C --> R[correspondencia por identificador]
    R --> K[afirmaciones y recuentos de rechazo]
    K --> L[CatalogRelease con huella]
    L --> S[instantánea del selector]
```

**Modelo canónico `UED-CANON v1`** (DU-09). Es la única forma en que los datos entran en el UED:

| Campo | Contenido |
|---|---|
| `id_kind`, `id` | `synthetic` y `SYN…` en R0; `ruc` solo tras autorización |
| `organization_class` | `company`, `public_entity`, `eps_organization`, `nonprofit` u `other_non_natural` |
| `legal_name`, `trade_name`, `former_names` | Valores originales; la normalización la hace el proceso común |
| `source_nature_code` | Naturaleza jurídica en el código de la fuente |
| `activity_code`, `activity_scheme` | Código de actividad y clasificación (por ejemplo, CIIU 4.1) |
| `registry_status` | Estado en la fuente |
| `registry_province` | Provincia registral |
| `establishments[]` | Código, tipo, provincia y cantón registrales, estado |

La **correspondencia** del `source_nature_code` y del `activity_code` con los grupos V18 y V20 es una **tabla versionada de HERMES**, por fuente. Así, un proveedor nuevo solo exige una tabla nueva, no cambios en MNEMOSYNE (§14). Los códigos de grupo los define el diccionario de MNEMOSYNE (OV-06-12); hasta entonces se usan códigos sintéticos provisionales.

**Garantías comunes:**

- todo o nada: un fallo, un tiempo agotado o una entrega parcial no producen ninguna versión (AC28-34);
- reimportar la misma huella no cambia nada;
- los rechazos solo se cuentan;
- sin archivos originales de fuentes reales almacenados (D28-04);
- el descriptor y el contrato se versionan con la `SourceRelease`.

### 13.3 Controles propios de cada modalidad

| Control | P1 | P2 | P3 |
|---|---|---|---|
| Origen | Archivo entregado por el operador | Solo la dirección del descriptor, por HTTPS; sin redirecciones a otros dominios | Solo el servicio del descriptor, por HTTPS |
| Integridad | Huella del archivo | Huella publicada por la fuente si existe; tamaño y tipo máximos; límite de expansión de comprimidos | Validación de cada respuesta contra el contrato |
| Volumen y frecuencia | Tamaño máximo | Periodicidad declarada, nunca mayor que la autorizada | Lotes con tamaño y frecuencia máximos; sin reintentos agresivos |
| Credenciales | Ninguna | Ninguna, salvo que la fuente las exija; entonces, secreto del perfil, nunca en el repositorio | Las que autorice la institución, en un secreto del perfil |
| Qué revela a la fuente | Nada | Que se descargó la distribución | Los identificadores consultados: por eso se consulta el **catálogo completo** en lotes, nunca organizaciones concretas ligadas a una persona o expediente |
| Proceso | Comando local | Comando local; nunca `api` ni `web` (DU-11) | Comando local; nunca `api` ni `web` |

### 13.4 Lo que no pueden hacer los proveedores

- Ser llamados desde `themis.research`, `apps/web` o una ruta del proceso `api` (AC28-36).
- Escribir en el dominio B o leerlo.
- Recibir texto de búsqueda de un participante o de un usuario.
- Admitir personas naturales o columnas fuera del contrato.

## 14. Transición entre proveedores sin cambiar MNEMOSYNE (revisión 2)

### 14.1 Frontera estable

MNEMOSYNE solo depende de dos cosas, ambas independientes del proveedor:

1. **El formato de la instantánea** `SYN-UED-SEL`, con su propia versión de formato (DU-10). Una campaña solo admite versiones de formato conocidas; una desconocida hace fallar la apertura (AC28-40).
2. **Las listas de códigos de V18 y V20**, que pertenecen al diccionario de MNEMOSYNE. Un proveedor nunca las cambia; solo HERMES ajusta su tabla de correspondencia hacia ellas.

Cambiar de P1 a P2, de P2 a P3 o de una institución a otra **no cambia ninguna de las dos**.

### 14.2 Procedimiento

| Paso | Acción | Efecto sobre campañas |
|---|---|---|
| 1 | Registrar el proveedor nuevo con su descriptor, contrato y tabla de correspondencia | Ninguno |
| 2 | Importación **en sombra**: el proveedor nuevo produce sus `SourceRelease` sin entrar en la precedencia vigente | Ninguno |
| 3 | Comparación con **recuentos agregados**: cobertura, rechazos por motivo, conflictos y cambios de grupo V18 o V20. Nunca listados por organización (AC28-38) | Ninguno |
| 4 | Decisión del responsable y nuevo conjunto de precedencia | Ninguno |
| 5 | Nueva `CatalogRelease` y nueva instantánea | **Solo campañas nuevas** |
| 6 | Vuelta atrás, si hace falta: el conjunto de precedencia anterior reproduce la versión anterior (AC28-39) | Ninguno |

### 14.3 Instantáneas anteriores

- Las instantáneas liberadas son **inmutables**. Se conservan con su huella mientras lo exija la reproducibilidad de sus campañas, con el plazo que fije D-24.
- Una campaña anterior sigue apuntando a su instantánea, que no se regenera ni se reescribe.
- Si una fuente revoca su licencia, se suspenden sus importaciones nuevas. Qué se hace con las versiones e instantáneas ya liberadas lo decide la revisión jurídica (D-26, D-24); el diseño no presume que puedan conservarse ni que deban borrarse (AC28-41).
- Cada campaña registra, junto a la instantánea, la versión de la tabla de correspondencia, para documentar la comparabilidad entre campañas.

## 15. Evaluación de una futura API propia de HERMES (revisión 2)

| Nivel | Qué es | Estado | Condiciones |
|---|---|---|---|
| **Servicios internos en proceso** | Funciones de HERMES llamadas por DIKE dentro del monolito | Patrón vigente (ADR-0001) | Sin cambios |
| **API interna de administración** | Rutas autenticadas `/v1/admin/sources` y `/v1/admin/imports` (HER-01, HER-02) | Existente | El UED podría añadir rutas de administración del mismo tipo, autenticadas, con ámbito y con su prueba negativa (ADR-0014), en un incremento autorizado |
| **Directorio para usuarios del dominio A** | La búsqueda de DIK-03, con sesión | Existente con `SYN-DIRECTORY` | Fuentes reales solo tras la Puerta B. Las consultas de un usuario revelan con qué empleador tiene un caso, así que siguen sin registros de consulta |
| **Instantánea del selector** | Archivo estático público, sin datos personales | Diseñado (§6.2) | La única salida pública prevista |
| **API pública de consulta del directorio** | Servicio abierto de búsqueda de organizaciones | **No prevista** (DU-13) | Ver abajo |

**Por qué no se prevé una API pública:**

- **Redistribución:** republicaría datos de terceros. Algunas fuentes no declaran licencia, y otras se reservan los derechos.
- **Privacidad de quien consulta:** cada consulta revela un interés por un empleador.
- **Abuso:** facilitaría la extracción masiva, los perfiles y las clasificaciones de empresas (AGENTS.md §4.8).
- **Exactitud:** la información queda desfasada respecto de la fuente oficial.
- **Infraestructura:** exigiría disponibilidad, límites de abuso y la seguridad de un servicio expuesto, fuera del alcance del MVP.

**Si alguna vez se propusiera**, requeriría:

- un ADR propio;
- autorización de las fuentes para redistribuir;
- revisión jurídica (D-26) y evaluación de impacto;
- ausencia de registros de consulta;
- límites de abuso;
- ninguna clasificación ni puntuación de organizaciones;
- separación completa de las rutas internas y de los dominios A y B;
- autorización expresa del responsable.

## 16. Alcance mínimo propuesto para HER-08 (pendiente de aprobación)

**Actualización:** el responsable autorizó este alcance y está implementado con datos sintéticos, sin cierre técnico ([registro de HER-08](HERMES-HER-08-RECORD.md)). El texto siguiente se conserva como la propuesta aprobada.

**Objetivo:** demostrar con datos sintéticos que la interfaz de proveedores, el modelo canónico y el proceso común funcionan, sin base de datos, red, rutas ni selector.

**Incluye:**

1. Paquete Python puro `themis.hermes.ued` (biblioteca estándar; sin dependencias nuevas), sin importar `themis.research` ni ser importado por él.
2. Modelo canónico `UED-CANON v1` y descriptor de proveedor.
3. Contratos de dos fuentes sintéticas, `SYN-TAX` y `SYN-SOC`, con columnas admitidas y descartadas, incluida una columna `representante_legal_SINTETICO` descartada sin leer.
4. Proveedor P1 de archivo local (CSV sintético) y un proveedor de prueba que falla a mitad de la entrega, para comprobar el todo o nada.
5. Proceso común:
   - validación y canonicalización del identificador;
   - normalización compartida, con su vector de pruebas;
   - rechazo de clases naturales o desconocidas;
   - duplicados en la misma versión;
   - correspondencia por identificador exacto;
   - afirmaciones con conflictos;
   - recuentos de rechazo sin valores;
   - tabla de correspondencia sintética hacia grupos provisionales de V18 y V20.
6. **Salida en archivos:** una `CatalogRelease` sintética (registros canónicos y manifiesto con huella), reproducible byte a byte.
7. **Pruebas:**
   - AC28-01 a AC28-12;
   - AC28-30, AC28-31, AC28-34 y AC28-35;
   - prueba de arquitectura de no importación desde `themis.research` y `apps/web`;
   - Ruff y mypy estricto.

**Excluye:**

- esquema, migración y base de datos;
- P2 y P3, incluso simulados;
- instantánea del selector y selector;
- fuentes reales y red externa;
- rutas HTTP;
- cambios en DIK-03, en `companies` o en el catálogo `SYN-DIRECTORY`;
- cambios en MNEMOSYNE o en el dominio B;
- DEV y DEMO.

**Requiere antes:**

- aceptación de ADR-0028, al menos de D28-01 a D28-06 y de D28-12 a D28-14;
- decisión del responsable sobre D-32 y D-37;
- autorización expresa de HER-08.

**Verificación:** solo pruebas unitarias en la imagen `themis-api:test`, sin PostgreSQL.

**Documentación en el mismo cambio:** BACKLOG, TRACEABILITY-MATRIX y TEST-PLAN. No cambian DATA-MODEL ni API-SPEC, porque no hay esquema ni rutas.
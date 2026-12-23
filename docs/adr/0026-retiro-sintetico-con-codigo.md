# ADR-0026: Retiro sintético con código, registro de publicaciones y auditoría conjunta con retiros (MNE-11)

- **Estado:** **Aceptado exclusivamente para R0/S0** (024-E.10.8, [acta de cierre de MNE-11](../MNEMOSYNE-MNE-11-CLOSURE.md)), con el límite de dos publicaciones por campaña (D11-10), tras el cotejo independiente favorable 024-E.10.7. Propuesto en 024-E.9. No autoriza R1, datos reales, HER-07, el selector de empleador, tres o más publicaciones por campaña ni publicación de producción alguna.
- **Alcance reducido (024-E.10.6):** tras el hallazgo bloqueante B-1 de la verificación 024-E.10.5, el responsable autorizó restringir MNE-11 a **dos publicaciones como máximo por campaña** en R0/S0 (D11-10). Las tres o más publicaciones **no están habilitadas ni acreditadas**.
- **Ámbito:** exclusivamente R0/S0 y datos sintéticos. Puertas B y B-R cerradas.
- **Fecha:** 2026-12-20.
- **Decisores:** Ing. Jorge Andrés Urgilés (responsable). Redactado con asistencia de IA.
- **Requisitos relacionados:** RF-31, RF-38; RNF-17, RNF-19; RB-21; PA-20, PA-22; ERS §1 (vínculo seudónimo del código); OV-07-09 y OV-07-12; D-19; limitaciones LIM-M10-1 y LIM-M10-2 del [acta de cierre de MNE-10](../MNEMOSYNE-MNE-10-CLOSURE.md).
- **Relación con otros ADR:** desarrolla [ADR-0021](0021-almacenamiento-cientifico-independiente.md) §8 (código, diario, operación de retiro) sin editarlo. **Sustituye parcialmente**, sin editar su texto aceptado:
  - a [ADR-0023](0023-importacion-atomica-lotes-canal-c.md) §5: cada fila admitida de un lote lleva la huella de su código (D11-03);
  - a [ADR-0024](0024-analisis-descriptivo-instantaneas-supresion.md) D9-02: `snapshot.freeze` se niega mientras haya retiros solicitados sin aplicar (D11-05) y desaparece la regla sobre objetos en el esquema `withdrawal`, cuya revisión ADR-0024 trasladó a MNE-11;
  - a [ADR-0025](0025-reconstruccion-intervalos-publicaciones-sucesivas.md) D10-07: la auditoría conjunta admite retiros entre publicaciones y certifica de nuevo los grupos entre publicaciones anteriores (D11-07), y la declaración de instantáneas no publicadas se sustituye por el registro (D11-06).

  Respeta ADR-0008, ADR-0010, ADR-0013 y ADR-0022. Ninguna dependencia ni extensión nueva: solo biblioteca estándar (`secrets`, `hashlib`, `fcntl`).

## Contexto

En 024-E.8 el responsable aceptó, solo para el entorno sintético:
- **D-19:** retiro con un código aleatorio (variante A del consentimiento S0 v0.1 §1, con sus marcadores pendientes);
- un retiro posterior a un congelamiento excluye la respuesta de las instantáneas futuras y **no** altera los agregados ya publicados (RB-21); las sales de las instantáneas se conservan;
- controles contra el abuso y la reutilización de códigos;
- un registro inmutable de publicaciones (LIM-M10-2);
- protección estadística frente a la divulgación por retiros y publicaciones sucesivas (LIM-M10-1 y su extensión a los retiros).

Hasta MNE-10, `admission.admit` no generaba códigos, `snapshot.freeze` se negaba ante cualquier objeto del esquema `withdrawal` y la auditoría conjunta exigía instantáneas anidadas (sin retiros).

## Decisión

### D11-01. Código de retiro (`domain/withdrawal_codes.py`)
- Formato `SYN-RET-` + 8 grupos de 4 dígitos hexadecimales (128 bits de `secrets`) + 1 grupo de control de 16 bits (primeros 4 hexadecimales de `sha256` del cuerpo). El prefijo `SYN` marca el código como sintético (RB-14).
- `canonical_code` acepta mayúsculas, espacios, guiones y la omisión del prefijo, y rechaza localmente un código con el grupo de control erróneo (`malformed`). Así un error de tecleo nunca llega a la base ni cuenta como intento fallido.
- Solo `code_digest = sha256(código ASCII canónico)` cruza la frontera de la base (ADR-0021 §8.1). El código no se registra, no se guarda y no aparece en registros.

### D11-02. Canal A
- Cada intento de envío genera un código nuevo; su huella viaja con el envío. El código se devuelve **una sola vez**, solo si ese intento guardó la respuesta (`admitted`). Un reintento que encuentra la respuesta ya guardada recibe `duplicate` sin código (limitación declarada: quien pierde la primera confirmación no recupera el código).
- `admission.admit` pasa a tener 7 parámetros (el 7.º, la huella). Sin huella de 32 bytes, o con una huella ya registrada, el resultado es `invalid` (CNT-09) y no se guarda nada. La respuesta y su código se guardan en la misma transacción o ninguno.
- `POST /v1/research/s0/withdrawals` (anónima, same-origin, mismas protecciones que el envío) responde `received` exista o no el código, se haya pedido ya o se haya aplicado ya; `malformed` si la forma o el control fallan; `throttled` si se superó el límite global. Es independiente del estado de la campaña.
- La web muestra el código en la confirmación y ofrece `/research/retiro`. El código solo viaja en el cuerpo de una solicitud same-origin; ni cookies ni almacenamiento del navegador ni URL.

### D11-03. Canal C
- `validate_content` asigna un código por K02 distinto (las copias idénticas comparten el código); cada fila lleva `withdrawal_digest`.
- `admission.admit_batch` exige la huella en cada fila, la registra para las filas nuevas y devuelve `coded_digests`. Una huella ya registrada es un rechazo de contenido.
- `import_batch` entrega los códigos de las filas admitidas **dentro** de la transacción, antes de confirmarla: si la entrega falla, no se admite nada. El comando local exige `--codes-out`, un archivo nuevo (`fila,codigo_retiro`) que nunca se sobrescribe; un desacuerdo entre los códigos entregados y los registrados (`CodesMismatch`) revierte la importación.

### D11-04. Solicitud y aplicación (ADR-0021 §8.3)
- `withdrawal.request(huella)` (research_app): bloquea la fila de la campaña, marca `requested` y responde `received`. Un código desconocido suma un fallo al cubo horario global `withdrawal.failed_attempts` (sin IP, dispositivo, código ni persona). Con 100 fallos en la hora, **toda** solicitud responde `throttled` antes de buscar el código.
- `withdrawal.pending()` (research_operator) devuelve `sha256(response_id)`, nunca K01. `withdrawal.apply(huella, secuencia)` (research_operator), en una transacción:
  - borra la respuesta y, en cascada, su código;
  - incrementa CNT-10 sin modificar `C_g` (CNT-06);
  - registra la secuencia en `withdrawal.applied_entries` (inmutable) y el evento `apply_withdrawal`.

  Devuelve `already_applied` si la secuencia ya está aplicada y la respuesta no existe, y `absent` si no hay respuesta. Falla si la secuencia ya está aplicada a otra respuesta (un segundo diario sobre la misma base) o si el retiro no fue solicitado.
- **Comando del operador** `scripts/research/withdraw.py` (servicio de un solo uso `research-withdraw`, perfil `withdraw`): el único, junto con su auxiliar, que monta el volumen del diario. Sin capacidades, de solo lectura y sin nuevos privilegios; usa `root` solo para escribir en el diario que creó el auxiliar.
  1. Reconcilia primero las intenciones abiertas.
  2. Para cada retiro pendiente: intención en el diario (con `flock`, cadena verificada antes de cada escritura y `fsync`), aplicación en la base y `applied` en el diario.
  3. Si un retiro pendiente ya figura en el diario (por ejemplo, tras una restauración no verificada), falla cerrado sin borrar nada.

  Imprime solo recuentos.

### D11-05. Congelamiento
`snapshot.freeze` se niega mientras la campaña tenga retiros solicitados sin aplicar. Así cada instantánea excluye todo retiro solicitado antes de ella y cumple `CNT-06 = filas + CNT-10`. Las instantáneas ya congeladas, sus filas y sus sales **no cambian** con un retiro posterior (D-19 en 024-E.8; RB-21). La nueva revisión `r0004_withdrawal` queda en el encabezado de las instantáneas nuevas.

### D11-06. Registro inmutable de publicaciones (LIM-M10-2)
- `snapshot.publications` guarda, por instantánea publicada: campaña, posición, huellas del JSON y del Markdown, huellas de las publicaciones previas (en orden), fecha y actor. Es inmutable y el analista solo puede leerla.
- `snapshot.record_publication` (solo research_analyst) acepta la publicación solo si `previous` coincide exactamente, en orden, con todas las publicaciones registradas de la campaña. Bloquea la campaña, de modo que dos publicaciones no compiten.
- `analyse_snapshot.py analyse` toma las publicaciones previas **del registro**: hay que aportar exactamente sus documentos. Desaparece `--unpublished`: lo no registrado no se publicó.
- `analyse_snapshot.py publish` registra solo lo verificado. Reproduce byte a byte el documento desde la instantánea congelada, con el protocolo, el prerregistro y el umbral que declara su manifiesto y con la auditoría conjunta de todas las publicaciones registradas, y exige que el Markdown sea el derivado. Si algo no coincide, no se registra nada.

### D11-07. Auditoría conjunta con retiros (protocolo §15.2, PA-20; LIM-M10-1)
Sin retiros entre dos publicaciones se conserva el modelo de MNE-10 (`clave = previa + diff`). Con retiros, para cada recuento por filas:
- `previa = stay + wd` y `actual = stay + add`;
- `wd` (respuestas retiradas) satisface todas las relaciones de la publicación previa, porque se cumplen fila a fila y, por tanto, sobre cualquier subconjunto. Por diferencia, también las satisfacen `stay` y `add`;
- los contadores solo crecen (`clave = previa + diff`). Además, por versión: `diff CNT-10 = wd(n) + tr` y `diff CNT-06 = add(n) + tr`, con `tr` las respuestas admitidas y retiradas entre ambas;
- las celdas `wd` y `add` con `0 < n < k` son **sensibles**: ninguna puede aislarse por diferencia, salvo N_val y `M01a=v|n`, que ya publican los contadores. `stay` queda oculta, pero no es sensible: no forma un grupo propio.

Además, cada publicación previa se importa con **todo** su libro: sus celdas propias como `prev{i}#…` y sus celdas entre publicaciones anteriores como `{tipo}{a}_{i}#…`, todavía sensibles. Así los grupos entre cualquier par de publicaciones anteriores se certifican de nuevo frente a la actual. Este diseño para tres o más publicaciones **no resuelve LIM-M10-1** y queda inhabilitado por D11-10 (hallazgo B-1). Las trazas previas se calculan una sola vez y se reutilizan (coste lineal, no exponencial). Antes de reproducir nada, una comprobación barata exige que, por versión, las respuestas que salen queden cubiertas por el aumento de CNT-10 y las que entran por el de CNT-06.

Se conservan el fallo cerrado y el presupuesto `MAX_AUDIT_WORK`: si no se puede certificar, no se publica. Sin retiros, el formato del documento, `ANALYSIS_VERSION` y las huellas de `check_analysis` no cambian.

### D11-08. Esquema `r0004_withdrawal`
- Precondiciones: revisión exacta `r0003_snapshots`, solo `plpgsql` y el esquema reservado `withdrawal` vacío.
- Acciones de auditoría nuevas: `apply_withdrawal` y `record_publication`.
- `CHECK` de revisión de instantáneas: `r0003_snapshots` o `r0004_withdrawal`.
- Las respuestas anteriores a r0004 no tienen código y no pueden retirarse por este mecanismo (solo afecta a perfiles sintéticos desechables).
- Sin bajada: la reversión es la restauración de un respaldo previo (PRH-6).

### D11-09. Certificados de la auditoría conjunta con retiros (024-E.10.2)
En 024-E.10 la auditoría conjunta de 120 → 116 + 20 respuestas superó 38 min de CPU sin terminar: la búsqueda genérica de INT-1 (`_extreme` y `_simplex`) sobre el libro conjunto (unas 10 000 celdas ocultas y 14 000 relaciones) costaba de 2 a 103 s por llamada, con miles de llamadas. Con retiros, el libro conjunto se certifica así:
- **Solo candidatos verificados.** Sobre el libro conjunto no hay búsqueda genérica (`intervals(..., search=False)`). Cada candidato se comprueba de forma exacta (`_Checker`): cada parte satisface todas las relaciones que toca, con cambios enteros de celdas registradas; la suma deja toda celda no negativa, y en cada ronda solo mueve celdas ocultas. Un candidato es solo una propuesta: su procedencia no afecta a la garantía.
- **Procedencia de los candidatos** (`report.py`):
  - *reetiquetado* de cada par con retiros (`stay = 0`, `wd = previa`, `add = actual`, con los contadores que siguen, `_Completion`);
  - *elevación* de los certificados de la última publicación previa (`wd` absorbe el cambio);
  - *elevación* de los certificados hallados en el **sub-libro propio** de la publicación actual (sus relaciones solas, unos miles de celdas), con `add` o `diff` absorbiendo el cambio, con y sin reetiquetado;
  - para un grupo retirado cuya celda previa no tiene certificado: búsqueda en el libro aislado de la publicación de origen. Desde la tercera publicación, el punto se eleva en cadena a través de los libros intermedios (`lift_from`), y en un libro previo que sea a su vez conjunto solo certifican los candidatos de su propio proponente verificados contra él (`Certifier`), sin búsqueda;
  - candidatos verificados de la auditoría previa que mueven celdas de publicaciones anteriores (`Suppression.certified`);
  - *por filas* (`_Lifter.by_rows`), a partir de las respuestas de la publicación previa, porque cada grupo de filas cumple todas las relaciones fila a fila:
    - *reetiquetado parcial:* hasta k respuestas presentes en ambas, en la base del grupo, se toman como retiradas y vueltas a añadir;
    - *intercambio:* una respuesta retirada y otra presente en ambas se intercambian; absorbe el grupo añadido o, si este no puede, el recuento actual, lo que solo es utilizable una vez oculto. Cuando absorbe el recuento actual, el grupo añadido (o `diff`) de cada uno de los demás pares lo sigue (024-E.10.3);
    - *intercambio combinado* (024-E.10.3): todas las respuestas retiradas de la base, a la vez, cada una con una respuesta distinta de fuera de ella, para que el grupo retirado alcance su valor mínimo; un intercambio simple solo lo baja en 1.
  - *intercambio de historia* (`_Lifter.swaps`, 024-E.10.3): una respuesta retirada y otra presente intercambian su presencia en todas las publicaciones. El resultado es otro conjunto de las mismas respuestas válidas. Cada recuento cambia según la pertenencia de las dos respuestas, evaluada con las **definiciones de cada publicación** (`Ledger.definitions`), porque una definición puede depender de los datos (las categorías restantes de T-13). Los grupos `stay` y `wd` siguen las definiciones de la publicación anterior del par, y `add` y `diff` se obtienen por diferencia;
  - *recodificación dentro del grupo retirado* (`_Lifter._recodes`, 024-E.10.3): la respuesta retirada se cuenta, solo en `wd`, como la misma respuesta con una variable cambiada a un valor que tiene una respuesta presente. `stay` y `add` lo absorben (`wd + v − w`, `stay − v + w`, `add + v − w`), así que no se mueve ningún recuento publicado. Se eligen los valores que respetan el margen restante de `stay` y `add`. Conserva las celdas raras de la respuesta, que las identidades pueden fijar a cero en otra publicación por una coincidencia de la muestra.
- **Cotas exactas para no buscar en vano.** Si el programa lineal del sub-libro propio alcanza el óptimo en ambos sentidos con anchura menor que `k` (`Interval.bounded`), o si su máximo entero (`Interval.ceiling`) es menor que `k` para la base de un grupo (`add ≤ actual`, `wd ≤ previa`), la celda queda estrecha sin búsqueda: una cota válida sobre un subconjunto de las relaciones lo es sobre todas.
- **Dirección segura.** Una celda que ningún candidato verificado certifica se trata como estrecha y se amplía la supresión:
  - primero, el conjunto más pequeño de celdas visibles cuya supresión permite que un candidato verificado la ensanche hasta k (`_completing`), nunca protegidas, conocidas ni constantes;
  - si no lo hay, la celda más cercana en el grafo de relaciones (`_nearest`). Si la capa más cercana solo contiene celdas protegidas (N_val), se pasa a la siguiente: suprimir una protegida no publica nada, así que esto solo cambia auditorías que, de otro modo, fallarían cerradas.
- **Sin retiros no cambia nada:** sin candidatos ni proponente se conserva la llamada de MNE-10. Las diferencias sin retiros siguen siendo sensibles para `diff < k`, incluido el 0 (ADR-0025). Los grupos con retiros lo son para `0 < n < k` (D11-07). Son idénticas a MNE-10 las huellas de `check_analysis.py` y el documento conjunto del caso sucesivo 300 → 433.

Se conservan el fallo cerrado, el determinismo y el presupuesto `MAX_AUDIT_WORK`. La comprobación independiente (`check_disclosure.py`) no usa el motor: reconstruye el libro del atacante y verifica cada certificado.

### D11-10. Dos publicaciones como máximo por campaña (024-E.10.6, R0/S0)

**Motivo (hallazgo B-1, 024-E.10.5).** Con tres publicaciones a < b < c, los grupos de retiro se definen por diferencia de multiconjuntos (D11-07). Para cada tipo de respuesta, (p_a − p_c)⁺ ≤ (p_a − p_b)⁺ + (p_b − p_c)⁺. Sumado sobre las filas de cada recuento, resulta una desigualdad lineal que cualquiera puede deducir de las reglas publicadas:

**D = wd(a,b) + wd(b,c) − wd(a,c) ≥ 0**, que equivale a `add(a,c) ≤ add(a,b) + add(b,c)`.

D no es una celda del libro, así que ni el motor (`_Checker`) ni `check_disclosure.py` exigen su no negatividad. En `SuccessiveWithdrawalTest` (150, 176 y 203 respuestas), 1 600 certificados INT-1 la incumplían, y 41 celdas se quedaban sin certificado admisible de anchura k. Entre ellas estaban los grupos de §2.4 del registro de implementación (`V03=act_g06`, `V09=p5|V05|unk`). No se demostró una reconstrucción por debajo de k, pero INT-1 no queda acreditado. Con dos publicaciones el problema no existe: `stay`, `wd` y `add` son celdas no negativas.

**Decisión.** En R0/S0 cada campaña tiene **como máximo dos publicaciones distintas**. Se aplica en tres niveles independientes, y en todos se rechaza la tercera sin salida y sin alterar las publicaciones previas:
- **Motor:** `analyse_traced` rechaza cualquier análisis con dos o más publicaciones previas (`MAX_PUBLICATIONS`, `TOO_MANY_PUBLICATIONS`). Lo hace antes de validar, reproducir o escribir nada, también con trazas previas suministradas.
- **Comandos:** `analyse_snapshot.py analyse` y `publish` se detienen si la campaña ya tiene dos publicaciones registradas. Lo comprueban antes de analizar, salen con código 1 y no escriben ninguna salida.
- **Registro** (`r0004_withdrawal`, 02_publications.sql):
  - `snapshot.record_publication` rechaza la tercera bajo el bloqueo de la campaña;
  - `CHECK (position BETWEEN 1 AND 2)`, junto con `UNIQUE (campaign, position)`, impide una tercera fila aunque se omita la función, incluidas las inserciones concurrentes.

  Se modifica r0004, sin crear una revisión nueva: r0004 no está integrada en `main` y solo se ha aplicado en perfiles desechables.

**Se conserva sin habilitar** el código de la auditoría conjunta con tres o más publicaciones: la elevación en cadena, `Certifier` sobre libros conjuntos previos y los grupos `{tipo}{a}_{b}`. Con D11-10 es inalcanzable. Las publicaciones con una o dos publicaciones no cambian: ni los documentos, ni `ANALYSIS_VERSION`, ni las huellas de `check_analysis.py`.

**Pendiente antes de habilitar tres o más publicaciones** (requiere autorización expresa y una nueva verificación independiente):
1. registrar, para cada terna a < b < c y cada recuento, una celda oculta y no sensible D con la relación `wd(a,b) + wd(b,c) = wd(a,c) + D` (wd = 0 en un par sin retiros), en el motor y en `check_disclosure.py`;
2. añadir una mutación del verificador que suprima D;
3. volver a ejecutar las cadenas de tres publicaciones.

Hasta entonces, LIM-M10-1 sigue abierta para tres o más publicaciones.


## Consecuencias

- Se cumple PA-22 en el entorno sintético: el código localiza la respuesta y nada más. El vínculo seudónimo `code_digest → response_id` desaparece con la respuesta.
- La restauración reaplica el diario como en HER-04. El borrado en cascada elimina también el código. La restauración no repone `applied_entries`: un retiro reaplicado responde `absent` si se reconcilia de nuevo.
- **Riesgos residuales (R0/S0), de resolución obligatoria antes de R1:**
  - **RR-M11-1:** las filas de las instantáneas ya congeladas conservan copias no agregadas (sin K01 y con orden salado) de respuestas retiradas después. Es lo que se decidió para el entorno sintético. Para R1 requiere revisión jurídica (ADR-0021 §8.3, «derivados no agregados») y una regla de conservación.
  - **RR-M11-2:** el límite global de solicitudes fallidas permite que un tercero bloquee los retiros durante una hora (denegación de servicio sin divulgación). Es aceptable en R0; R1 requiere otro control.
  - **RR-M11-3:** quien pierde la primera confirmación no recupera el código (D11-02).
  - **RR-M11-4:** el canal y el plazo del retiro, y el tratamiento de los respaldos, siguen como marcadores del consentimiento (sin aprobación jurídica ni ética).
  - **RR-M11-5:** la auditoría conjunta con retiros es heurística como en MNE-10: puede suprimir más de lo necesario o no publicar, nunca publicar menos protegido. INT-1 se verifica sobre el sistema lineal del atacante. No exige que las soluciones correspondan a conjuntos de respuestas reales, y la recodificación de D11-09 no lo hace. Un atacante que razone sobre respuestas completas no está modelado.
  - **RR-M11-6 (B-1):** tres o más publicaciones por campaña siguen sin habilitar ni acreditar hasta cumplir lo pendiente de D11-10 (desigualdad D ≥ 0).
  - **RR-M11-7:** la base solo comprueba las huellas y su orden en `record_publication`. La reproducción y la auditoría las hace el comando del analista (`publish`), así que la base confía en ese comando.
  - **RR-M11-8:** los disparadores de inmutabilidad de `snapshot.publications` y `withdrawal.applied_entries` no cubren TRUNCATE. Solo el propietario puede ejecutarlo, como en r0001 a r0003.

## Alternativas consideradas

- **Recalcular las instantáneas congeladas tras un retiro:** descartada por D-19 (024-E.8). Cambiaría agregados publicados y abriría la divulgación por diferencia exacta.
- **Límite de intentos por IP o dispositivo:** descartado, porque identificaría a personas (OV-07-12).
- **Declarar las publicaciones a mano (MNE-10):** sustituido por el registro. Una declaración errónea anulaba la auditoría conjunta (LIM-M10-2).
- **Generar el código en SQL (`pgcrypto`):** descartado. AC-10 prohíbe extensiones y ADR-0021 §8.1 fija `secrets`.

# THEMIS — Complemento S0 v0.4: lotes del canal C y contadores de importación (PROP-CNT-03)

- **Identificador:** `MNE-S0-ADD-v0.4`.
- **Estado:** **BORRADOR, revisión 4** (T-01 a T-11 de 024-D.5 atendidos en 024-D.6.1), **para cotejo independiente de R-01 y R-02.** Redactado en PROMPT 024-D.2, remediado en 024-D.4 y ajustado en 024-D.6 (R-01, R-02 del dictamen 024-D.5). Cuando una sesión independiente coteje R-01 y R-02, queda autorizada su aceptación (024-D.6). Remediado en 024-D.4 (TRABAJO, 18-12-2026) por autorización expresa del Ing. Jorge Andrés Urgilés, tras el dictamen independiente 024-D.3 (comunicado por el responsable; no versionado). Forma parte del [paquete de revisión de HER-05](HERMES-HER-05-REVIEW-PACKAGE.md), junto con el [ADR-0023 propuesto](adr/0023-importacion-atomica-lotes-canal-c.md). **No rige** hasta que el responsable acepte su verificación.
- **Ámbito:** exclusivamente R0/S0 y datos sintéticos (`SYN`). **No congela el instrumento para R1**, no autoriza HER-05 y no acredita PA-16, PA-18 ni RF-33. Puertas B y B-R cerradas.
- **Naturaleza:** revisión metodológica de MNE-06 §8 exigida por ADR-0021 (anexo C.4). Al aceptarse, el **diccionario v0.4** (`SYN-DICT-v0.4`) estará formado por el diccionario v0.1, los apartados §1 y §2 del complemento S0 v0.2, los apartados §3 a §9 del complemento S0 v0.3 y los apartados §3 a §10 de este complemento.
  - **No es una versión nueva del instrumento ejecutable.** Ítems, códigos, saltos, textos visibles y huellas de `SYN-INSTR-S0-v0.2` no cambian.
  - Este complemento prevalece sobre el S0 v0.3 solo en lo relativo a lotes y a CNT-07 (en lotes), CNT-08, CNT-09 (filas), CNT-13, CNT-19 y CNT-20. MNE-05 prevalece sobre MNE-06 y sobre este complemento.
- **Documentos protegidos (no se modifican):** MNE-05 a MNE-08, los complementos S0 v0.2 y v0.3, ADR-0021, ADR-0022, las actas de aceptación y de cierre y el paquete verificado de HER-04 (manifiestos `0cc254c5…1d29`, 61/61, y `b425f871…2262`, 8/8).
- **Antecedentes:** ADR-0021 §7.6 y anexo C; ADR-0022 §6 y AC22-09; complemento S0 v0.3 §5, §6 (NC-03) y §11 (SYN-C3-26); [acta de cierre de HER-04](HERMES-HER-04-CLOSURE.md) §5, §7 y §8; informes 024-D.1 y 024-D.3 (no versionados).

## 1. Alcance y decisiones

### 1.1 Problemas que resuelve

| ID | Problema | Origen |
|---|---|---|
| PROP-CNT-03 | Unidad del rechazo de un lote por cierre | ADR-0021 §7.6; ADR-0022 AC22-09; S0 v0.3 NC-03 |
| LAG-02 | PA′-3 y PA′-4 exigen contar el evento agregado tras el cierre; sin contador de lotes, el canal C lo incumple | Protocolo §10.3 |
| CNT13-V | Casilla de versión de CNT-13 pendiente | ADR-0022 §6; S0 v0.3 §5 |
| LOT-INV | Atribución del rechazo de un lote inválido con importación atómica | 024-D.2 (DA-02, DA-03) |
| LOT-CONS | Consentimiento en el canal C | S0 v0.3 §4.1 |
| LOT-PREC | Precedencia entre reimportación, cierre, capacidad y validación | 024-D.2; PP-03 |
| LOT-INSP | Niveles de procesamiento del archivo y su relación con el cierre | 024-D.3, B-01 y B-02 |
| LOT-CH | Distinción por canal de las métricas de duplicados | 024-D.3; CP-17, PP-10 |

### 1.2 Decisiones del responsable

| ID | Decisión | Origen |
|---|---|---|
| DC4-01 | **Opción D:** CNT-19 es el contador exclusivo de lotes rechazados por cierre de campaña | 024-D.2 |
| DC4-02 | CNT-13 se mantiene para los lotes rechazados por capacidad | 024-D.2 |
| DC4-03 | Casilla residual de versión para CNT-13 y CNT-19 | 024-D.2 |
| DC4-04 | Estos contadores cuentan **intentos de importación**, no personas ni filas | 024-D.2 |
| DC4-05 | No se conservan huellas de lotes rechazados | 024-D.2 |
| DC4-06 | No se interpretan las respuestas de un lote cuando prevalece el cierre | 024-D.2; precisado en 024-D.4 (§3.2) |
| DC4-07 | Concurrencia provisional hasta ratificar PP-03 | 024-D.2 |
| DC4-08 | Se preservan `C_g` y los denominadores científicos | 024-D.2 |
| DC4-09 | **Comprobación previa de capacidad sin contabilización**, con el mismo bloqueo; la decisión y los incrementos corresponden solo a `admit_batch()` (B-01) | 024-D.4 |
| DC4-10 | **Se distingue la lectura de bytes para la integridad de la interpretación de respuestas**, armonizada con LIM-01 (B-02) | 024-D.4 |
| DC4-11 | Las simulaciones no incrementan contadores | 024-D.4 |
| DC4-12 | CP-17 y PP-10 **no se ratifican**; se documenta la necesidad de distinguir canales en las métricas de duplicados y se preserva la deduplicación entre canales | 024-D.4 |
| DA-02, DA-04, DA-05 | Importación atómica; consentimiento explícito por fila sin imputación; idempotencia de lotes admitidos (decisiones arquitectónicas con efecto metodológico) | 024-D.2 |

**Propuestas consideradas favorablemente por el responsable (024-D.3), pendientes de aceptación formal:** CNT-20, importación atómica, reimportación idempotente antes del cierre, orden estructura → capacidad → contenido, consentimiento explícito, prohibición de K01, traslado de CNT-08 y límite de 2 MiB. Se mantienen con la marca **[propuesta]**.

**Otras propuestas identificadas expresamente (T-02, 024-D.6.1):** PL-05 (una sola versión por lote), PL-10 (K03 reducida a la huella del archivo), E-08 (conflicto de K02 y K02 no ASCII), NC-03′ (lotes con la campaña sin abrir o en pausa, sin contador), NC-07 (manifiesto rechazado, sin contador), NC-08 (reimportación sin contador) y el literal exacto `yes` de `consent_affirmed` (PL-C3). Ninguna procede de un documento cerrado; todas llevan la marca **[propuesta]** y se aceptan o rechazan con P-C4-02.

## 2. Fundamento en los documentos cerrados

- **PA′-3 y PA′-4:** tras el cierre, todo envío se rechaza sin almacenamiento sustantivo y «solo se cuenta el evento agregado» (LAG-02).
- **PA′-5:** el lote cuyas **filas únicas** exceden `500 − C_g` se rechaza completo. La unidad de rechazo por capacidad ya es el lote (CNT-13, diccionario §8).
- **§12.3 y §10.3:** contadores agregados, por versión, sin marca temporal y sin vínculo con las respuestas; distinguen envíos rechazados por cierre y lotes rechazados por capacidad.
- **RL-07 (OV-06-07):** duplicados técnicos por clave de envío o por huella de lote y posición; se conserva una copia.
- **RF-33 y PA-18:** columnas identificativas o fuera del diccionario rechazan el lote; reimportar es idempotente; errores sin valores; simulación previa.
- **RF-31 y RL-01:** sin consentimiento afirmativo de la versión vigente no se guarda nada.
- **ADR-0022 §1.5:** atribución invariante respecto de la capa que detecta el defecto.

## 3. Unidades, niveles de procesamiento y canales

### 3.1 Unidades

| ID | Regla |
|---|---|
| PL-01 | **Un lote es un intento de importación** de un archivo sintético con manifiesto, dirigido a una campaña. CNT-13, CNT-19 y CNT-20 cuentan **lotes**, nunca filas ni personas (DC4-04). Los tres tienen la misma unidad, el mismo momento de incremento (la decisión de `admit_batch()`) y la misma regla de versión (PL-06). |
| PL-02 **[propuesta]** | **Una fila de un lote es un envío exportado** del canal C, con su propia K02. Solo por eso CNT-06 y CNT-07 aumentan **por fila** cuando el lote se **admite**. Ningún contador de rechazo de lotes aumenta por fila. |
| PL-03 **[propuesta]** | **CNT-20 `batches_rejected_invalid`:** lote rechazado completo por errores de validación (§5.3). Unidad: lote. |
| PL-04 **[propuesta]** | CNT-09 y CNT-16 **no aumentan por filas de lotes**. La rama «fila» de CNT-09 no se activa en S0 porque la importación es atómica. CNT-16 sigue siendo exclusivo de envíos individuales. |
| PL-05 **[propuesta]** | **Un lote tiene una sola versión del instrumento**, declarada en su manifiesto. Una fila con otra M01a invalida el lote. |
| PL-06 | **Versión de CNT-13, CNT-19 y CNT-20:** AV-01 a AV-04 y AV-08 (S0 v0.3) aplicados a la versión declarada en el manifiesto; no reconocida → casilla residual. El valor no reconocido no se almacena, no se registra ni se devuelve. |
| PL-07 | CNT-06 nunca usa la casilla residual. CNT-07 de un lote admitido se registra en la versión del lote, siempre reconocida y admitida. |

### 3.2 Niveles de procesamiento del archivo (DC4-06, DC4-10)

| Nivel | Qué se hace | Qué no se hace |
|---|---|---|
| **N0 · Integridad** | Leer los bytes para calcular su huella SHA-256 y su tamaño; leer y validar el manifiesto | Ni decodificar ni separar el CSV |
| **N1 · Estructura** | Decodificar UTF-8, separar el CSV, comparar la cabecera con la lista de permitidas, contar filas y campos por fila | Ni conservar ni interpretar el contenido de las celdas |
| **N2 · Clave técnica** | Extraer la columna K02 y calcular la huella de cada K02 | Interpretar otras columnas |
| **N3 · Interpretación** | Leer M01a, M01b, `consent_affirmed` y las variables; validar RL-01, RL-03, RL-04 y RL-07 | — |

- **Calcular la huella del archivo (N0) no es interpretar respuestas.** Es necesario para la idempotencia (PL-08) y no revela contenido: la huella solo se conserva si el lote se admite (DC4-05).
- **Garantía DC4-06 (normativa):** si la comprobación previa bajo bloqueo determina que prevalece el cierre o el estado de la campaña (L1 a L6), el archivo **no pasa de N0**.
- **Causas de L7 evaluables en N0 (R-01, 024-D.6):** la versión no admitida (E-01) y el código de lote ya usado (E-04) se deciden con datos del manifiesto, sin abrir el CSV. La comprobación previa recibe para ello la versión y el código de lote; si aplican, el archivo **no pasa de N0** y el lote cuenta en CNT-20.
- **Garantía DC4-09 (normativa):** si la comprobación previa de capacidad determina que el lote no cabe, el archivo **no pasa de N2**.
- **LIM-01 (provisional, DC4-07):** con el bloqueo retenido en una única transacción, solo el paso del tiempo puede cambiar el veredicto entre la comprobación previa y la decisión. Si la campaña vence en ese intervalo, el lote puede haber llegado a N3 y se cuenta en CNT-19; nada se guarda. LIM-01 queda acotado por la duración máxima de la transacción (§5.5) y se ratificará o corregirá con PP-03.

### 3.3 Canales y deduplicación

| ID | Regla |
|---|---|
| PL-CH1 | **La deduplicación entre canales se preserva:** una K02 admitida por cualquier canal hace duplicada la misma K02 en el otro. Un envío individual con una K02 ya admitida por un lote cuenta en CNT-07 (vía individual); una fila de lote con una K02 ya admitida individualmente se descarta y cuenta en CNT-07 si el lote se admite. |
| PL-CH2 | **Distinción de canal sin contador nuevo:** por campaña y versión, `CNT-06(C) = Σ admitted_rows` y `CNT-07(C) = Σ duplicate_rows` de los lotes admitidos; la parte del canal A se obtiene por diferencia. Es exacta porque los incrementos de un lote y su registro se confirman en la misma transacción (IB-07 de ADR-0023). |
| PL-CH3 | **CP-17 y PP-10 no se ratifican** (DC4-12). Toda métrica futura de duplicados para PA′-11 debe calcularse **por canal**, porque los duplicados de un lote reflejan la preparación del archivo por el operador y no el comportamiento de las personas. Esta es una condición de diseño para CP-17, no un umbral. |

## 4. Contadores nuevos y modificados

| ID | Código | Evento | Unidad | Regla de incremento | Casilla residual | Afecta a `C_g` |
|---|---|---|---|---|---|---|
| CNT-13 (modificado) | `batches_rejected_capacity` | Lote cuyas filas únicas exceden `500 − C_g` | Lote | +1 por intento, en la decisión | **Sí** (DC4-03) | No |
| **CNT-19** | `batches_rejected_closed` | Lote decidido con la campaña cerrada, o que la cierra por vencimiento o límite | Lote | +1 por intento, en la decisión | **Sí** | No |
| **CNT-20** **[propuesta]** | `batches_rejected_invalid` | Lote rechazado completo por errores de validación | Lote | +1 por intento, en la decisión | **Sí** | No |

- **Un solo CNT-19.** `closed` es terminal y tiene un único motivo por campaña; el desglose no añade información y multiplica celdas pequeñas.
- **No se usa CNT-18**, declarado inexistente (DC3-04) y reservado para NC-01 y NC-02.
- **CNT-20 en lugar de CNT-09 por filas:** con importación atómica, contar filas haría depender el contador del punto del primer error y mezclaría unidades.
- **Ninguna comprobación previa ni simulación incrementa contadores** (DC4-09, DC4-11).

### 4.1 Fichas

| Aspecto | CNT-19 | CNT-20 | CNT-13 |
|---|---|---|---|
| Filas de §6 | L2, L3, L6 | L7, L9 | L8 |
| Nivel máximo de procesamiento | N0 (N3 solo en LIM-01) | N1 (L7) o N3 (L9) | N2 |
| Se conserva del lote | Nada | Nada | Nada |
| Reintentos | Cada intento cuenta | Cada intento cuenta | Cada intento cuenta |
| Uso | Descriptivo; nunca decide (PA′-13) | Descriptivo | Descriptivo |

**CNT-13 residual:** un lote con versión no reconocida no llega a L8 porque E-01 lo rechaza en L7. La casilla se admite por uniformidad y defensa.

### 4.2 CNT-08 [propuesta]

El marcado de duplicados posteriores al guardado (CNT-08) se asigna a **MNE-09**. HER-05 no produce duplicados posteriores al guardado (PL-08, PL-09).

## 5. Reglas del lote

### 5.1 Manifiesto (L0)

| Campo | Regla |
|---|---|
| Codificación | JSON en UTF-8 sin BOM, **como máximo 16 KiB**; claves duplicadas, `NaN`, `Infinity` o tipos distintos de los previstos → `manifest_rejected` |
| Claves | Exactamente: `format`, `campaign`, `batch_code`, `instrument_version`, `file_sha256`, `file_bytes`, `rows`, `columns`, `dataset_kind`. Ninguna otra (en particular, ninguna fecha, hora, autor, origen ni nombre de archivo) |
| `format` | `SYN-BATCH-MANIFEST-v1` |
| `campaign` | Patrón `instrument.synthetic_code` e **igual a la campaña indicada al comando** |
| `batch_code` | `^SYN-BATCH-[A-Za-z0-9._-]{1,64}$` |
| `instrument_version` | Cadena de hasta 128 caracteres; su reconocimiento se decide en L7, no en L0 |
| `file_sha256` | 64 caracteres hexadecimales en minúscula, igual a la huella de los bytes del archivo |
| `file_bytes` | Entero, igual al tamaño del archivo, **como máximo 2 MiB** **[propuesta]** |
| `rows` | Entero de 1 a **1 000** |
| `columns` | Lista no vacía de cadenas de hasta 64 caracteres, sin repeticiones. **En L0 solo se comprueba su forma.** La comparación con la cabecera del archivo y con la lista de permitidas es N1 y se evalúa en L7 (E-02; R-01, 024-D.6) |
| `dataset_kind` | `synthetic` |

Cualquier incumplimiento → `manifest_rejected`, **sin contador** (NC-07), antes de consultar la campaña. El manifiesto no se almacena.

### 5.2 Columnas y consentimiento

| ID | Regla |
|---|---|
| PL-C1 | Lista de permitidas, en orden exacto: `K02`, `M01a`, `M01b`, `consent_affirmed` y las variables de la versión anclada. Cualquier otra columna rechaza el lote (L7). |
| PL-C2 **[propuesta]** | **K01 no se admite**: el almacenamiento genera sus propios K01 (ADR-0021 §10). |
| PL-C3 (DA-04; literal `yes` **[propuesta]**) | Por fila: `consent_affirmed` exactamente `yes` (sin normalizar mayúsculas, espacios ni sinónimos) y `M01b` admitida para la versión del lote en la campaña. **Sin imputación** por omisión, manifiesto o lote. `consent_affirmed` se verifica y no se almacena. |

### 5.3 Causas de lote inválido (CNT-20)

| ID | Causa | Fila | Nivel |
|---|---|---|---|
| E-01 | Versión del manifiesto no reconocida, en borrador, retirada o no admitida (RL-03) | L7 | N0 |
| E-02 | Cabecera distinta de PL-C1 (ausentes, sobrantes, identificativas, K01, M02, marcas temporales, repetidas o desordenadas), o distinta de `columns` del manifiesto | L7 | N1 |
| E-03 | Filas distintas del manifiesto, anchura distinta, UTF-8 inválido, BOM o CSV no conforme a RFC 4180 | L7 | N1 |
| E-04 | Código de lote ya admitido en la campaña con otra huella | L7 | N0 |
| E-09 | Más de 1 000 filas de datos (defensa; el manifiesto ya lo limita) | L7 | N1 |
| E-05 | Fila con M01a distinta de la del manifiesto | L9 | N3 |
| E-06 | Fila sin consentimiento explícito o con consentimiento no admitido | L9 | N3 |
| E-07 | Fila que incumple RL-04 según la versión anclada | L9 | N3 |
| E-08 **[propuesta]** | K02 mal formada, o la misma K02 repetida con contenido distinto (L9, N3). Una K02 **no ASCII** no tiene huella: se detecta al calcular las huellas (N2) y se decide como rechazo estructural (L7), antes de la capacidad (T-04) | L9 (L7 si no es ASCII) | N3 (N2) |

### 5.4 Duplicados técnicos y reimportación (RL-07)

| ID | Regla |
|---|---|
| PL-08 **[propuesta]** | **Reimportación idempotente:** si la huella del archivo es la de un lote **admitido** en la campaña, el resultado es `already_admitted`: nada se guarda, ningún contador cambia y no hay transición, **sea cual sea el estado de la campaña** (L1 antes de L2). **Fundamento (T-01):** la ERS exige en RF-33 que «reimportar el mismo archivo es idempotente», y PA-18 lo verifica. Una operación idempotente no puede tener efectos la segunda vez, y contar la reimportación en CNT-19 sería un efecto. Además, ese conteo declararía el lote a la vez admitido y rechazado. Es una diferencia deliberada con V-02 de los envíos individuales, a los que RF-33 no se aplica. |
| PL-09 | **Filas únicas:** K02 distintas del lote cuya huella no figura entre las K02 ya admitidas en la campaña por cualquier canal. Al admitirse, una fila repetida con contenido idéntico o con K02 ya admitida se descarta, se conserva una copia y se cuenta en CNT-07 (PL-02, PL-CH1). **Huella de K02 (T-04):** SHA-256 de los bytes ASCII de K02, la misma función que usa `storage/submissions.py` en la vía individual. Así la deduplicación entre canales es exacta. |
| PL-10 **[propuesta]** | **K03 se reduce a la huella del archivo:** la posición de fila no se conserva. Huella y código de lote se conservan **solo para lotes admitidos**. |

### 5.5 Límites

| Límite | Valor | Efecto |
|---|---|---|
| Tamaño del archivo | 2 MiB **[propuesta]** | L0 |
| Tamaño del manifiesto | 16 KiB | L0 |
| Filas de datos | 1 000 | L0 (manifiesto) y L7 (E-09) |
| Duración de la transacción de importación | 120 s | Error interno: se revierte todo (NC-04) |

Con 1 000 filas como máximo, un lote de más de 500 filas únicas sigue llegando a L8 y cuenta en CNT-13 (PA′-5). Los límites son técnicos y su fijación definitiva se hace con ADR-0023.

## 6. Matriz de precedencia de lotes

**Orden (PL-11) [propuesta]:** integridad → reimportación → cierre y estado → defensa del límite → estructura → capacidad → contenido → admisión. El primer resultado que aplica en la **decisión** decide. Cada intento produce exactamente un resultado.

| Orden | Resultado | Condición | Contador | Se guarda | Cambio de estado | Nivel máximo |
|---|---|---|---|---|---|---|
| L0 | `manifest_rejected` | §5.1 | Ninguno (NC-07) | Nada | — | N0 |
| L1 | `already_admitted` | Huella de un lote admitido (PL-08) | Ninguno (NC-08) | Nada | — | N0 |
| L2 | `closed_limit` / `closed_deadline` / `closed_early` | `closed` | **CNT-19** | Nada | — (terminal) | N0 |
| L3 | `deadline` | `open` o `paused` y `t >` vencimiento | **CNT-19** | Nada | → `closed` (`deadline`) | N0 (N3 en LIM-01) |
| L4 | `not_open` | `draft` o `t <` apertura | Ninguno (NC-03′) | Nada | — | N0 |
| L5 | `paused` | `paused` | Ninguno (NC-03′) | Nada | — | N0 |
| L6 | `limit` | `open` y `C_g >= 500` (defensa) | **CNT-19** | Nada | → `closed` (`limit`) | N0 |
| L7 | `invalid` | E-01 y E-04 (N0); E-02, E-03 y E-09 (N1) | **CNT-20** | Nada | — | N0 o N1 |
| L8 | `capacity` | Filas únicas `> 500 − C_g` | **CNT-13** | Nada | — | N2 |
| L9 | `invalid` | E-05 a E-08 | **CNT-20** | Nada | — | N3 |
| L10 | `admitted` | Ninguno de los anteriores | CNT-06 + filas únicas; CNT-07 + filas descartadas | Respuestas únicas, huellas de K02 y registro del lote | → `closed` (`limit`) si `C_g = 500` | N3 |

**Fundamento del orden L7 → L8 → L9:** la capacidad es una condición de la campaña y debe evaluarse antes del contenido, para no interpretar respuestas de un lote que no cabe; pero contar filas únicas exige una estructura válida y la columna K02.

### 6.1 Concurrencia (provisional, DC4-07)

- Lotes y envíos individuales se serializan con el mismo bloqueo de campaña; el orden del bloqueo es el orden de admisión (PA′-2). Un lote se admite o se rechaza como una unidad en un único punto de ese orden.
- La comprobación previa, la comprobación de capacidad y la decisión se hacen en **una sola transacción** con el bloqueo retenido; **una sola decisión por transacción** (ADR-0023 §5.4).
- LIM-01 (§3.2) es la única excepción a DC4-06 y queda acotada por §5.5.
- Provisional hasta ratificar PP-03 antes del depósito y de CP-06.

### 6.2 Simulación previa (DC4-11)

La simulación (RF-33) ejecuta L0, la comprobación previa, la comprobación de capacidad y la validación local, y **revierte** la transacción. **No llama a la función de decisión**: no incrementa contadores, no cambia el estado (aunque el plazo haya vencido), no escribe la bitácora y no conserva huellas. Informa el resultado que tendría el lote en ese momento, que no está garantizado en una importación posterior.

## 7. Escenarios no contabilizados (actualiza S0 v0.3 §6)

| ID | Escenario | Tratamiento |
|---|---|---|
| NC-03 | **Sustituido:** lote rechazado por cierre → CNT-19 | — |
| NC-03′ **[propuesta]** | Lote con la campaña sin abrir o en pausa, o dirigido a una campaña inexistente | Sin contador; se revisa con P-C3-05 antes de R1 |
| NC-04 | Error interno, incluido el agotamiento de los límites de tiempo | Se revierte todo |
| NC-07 **[propuesta]** | Manifiesto rechazado (L0) | Sin contador |
| NC-08 **[propuesta]** | Reimportación de un lote admitido, también con otro código de lote (misma huella) | Sin contador |
| NC-09 | Decisión sin filas cuando la campaña ya no rechaza (`retry_required`) | Sin contador; se revierte |
| NC-10 | Simulación previa | Sin contador |

**Declaración obligatoria en T-14 (sustituye la de S0 v0.3 §6):** «Los envíos y los lotes presentados con la campaña sin abrir o en pausa, los manifiestos rechazados por integridad, las reimportaciones de lotes ya admitidos, las simulaciones y los eventos previos al envío fuera de la campaña abierta no se contabilizan.»

## 8. Efectos sobre resultados y divulgación

- **Sin cambios (DC4-08):** `C_g`, `N_val`, `U(Y)`, los denominadores de §12.2, T-01 a T-13 y T-15, la tasa `CNT-03 / (CNT-02 + CNT-03)` y la nota de interpretación de CNT-02 − CNT-06.
- **Invariante de ADR-0021 §7.7 sin cambios:** `Σ CNT-06 = filas almacenadas + CNT-10`.
- **T-14:** bloque «Lotes del canal C» con CNT-13, CNT-19 y CNT-20, por versión, casilla residual y total, sin sumarse a los contadores de envíos. Si MNE-09 desglosa CNT-06 o CNT-07 por canal (PL-CH2), aplica la supresión primaria y complementaria de S0 v0.3 §9.
- **Correlación por metadatos transaccionales y físicos (T-08):**
  - En el origen, las filas admitidas en un lote comparten `xmin` con el registro del lote y con su evento de bitácora (ADR-0023 §9), y quedan físicamente contiguas. Quien tenga acceso directo a las tablas puede saber qué respuestas llegaron juntas y cuándo.
  - **La proximidad física puede sobrevivir al respaldo y a la restauración.** El volcado lógico y su restauración conservan en la práctica el orden de las filas, de modo que las de un mismo lote pueden seguir siendo contiguas en el destino restaurado.
  - La restauración asigna identificadores de transacción nuevos, pero eso **no es una garantía de anonimato** ni elimina la correlación por orden.
  - No afecta a los resultados agregados. Se declara como riesgo residual y se revisa antes de R1.
- **Preregistro:** debe incorporar CNT-19, CNT-20, la atomicidad, PL-CH3 y §7 antes de cualquier congelamiento para R1.

## 9. Relación con el oráculo de MNE-08

### 9.1 Divergencias

| ID | Aspecto | Oráculo `import_batch` (MNE-08) | HER-05 | Equivalencia exigida |
|---|---|---|---|---|
| DV-01 | Filas inválidas | Rechazo por fila; el resto se admite | Rechazo del lote completo | Mismo veredicto (posición y regla) por fila |
| DV-02 | K01 | Columna obligatoria | Prohibida | La transformación T la elimina |
| DV-03 | Consentimiento | Implícito en el registro generado | `consent_affirmed = yes` por fila | T añade `yes`: todo registro del generador procede de un envío con consentimiento vigente |
| DV-04 | Reimportación | Libro `(huella, posición)`: filas duplicadas, nada admitido | `already_admitted` sin contadores | Mismo efecto sobre los datos: ninguna fila nueva |
| DV-05 | K02 repetida en el lote | Por el orden de validación del oráculo (`(huella, posición)` → validación → K02), **solo una repetición que supera la validación** se marca como duplicada; una repetición inválida se rechaza por su regla. Entre las repeticiones válidas, la primera se admite y las demás se marcan duplicadas, sea cual sea su contenido (T-10) | Idéntica → duplicada; distinta → lote inválido (E-08) | Igual para **repeticiones válidas idénticas**, que son las únicas que produce el generador (comprobado: ninguna K02 repetida difiere al eliminar K01). Las repeticiones inválidas siguen DV-01 |
| DV-06 | Orden por fila | `(huella, posición)` → validación → K02 | Estructura → capacidad → contenido por lote | Comparación de veredictos de validación independiente del orden |
| DV-07 | Huella | SHA-256 de la cadena del CSV del oráculo codificada en UTF-8 | SHA-256 de los bytes del archivo HER-05 | Las huellas no son comparables, porque los contenidos difieren (DV-02, DV-03, DV-10). La huella de oro de HER-05 es propia (§9.2, punto 5) |
| DV-08 | Cabecera no admitida | Lote rechazado sin contador | L7, CNT-20 | Mismo rechazo |
| DV-09 | Manifiesto, campaña, capacidad y contadores | No existen | L0 a L10 | Sin equivalente; pruebas propias |
| DV-10 | Orden de columnas | `K01, K02, M01a, M01b` + variables | `K02, M01a, M01b, consent_affirmed` + variables | T reordena |
| DV-11 | Informe de errores | `(posición, regla)` | `(posición, ordinal de columna, regla)` | Coinciden posición y regla |
| DV-12 | `quality_flags` | No los calcula | La base calcula Q01 igual que en la vía individual | Se compara con la vía individual, no con el oráculo |
| DV-13 (R-02, 024-D.6) | Versiones M01a distintas en un mismo lote | Cada fila se valida con la versión que declara: un archivo puede mezclar versiones registradas y se admiten las filas válidas de cada una | Una sola versión por lote (PL-05). Una fila con M01a distinta de la del manifiesto invalida el lote completo (E-05, CNT-20 en la versión del manifiesto) | El lote de referencia tiene una sola versión (`SYN-INSTR-S0-v0.2`), así que no hay diferencia en T. La mutación «fila con otra M01a registrada» se prueba aparte: el oráculo la admite y HER-05 rechaza el lote |

### 9.2 Transformación reproducible del lote de referencia (T)

1. `DATA = generate(20261216, 500, syn_cat_v1())`, con `GENERATOR_VERSION = SYN-GEN-MNE08-v0.2.0`; verificar `records_sha256 = 276e217c224fcaf1b492d7808aca4cd9e437f35876fca198de50f04e0330aa49`. Si no coincide, se detiene.
2. Oráculo: `to_csv(DATA.records)` e `import_batch` con un libro vacío, que da los veredictos de referencia: aceptadas, duplicadas y rechazadas por posición.
3. Archivo HER-05: para cada registro, en el orden original, las columnas de PL-C1. Se omite K01, `consent_affirmed = yes`, V13 en forma de tupla unida con `+` (igual que `to_csv`) y el resto de valores como texto sin cambios. `csv.writer` con `lineterminator="\n"` y comillas mínimas, UTF-8 sin BOM.
4. Manifiesto: `campaign = SYN-CAMP-REF-H05`, `batch_code = SYN-BATCH-REF-01`, `instrument_version` de `DATA.manifest`, y huella, tamaño, filas y columnas del archivo.
5. La huella del archivo resultante se fija en la implementación como **huella de oro de HER-05** y debe reproducirse igual en Python 3.12 y 3.13.
6. **Resultados esperados** (comprobados en 024-D.4 con una sonda de solo lectura en Python 3.13.17: el generador reproduce su huella de oro, ninguna K02 repetida tiene contenido distinto al eliminar K01 y el oráculo da 404 aceptadas, 29 duplicadas y 0 rechazadas):
   - mismos veredictos que el oráculo por posición;
   - en una campaña nueva (`C_g = 0`), lote `admitted` con `declared_rows = 433`, `admitted_rows = 404` y `duplicate_rows = 29`;
   - archivo de 74 175 bytes. La sonda obtuvo la huella `9bffd2912a92d9e1590d29cd27700ce27a746b1d595beadd60ea102fc2d9b8b9`, que es **orientativa**: la huella de oro la fija la implementación (punto 5);
   - reimportación: `already_admitted`;
   - **mutaciones por fila** (por ejemplo, `V05 = maybe` en la fila 1): mismo `(posición, regla)` que el oráculo y lote completo `invalid` (DV-01).
7. La transformación vive fuera de `apps/api`, en un script de `scripts/research/`, como `check-research-port.py`. MNE-08 no se modifica.

## 10. Casos sintéticos de comprobación

**Entorno común (ficticio):** campaña `SYN-CAMP-C4` abierta, `C_g = 480` salvo indicación; versiones `SYN-INSTR-S0-v0.2` (admitida) y `SYN-INSTR-S0-v0.1` (retirada); consentimientos `SYN-CONS-A` (admitido) y `SYN-CONS-Z` (no admitido); lotes `SYN-BATCH-nn`; claves `SYN-K02-nnn`. Salvo en los admitidos, no queda guardada ninguna respuesta, huella de K02, huella de lote ni código de lote. «No pasa de Nk» se verifica con un espía del analizador.

### 10.1 Positivos

| ID | Escenario | Resultado esperado |
|---|---|---|
| SYN-C4-01 | 10 filas únicas válidas | `admitted`; CNT-06 +10; `C_g = 490`; lote y evento de bitácora registrados |
| SYN-C4-02 | 20 filas únicas con `C_g = 480` | `admitted`; `C_g = 500`; → `closed` (`limit`) |
| SYN-C4-03 | 12 filas: 10 únicas, 1 repetida idéntica, 1 con K02 admitida individualmente | `admitted`; CNT-06 +10; CNT-07 +2 |
| SYN-C4-04 | 5 filas con K02 ya admitidas | `admitted` con 0 filas nuevas; CNT-07 +5 |

### 10.2 Negativos

| ID | Escenario | Resultado esperado |
|---|---|---|
| SYN-C4-05 | Cerrada por `limit`; lote válido | `closed_limit`; CNT-19 +1; no pasa de N0 |
| SYN-C4-06 | Cerrada por `deadline`; columna `ruc` | `closed_deadline`; CNT-19 +1; CNT-20 sin cambio; no pasa de N0 |
| SYN-C4-07 | Cerrada por `early_termination`; versión `SYN-INSTR-S0-v9.9` | `closed_early`; CNT-19 +1 (residual); la cadena no aparece en ningún registro |
| SYN-C4-08 | En pausa | `paused`; ningún contador; N0 |
| SYN-C4-09 | En `draft` | `not_open`; ningún contador; N0 |
| SYN-C4-10 | Columna identificativa | `invalid` (E-02); CNT-20 +1; informe con ordinal, sin nombre ni valores; no pasa de N1 |
| SYN-C4-11 | Columna K01 | `invalid` (E-02); CNT-20 +1 |
| SYN-C4-12 | Columna de fecha o semana | `invalid` (E-02); CNT-20 +1 |
| SYN-C4-13 | Una fila con `consent_affirmed` vacío | `invalid` (E-06); CNT-20 +1; CNT-16 sin cambio |
| SYN-C4-14 | Una fila con `M01b = SYN-CONS-Z` | `invalid` (E-06); CNT-20 +1; `SYN-CONS-Z` no aparece |
| SYN-C4-15 | Versión del manifiesto v0.1 (retirada), **que figura en `campaign_versions` de la campaña** (configurada con v0.2 y v0.1), y por tanto es reconocida (AV-01) | `invalid` (E-01); CNT-20 +1 en la casilla de v0.1, no en la residual; no pasa de N0 |
| SYN-C4-16 | Fila con M01a distinta | `invalid` (E-05); CNT-20 +1 |
| SYN-C4-17 | Código no listado en V03 | `invalid` (E-07); CNT-20 +1; CNT-09 sin cambio |
| SYN-C4-18 | Misma K02 con contenido distinto | `invalid` (E-08); CNT-20 +1 |
| SYN-C4-19 | Huella del manifiesto distinta del archivo | `manifest_rejected`; ningún contador; la campaña no se consulta |
| SYN-C4-20 | Manifiesto con datos no sintéticos o con fecha | `manifest_rejected` |
| SYN-C4-21 | Código de lote admitido con otra huella | `invalid` (E-04); CNT-20 +1 |

### 10.3 Límite y capacidad

| ID | Escenario | Resultado esperado |
|---|---|---|
| SYN-C4-22 | 30 filas únicas válidas (E-10, DD-34) | `capacity`; CNT-13 +1; `C_g = 480`; no pasa de N2 |
| SYN-C4-23 | 21 filas con 1 K02 ya admitida | 20 únicas → `admitted`; CNT-06 +20; CNT-07 +1; → `closed` (`limit`) |
| SYN-C4-24 | 30 filas únicas con valores inválidos | `capacity`; CNT-13 +1; CNT-20 sin cambio; **el validador de contenido no se invoca** |
| SYN-C4-25 | 30 filas y columna identificativa | `invalid` (E-02); CNT-20 +1; CNT-13 sin cambio |
| SYN-C4-26 | `C_g = 500` con la campaña aún `open` | `limit`; CNT-19 +1; → `closed` (`limit`) |
| SYN-C4-27 | En pausa con plazo vencido | `deadline`; CNT-19 +1; → `closed` (`deadline`) |
| SYN-C4-28 | 501 filas únicas con `C_g = 0` | `capacity`; CNT-13 +1 |
| SYN-C4-29 | Envíos individuales y un lote de 15 filas simultáneos con `C_g = 490` | Orden único; `C_g ≤ 500`; CNT-13 +1 si el lote llega con capacidad < 15; §7.7 se cumple |
| SYN-C4-30 | Dos lotes distintos simultáneos que juntos exceden la capacidad | El primero en el orden se admite; el segundo, `capacity` o `closed_limit` |
| SYN-C4-31 | Vencimiento entre la comprobación previa y la decisión (LIM-01) | `deadline`; CNT-19 +1; nada guardado |

### 10.4 Idempotencia

| ID | Escenario | Resultado esperado |
|---|---|---|
| SYN-C4-32 | Reimportación exacta de C4-01, campaña abierta | `already_admitted`; nada cambia; sin evento de bitácora |
| SYN-C4-33 | Reimportación exacta de C4-02 tras el cierre | `already_admitted`; CNT-19 sin cambio |
| SYN-C4-34 | Dos importaciones simultáneas del mismo archivo | Una `admitted` y otra `already_admitted` |
| SYN-C4-35 | Reimportación de un lote rechazado (C4-22) | Se evalúa de nuevo; CNT-13 +1 otra vez |
| SYN-C4-36 | Mismo contenido con otro fin de línea y el mismo código | `invalid` (E-04); CNT-20 +1 |
| SYN-C4-37 | Mismo contenido, otra huella y otro código | `admitted` con 0 filas nuevas; CNT-07 + filas |
| SYN-C4-38 | Error interno durante la admisión | Se revierte todo, incluido el evento de bitácora |
| SYN-C4-39 | Mezcla de C4-01 a C4-37 | §7.7; `C_g = Σ CNT-06`; `N_val` y `U(Y)` iguales a los de las mismas filas sin rechazos intercalados |

### 10.5 Casos añadidos en 024-D.4

| ID | Escenario | Resultado esperado |
|---|---|---|
| SYN-C4-40 | Comprobación previa `reject` (campaña cerrada) | El analizador N1 no se invoca; CNT-19 +1 solo por la decisión |
| SYN-C4-41 | Comprobación de capacidad `capacity` con contenido inválido | N3 no se invoca; CNT-13 +1 solo por la decisión |
| SYN-C4-42 | Simulación de un lote válido | Informe `admitted` previsto; ningún contador, fila, evento ni transición |
| SYN-C4-43 | Simulación con el plazo vencido y la campaña `open` | Informe `deadline` previsto; la campaña sigue `open` y CNT-19 no cambia |
| SYN-C4-44 | Dos decisiones en la misma transacción | La segunda falla y toda la transacción se revierte; nada persiste |
| SYN-C4-45 | Envío individual posterior con una K02 admitida por lote | CNT-07 +1 (vía individual); ninguna fila nueva |
| SYN-C4-46 | Lote con una K02 que antes se rechazó como envío individual (no admitida) | La fila es única y se admite (K02 solo en el éxito) |
| SYN-C4-47 | 1 001 filas declaradas | `manifest_rejected` |
| SYN-C4-48 | 1 001 filas reales con manifiesto que declara 1 000 | `invalid` (E-03); CNT-20 +1 |
| SYN-C4-49 | Archivo de 2 MiB + 1 byte | `manifest_rejected` |
| SYN-C4-50 | Manifiesto con clave repetida, clave adicional, huella en mayúsculas, campaña distinta de la del comando, `batch_code` sin `SYN-BATCH-`, `rows = 0`, BOM o más de 16 KiB | `manifest_rejected` en cada variante |
| SYN-C4-51 | `consent_affirmed` igual a `YES`, `true`, `1` o ` yes` | `invalid` (E-06) en cada variante |
| SYN-C4-52 | Otra transacción retiene el bloqueo de la campaña más allá de `lock_timeout` | Error interno; nada persiste ni se cuenta |
| SYN-C4-53 | Bitácora tras C4-01 a C4-38 | Un evento por decisión contabilizada, del tipo esperado; ninguno por L0, L1, L4, L5, NC-09 ni simulaciones; ninguno contiene huellas, K02, consentimientos ni valores |
| SYN-C4-54 | Distinción de canal tras C4-39 | `Σ admitted_rows` y `Σ duplicate_rows` iguales a las cuentas independientes de filas de lote admitidas y descartadas |
| SYN-C4-REF | Lote de referencia T (§9.2) | Resultados de §9.2, punto 6 |
| SYN-C4-55 (R-01) | Versión del manifiesto no admitida o código de lote ya admitido, con columna identificativa en el CSV | `invalid`; CNT-20 +1; **no pasa de N0** (el CSV no se abre) |
| SYN-C4-56 (R-01) | `columns` del manifiesto distinto de la cabecera | `invalid` (E-02, L7); CNT-20 +1; no es `manifest_rejected` |
| SYN-C4-57 (R-02, DV-13) | Lote con una fila cuya M01a es otra versión registrada en la campaña (en el arnés de CASA, v0.1, la única otra versión disponible en el perfil) | `invalid` (E-05); CNT-20 +1 en la versión del manifiesto; el oráculo admitiría esa fila |

### 10.6 Casos añadidos en 024-D.6.1 (T-06, T-07)

| ID | Escenario | Resultado esperado |
|---|---|---|
| SYN-C4-58 | Cabecera con una columna repetida, manifiesto con `columns` correcta | `invalid` (E-02, ordinal de la repetición); CNT-20 +1 |
| SYN-C4-59 | `columns` del manifiesto con una columna repetida | `manifest_rejected` (L0); ningún contador |
| SYN-C4-60 | Cabecera con dos columnas en orden cambiado | `invalid` (E-02, ordinal 1); CNT-20 +1 |
| SYN-C4-61 | Archivo con BOM, con UTF-8 inválido o no conforme a RFC 4180 (texto tras una comilla de cierre), con manifiesto coherente con sus bytes | `invalid` (E-03) en cada variante; CNT-20 +1 cada una |
| SYN-C4-62 | Una K02 con caracteres no ASCII | `invalid` (E-08 en N2, decidido en L7); CNT-20 +1; la capacidad no se consulta |
| SYN-C4-63 | Campaña inexistente (manifiesto y comando coherentes) | `not_open`; ningún contador ni evento (NC-03′) |
| SYN-C4-64 | Mismo archivo de un lote admitido con otro código de lote | `already_admitted` (L1 precede a E-04); nada cambia (NC-08) |
| SYN-C4-65 | CNT-13 en la casilla residual | No alcanzable por la vía normal, porque una versión no reconocida se rechaza antes en L7 (E-01). Se verifica que el esquema lo admite mediante inserción de accesorio (AC23-02) |
| SYN-C4-66 | `increment_by` con cantidad negativa o nula / con cero | Excepción / ninguna escritura (T-07). Un lote admitido con cero filas nuevas no crea ni modifica la fila de CNT-06 |

SYN-C3-26 queda **sustituido** por SYN-C4-05 a SYN-C4-07. Estos casos son especificación documental: no se ejecutan en este incremento.

## 11. Trazabilidad

| Elemento | MNE-05 | MNE-06 / complementos | ADR-0023 | Casos |
|---|---|---|---|---|
| CNT-19 | PA′-3, PA′-4, §12.3 | §8; S0 v0.3 NC-03 | §3, AC23-03 | C4-05 a 07, 26, 27, 31, 33, 40 |
| CNT-13 residual | PA′-5 | §8 | §4, AC23-05 | C4-22, 24, 28, 41 |
| CNT-20 | RL-01, RL-03, RL-04, RL-07 | §5.4, §8 | §3, AC23-01 | C4-10 a 18, 21, 25, 36, 48, 51 |
| Niveles N0 a N3 | PA′-3, PA′-4 | — | §5.3, AC23-11 | C4-05, 06, 10, 22, 24, 40, 41 |
| Huellas solo de admitidos | RL-07 | K03 | §4, AC23-07 | C4-35 |
| Idempotencia | RL-07 | K03 | §3 L1, AC23-06 | C4-32 a 37 |
| Consentimiento por fila | RL-01 | M01b | §6.3, AC23-10 | C4-13, 14, 51 |
| Concurrencia y una decisión | PA′-2, PP-03 | — | §5.4, AC23-04, AC23-14 | C4-29 a 31, 34, 44, 52 |
| Simulación | — | — | §5.6, AC23-15 | C4-42, 43 |
| Canales | PA′-11 | §8 | IB-07, AC23-16 | C4-45, 46, 54 |
| Bitácora | — | — | §9, AC23-17 | C4-53 |
| Manifiesto y límites | — | K03 | §6, §5.5 | C4-19, 20, 47 a 50 |
| Equivalencia con MNE-08 | RL-04, RL-07 | §5.4 | — | C4-REF |
| Preservación | §12.2 | §8 | IB-05 | C4-39 |

## 12. Decisiones pendientes

| ID | Decisión | Momento |
|---|---|---|
| P-C4-01 | Verificación focalizada de la revisión 2 y aceptación | Antes de autorizar HER-05 |
| P-C4-02 | Aceptación formal de las propuestas marcadas [propuesta] | Con P-C4-01 |
| P-C4-03 | Aceptación de DV-01 a DV-13 y de la transformación T | Con P-C4-01 |
| PP-03 | Instante de corte, lotes concurrentes y LIM-01 | Antes del depósito y de CP-06 |
| CP-17, PP-10 | Umbrales antiabuso y de duplicados, por canal (PL-CH3) | Según sus plazos; no ratificados |
| P-C3-05 | CNT-18 y NC-03′ | Antes de R1 |
| — | Riesgo de correlación por metadatos transaccionales (§8) | Antes de R1 |
| — | Preregistro (CNT-19, CNT-20, atomicidad, PL-CH3, §7) | Antes del congelamiento para R1 |

## 13. Condiciones de vigencia

1. No rige hasta que el responsable acepte su verificación.
2. No autoriza implementación, migraciones, dependencias, servicios ni datos reales.
3. No declara satisfechos RF-33, RF-34, PA-16, PA-18, CP-12 ni B-07. RF-42 sigue parcial.
4. Los documentos protegidos se conservan sin cambios.
5. Puertas B y B-R cerradas.

## 14. Historial

| Revisión | Origen | Resumen |
|---|---|---|
| 1 | PROMPT 024-D.2 | Redacción inicial; manifiesto del paquete `9ef43091…4aa0` |
| 2 | PROMPT 024-D.4 | Remediación de 024-D.3: DC4-09 a DC4-12; niveles N0 a N3 y LIM-01 armonizados; comprobación previa de capacidad; canales (PL-CH1 a PL-CH3); restricciones del manifiesto y límites; simulación sin contadores; correlación transaccional; DV-01 a DV-12 y transformación T; casos C4-40 a C4-54 y C4-REF; manifiesto `8749b1cf…ea5f` |
| 3 | PROMPT 024-D.6 | R-01 (columnas del manifiesto evaluadas en L7; E-01 y E-04 decididos en N0 mediante la comprobación previa), R-02 (DV-13) y casos C4-55 a C4-57; manifiesto `32ccf063…a4d0` |
| 4 | PROMPT 024-D.6.1 | Observaciones T-01, T-02, T-04, T-06, T-08 y T-10 del dictamen 024-D.5: fundamento de PL-08 en RF-33; propuestas identificadas expresamente; huella de K02 en ASCII y K02 no ASCII en N2; casos C4-58 a C4-66 y precisión de C4-15 y C4-57; proximidad física tras la restauración; DV-05 limitado a repeticiones válidas. Su huella consta en el [manifiesto del paquete](HERMES-HER-05-REVIEW-SHA256.txt) |

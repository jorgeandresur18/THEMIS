# THEMIS — Complemento S0 v0.3: contadores de participación (PROP-CNT-01 y PROP-CNT-02)

- **Identificador:** `MNE-S0-ADD-v0.3`.
- **Estado:** **BORRADOR para verificación independiente.** Redactado en PROMPT 024-C.7 (TRABAJO, 17-12-2026) por autorización expresa del Ing. Jorge Andrés Urgilés, que fijó las decisiones de §1.2. Revisado en 024-C.8 para incorporar AV-06, AV-07 y ASIM-B como propuestas (DC3-07) y para enlazar el [ADR-0022 propuesto](adr/0022-armonizacion-contadores-admision.md). Forma parte del paquete de revisión conjunto [024-C.8](HERMES-ADR-0022-REVIEW-PACKAGE.md). No rige hasta que el responsable acepte la verificación independiente.
- **Ámbito:** exclusivamente R0/S0 y datos sintéticos. **No congela el instrumento para R1** ni autoriza la implementación de HER-04. Puertas B y B-R cerradas.
- **Naturaleza:** complemento metodológico de la sección de contadores del diccionario (MNE-06 §8). Al aceptarse, el **diccionario v0.3** (`SYN-DICT-v0.3`) estará formado por el [diccionario v0.1](MNEMOSYNE-DATA-DICTIONARY-v0.1.md), los apartados §1 y §2 del [complemento S0 v0.2](MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md) y los apartados §3 a §9 de este complemento.
  - La denominación v0.3 corresponde al complemento metodológico. **No es una nueva versión del instrumento ejecutable.** Ítems, códigos, saltos, textos visibles y huellas de `SYN-INSTR-S0-v0.2` no cambian.
  - Este complemento prevalece en caso de conflicto sobre contadores y su divulgación. En todo lo demás rigen los documentos base. MNE-05 prevalece sobre MNE-06 y sobre este complemento.
- **Documentos protegidos:** no se modifican MNE-05, MNE-06, MNE-07, MNE-08, el complemento S0 v0.2 ni ningún ADR aceptado. Los manifiestos de MNE-07 (`87b3167b…8aebe`, 7/7) y MNE-08 (`adaa3e9c…48d5`, 20/20) se verificaron sin cambios en 024-C.6.
- **Antecedentes:** [ADR-0021](adr/0021-almacenamiento-cientifico-independiente.md), §7.2, §7.4 y anexo C (PROP-CNT-01 a 03, V-02 y V-03); [acta de aceptación del ADR-0021](HERMES-ADR-0021-ACCEPTANCE.md); informe de recuperación 024-C.6 (emitido en sesión, no versionado).

## 1. Alcance y decisiones

### 1.1 Problemas que resuelve

| ID | Problema | Origen |
|---|---|---|
| PROP-CNT-02 | Los contadores van «por versión del instrumento (M01a)» (MNE-06 §8), pero un envío puede declarar una versión que no pertenece a la campaña. ¿A qué versión se atribuye el rechazo? | ADR-0021 §7.2, diseño provisional |
| PROP-CNT-01 | Algunos rechazos de la matriz §7.4 no tienen contador: campaña sin abrir, en pausa o parada, cerrada por terminación anticipada, y envíos sin consentimiento | ADR-0021 §7.4 |
| V-02 | La precedencia de `duplicate` sobre `consent_missing` e `invalid` fija la atribución de contadores | ADR-0021, anexo C.3 |
| ASIM-01 | `admit()` y `reject_invalid()` no aplican la misma precedencia (§7) | 024-C.6 |
| LAG-01 | MNE-05 exige un «evento agregado» para RL-01, pero MNE-06 §8 no define ningún contador para él | Protocolo, RL-01; 024-C.6 |

### 1.2 Decisiones del responsable (024-C.7)

| ID | Decisión |
|---|---|
| DC3-01 | **PROP-CNT-02:** se acepta la casilla residual `instrument_version = NULL` para las versiones no reconocidas. El valor declarado no se almacena ni se imputa a una versión existente |
| DC3-02 | Se incorpora **CNT-16** `rejected_rl01_no_consent` |
| DC3-03 | Se incorpora **CNT-17** `rejected_after_early_termination` |
| DC3-04 | **CNT-18 no se incorpora por ahora.** Los escenarios que quedan sin contar se documentan (§6) |
| DC3-05 | **PROP-CNT-03** sigue pendiente hasta HER-05 |
| DC3-06 | Los contadores nuevos **no modifican `C_g`** ni ningún resultado científico |
| DC3-07 (024-C.8) | Se incorporan **como propuestas metodológicas, sujetas a verificación independiente**, AV-06, AV-07 y ASIM-B |

Las precisiones que van más allá de DC3-01 a DC3-06 se marcan como **[precisión propuesta]**. AV-06, AV-07 y ASIM-B están incorporadas por DC3-07, pero siguen siendo propuestas hasta la aceptación. Ninguna otra decisión metodológica se añade sin esa marca.

## 2. Fundamento en los documentos cerrados

- **Protocolo, RL-01:** «Sin consentimiento afirmativo de la versión vigente → No se guarda nada (RF-31); evento agregado». Exige contar el evento. MNE-06 §8 no lo hace (LAG-01) y, por la regla de precedencia del diccionario, prevalece MNE-05. CNT-16 cubre esa laguna.
- **Protocolo §12.3:** los contadores son solo agregados, por versión del instrumento, sin marcas de tiempo y sin vínculo con las respuestas. Incluye las respuestas «rechazadas por RL-03 o RL-04». Por eso no contar las versiones no reconocidas contradiría el protocolo, y DC3-01 lo evita.
- **Protocolo, PA′-3 y PA′-4:** tras el cierre, el envío se rechaza «sin almacenamiento sustantivo; solo se cuenta el evento agregado».
- **Protocolo, PA′-12:** la terminación anticipada es una forma de cierre registrada. CNT-17 da a ese cierre el mismo tratamiento que CNT-11 y CNT-12 dan al límite y al plazo.
- **Diccionario §8:** CNT-03 cuenta el clic en «No acepto», que no genera envío. CNT-09 cuenta solo los rechazos por RL-03 y RL-04. Ninguno de los dos puede absorber el rechazo por RL-01 sin cambiar su definición.

## 3. Atribución de versión y casilla residual (PROP-CNT-02)

| Regla | Contenido |
|---|---|
| AV-01 | **Versión reconocida:** la versión del instrumento declarada figura en `campaign_versions` de esa campaña, sea cual sea su estado (admitida, en borrador o retirada). El rechazo se atribuye a esa versión. |
| AV-02 | **Versión no reconocida:** cualquier otro valor declarado, incluidos el vacío, el mal formado, el excesivamente largo y el de una versión de otra campaña o de otra línea. El rechazo se atribuye a la casilla residual `instrument_version = NULL` de la campaña. |
| AV-03 | **Privacidad:** el valor declarado de una versión no reconocida **no se almacena, no se registra en bitácoras ni en mensajes de error y no se devuelve.** La casilla residual no tiene subdivisiones. |
| AV-04 | **Sin imputación:** la casilla residual nunca se suma a una versión, no se reparte entre versiones y no se reasigna a posteriori. |
| AV-05 | **CNT-06 nunca usa la casilla residual.** Solo se admite con una versión admitida (RL-03); un CNT-06 en la casilla residual es un defecto. |
| AV-06 **[precisión propuesta]** | La casilla residual se aplica a **todos los contadores de rechazo de envíos**: CNT-07, CNT-09, CNT-11, CNT-12, CNT-16 y CNT-17. Ejemplo: un envío con versión no reconocida tras el cierre por límite cuenta en CNT-11, en la casilla residual. ADR-0021 solo la prevé para CNT-09; para los demás contadores no dice a qué versión se atribuye el rechazo. |
| AV-07 **[precisión propuesta]** | Los contadores de eventos previos al envío (CNT-01, CNT-01c y CNT-02 a CNT-05) **no** usan la casilla residual. Si se registran con una versión no reconocida, no se cuentan (§6, escenario NC-05), porque el formulario solo se sirve con versiones reconocidas. |
| AV-08 | La casilla residual pertenece a la campaña. Un envío que declara una versión de otra campaña no altera ningún contador de esa otra campaña. |

**Nota técnica, no normativa.** PostgreSQL 17, la imagen fijada en `compose.yaml`, admite `UNIQUE NULLS NOT DISTINCT`, que da unicidad a la casilla residual sin dependencias nuevas. La forma concreta corresponde a HER-04.

## 4. Contadores nuevos

Se añaden al §8 del diccionario y siguen su formato y sus reglas generales: contadores enteros incrementados de forma atómica, por versión del instrumento (más la casilla residual), sin registros individuales, sin marca temporal, IP ni datos del dispositivo, y sin vínculo con las respuestas.

| ID | Contador | Evento | Unidad | Regla de incremento | Denominador o uso |
|---|---|---|---|---|---|
| CNT-16 | `rejected_rl01_no_consent` | Envío rechazado por RL-01: `consent_affirmed` no es verdadero, o la versión de consentimiento (M01b) no está admitida en la campaña | Envío | +1; nada se guarda; CNT-03 no cambia | Ninguno; descriptivo |
| CNT-17 | `rejected_after_early_termination` | Envío recibido con la campaña cerrada por terminación anticipada (PA′-12) | Envío | +1; nada se guarda; el estado no cambia | Ninguno; descriptivo |

### 4.1 Ficha de CNT-16

- **Aplicabilidad:** envíos individuales (canal A y envíos sintéticos equivalentes) que llegan con la campaña admitiendo envíos y sin una K02 ya admitida.
  - Los lotes del canal C quedan fuera: su tratamiento del consentimiento corresponde a HER-05.
  - En el canal A, el formulario no se envía sin la afirmación. Un CNT-16 distinto de cero indica, por tanto, un fallo técnico, una versión de consentimiento caducada o una manipulación. No mide decisiones de las personas, que corresponden a CNT-03.
- **Precedencia:** fila 7 de §7.
- **Privacidad:**
  - No se almacena la versión de consentimiento declarada ni el valor de la afirmación.
  - No se conserva la huella de K02 del envío rechazado.
  - No se examina ni se guarda el contenido de las respuestas a efectos de este contador.
- **Reenvíos:** como K02 no se guarda tras un rechazo, cada reenvío vuelve a contar. CNT-16 cuenta **envíos, no personas** (igual que CNT-09).
- **Relación con otros contadores:** es independiente de CNT-02 y CNT-03. No se suma a CNT-03 ni entra en la tasa `CNT-03 / (CNT-02 + CNT-03)`.
- **Trazabilidad:** protocolo RL-01 y §12.3; RF-31; DH4-04 (consentimiento simulado en R0). **No acredita RF-31 ni PA-17.**

### 4.2 Ficha de CNT-17

- **Aplicabilidad:** envíos individuales con `status = closed` y motivo `early_termination`, con cualquier contenido, consentimiento o versión (aplica AV-06).
  - El rechazo de lotes por cierre sigue pendiente (PROP-CNT-03).
- **Precedencia:** fila 1 de §7, la misma que CNT-11 y CNT-12.
- **Privacidad:** igual que CNT-16. No registra el motivo detallado de la terminación, que consta en la auditoría de la campaña y no en el contador.
- **PA′-13:** el contador es descriptivo y nunca se usa para decidir parar, prolongar o reabrir. `closed` es terminal.
- **Trazabilidad:** protocolo PA′-12 y §12.3 («envíos rechazados por cierre»).

## 5. Tabla definitiva de contadores (R0/S0)

| ID | Código | Unidad | Persistente | Casilla residual | Afecta a `C_g` | Función prevista (ADR-0021) | Incremento habilitado en |
|---|---|---|---|---|---|---|---|
| CNT-01 | `info_opened` | Evento | Sí | No (AV-07) | No | `record_event` | HER-04/HER-06 |
| CNT-01c | `info_opened_by_channel` | Evento | Sí | No | No | `record_event` | HER-04/HER-06 |
| CNT-02 | `consent_accepted` | Evento | Sí | No | No | `record_event` | HER-04/HER-06 |
| CNT-03 | `consent_declined` | Evento | Sí | No | No | `record_event` | HER-04/HER-06 |
| CNT-04 | `ended_by_f1` | Evento | Sí | No | No | `record_event` | HER-04/HER-06 |
| CNT-05 | `ended_by_f2` | Evento | Sí | No | No | `record_event` | HER-04/HER-06 |
| CNT-06 | `responses_saved` (`C_g`) | Respuesta | Sí | **Nunca** (AV-05) | **Es `C_g`** | `admit` | HER-04 |
| CNT-07 | `duplicates_pre_save` | Envío | Sí | Sí (AV-06) | No | `admit`; `reject_invalid` si se adopta PCA-03 | HER-04 |
| CNT-08 | `duplicates_post_save` | Respuesta | Sí | No | No | Marcado en la limpieza | HER-05 o MNE-09 |
| CNT-09 | `rejected_rl03_rl04` | Envío o fila | Sí | **Sí** (DC3-01) | No | `admit`, `reject_invalid` | HER-04 (filas: HER-05) |
| CNT-10 | `withdrawals` | Respuesta | Sí | No | No (PA′-7) | Retiro | MNE-11 (si D-19) |
| CNT-11 | `rejected_after_limit` | Envío | Sí | Sí (AV-06) | No | `admit`, `reject_invalid` | HER-04 |
| CNT-12 | `rejected_after_deadline` | Envío | Sí | Sí (AV-06) | No | `admit`, `reject_invalid` | HER-04 |
| CNT-13 | `batches_rejected_capacity` | Lote | Sí | Pendiente (HER-05) | No | `admit_batch` | HER-05 |
| CNT-14 | `responses_valid` (`N_val`) | Respuesta | **No**; se calcula sobre la instantánea | No | No | MNE-09 | MNE-09 |
| CNT-15 | `useful_by_outcome` (`U(Y)`) | Respuesta | **No**; se calcula sobre la instantánea | No | No | MNE-09 | MNE-09 |
| **CNT-16** | `rejected_rl01_no_consent` | Envío | Sí | Sí | No | `admit`; `reject_invalid` si se adopta PCA-03 | HER-04, **con PCA-01** |
| **CNT-17** | `rejected_after_early_termination` | Envío | Sí | Sí | No | `admit`, `reject_invalid` | HER-04, **con PCA-02** |

No existe ningún otro código. **CNT-18 no existe** (DC3-04).

## 6. Escenarios no contabilizados (DC3-04)

| ID | Escenario | Tratamiento | Motivo |
|---|---|---|---|
| NC-01 | Envío con la campaña en `draft` o antes de la apertura (`not_open`) | Rechazo sin guardar ni contar | En el canal A el formulario no se sirve; es un escenario excepcional. Se reevaluará antes de R1 (CNT-18 diferido) |
| NC-02 | Envío con la campaña en pausa, sea por `pause` (PA′-9) o por `immediate_stop` (PA′-10) | Igual que NC-01 | Igual. **Excepción:** si el plazo ya venció, prevalece la fila 2 (cuenta en CNT-12 y cierra la campaña) |
| NC-03 | Lote rechazado por cierre o por estado | Sin contador | PROP-CNT-03 está pendiente hasta HER-05 |
| NC-04 | Error interno | Se revierte todo; sin contador | ADR-0021 §7.3, paso 6 |
| NC-05 | Evento previo al envío (CNT-01 a CNT-05) con la campaña fuera de `open` o con una versión no reconocida | Sin contador | ADR-0021 §7.5 y AV-07 |
| NC-06 | Sesión abandonada sin envío | Sin contador específico | No hay evento de servidor; forma parte de la diferencia CNT-02 − CNT-06 |

**Declaración obligatoria en T-14:** «Los envíos recibidos con la campaña sin abrir o en pausa, los lotes rechazados por cierre y los eventos previos al envío fuera de la campaña abierta no se contabilizan.»

## 7. Reglas de precedencia

### 7.1 Matriz única

La matriz se aplica **igual sea cual sea la función o capa que detecte el defecto**. El primer resultado que aplica decide. La versión del contador se determina con AV-01 a AV-06.

| Orden | Resultado | Condición | Contador | Estado resultante |
|---|---|---|---|---|
| 1 | `closed_limit` / `closed_deadline` / `closed_early` | `closed`, por motivo | CNT-11 / CNT-12 / **CNT-17** | Sin cambio (terminal) |
| 2 | `deadline` | `open` o `paused` con `t >` vencimiento | CNT-12 | → `closed` (`deadline`) |
| 3 | `not_open` | `draft` o `t <` apertura | Ninguno (NC-01) | — |
| 4 | `paused` | `paused` | Ninguno (NC-02) | — |
| 5 | `limit` | `open` y `C_g >= 500` (defensa) | CNT-11 | → `closed` (`limit`) |
| 6 | `duplicate` | Ya existe la huella de K02 de un envío **admitido** | CNT-07 | — |
| 7 | `consent_missing` | RL-01 | **CNT-16** | — |
| 8 | `invalid` | RL-03 (versión), RL-04 (claves) o RL-04 (valores) | CNT-09 | — |
| 9 | `admitted` | Ninguno de los anteriores | CNT-06 | → `closed` (`limit`) si `C_g` llega a 500 |

### 7.2 Ratificación de V-02 (orden de las filas 6 a 8)

Se propone ratificar el orden **cierre > estado de la campaña > duplicado > consentimiento > validez**:

1. **Cierre y estado primero.** Son condiciones de la campaña, independientes del contenido. PA′-3 y PA′-4 exigen rechazar todo envío; así, el contador de cierre no depende de la calidad del envío.
2. **Duplicado antes que consentimiento y validez.** Una K02 ya admitida identifica el reenvío de una participación que ya cuenta en CNT-06. Atribuirlo a CNT-16 o CNT-09 inflaría los flujos de rechazo con una participación ya guardada. Es coherente con PA′-6, DD-32 y SYN-07-42.
3. **Consentimiento antes que validez.** Sin consentimiento, el contenido no debe tratarse a efectos del estudio (RF-31: «no se guarda nada»). El rechazo se atribuye a la falta de consentimiento, no a la calidad de las respuestas. Si una capa valida valores antes en memoria, eso no altera la atribución.

**Consecuencia:** CNT-09 cuenta solo los envíos con consentimiento válido y sin duplicado admitido. CNT-16 cuenta los que carecen de consentimiento, sean o no válidos.

## 8. Asimetría entre `admit()` y `reject_invalid()` (ASIM-01)

**Hallazgo.** Según ADR-0021 §7.4, `reject_invalid(campaign, instrument_version)` aplica solo las filas 1 a 5 y después incrementa CNT-09. No recibe K02 ni datos de consentimiento. En cambio, `admit()` aplica las filas 6 y 7 antes de la 8. Por eso el mismo envío se atribuye a contadores distintos según la capa que detecte el defecto:

| Envío | Vía `admit()` (defecto estructural) | Vía `reject_invalid()` (defecto de valores) |
|---|---|---|
| Reenvío de una K02 admitida | CNT-07 | CNT-09 |
| Sin consentimiento | CNT-16 (este complemento) | CNT-09 |

**Requisito metodológico (invariancia de atribución).** El contador de un envío depende solo del envío y del estado de la campaña, nunca de la capa que valida. Con la asimetría, CNT-07, CNT-09 y CNT-16 serían contadores sin una definición operativa única.

**Opciones:**

| Opción | Descripción | Cambia ADR-0021 | Valoración |
|---|---|---|---|
| ASIM-A | Mantener la asimetría y declararla como limitación en T-14 | No | Incumple la invariancia; CNT-09 queda sobrestimado y CNT-07 y CNT-16, subestimados. **No recomendada** |
| **ASIM-B (incorporada como propuesta, DC3-07)** | `reject_invalid` recibe `k02_digest`, `consent_affirmed` y `consent_version` (sin `answers`) y aplica las filas 1 a 7 con el mismo bloqueo antes de CNT-09. **Nunca inserta la huella de K02** | Sí (PCA-03) | Restablece la invariancia con un cambio mínimo; conserva los nombres, los permisos y la regla «K02 solo en el éxito» |
| ASIM-C | Una única función `admit()` que recibe el veredicto de validación de valores calculado en Python y aplica la matriz completa | Sí (más amplio) | Equivalente en resultado, pero cambia más superficie del ADR |

**Efecto de ASIM-B sobre V-03:** `research_app` también podría inflar CNT-07 y CNT-16 por esta vía. Sigue sin poder alterar `C_g` ni guardar nada. Se amplía la declaración de riesgo residual de V-03.

## 9. Efectos sobre T-14, denominadores y resultados

- **`C_g`, `N_val` y `U(Y)` no cambian.** CNT-16 y CNT-17 no guardan filas, no intervienen en ningún denominador del protocolo §12.2 y no afectan a T-01 a T-13 ni a T-15 (DC3-06).
- **El invariante de ADR-0021 §7.7 no cambia:** `Σ CNT-06 = filas almacenadas + CNT-10`.
- **La tasa `CNT-03 / (CNT-02 + CNT-03)` no cambia.** CNT-16 no se suma a ella (§4.1).
- **Estructura de T-14:** una columna por versión reconocida, una columna «Versión no reconocida» (solo con contadores de rechazo de envíos) y una columna con el total de la campaña. El total es la suma de las versiones y de la casilla residual. La casilla residual nunca se reparte (AV-04).
- **Divulgación (protocolo §15.2):**
  - Se aplican la supresión primaria (`n < 10`) y la complementaria.
  - Si se suprime una celda de la casilla residual, el total de la campaña de ese contador solo se publica si no permite recalcularla. Si no puede garantizarse, se publica únicamente el total.
  - Toda salida declara el riesgo residual.
- **Nota de interpretación que sustituye a la de MNE-06 §8:** «La diferencia CNT-02 − CNT-06 **no** mide exclusivamente abandonos. Incluye:
  - terminaciones por filtros;
  - envíos rechazados por cierre (CNT-11, CNT-12 y CNT-17);
  - envíos rechazados por RL-03 o RL-04 (CNT-09);
  - duplicados (CNT-07);
  - abandonos sin envío y los escenarios no contabilizados de §6.

  CNT-16 puede incluir envíos sin un CNT-02 previo, por lo que **no se resta** de esa diferencia. No se atribuye a causas individuales.»
- **Preregistro:** el borrador de preregistro debe incorporar CNT-16, CNT-17, la casilla residual y la declaración de §6 antes de cualquier congelamiento para R1. No se edita ahora.

## 10. Propuesta de cambio arquitectónico (no aplicada)

ADR-0021 está aceptado y **no se edita**. Las decisiones DC3-02 y DC3-03 y la opción ASIM-B contradicen partes literales del ADR. Por eso, conforme a AGENTS.md §4.3 y §10, se propone un ADR nuevo que sustituya parcialmente a ADR-0021 solo en los puntos siguientes. Se redactó en 024-C.8 como [ADR-0022, en estado Propuesto](adr/0022-armonizacion-contadores-admision.md).

| ID | Punto de ADR-0021 | Cambio propuesto |
|---|---|---|
| PCA-01 | §7.4, fila 7, y nota «Rechazos sin contador» | `consent_missing` → CNT-16 +1 en la versión atribuida (AV) |
| PCA-02 | §7.4, fila 1 (`closed_early`) | CNT-17 +1 |
| PCA-03 | §7.4, nota sobre `reject_invalid` | Firma ampliada y filas 1 a 7 (ASIM-B); K02 nunca se inserta en el rechazo |
| PCA-04 | §7.2 | Casilla residual extendida a los contadores de AV-06; exclusión de AV-05 y AV-07 |
| PCA-05 | AC-23 y prueba 25 | Lista cerrada de códigos: CNT-01, CNT-01c, CNT-02 a CNT-13, CNT-16 y CNT-17 |
| PCA-06 | Prueba 18, segunda frase | Rechazo con CNT-16 (no «sin contador») |
| PCA-07 | Anexo C.3, V-03 | Riesgo residual ampliado a CNT-07, CNT-16 y CNT-17 |
| PCA-08 | Anexo C.3, V-05 | Incorporar los casos SYN-C3 de §11 a AC-23 y a las pruebas 18 y 19 |

PROP-CNT-02 en sentido estricto (CNT-09 con la casilla `NULL`) **no requiere cambio de ADR**: confirma el diseño provisional de §7.2.

## 11. Casos sintéticos de comprobación

**Entorno común (ficticio):**
- Campaña `SYN-CAMP-C3`, abierta y con `C_g < 500`.
- Versiones de instrumento registradas: `SYN-INSTR-S0-v0.2` (admitida) y `SYN-INSTR-S0-v0.1` (retirada).
- Consentimiento admitido: `SYN-CONS-A`. Consentimiento no admitido: `SYN-CONS-Z`.
- Claves `SYN-K02-nnn`.

**Comprobación común a todos los casos:** salvo en C3-01, no se guarda ninguna respuesta ni huella de K02.

| ID | Escenario | Resultado esperado | Requiere |
|---|---|---|---|
| SYN-C3-01 | Envío válido y con consentimiento, v0.2 | CNT-06 +1 (v0.2) | — |
| SYN-C3-02 | `consent_affirmed = false`, v0.2, K02 nueva | CNT-16 +1 (v0.2); CNT-03 sin cambio | PCA-01 |
| SYN-C3-03 | Consentimiento `SYN-CONS-Z`, v0.2 | CNT-16 +1 (v0.2); `SYN-CONS-Z` no aparece en la base ni en los registros | PCA-01 |
| SYN-C3-04 | Sin consentimiento y versión `SYN-INSTR-S0-v9.9` | CNT-16 +1 (residual); CNT-09 sin cambio | PCA-01, PCA-04 |
| SYN-C3-05 | Con consentimiento y versión `SYN-INSTR-S0-v9.9` | CNT-09 +1 (residual); la cadena declarada no aparece en la base, la bitácora, la auditoría ni la respuesta de la función | — |
| SYN-C3-06 | Con consentimiento, versión v0.1 (retirada) | CNT-09 +1 (v0.1) | — |
| SYN-C3-07 | Versión vacía, mal formada o de 10 000 caracteres | CNT-09 +1 (residual) en cada caso | — |
| SYN-C3-08 | Versión registrada solo en `SYN-CAMP-C3B` | CNT-09 +1 (residual en `SYN-CAMP-C3`); `SYN-CAMP-C3B` sin cambios | — |
| SYN-C3-09 | Reenvío idéntico de una K02 admitida | CNT-07 +1 (v0.2) | — |
| SYN-C3-10 | Reenvío de una K02 admitida sin consentimiento | CNT-07 +1; CNT-16 sin cambio (V-02) | PCA-01 |
| SYN-C3-11 | Reenvío de una K02 admitida con un valor inválido (vía de valores) | CNT-07 +1; CNT-09 sin cambio | PCA-03 |
| SYN-C3-12 | K02 nueva, sin consentimiento y con un valor inválido (vía de valores) | CNT-16 +1; CNT-09 sin cambio | PCA-01, PCA-03 |
| SYN-C3-13 | Campaña cerrada por `early_termination`; envío válido | CNT-17 +1 (v0.2); estado sin cambio | PCA-02 |
| SYN-C3-14 | Igual que C3-13, sin consentimiento | CNT-17 +1; CNT-16 sin cambio | PCA-02 |
| SYN-C3-15 | Igual que C3-13, con versión no reconocida | CNT-17 +1 (residual) | PCA-02, PCA-04 |
| SYN-C3-16 | Igual que C3-13, con un valor inválido (vía de valores) | CNT-17 +1; CNT-09 sin cambio | PCA-02 |
| SYN-C3-17 | Campaña cerrada por `limit`, versión no reconocida | CNT-11 +1 (residual) | PCA-04 |
| SYN-C3-18 | Campaña en pausa (`pause` o `immediate_stop`), envío válido | Ningún contador cambia (NC-02) | — |
| SYN-C3-19 | Campaña en `draft` o antes de la apertura | Ningún contador cambia (NC-01) | — |
| SYN-C3-20 | Campaña en pausa con `t >` vencimiento | CNT-12 +1; → `closed` (`deadline`) | — |
| SYN-C3-21 | Error interno inyectado en la evaluación de un envío sin consentimiento | Se revierte todo; CNT-16 sin cambio (NC-04) | — |
| SYN-C3-22 | `record_event` (CNT-02) con versión no reconocida | Sin contador (AV-07, NC-05) | PCA-04 |
| SYN-C3-23 | Intento de incrementar CNT-06 en la casilla residual o de crear CNT-18 | Rechazo | PCA-05 |
| SYN-C3-24 | Mezcla sintética de C3-01 a C3-20 | Se cumple el invariante de §7.7; `C_g` = Σ CNT-06; `N_val` y `U(Y)` iguales a los de una ejecución sin rechazos | — |
| SYN-C3-25 | T-14 sintética de C3-24 | Columna residual separada; total = versiones + residual; supresión `n < 10` y complementaria aplicadas; declaración de §6 presente | — |
| SYN-C3-26 | Lote rechazado por cierre | Sin contador **[cond.: HER-05, PROP-CNT-03]** | — |

Estos casos son especificación documental. No se ejecutan en este incremento y no modifican `research/mnemosyne/`.

## 12. Trazabilidad

| Elemento | MNE-05 (protocolo) | MNE-06 (diccionario) | MNE-07 | MNE-08 | ADR-0021 |
|---|---|---|---|---|---|
| AV-01 a AV-08 | §12.3; RL-03 | §8 («por versión M01a») | SYN-07-29 | No implementa contadores (traslado a HER-04 a HER-06) | §7.2; PROP-CNT-02; PCA-04 |
| CNT-16 | RL-01; §12.3 | §8 (nuevo) | — | — | §7.4, fila 7; PROP-CNT-01; PCA-01 |
| CNT-17 | PA′-12; §12.3 | §8 (nuevo) | — | — | §7.4, fila 1; PCA-02 |
| NC-01 a NC-06 | PA′-9, PA′-10 | §8 | — | — | §7.3, §7.5; PROP-CNT-03 |
| Precedencia y V-02 | PA′-3, PA′-4, PA′-6, RL-01, RL-03, RL-04 | §8; DD-32 | SYN-07-42 | — | §7.4; V-02 |
| ASIM-01 | — | §8 (definiciones de CNT-07 y CNT-09) | — | — | §7.4, nota; PCA-03; V-03 |
| T-14 y divulgación | §12.3, §13.3, §15.2 | §8, nota de interpretación | — | — | — |

## 13. Impacto sobre HER-04

| Aspecto | Efecto |
|---|---|
| Condición «PROP-CNT-02 antes de implementar» | Queda satisfecha **cuando el responsable acepte este complemento** tras la verificación independiente. No requiere cambiar el ADR |
| PROP-CNT-01 | Se resuelve metodológicamente aquí, pero su implementación exige PCA-01, PCA-02 y PCA-05. Se recomienda aceptar el ADR nuevo **antes** de autorizar HER-04, para no crear un esquema que haya que corregir después |
| Esquema de contadores | Dominio de códigos ampliado; `instrument_version` admite nulo salvo para CNT-06; unicidad compatible con la casilla residual |
| Funciones | `admit()` cuenta CNT-16 y CNT-17; `reject_invalid()` cambia de firma y de precedencia (ASIM-B) |
| Pruebas | SYN-C3-01 a SYN-C3-25 se añaden a AC-23 y a las pruebas 18, 19 y 25. Esto atiende V-05 en lo relativo a contadores |
| Riesgo residual | V-03 se amplía (PCA-07) |
| Sin cambios | `C_g`, regla de parada, invariante §7.7, retiro, K02 «solo en el éxito», separación de dominios, permisos de roles, A-1 y A-2 |

## 14. Decisiones pendientes

| ID | Decisión | Momento |
|---|---|---|
| P-C3-01 | Verificación independiente de este complemento y aceptación del responsable | Antes de autorizar HER-04 |
| P-C3-02 | Aceptación definitiva de AV-06 y AV-07 (incorporadas como propuestas en 024-C.8) | Con P-C3-01 |
| P-C3-03 | Aceptación definitiva de ASIM-B (incorporada como propuesta en 024-C.8) | Con P-C3-01 |
| P-C3-04 | Verificar y aceptar el ADR-0022 (redactado como Propuesto en 024-C.8) | Antes de autorizar HER-04 (recomendado) o, como mínimo, antes de su cierre técnico |
| P-C3-05 | Incorporar o no CNT-18 (NC-01 y NC-02) | Antes de R1 |
| PROP-CNT-03 | Unidad del rechazo de un lote por cierre | Antes de HER-05 |
| — | Actualizar el preregistro con CNT-16, CNT-17, la casilla residual y §6 | Antes del congelamiento para R1 |
| — | Siguen abiertas: A-1, A-2, V-01 y V-04 a V-07, PP-03, PP-10, PP-14, CP-12, CP-17, D-19, D-24 a D-26, D-29 y DH4-08 | Según sus propios plazos |

## 15. Condiciones de vigencia

1. Este complemento no rige hasta que el responsable acepte su verificación independiente.
2. No autoriza implementación, migraciones, dependencias, servicios ni datos reales.
3. No declara satisfechos RF-31, PA-16, PA-17, CP-12, B-07 ni AC-01 a AC-27. RF-42 sigue siendo parcial.
4. Los documentos cerrados de MNE-05 a MNE-08, el complemento S0 v0.2 y los ADR aceptados se conservan sin cambios.
5. Puertas B y B-R cerradas.

## 16. Historial

| Revisión | Origen | Resumen |
|---|---|---|
| 1 | PROMPT 024-C.7 | Redacción inicial, SHA-256 `8ea948399358236a403385a35b37e68a64234a7efc668d527d97fea0859205a4` |
| 2 | PROMPT 024-C.8 | Incorpora DC3-07 (AV-06, AV-07 y ASIM-B como propuestas) y enlaza el ADR-0022 propuesto y el paquete de revisión. No cambian las reglas, los contadores, la precedencia ni los casos. La huella de esta revisión consta en el [manifiesto del paquete](HERMES-ADR-0022-REVIEW-SHA256.txt) |

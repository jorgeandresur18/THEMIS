# ADR-0022: Armonización de los contadores y de la admisión del dominio B

- **Estado:** **Propuesto.** Redactado en PROMPT 024-C.8 (TRABAJO, 2026-12-17) por autorización expresa del responsable. **No está aceptado:** requiere verificación independiente y aceptación expresa. No autoriza la implementación de HER-04, migraciones, servicios, dependencias ni datos.
- **Ámbito:** exclusivamente R0/S0 y datos sintéticos. Puertas B y B-R cerradas.
- **Fecha:** 2026-12-17.
- **Decisores:** Ing. Jorge Andrés Urgilés (responsable). Redactado con asistencia de IA.
- **Requisitos relacionados:**
  - RF-31, RF-41; RNF-16, RNF-18, RNF-22.
  - Protocolo MNE-05: RL-01, RL-03, RL-04, PA′-2 a PA′-4, PA′-6, PA′-9, PA′-10, PA′-12 y PA′-13; §12.3; §15.2.
  - Diccionario MNE-06 §8, con el [complemento S0 v0.3](../MNEMOSYNE-S0-v0.3-COUNTERS-ADDENDUM.md) (en revisión).
- **Relación con otros ADR:**
  - **Sustituye parcialmente a [ADR-0021](0021-almacenamiento-cientifico-independiente.md)**, solo en los puntos enumerados en §2, y lo complementa en otros. El texto aceptado de ADR-0021 **no se modifica**. Todo lo no enumerado en §2 sigue rigiendo tal como se aceptó en 024-C.5.
  - No modifica ningún otro ADR.

## Contexto

ADR-0021 (aceptado para R0/S0 en 024-C.5) dejó abiertas tres cuestiones de contadores:

- PROP-CNT-01: rechazos sin contador.
- PROP-CNT-02: casilla `NULL` para versiones no reconocidas, que debía resolverse antes de implementar.
- PROP-CNT-03: unidad del rechazo de un lote, que corresponde a HER-05.

ADR-0021 encargó resolverlas mediante una revisión metodológica de MNE-06 (anexo C.4). Esa revisión es el complemento S0 v0.3. Con las decisiones DC3-01 a DC3-07 del responsable (024-C.7 y 024-C.8), el complemento:

- acepta la casilla residual de versión (PROP-CNT-02);
- crea CNT-16 (`rejected_rl01_no_consent`) y CNT-17 (`rejected_after_early_termination`);
- no crea CNT-18 y documenta los escenarios sin contar;
- ratifica la precedencia de V-02;
- propone AV-06, AV-07 y ASIM-B.

Tres puntos del complemento contradicen texto literal de ADR-0021:

- la fila 7 y la fila `closed_early` de §7.4 dicen «Ninguno»;
- AC-23 y la prueba 25 cierran la lista de códigos en CNT-13;
- la nota de §7.4 limita `reject_invalid` a las filas 1 a 5.

Esta última limitación produce además una **asimetría** (ASIM-01): el mismo envío cuenta en CNT-07, CNT-16 o CNT-09 según la capa que detecte el defecto. Como AGENTS.md §4.3 prohíbe editar un ADR aceptado, este ADR recoge los cambios PCA-01 a PCA-08 del complemento §10.

## Alcance

| Incluido | Excluido |
|---|---|
| Matriz de resultados y contadores de la admisión individual | Lotes y CNT-13 (HER-05; PROP-CNT-03) |
| Atribución de versión y casilla residual | Formulario, consulta del estado de la campaña y K02 en el cliente (HER-06; V-04) |
| Firma y precedencia de `admit()`, `reject_invalid()` y `record_event()` | Retiro y CNT-10 (MNE-11) |
| Dominio de códigos de contador | Instantáneas, T-14 y CNT-14 y CNT-15 (MNE-09) |
| Criterios y pruebas afectados | Clúster, roles, respaldos, diario, versionado, A-1, A-2 y cualquier otra decisión de ADR-0021 |

## Decisión

### 1. Principios que se conservan

1. **Separación de dominios sin cambios:** clúster, esquemas, roles, respaldos y bitácora propios (ADR-0021 §1 y §9). Ninguna función nueva y ningún permiso nuevo.
2. **Minimización:** ningún rechazo almacena contenido sustantivo, versiones declaradas no reconocidas, versiones de consentimiento declaradas, el valor de la afirmación ni la huella de K02.
3. **K02 solo en el éxito** (ADR-0021 §7.3, paso 5), también en `reject_invalid()`.
4. **Una sola magnitud de parada:** `C_g = Σ CNT-06`. Ningún contador nuevo la altera.
5. **Atribución invariante:** el resultado y el contador de un envío dependen solo del envío, del estado de la campaña y del instante evaluado tras el bloqueo, **nunca de la función o capa que detecte el defecto**.

### 2. Puntos de ADR-0021 afectados

| PCA | Punto de ADR-0021 | Tipo | Contenido de este ADR |
|---|---|---|---|
| PCA-01 | §7.4, fila 7 (`consent_missing`), y la nota «Rechazos sin contador» en lo que respecta al consentimiento | **Sustituye** | Fila 7 → CNT-16 +1 (§3) |
| PCA-02 | §7.4, fila 1 (`closed_early`), y la misma nota en lo que respecta a la terminación anticipada | **Sustituye** | Fila 1 `closed_early` → CNT-17 +1 (§3) |
| PCA-03 | §7.4, primera nota (`reject_invalid` con filas 1 a 5); §7.3 en cuanto a la firma ilustrativa | **Sustituye** la nota; **complementa** §7.3 | ASIM-B (§5.2) |
| PCA-04 | §7.2, viñeta «Casilla de versión no reconocida»; §7.5, fila de `record_event` | **Confirma** la casilla para CNT-09 y la **complementa** para otros contadores | Atribución de versión (§4) |
| PCA-05 | AC-23 (lista de códigos) y prueba negativa 25 | **Sustituye** la lista de códigos | §6, AC22-05 y prueba 25′ |
| PCA-06 | Prueba negativa 18, segunda frase | **Sustituye** | Prueba 18′ |
| PCA-07 | Anexo C.3, V-03 | **Complementa** (el anexo es un registro y no se edita) | §7, riesgo residual ampliado |
| PCA-08 | Anexo C.3, V-05; AC-23; pruebas 18 y 19 | **Complementa** | Trazabilidad de §11 y pruebas 18′, 19′, N22-01 y N22-02 |

**Sin cambios en ADR-0021:**
- §1 a §6, §7.1, §7.6, §7.7, §7.8, §8 a §10;
- los demás criterios AC y las pruebas negativas 1 a 17, 20 a 24 y 26 a 30;
- DH4-01 a DH4-08, A-1, A-2, V-01, V-02 (ratificada), V-04, V-06 y V-07;
- el anexo B y PROP-CNT-03.

Además, la fila de §7.4 `not_open`/`paused` mantiene «Ninguno» (DC3-04).

### 3. Matriz de admisión armonizada (sustituye la tabla de ADR-0021 §7.4)

La aplican `admit()` y `reject_invalid()` con el mismo bloqueo (`SELECT … FOR UPDATE` sobre la campaña) y el mismo instante `t := clock_timestamp()`, tomado después del bloqueo. El primer resultado que aplica decide. La casilla de versión se determina con §4.

| Orden | Resultado | Condición | Contador | Se guarda | Cambio de estado | Regla |
|---|---|---|---|---|---|---|
| 1 | `closed_limit` | `closed`, motivo `limit` | CNT-11 +1 | Nada | — | PA′-3 |
| 1 | `closed_deadline` | `closed`, motivo `deadline` | CNT-12 +1 | Nada | — | PA′-4 |
| 1 | `closed_early` | `closed`, motivo `early_termination` | **CNT-17 +1** | Nada | — | PA′-12 |
| 2 | `deadline` | `open` o `paused`, y `t >` vencimiento | CNT-12 +1 | Nada | → `closed` (`deadline`) | PA′-1, PA′-4 |
| 3 | `not_open` | `draft` o `t <` apertura | Ninguno (NC-01) | Nada | — | PA′-1 |
| 4 | `paused` | `paused` | Ninguno (NC-02) | Nada | — | PA′-9, PA′-10 |
| 5 | `limit` | `open` y `C_g >= 500` (defensa) | CNT-11 +1 | Nada | → `closed` (`limit`) | PA′-3 |
| 6 | `duplicate` | Existe la huella de K02 de un envío **admitido** | CNT-07 +1 | Nada | — | PA′-6 |
| 7 | `consent_missing` | `consent_affirmed` no es verdadero, o la versión de consentimiento no está admitida en la campaña (RL-01) | **CNT-16 +1** | Nada | — | RF-31, RL-01 |
| 8 | `invalid` | RL-03 (versión no admitida, en borrador, retirada o no reconocida); RL-04 sobre claves (`admit`); RL-04 sobre valores (`reject_invalid`) | CNT-09 +1 | Nada | — | RL-03, RL-04 |
| 9 | `admitted` | Ninguno de los anteriores (solo `admit`) | CNT-06 +1 | Respuesta y huella de K02 | → `closed` (`limit`) si `C_g` llega a 500 | PA′-2 |

**Consecuencias de la matriz:**
- Un envío inválido o sin consentimiento con la campaña cerrada cuenta en el contador de cierre.
- Un reenvío de una K02 admitida cuenta en CNT-07, sea cual sea su consentimiento o su validez.
- Un envío sin consentimiento cuenta en CNT-16 aunque además sea inválido.

### 4. Atribución de versión (PCA-04)

| ID | Regla |
|---|---|
| AV-01 | La versión declarada es **reconocida** si figura en `admission.campaign_versions` de la campaña, en cualquier estado. El contador se registra en esa versión. |
| AV-02 | Cualquier otro valor (vacío, mal formado, excesivamente largo o de otra campaña) es **no reconocido** y se registra en la casilla `instrument_version = NULL` de la campaña. |
| AV-03 | El valor no reconocido no se almacena, no se escribe en la bitácora ni en los registros y no se devuelve. La función solo devuelve el código de resultado. |
| AV-04 | La casilla residual no se reparte ni se reasigna. |
| AV-05 | CNT-06 nunca usa la casilla residual. |
| AV-06 *[propuesta, DC3-07]* | La casilla residual se aplica a CNT-07, CNT-09, CNT-11, CNT-12, CNT-16 y CNT-17. |
| AV-07 *[propuesta, DC3-07]* | `record_event()` con una versión no reconocida devuelve un código de rechazo y no incrementa nada. |
| AV-08 | Un envío que declara una versión de otra campaña no modifica ningún contador de esa otra campaña. |

La forma técnica es libre dentro del stack vigente, por ejemplo `UNIQUE NULLS NOT DISTINCT (campaign, instrument_version, code)` en PostgreSQL 17, más un `CHECK` que solo admita `instrument_version IS NULL` para los códigos de AV-06.

### 5. Funciones

#### 5.1 `admission.admit(...)`

ADR-0021 §7.3 se mantiene, con la matriz de §3 y las reglas de §4. La firma ilustrativa no cambia.

#### 5.2 `admission.reject_invalid(...)`: ASIM-B (PCA-03) *[propuesta, DC3-07]*

- **Firma ilustrativa:** `reject_invalid(campaign, k02_digest, consent_affirmed, consent_version, instrument_version)`. **No recibe `answers`.**
- Se invoca cuando la validación de valores del dominio en Python (RL-04 sobre los valores) ha fallado.
- Es `SECURITY DEFINER`, con `search_path` fijo y nombres con esquema, igual que `admit()`.
- **Pasos:**
  1. Toma el mismo bloqueo y el mismo `t` que `admit()`.
  2. Aplica las filas 1 a 7 de §3 en el mismo orden.
  3. Si ninguna aplica, incrementa CNT-09 (fila 8) en la versión de §4.
- **Nunca inserta la huella de K02.** Solo la consulta para la fila 6. Por eso se conserva la prueba 23 de ADR-0021: un envío rechazado y reenviado corregido no es un duplicado.
- **Devuelve solo el código de resultado**, del mismo conjunto que `admit()`. No revela nada que `admit()` no revele ya con la misma K02.
- **No registra** `k02_digest`, `consent_version` ni la versión declarada en la bitácora ni en los registros (ADR-0021 AC-12 y AC-18).
- Un error interno revierte la transacción sin incrementos (ADR-0021 AC-24).
- **Permisos sin cambios:** solo `research_app`.

#### 5.3 `admission.record_event(...)`

ADR-0021 §7.5 se mantiene, solo con la campaña `open` y los códigos CNT-01, CNT-01c y CNT-02 a CNT-05. Se añade AV-07.

### 6. Dominio de códigos (PCA-05)

Los únicos códigos admitidos en `admission.counters` son: **CNT-01, CNT-01c, CNT-02 a CNT-13, CNT-16 y CNT-17**.

- CNT-14 y CNT-15 no se persisten.
- **CNT-18 no existe.**
- CNT-13 se mantiene reservado para HER-05. Su casilla de versión la decidirá HER-05.

### 7. Riesgo residual (PCA-07, complementa V-03)

`research_app` puede inflar CNT-01 a CNT-05, CNT-07, CNT-09, CNT-16 y CNT-17 invocando `record_event()`, `admit()` o `reject_invalid()` con datos fabricados. Hay dos límites:

- **No puede** alterar `C_g`, guardar respuestas sin pasar por `admit()`, reducir contadores ni crear códigos.
- Los contadores afectados son descriptivos y no intervienen en ningún denominador.

La detección de patrones anómalos depende de CP-17 y PP-10, que siguen pendientes.

### 8. Consistencia entre rechazos, contadores y precedencia

| ID | Invariante |
|---|---|
| I-01 | Cada llamada a `admit()` o `reject_invalid()` que no termina en error interno produce **exactamente un** resultado de §3 e incrementa **como máximo un** contador. Solo `not_open` y `paused` no incrementan ninguno. |
| I-02 | **Invariancia:** para el mismo estado de la campaña, el mismo `t`, la misma K02, el mismo consentimiento y la misma versión, `admit()` y `reject_invalid()` producen el mismo resultado en las filas 1 a 7. |
| I-03 | Ningún resultado distinto de `admitted` guarda respuesta ni huella de K02. |
| I-04 | `C_g` solo cambia con `admitted`. |
| I-05 | El invariante de ADR-0021 §7.7 (`Σ CNT-06 = filas almacenadas + CNT-10`) no cambia. |
| I-06 | Las transiciones de estado solo ocurren en las filas 2, 5 y 9, como en ADR-0021. |

### 9. Preservación de la metodología

- **Sin cambios** en `C_g`, `N_val`, `U(Y)`, los denominadores del protocolo §12.2, las tablas T-01 a T-13 y T-15, ni la tasa `CNT-03 / (CNT-02 + CNT-03)`.
- CNT-16 y CNT-17 son **descriptivos**. Se divulgan en T-14 según el complemento S0 v0.3 §9 y el protocolo §15.2, cuando lo habilite MNE-09.
- Este ADR no crea ninguna regla metodológica propia: las reglas proceden del complemento S0 v0.3. AV-06, AV-07 y ASIM-B están marcadas como propuestas (DC3-07).

## Criterios de aceptación verificables

Los criterios **[cond.]** dependen de una autorización o decisión pendiente.

| ID | Sustituye o complementa | Criterio |
|---|---|---|
| AC22-01 | Sustituye la primera parte de AC-23 | Cada fila de la matriz de §3 produce exactamente el contador, la persistencia y el cambio de estado indicados, tanto en `admit()` como en `reject_invalid()` (filas 1 a 8). |
| AC22-02 | Complementa AC-23 | La versión del contador sigue AV-01 a AV-08. CNT-06 nunca está en la casilla residual. La casilla residual es única por campaña y código. |
| AC22-03 | Complementa AC-12, AC-18 y AC-24 | Los valores declarados no reconocidos, las versiones de consentimiento declaradas y `k02_digest` de un rechazo no aparecen en la base, la bitácora, los registros ni las respuestas de las funciones. Ningún rechazo inserta huella de K02. |
| AC22-04 | Nuevo (ASIM-B) | Se cumple I-02 en todos los casos de §11 marcados como «ambas vías». |
| AC22-05 | Sustituye la lista de códigos de AC-23 | Solo existen los códigos de §6. Crear otro código, incluido CNT-18, se rechaza. |
| AC22-06 | Nuevo (preservación) | Para el mismo lote sintético admitido, `C_g`, el número de filas almacenadas y el invariante §7.7 son idénticos con y sin rechazos intercalados. Los rechazos no alteran las respuestas almacenadas. |
| AC22-07 **[cond.: MNE-09]** | Nuevo | T-14 presenta la columna residual separada, los totales consistentes, la supresión aplicada y la declaración de los escenarios no contabilizados. |
| AC22-08 | Complementa AC-23 | `not_open`, `paused`, los errores internos y `record_event` fuera de `open` o con una versión no reconocida no incrementan ningún contador. |
| AC22-09 **[cond.: HER-05]** | Nuevo | Un lote rechazado por cierre no incrementa contadores hasta que se resuelva PROP-CNT-03. |

AC-07, AC-19 y AC-24 de ADR-0021 siguen vigentes sin cambios.

## Pruebas negativas

**Sustituyen a las de ADR-0021:**

- **18′.** Respuesta a una versión `draft`, `retired`, no admitida o no reconocida: rechazo con CNT-09 (RL-03), en la versión de §4. Respuesta sin consentimiento afirmado o con una versión de consentimiento no admitida: rechazo con **CNT-16** (RL-01). Ambas vías.
- **19′.** Admisión con la campaña sin abrir, en pausa o parada, cerrada por terminación anticipada, cerrada por límite o vencida, o con `C_g = 500`: se rechaza sin guardar y solo se incrementa el contador de la matriz de §3. Ambas vías.
- **25′.** Intento de reducir `C_g`, de modificar un contador fuera de las funciones o de crear un código distinto de los de §6: debe rechazarse.

**Nuevas:**

- **N22-01** (V-05). `reject_invalid()` con la campaña cerrada por cada motivo: incrementa CNT-11, CNT-12 o CNT-17, nunca CNT-09.
- **N22-02** (V-05). `record_event()` con la campaña en `draft`, `paused` o `closed`: no incrementa nada.
- **N22-03.** Búsqueda de la versión declarada no reconocida, de `SYN-CONS-Z` y de la K02 rechazada en la base, la bitácora y los registros: no debe aparecer ninguna.
- **N22-04.** Envíos simultáneos mezclados entre `admit()` y `reject_invalid()` sobre la misma campaña cerca de `C_g = 500`: se cumple I-01 y `C_g` no supera 500.

## Trazabilidad de los casos sintéticos

Los casos proceden del [complemento S0 v0.3 §11](../MNEMOSYNE-S0-v0.3-COUNTERS-ADDENDUM.md#11-casos-sintéticos-de-comprobación). En la columna «Vía», «ambas» significa que el caso se ejecuta por `admit()` y por `reject_invalid()` cuando el envío es inválido en valores.

| Caso | Escenario resumido | Vía | Criterios | Pruebas | PCA |
|---|---|---|---|---|---|
| SYN-C3-01 | Envío válido admitido | `admit` | AC22-01, AC-07 | — | — |
| SYN-C3-02 | Sin afirmación de consentimiento | Ambas | AC22-01, AC22-03, AC22-04 | 18′ | PCA-01 |
| SYN-C3-03 | Consentimiento no admitido | Ambas | AC22-01, AC22-03 | 18′, N22-03 | PCA-01 |
| SYN-C3-04 | Sin consentimiento y versión no reconocida | Ambas | AC22-01, AC22-02 | 18′ | PCA-01, PCA-04 |
| SYN-C3-05 | Versión no reconocida | `admit` | AC22-02, AC22-03 | 18′, N22-03 | PCA-04 |
| SYN-C3-06 | Versión retirada | `admit` | AC22-02 | 18′ | — |
| SYN-C3-07 | Versión vacía, mal formada o larga | `admit` | AC22-02, AC22-03 | 18′, N22-03 | PCA-04 |
| SYN-C3-08 | Versión de otra campaña | `admit` | AC22-02 | 18′ | PCA-04 |
| SYN-C3-09 | Reenvío de una K02 admitida | `admit` | AC22-01, AC-07 | 22 | — |
| SYN-C3-10 | K02 admitida sin consentimiento | Ambas | AC22-01, AC22-04 | 18′ | PCA-01 |
| SYN-C3-11 | K02 admitida con un valor inválido | `reject_invalid` | AC22-04 | — | PCA-03 |
| SYN-C3-12 | Sin consentimiento y con un valor inválido | `reject_invalid` | AC22-04 | 18′ | PCA-01, PCA-03 |
| SYN-C3-13 | Terminación anticipada, envío válido | `admit` | AC22-01 | 19′ | PCA-02 |
| SYN-C3-14 | Terminación anticipada, sin consentimiento | Ambas | AC22-01, AC22-04 | 19′ | PCA-02 |
| SYN-C3-15 | Terminación anticipada, versión no reconocida | Ambas | AC22-01, AC22-02 | 19′ | PCA-02, PCA-04 |
| SYN-C3-16 | Terminación anticipada, valor inválido | `reject_invalid` | AC22-01, AC22-04 | 19′, N22-01 | PCA-02, PCA-03 |
| SYN-C3-17 | Cierre por límite, versión no reconocida | Ambas | AC22-02 | 19′, N22-01 | PCA-04 |
| SYN-C3-18 | Campaña en pausa | Ambas | AC22-08 | 19′ | — |
| SYN-C3-19 | Campaña sin abrir | Ambas | AC22-08 | 19′ | — |
| SYN-C3-20 | Pausa con el plazo vencido | Ambas | AC22-01, AC-19 | 19′, 20 | — |
| SYN-C3-21 | Error interno | Ambas | AC22-08, AC-24 | 24 | — |
| SYN-C3-22 | `record_event` con versión no reconocida | `record_event` | AC22-02, AC22-08 | N22-02 | PCA-04 |
| SYN-C3-23 | CNT-06 residual o CNT-18 | Directa | AC22-02, AC22-05 | 25′ | PCA-05 |
| SYN-C3-24 | Mezcla de C3-01 a C3-20 | Ambas | AC22-06, AC-07 | N22-04 | — |
| SYN-C3-25 | T-14 sintética | MNE-09 | AC22-07 **[cond.]** | — | — |
| SYN-C3-26 | Lote rechazado por cierre | `admit_batch` | AC22-09 **[cond.]** | — | — |

**Cobertura:** los 26 casos están trazados. SYN-C3-25 y SYN-C3-26 son condicionales. N22-02 atiende la parte de V-05 sobre `record_event` fuera de `open`, que no tiene caso en el complemento.

## Alternativas consideradas

| Alternativa | Motivo de descarte |
|---|---|
| ASIM-A: declarar la asimetría | Incumple la invariancia de atribución; CNT-09 queda sobrestimado y CNT-07 y CNT-16, subestimados |
| ASIM-C: una sola función `admit()` con el veredicto de validación | Mismo resultado que ASIM-B, pero cambia más superficie de ADR-0021 (firma de `admit()`, permisos y pruebas) |
| Editar ADR-0021 | Prohibido por AGENTS.md §4.3 |
| Implementar HER-04 con la matriz de ADR-0021 y corregir después | Obligaría a migrar el dominio de códigos y la firma de `reject_invalid()` dentro del mismo incremento |

## Consecuencias

- **Positivas:**
  - Cierra PROP-CNT-01 y PROP-CNT-02 en el diseño.
  - Los contadores tienen una definición operativa única.
  - Se atiende RL-01 («evento agregado»).
  - Se cubren los vacíos de V-05 relativos a contadores.
- **Negativas:**
  - `reject_invalid()` recibe la huella de K02 y los datos de consentimiento, lo que amplía su superficie de parámetros. Se mitiga con AV-03, AC22-03 y N22-03.
  - Aumenta el riesgo residual de inflado (§7).
- **Neutras:** no cambia la regla de parada, la separación de dominios, los roles, los respaldos ni la metodología científica.

## Propuestas metodológicas identificadas

| ID | Origen | Estado |
|---|---|---|
| AV-06, AV-07 | Complemento S0 v0.3 §3 | Propuestas (DC3-07), sujetas a verificación |
| ASIM-B | Complemento S0 v0.3 §8 | Propuesta (DC3-07), sujeta a verificación |

Este ADR no introduce otras decisiones metodológicas. Las decisiones técnicas que añade son:

- la forma de la unicidad y del `CHECK` (§4);
- la ausencia de `answers` en `reject_invalid()`;
- las invariantes I-01 a I-06;
- las pruebas N22-01 a N22-04.

Todas derivan de reglas ya existentes y se someten igualmente a verificación.

## Condiciones para implementar

1. Verificación independiente conjunta de este ADR y del complemento S0 v0.3 por quien no los haya redactado.
2. Aceptación expresa del complemento y, aparte, de este ADR.
3. Autorización expresa de HER-04 que decida A-1 y A-2 y declare V-01 como provisional.
4. Las condiciones 4 a 11 de ADR-0021 («Condiciones para implementar»), sin cambios.
5. Al aceptarse, se registra en `docs/adr/README.md` junto a ADR-0021: «sustituido parcialmente por ADR-0022 (contadores y admisión)». **En 024-C.8 no se edita el índice.**

## Validación pendiente

- Verificación independiente y aceptación (condiciones 1 y 2).
- PROP-CNT-03 (HER-05), CNT-18 (antes de R1), CP-17 y PP-10.
- Actualización del preregistro antes de R1.

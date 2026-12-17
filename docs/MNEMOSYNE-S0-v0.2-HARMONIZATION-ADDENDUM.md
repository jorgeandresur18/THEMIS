# THEMIS — Complemento S0 v0.2: armonización HARM-01 y HARM-02

- **Identificador:** `MNE-S0-ADD-v0.2`.
- **Estado:** VIGENTE para el diseño sintético R0/S0 desde PROMPT 024-B.6.1 (CASA, 16-12-2026), por autorización expresa del Ing. Jorge Andrés Urgilés.
- **No congela el instrumento para R1** (protocolo §20, paso 6). La verificación independiente sigue pendiente.
- **Naturaleza.** Complemento documental versionado. Junto con los documentos base que se conservan intactos, define:
  - **Diccionario v0.2** (`SYN-DICT-v0.2`) = [diccionario v0.1](MNEMOSYNE-DATA-DICTIONARY-v0.1.md) + §1 y §2 de este complemento.
  - **Instrumento S0 v0.2** (`SYN-INSTR-S0-v0.2`) = [cuestionario S0 v0.1](MNEMOSYNE-QUESTIONNAIRE-S0-v0.1.md) + §2 de este complemento.

  En caso de conflicto en V12, Q13, V14_01 o Q15.01, prevalece este complemento. En todo lo demás rigen los documentos base.
- **Documentos protegidos.** No se modifican MNE-05, MNE-06 ni MNE-07; sus huellas se conservan. El manifiesto de MNE-07 sigue en `87b3167b…8aebe`.
- **Antecedente:** [propuesta de armonización](MNEMOSYNE-MNE-08-HARMONIZATION-PROPOSAL.md).

## 1. HARM-01 — V12 alineado con Q13 (aprobado)

Sustituye los campos indicados de la ficha V12 del diccionario v0.1. El identificador, los códigos, G12, T-10 y el texto visible de Q13 no cambian.

| Campo | Contenido v0.2 |
|---|---|
| Definición | Proporción declarada de los pagos acordados del empleo de referencia con plazo vencido en los últimos 12 meses que no se pagaron a tiempo, porque llegaron tarde o siguen adeudados. **Incluye el caso de un único pago vencido.** |
| Período | Ventana de vencimientos: plazos vencidos dentro de los últimos 12 meses. |
| Códigos | `never`: ninguno. `occasional`: más de cero y menos de la mitad. `frequent`: la mitad o más, sin ser todos. `always`: todos. |
| NA | Solo cuando la persona **sabe** que ningún pago del trabajo venció en la ventana. Se retira el ejemplo «si no hubo pagos periódicos». |
| NS | No sabe si venció algún pago o no puede estimar la frecuencia. El desconocimiento nunca produce NA. |
| Límites | Exactamente la mitad → `frequent`; uno menos que la mitad → `occasional`; todos menos uno → `frequent`; todos → `always`. |

## 2. HARM-02 — V14_01, opción A (aprobado)

Sustituye la ficha V14_nn para V14_01 y la tabla de códigos de Q15.01. El texto visible de Q15.01, su ayuda y el resto de la lista V14 (solo V14_01) no cambian.

| Campo | Contenido v0.2 |
|---|---|
| Definición | Si las condiciones comunicadas o acordadas del empleo de referencia **incluían** días de vacaciones pagadas, aunque no se usaran. No mide uso, derecho, exigibilidad ni cumplimiento. |
| Códigos vigentes | `included` (incluían vacaciones pagadas) y `not_included` (no las incluían). |
| Códigos retirados | `receives` y `not_receives`, de S0 v0.1. **No se reutilizan** con ningún significado. Una fila con esos códigos se rechaza por RL-04 (a); una fila con M01a = S0 v0.1 se rechaza por RL-03, porque esa versión está retirada. No hay respuestas reales que reclasificar. |
| NA | Solo una entrega puntual por precio único, sin períodos de trabajo y descanso a los que referir la pregunta. No se infiere de V04, V07, de haber terminado el trabajo ni de no haber tomado vacaciones. |
| NS | No sabe si estaban incluidas. Un pago recibido al terminar no cuenta como vacaciones pagadas. |
| Estados | NS, NA, PNR, OM y AB, como en el diccionario v0.1 §4.2. |

**Efecto en los casos de MNE-07** (se citan sin editarlos). En SYN-07-39 los resultados pasan a ser `included`, `not_included`, NS y NA. SYN-07-23 no cambia.

## 3. PP-14

PP-14 (V03-AGG) **sigue sin ratificar**. Este complemento no la adopta. Su implementación solo se ejecuta en modo experimental explícito y no se aplica por defecto a ninguna tabla.

## 4. Versiones y huellas

| Elemento | Valor |
|---|---|
| Instrumento sintético S0 v0.2 (huella del contenido ejecutable, algoritmo `SYN-FP-2`) | `c8c487dda7aca20478d190583dae2b0e1d1902ce46366870ebd90ff487eda6f8` |
| Instrumento sintético S0 v0.1 (retirado, algoritmo `SYN-FP-1`) | `242b40ed0be312bfe16f8866a15a17634669d41eed5991be8880b13fc2f8377c` |
| Algoritmos (024-B.6.3, O-01) | `SYN-FP-1`: SHA-256 del JSON canónico (claves ordenadas, separadores `,` y `:`, UTF-8) de `{version, catalog, items}`, donde cada ítem es `[item_id, variable, códigos, estados ordenados, territorial, multi]`. `SYN-FP-2`: igual, añadiendo `dictionary`. Las dos huellas históricas se reproducen en las pruebas. |
| Generador | `SYN-GEN-MNE08-v0.2.0` |
| Lote de referencia (semilla `20261216`, 500 sesiones, 433 filas) | `276e217c224fcaf1b492d7808aca4cd9e437f35876fca198de50f04e0330aa49`. Al deshacer HARM-02 y M01a se reproduce exactamente la huella de v0.1 (`e39eee3b…b6d8`). |

Las huellas de los archivos constan en [`MNEMOSYNE-MNE-08-SHA256.txt`](MNEMOSYNE-MNE-08-SHA256.txt).

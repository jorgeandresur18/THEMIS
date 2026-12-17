# THEMIS — Propuesta de armonización V12/Q13 y V14_01/Q15.01 (MNE-08)

**Estado:** PROPUESTA de 024-B.6, **aprobada en 024-B.6.1**: HARM-01 y HARM-02 con la opción A. Las decisiones vigentes constan en el [complemento S0 v0.2](MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md); este documento se conserva como antecedente. PROMPT 024-B.6 (CASA, 16-12-2026). Solo R0/S0 y datos sintéticos.

**No modifica** el [diccionario v0.1](MNEMOSYNE-DATA-DICTIONARY-v0.1.md), el [cuestionario S0 v0.1](MNEMOSYNE-QUESTIONNAIRE-S0-v0.1.md) ni ningún documento con huella de MNE-05, MNE-06 o MNE-07. Atiende la condición del [acta de cierre de MNE-07](MNEMOSYNE-MNE-07-CLOSURE.md#condiciones-antes-del-congelamiento): un cambio documental expresamente autorizado, versionado y cotejado antes del congelamiento. Si se aprueba, el cambio se materializa en versiones nuevas (diccionario v0.2 e instrumento S0 v0.2) con huella y registro de cambios propios.

## 1. HARM-01 — V12 (diccionario) frente a Q13 (instrumento)

### 1.1 Diferencias verificadas

| Aspecto | Diccionario v0.1, ficha V12 y §2.1 | Cuestionario S0 v0.1, Q13 y su ayuda | Efecto |
|---|---|---|---|
| Definición | «Con qué frecuencia recibe o recibió sus pagos con retraso» | Pagos acordados cuyo plazo **venció** en los últimos 12 meses; «no llegó a tiempo» = llegó tarde **o todavía se lo deben** | El diccionario no cubre los pagos adeudados que nunca se recibieron |
| Período | «Situación habitual en los 12 meses» | Ventana de vencimientos: plazos vencidos dentro de los 12 meses | Referencias temporales distintas |
| NA | «por ejemplo, si no hubo pagos periódicos» | Solo si **ningún pago de ese trabajo venció** en la ventana; un pago único vencido es aplicable | Divergencia sustantiva: con un pago único vencido, el ejemplo del diccionario sugiere NA y el instrumento exige un valor sustantivo (SYN-07-37) |
| Umbrales | No definidos | `occasional` = menos de la mitad; `frequent` = la mitad o más, sin ser todas; `always` = todas | El diccionario no fija los límites de las categorías |
| NS | Añadido por OV-06-08, sin criterio | Si no sabe si venció algún pago o no puede estimar la frecuencia | Sin conflicto; falta transcribir el criterio |

### 1.2 Propuesta

Ficha V12 del diccionario v0.2, **sin cambiar** el identificador, los códigos, G12 ni T-10:

- **Definición:** proporción declarada de los pagos acordados del empleo de referencia con plazo vencido en los últimos 12 meses que no se pagaron a tiempo, porque llegaron tarde o siguen adeudados. Incluye el caso de un pago único.
- **Período:** ventana de vencimientos, es decir, plazos vencidos dentro de los últimos 12 meses.
- **Códigos:** `never` (ninguno), `occasional` (más de cero y menos de la mitad), `frequent` (la mitad o más, sin ser todos) y `always` (todos).
- **NA:** declarado solo cuando ningún pago del trabajo venció en la ventana. Se elimina el ejemplo «si no hubo pagos periódicos».
- **NS:** no sabe si venció algún pago o no puede estimar la frecuencia.

El texto visible de Q13 no cambia. La fila «Q13 → V12» de la [trazabilidad de MNE-07](MNEMOSYNE-MNE-07-TRACEABILITY.md) se cita en la nueva versión, sin editarla.

### 1.3 Efectos cotejados

| Caso | Sin armonizar | Con la propuesta |
|---|---|---|
| SYN-07-37: pago único vencido y adeudado, o tardío | Ambiguo; el diccionario sugiere NA | `always`; dentro de `N_apl(V12)` |
| SYN-07-38 (a): ningún plazo vencido | NA | NA, en nota de T-10 |
| SYN-07-38 (b): dos plazos vencidos, ambos pendientes | No cubierto («recibe con retraso») | `always` |
| SYN-07-23, C-06, D-05, DD-23 | Sin cambio | Sin cambio |

El generador sintético implementa ya la semántica de Q13. Las pruebas afectadas llevan la etiqueta `HARM-01`; su aceptación depende de esta propuesta.

## 2. HARM-02 — V14_01 (diccionario) frente a Q15.01 (instrumento)

### 2.1 Diferencias verificadas

| Aspecto | Diccionario v0.1, ficha V14_nn | Cuestionario S0 v0.1, Q15.01 y su ayuda | Efecto |
|---|---|---|---|
| Definición | «si la persona lo **recibe o recibió**» | Si las condiciones comunicadas o acordadas **incluían** vacaciones pagadas, «aunque no se usara» | El diccionario mide recepción; el instrumento mide si el beneficio estaba contemplado |
| Códigos | `receives`, `not_receives` | Las mismas etiquetas de código, con el significado de Q15.01 | El nombre técnico sugiere recepción efectiva |
| NA | Admitido, sin criterio propio | Solo una entrega puntual por precio único, sin períodos de trabajo y descanso; no se infiere de Q5, de la duración ni de no haber tomado vacaciones | Falta transcribir el criterio en el diccionario |
| Pago al terminar | No tratado | No cuenta como vacaciones pagadas | Falta transcribirlo |

### 2.2 Opciones

El diccionario §1 prohíbe reutilizar un identificador con otro significado. Como no existen respuestas reales, el cambio no afecta a la comparabilidad. Aun así, cambiar el significado de `receives` sin renombrarlo contradiría esa convención.

| Opción | Contenido | Valoración |
|---|---|---|
| **A (recomendada)** | Diccionario v0.2: V14_01 redefinido como «beneficio contemplado en las condiciones comunicadas o acordadas», con códigos **nuevos** `included` y `not_included`. `receives` y `not_receives` se retiran y no se reutilizan. Se añaden los criterios de NA y de pago al terminar. | Respeta la convención §1 y elimina la lectura de «recepción efectiva» |
| B | Mantener `receives` y `not_receives` y redefinir solo el texto de la ficha | Menos cambios, pero reutiliza códigos con otro significado |
| C | Retirar Q15.01 antes del congelamiento (cuestionario §3, lista V14) | Solo si la revisión laboral, jurídica y cognitiva no logra una interpretación comparable |

Con la opción A, el instrumento S0 v0.2 solo cambia la tabla de códigos de Q15.01, no su texto visible. El generador usa hoy los códigos vigentes (`receives` y `not_receives`) con la semántica de Q15.01; si se aprueba A, se actualizará en la nueva versión del instrumento. Las pruebas afectadas llevan la etiqueta `HARM-02`.

### 2.3 Efectos cotejados

| Caso | Resultado con la semántica de Q15.01 |
|---|---|
| SYN-07-39: vacaciones conocidas, no tomadas | `receives` (A: `included`) |
| SYN-07-39: falta conocida del beneficio en un acuerdo al que aplica | `not_receives` (A: `not_included`) |
| SYN-07-39: pago de salida sin saber si había vacaciones | NS |
| SYN-07-39: entrega única por precio único | NA, fuera de `N_apl(V14_01)` |
| SYN-07-23: Q15.01 PNR y NS | Se conservan distintos; no se infiere NA |

## 3. Procedimiento propuesto

1. El responsable decide sobre HARM-01 y sobre HARM-02 (opción A, B o C).
2. Se redactan el diccionario v0.2 y el cuestionario S0 v0.2 como documentos nuevos, con huellas y registro de cambios. Las versiones v0.1 se conservan intactas.
3. Se revisan los casos `SYN-07-23`, `-37`, `-38` y `-39` y las pruebas `HARM-01` y `HARM-02` del generador.
4. Se aplica una verificación independiente focalizada antes del congelamiento (paso 6 del protocolo §20).

Esta propuesta no resuelve las revisiones laboral, jurídica, ética ni cognitiva (OV-07-11) ni sustituye a CP-10.

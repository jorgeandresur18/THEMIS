# THEMIS — Trazabilidad del instrumento S0

**PROMPT 024-B.3 · borrador R0 corregido en 024-B.3.2.** Vínculos: [cuestionario](MNEMOSYNE-QUESTIONNAIRE-S0-v0.1.md), [diccionario MNE-06 §§2–5 y 10](MNEMOSYNE-DATA-DICTIONARY-v0.1.md) y [protocolo MNE-05 §13.3](MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md#133-matriz-única-pregunta--análisis--tabla). Se conserva el análisis aprobado; esta tabla especifica qué evidencia aporta cada ítem.

| Ítem | Variable o registro | PI/HE o propósito → análisis | Tablas y base particular (además de las marginales que correspondan) |
|---|---|---|---|
| C1 | Sin variable; CNT-02/03; M01b etiqueta la versión de la hoja con su C1 único (H-04) | OE-6 → AD-08; RF-31/PA-17; RL-01 en entrada y admisión | T-14; rechazo explícito sobre decisiones afirmativas y negativas, eventos, no personas. |
| F1 | Sin variable; CNT-04 | OE-6 → AD-08; RL-02 | T-14; terminaciones por F1 frente a CNT-02. |
| F2 | Sin variable; CNT-05 | OE-6 → AD-08; RL-02; delimita cada trabajo elegible (H-01) | T-14; terminaciones por F2 frente a CNT-02. |
| Guía de referencia | Sin variable | Unidad de análisis y comparabilidad; OV-07-01 a 04 y 16; PP-01 ratificada | Transversal; comparar solo horas en Ecuador en la ventana para trabajos que cumplen F2, sin indicador de pluriempleo ni tabla por organización. |
| Q1 | V17 | PI-5 → AD-01/06 | Control de elegibilidad de T-13; V17 siempre aplicable. |
| Q2 | V02 | PI-5 → AD-06 | T-12a/b: `N_apl(V05; V02 = p)` / `N_apl(V04; V02 = p)`; V02 no aplicable solo por SE. |
| Q3 | V16 | PI-5 → AD-06 | T-13: `N_apl(V05; V16 = c)` entre lugar fijo y cantón sustantivo. |
| Derivación de Q2 (sin pregunta) | V01 | PI-2/5 → AD-03/06; agrupación prevista de CD-1/CD-4 | T-07 a/b: `N_apl(V05; V01 = r)` / `N_apl(V04; V01 = r)`; T-08 según protocolo, solo si cumple. |
| Q4 | V03 | PI-2 → AD-03; actividad principal declarada del lugar con más horas en Ecuador en la ventana, con desempate y NS (H-05) | T-04: `N_apl(V05; V03 = x)`; PP-14 pendiente. |
| Q5 | V04 | PI-2/3/5; HE-1/4 → AD-03/04/06, AE-1/4 | T-03: `N_apl(V05; V04 = x)`; T-07b y T-12b; CD-1/2/3 en T-08; SA-02 excluye pasantía pagada. |
| Q6 | V10 | PI-3 → AD-04 | T-08: CD-1 y CD-2, `N_apl(CD)` y secundaria `N_det(CD)`. |
| Q7 | V11 | PI-3 → AD-04 | T-08: CD-1 y CD-2, mismas bases; `partial` y `no` hacen falso el componente de horario. |
| Q8 | V07 | HE-2/4 → AE-2/4 | T-09: `N_apl(Y; V07 = b)`, Y = CD-4, E3 (aplicabilidad V06b) o E4 (V06c); G07; ítem fáctico T-11. |
| Q9 | V08 | PI-2/3; HE-4 → AD-03/04, AE-4 | T-05: `N_apl(V05; V08 = x)`; CD-2/JV en T-08; ítem fáctico T-11. |
| Q10 | V05 | PI-1/2/5, HE-1/3, calidad → AD-02/03/06/07, AE-1/3 | E1 T-02: `N_apl(V05)`, filas T-03 a T-07, T-10/12/13; CD-3 T-08; IL-1 T-15 sobre `N_val`; E1 útil T-14. |
| Q11a | V06a | PI-1, HE-2/4, calidad → AD-02/07, AE-2/4 | E2 T-02: `N_apl(V06a)`; aplicabilidad E3/E4 y CD-4 (T-08/09); IL-1 y CD-5 T-15; ítem jurídico T-11. |
| Q11b | V06b | PI-1, HE-2/4 → AD-02, AE-2/4 | E3 T-02: `N_apl(V06b)` = V06a Sí; CD-4/P1–P5 T-08; T-09 por banda; E3 útil T-14; ítem jurídico T-11. |
| Q11c | V06c | PI-1, HE-2/4 → AD-02, AE-2/4; incluye pérdida durante el trabajo sin reactivación, excluye cambios solo posteriores al término (H-05) | E4 T-02: `N_apl(V06c)` = V06a Sí; CD-4/P1–P5 T-08; T-09 por banda; E4 útil T-14; ítem jurídico T-11. |
| Q12 | V09 | PI-2 → AD-03 | T-06: `N_apl(V05; V09 = x)`; uso nacional. |
| Q13 | V12 | HE-3 → AE-3; frecuencia entre pagos cuyo plazo venció en la ventana, incluso pago único o pendiente (H-02) | T-10: `N_apl(V05; V12 = x)` por categoría y G12; NS/PNR/OM/AB en fila sin valor sustantivo; NA y SE en nota (SE no se asigna en la ruta S0 de Q13). |
| Q14 | V13 | Calidad → AD-07; ausencia conocida de descuentos frente a falta de información, sin NA (H-02) | T-15: CD-5 sobre `N_apl(CD-5)`; D13 distingue descuento de aporte, su ausencia y estados indeterminados. En T-01, declarar base y selección múltiple sin sumar las opciones como si fueran personas. |
| Q15.01 | V14_01 | OG, PI-4 y HE-4 → AD-01/05, AE-4; beneficio contemplado según lo comunicado o acordado, sin medir su utilización ni el pago de salida (H-03) | T-01 nacional por ítem; T-11 jurídico, `m(v)` sobre `N_apl(V14_01)`; NA declarado fuera de esa base y descrito sobre `N_val`. Sin cruce territorial ni inferencia de derechos. |
| Envío/identificación de versión | M01a/M01b; K01/K02; CNT-06/07/09/11/12 cuando proceda | RF-29/31/34/41; OE-6 → AD-08; PP-11 ratificada (H-04) | T-14 distingue guardadas, válidas y útiles. El confirmado sin sustantivos se conserva si se admite (RL-05); el incierto no es un rechazo. La clave de reintento no entra al análisis. |
| Retiro condicionado | K04 si D-19 A; CNT-10 si se elimina antes del corte | RF-36, RB-21, PA-22 → AD-08 | T-14; retiros no restan de CNT-06. |

**Lectura común:** T-01 usa `N_val` por estado; T-11 (PI-4) usa `N_apl(v)` para NS, PNR, OM, AB y `m(v)` donde corresponda; NA y SE se describen sobre `N_val`. `N_apl(v) = N_val − NA(v) − SE(v)`; `N_sus(v)` descuenta además NS, PNR, OM y AB. Base cero = no calculable, distinta de cero observado y de suprimido. SA-03 se limita a los resultados y tablas del protocolo §13.5.1, excluye NA/SE de posibles positivos y es condicional a V06a Sí para E3/E4. HE-4 conserva la propuesta PP-12 de base mínima por ítem; no es el umbral de divulgación.

**Redacción sustitutiva para S0 (OV-07-13):** «Cantón × una sola variable de resultado: en T-13, exclusivamente el último estado de afiliación declarado (V05). No cruzar cantón con sector, remuneración, antigüedad, modalidad contractual ni otra variable». Provincia y región siguen los cruces del protocolo. **`k = 10` es mínimo necesario, no suficiente**: supresión primaria y complementaria, geografías equivalentes como una celda y control de reconstrucción entre tablas/niveles/publicaciones sucesivas; agregar o suprimir si hay riesgo de atributos o represalias. El cantón es excepcional y depende de PA-23; sus combinaciones de riesgo se evalúan internamente sin divulgarlas. Salidas R1 internas; eventual divulgación externa solo en OBS con autorización propia.

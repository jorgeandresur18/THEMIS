# THEMIS — Propuestas de simplificación de redacción del cuestionario S0

**Estado:** PROPUESTA, sin aprobar ni aplicar. Surge de la revisión UX/UI del [prototipo aislado del formulario](HERMES-HER-06-FORM-PROTOTYPE.md) (18-12-2026).

**Alcance.** Este documento no modifica el [cuestionario S0](MNEMOSYNE-QUESTIONNAIRE-S0-v0.1.md) ni el [complemento v0.2](MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md). Tampoco cambia el texto del prototipo, que sigue mostrando la redacción vigente. Ninguna propuesta cambia códigos, opciones, estados, saltos ni períodos de referencia.

## 1. Condiciones para adoptar cualquier propuesta

1. **Revisión cognitiva (CP-10) y metodológica.** Cada cambio puede alterar lo que se mide. Las propuestas que tocan conceptos jurídicos (afiliación, acuerdo, vacaciones) requieren además revisión laboral y jurídica.
2. **Versión nueva del instrumento**, con su propio complemento, sin editar los documentos con huella.
3. **Versionado del texto visible.** La huella SYN-FP-2 solo cubre códigos, estados y estructura, no el texto visible. Si se cambia la redacción sin un mecanismo explícito de versión, la huella no detectaría el cambio. Se recomienda decidir cómo se versiona el texto visible antes de adoptar ninguna propuesta.
4. Mantener las ayudas que hoy definen límites (por ejemplo, Q13 y Q15.01). Simplificar la pregunta no autoriza a retirar su ayuda.

## 2. Propuestas por pregunta

| ID | Redacción vigente (resumen) | Dificultad observada | Propuesta | Riesgo o condición |
|---|---|---|---|---|
| F2 | «En los últimos 12 meses, ¿hizo en Ecuador algún trabajo para otra persona, empresa, institución u organización a cambio de un pago acordado?» y una ayuda de un solo párrafo | Pregunta larga, y una ayuda densa que mezcla lo que cuenta con lo que no | Mantener la pregunta. Presentar la ayuda en dos listas: «Cuenta» (trabajo terminado, sector público, hogar, pasantía pagada, cuenta propia con una parte que contrata) y «No cuenta» (solo fuera de Ecuador, voluntariado, ayuda familiar sin pago, prácticas sin pago) | Es un cambio de formato; aun así, confirmar en CP-10 que no altera la elegibilidad |
| Guía | Cuatro párrafos sobre la elección del trabajo y los desempates | Carga de lectura alta antes de la primera pregunta | Presentarla en pasos numerados: 1) qué trabajos comparar; 2) cuál elegir; 3) cómo desempatar; 4) quién le emplea y quién le contrata, con el ejemplo | PP-01 está ratificada para R0: el orden de desempate no puede cambiar |
| Q1 `no_fixed_site` | «De forma presencial, sin un lugar habitual y sin recorrer lugares como parte del trabajo» | Doble negación; difícil de distinguir de `itinerant` | «En persona, pero sin un lugar habitual de trabajo» | Riesgo de confusión con `itinerant`. Probar con casos de MNE-07 |
| Q5 `verbal_agreement` | «Solo un acuerdo de palabra, si ninguna de las anteriores describe mi acuerdo» | La regla de precedencia está dentro de la opción | Opción: «Solo un acuerdo de palabra». Antes de las opciones: «Elija la primera opción que describa cómo se acordó el trabajo» | La regla «primera opción que describa» del §3 debe quedar visible |
| Q7 | «¿quien le contrató decidía su horario, directamente o mediante alguien que se lo comunicaba por su cuenta?» | Subordinadas encadenadas | «En ese trabajo, ¿quien le contrató decidía su horario? Cuente también si se lo comunicaba otra persona en su nombre.» | No debe sugerir que se atribuya un horario fijado por el lugar de trabajo (§3, Q7) |
| Q8 | «Desde que empezó ese trabajo hasta hoy, si sigue, o hasta que terminó, ¿cuánto duró en total?» | Incisos condicionales antes de la pregunta | «En total, ¿cuánto tiempo ha durado ese trabajo? Si ya terminó, cuente hasta que terminó.» | Período T sin cambios. Comprobar que no se trunque a 12 meses |
| Q9 | Bandas «Desde 20 y menos de 40», «Más de 40 y hasta 48» | Lectura lenta de los límites | «De 20 a menos de 40», «Más de 40, hasta 48» | Los límites deben seguir admitiendo medias horas sin mover 40 ni 48 |
| Q10 | «Por ese trabajo, ¿está afiliado o afiliada al IESS si todavía sigue allí, o lo estaba justo al terminar si ese trabajo ya terminó?» | Dos condiciones en una sola pregunta | «¿Está afiliado o afiliada al IESS por ese trabajo? Si ese trabajo ya terminó, responda cómo estaba justo al terminar.» | Período U y resultado principal E1: requiere revisión metodológica estricta |
| Q11c | «Después de empezar a estar afiliado o afiliada por ese trabajo, ¿hubo algún tiempo en que siguió trabajando allí pero dejó de estar afiliado o afiliada?» | Larga, con flexión de género repetida | «Después de su primera afiliación por ese trabajo, ¿hubo algún tiempo en que siguió trabajando allí sin estar afiliado o afiliada?» | E4 y CD-4. Conservar la ayuda sobre cambios posteriores al fin del trabajo |
| Q12 (ayuda) | Un párrafo sobre bruto, componentes y equivalencias de periodicidad | Densa; mezcla qué incluir con cómo convertir | Dos listas («Incluya» / «No incluya») y una línea de conversión por periodicidad | La revisión experta sobre facturas y pagos variables (§5) sigue pendiente |
| Q13 | Dos oraciones: contexto de pagos vencidos y pregunta de frecuencia | Concepto de «plazo vencido» abstracto | «En los últimos 12 meses, de los pagos de ese trabajo que ya tenían que hacerle, ¿con qué frecuencia no le pagaron a tiempo?» | HARM-01 define con precisión «plazo vencido» y NA. Mantener la ayuda íntegra |
| Q15.01 | «¿las condiciones que le comunicaron o acordaron con usted incluían días de vacaciones en los que seguiría recibiendo su pago?» | Larga | «Según lo que le dijeron o acordaron, ¿ese trabajo incluía vacaciones pagadas?» | La definición operativa («días en los que seguiría recibiendo su pago») debe pasar a la ayuda. Requiere revisión laboral y jurídica (HARM-02) |

## 3. Sin propuesta

- C1, Q2, Q3, Q4, Q6, Q11a, Q11b y Q14 se consideran suficientemente claras para R0.
- Su comprensión se sigue verificando en CP-10.
- Las etiquetas de actividad de Q4 tampoco se modifican. El prototipo añade una ayuda de búsqueda por términos equivalentes que no cambia el texto visible de las opciones.

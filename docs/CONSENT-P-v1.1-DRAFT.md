# Borrador de la hoja P-v1.1: textos de la organización (060)

- **Estado:** **borrador, sin efecto** (D-060-5). No está en el código, no tiene huella y no se muestra a nadie.
- **Alcance:** solo para quienes participen en una **campaña futura**. **R1 sigue con P-v1.0** y sus respuestas se rigen por lo que esa hoja dijo; esta versión no se les aplica nunca.
- **Para entrar en vigor:**
  - aprobar el texto;
  - la revisión jurídica (V-02, preguntas 2 y 6);
  - congelar una versión nueva de la hoja, con su huella, su anclaje y su acta;
  - añadirla a la lista de hojas de `linkage.one` (ADR-0038 D38-04).
- Solo cambian los textos de la organización; el resto de P-v1.0 se conserva.

## Cambios respecto de P-v1.0

| P-v1.0 | Propuesta P-v1.1 | Por qué |
|---|---|---|
| C-1: «…Es un cálculo de un solo sentido, no un cifrado que se pueda descifrar: con el código no se obtiene el RUC. THEMIS no guarda ni el RUC ni el nombre.» | «…Es un cálculo de un solo sentido: el código por sí solo no revela el RUC, y THEMIS no guarda ni el RUC ni el nombre. **Pero quien tenga la clave secreta y la lista pública puede saber a qué organización corresponde el código. Esa clave la custodia solo el investigador responsable, fuera del servidor.**» | Elimina la lectura de que nadie puede saber la organización |
| C-5: «…Saber a qué organización corresponde exige la clave secreta, que custodia solo el investigador responsable.» | «…Solo el investigador responsable, con esa clave y en su propia computadora, puede saber a qué organización corresponde un código. **Lo hará para analizar en conjunto las respuestas sobre cada organización y, de forma excepcional y registrada, para comprobar la calidad de una respuesta concreta.** Nunca comunicará a nadie, tampoco a la organización, qué organización eligió una persona, ni lo usará para contactar a personas u organizaciones.» | Informa de forma expresa la consulta individual (F-4), su finalidad y sus límites |
| C-3: «…por eso no se publicarán resultados por organización sin controles de privacidad aprobados.» | «…por eso no se publicará ningún resultado de una organización con menos de 10 respuestas, ni cruzado con el lugar o la ocupación, ni sin controles de privacidad aprobados.» | Hace visibles a quien participa los criterios esenciales de ADR-0039 |

## Texto nuevo de riesgo (se añade a C-7)

> «Si una persona de su organización supiera que usted participó, los resultados de una organización con pocas respuestas podrían darle pistas sobre lo que usted respondió. Por eso THEMIS no muestra resultados de organizaciones con pocas respuestas y publica en tramos los resultados casi unánimes.»

## Lo que no cambia

- La organización sigue siendo opcional, con las mismas rutas alternativas.
- El retiro elimina la respuesta y su código de organización.
- Las cuentas de análisis siguen sin leer el código.

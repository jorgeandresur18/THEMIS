# THEMIS: complemento S1-R1 del prerregistro MNEMOSYNE (borrador v0.2)

> **BORRADOR, sin depositar ni aprobar** (042, 26-12-2026). Complementa el [borrador de prerregistro v0.1](MNEMOSYNE-PREREGISTRATION-DRAFT-v0.1.md) y no lo edita. Recoge lo que cambia para el piloto R1 con la variante S1 y las decisiones del responsable de 042. Se completa después de CP-10 y de la revisión metodológica (V-04), y se deposita con la huella de la versión congelada (CP-04, D-6) **antes** de la primera respuesta real.

## 1. Relación con el prerregistro v0.1

Para todo lo que este complemento no cambia, rige el prerregistro v0.1 (preguntas de investigación, hipótesis descriptivas, estados y denominadores, plan de análisis, datos faltantes, exclusión, sensibilidad, reproducibilidad, desviaciones y secuencia del depósito).

Si hay contradicción, prevalece este complemento, y la contradicción se registra como precisión en el depósito.

## 2. Cambios

| # | Apartado del v0.1 | Cambio | Fundamento |
|---|---|---|---|
| A-01 | §1 Versión y estado | Variante **S1**, instrumento `THM-INSTR-S1-v1.0`, diccionario `THM-DICT-S1-v1.0`, hoja `THM-CONSENT-S1-v1.0` y catálogo `THM-CAT-DPA2026`, con las huellas del congelamiento ‹por completar› | R-05; ADR-0032 y ADR-0033 |
| A-02 | §4 Instrumento | S1 v0.4 (o la versión que salga de CP-10) en lugar de S0. Añade: organización empleadora opcional (V18, P18, V20 y PAR, más la referencia seudónima `ORG-`, fuera de las respuestas); ocupación por subgrupo CIUO 08 (V21); décimos y utilidades (Q15.02 a Q15.04); afiliación derivada de V05 | ADR-0030 a ADR-0032 |
| A-03 | §6 Meta | **Meta operativa: 400 respuestas válidas** (antes, 300). El límite `L = 500` respuestas guardadas, máximo estricto, no cambia. Tampoco cambian la duración máxima de 56 días ni las reglas PA′-1 a PA′-13. La meta no detiene ni prolonga la captación (PA′-8), y **no garantiza representatividad estadística** | R-09 |
| A-04 | §2 PI-5 y §11 | **Ningún resultado por debajo de la provincia** durante esta fase. El cantón sigue siendo opcional en el cuestionario: se guarda como respuesta y se valida su pertenencia a la provincia, pero no aparece en ninguna tabla ni salida de esta fase. Se elimina la desagregación cantonal excepcional de PI-5 | R-09 |
| A-05 | §11 Divulgación | Se mantiene `k = 10` con supresión complementaria (R-13, provisional, pendiente de V-04). Ninguna tabla por organización ni por referencia `ORG-`. Ninguna clasificación de organizaciones | R-13, R-17; AGENTS.md §4.8 |
| A-06 | §10 Exclusión | Duplicados técnicos por la clave de envío (K02), según ADR-0027. Las respuestas retiradas con su código antes del congelamiento se eliminan y no se reponen (PA′-7) | ADR-0026 y ADR-0027; R-07 |
| A-07 | §8 Plan de análisis | En S1, PI-2 se desagrega también por V18 (tipo de organización), nunca por organización. V21 solo se describe a nivel de subgrupo, con `k = 10` | Protocolo §10.5; ADR-0032 |
| A-08 | §12 Reproducibilidad | Perfil de datos real impuesto por la base (`r0010`), instantánea H11 `H11-UED-SEL-1.0.0` (SHA-256 `a28c224d…e4ee`) y anclajes reales ‹huella del manifiesto› | ADR-0033 |
| A-09 | §13 Limitaciones | Muestra voluntaria por canales declarados. Alojamiento fuera de Ecuador. El listado del SRI tiene fechas de actualización distintas por provincia (04-08-2025 y 07-08-2026). Los códigos `SYN-V18-*` y `SYN-V20-*` son categorías heredadas, no marcas de datos sintéticos (R-06) | Acta H11; R-06 |
| A-10 | §14 Desviaciones | Todo cambio tras el depósito se registra como desviación fechada, con su motivo, antes de ver resultados | Prerregistro v0.1 §14 |

## 3. Pendiente antes del depósito

1. Resultados de CP-10 y, si los hay, cambios con su versión (P-v0.9 o S1 v0.5).
2. Dictamen de V-04 sobre A-03, A-04, A-05 y los sinónimos CIUO y términos CIIU.
3. Textos de la hoja v1.0 que dependen de V-01 y V-02.
4. Huellas del congelamiento (A-01 y A-08).
5. Ratificación definitiva de PP-03 (alternativa A′), CP-06 y CP-17, que siguen pendientes según el v0.1.
6. **Registro.** Elegir dónde se deposita. Una opción habitual es OSF Registries: sus condiciones y si admite a un investigador independiente están **pendientes de verificación**. El depósito lo hace el responsable.
7. Declaración de conflictos de interés (CP-13).

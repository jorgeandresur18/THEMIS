# THEMIS: Metodología de investigación (MNEMOSYNE) y especificación de APOLLO

**Revisión:** 0.1 | **Fecha:** 13 de diciembre de 2026 | **Fase:** ATHENA | **Estado:** borrador para revisión  
**Base:** [ERS v0.7](THEMIS-ERS-v0.7.md) §9, §14; RF-17, RF-18; ADR-0008, ADR-0019 (revisión experimental de ADR-0015). La activación documental conserva APO-07 como revisión obligatoria y no modifica métodos, rúbricas ni elegibilidad matemática.

> **Estado científico.** Todas las formulaciones de este documento son **propuestas metodológicas no validadas**. D-08 las aprueba solo de forma provisional, sujetas a revisión científica adicional. Ningún resultado de APOLLO es una probabilidad, una determinación jurídica ni evidencia de superioridad de la neutrosofía. Las referencias bibliográficas están **pendientes de localización y verificación** (§9); no se citan como verificadas.

---

## 1. Propósito

1. Definir cómo MNEMOSYNE produce conocimiento reproducible: preguntas, datos admisibles, protocolos, registros y publicación.
2. Especificar matemáticamente APOLLO (métodos neutrosóficos y líneas base), sus propiedades verificables, sus casos límite y sus limitaciones.

## 2. Líneas de investigación y alcance por versión

| Línea | Pregunta | 0.1 (MVP) | 0.3 en adelante |
|---|---|---|---|
| THM-R01 | Detección de posibles discrepancias de afiliación | Casos sintéticos para pruebas de reglas | Registros aportados legítimamente, con autorización |
| THM-R02 | Modalidades ofrecidas en pymes | — | Ofertas públicas reutilizables; entrevistas voluntarias (RF-25, RF-26) |
| THM-R03 | Distribución de la mora patronal | Certificados sintéticos | Series agregadas institucionales |
| THM-R04 | Discrepancias pagos/acuerdos | Casos sintéticos | Registros autorizados |
| THM-R05 | Valor de la representación neutrosófica | Implementación, propiedades y demostración | Experimento comparativo preregistrado (RF-18) |

## 3. Principios

1. **Preregistro:** hipótesis, métricas, particiones y análisis se fijan por escrito **antes** de ver los resultados de prueba.
2. **Reproducibilidad:** cada ejecución registra commit, versión de método, rúbrica (hash), parámetros, semilla, hash del dataset y entorno.
3. **Separación de datos:** desarrollo y prueba disjuntos; el conjunto de prueba se usa una sola vez por hipótesis.
4. **Resultados negativos:** se publican igual que los positivos.
5. **Independencia del etiquetado:** las etiquetas de referencia las asignan especialistas que no diseñaron la rúbrica y que no conocen la salida de los métodos.
6. **Muro diagnóstico/investigación (RB-12):** ningún expediente personal entra al corpus científico sin base jurídica, autorización y evaluación de conflicto de interés.
7. **No sobreafirmar:** las conclusiones se limitan al corpus evaluado; las muestras no probabilísticas no se extrapolan a la población.

## 4. Especificación de APOLLO

### 4.1 Proposición y notación

Una **proposición** p es un enunciado concreto sobre un hallazgo; nunca sobre la reputación de una empresa. Ejemplo: «existe una posible discrepancia entre los períodos trabajados y los períodos de afiliación declarados entre 2026-01-01 y 2026-06-30».

Cada tipo de proposición tiene una **rúbrica** versionada R = (K, w, tablas de calidad, reglas de relevancia) con:
- K = {k₁,…,kₙ}, n ≥ 1, criterios predefinidos.
- w_k ≥ 0 con W = Σ w_k > 0; pesos normalizados ŵ_k = w_k / W.

Una **evidencia** e es una tupla (k(e), π(e), s(e), q(e), a(e), g(e)):

| Símbolo | Dominio | Significado | Origen |
|---|---|---|---|
| k(e) | K | Criterio al que se refiere | Rúbrica |
| π(e) | {+, −, 0} | Polaridad: apoya p, apoya ¬p, neutra/inconclusa | Rúbrica aplicada a datos estructurados |
| s(e) | [0,1] | Fuerza o relevancia de la evidencia para el criterio | Rúbrica |
| q(e) | [0,1] | Calidad: q_ver(nivel de verificación) · q_age(antigüedad respecto de `as_of`) | Tablas de la rúbrica |
| a(e) | [0,1] | Ambigüedad interpretativa | Rúbrica |
| g(e) | identificador | Grupo de procedencia (mismo documento, misma declaración o mismo registro de origen) | DIKE/HERMES |

E_k es el conjunto de evidencias del criterio k, y G_k la partición de E_k por procedencia.

**Tablas de calidad ilustrativas (NO calibradas; requieren revisión de especialistas):**

| Nivel de verificación | q_ver | | Antigüedad respecto de `as_of` | q_age |
|---|---|---|---|---|
| declarado | 0,5 | | ≤ 90 días | 1,0 |
| documental | 0,8 | | 91–365 días | 0,8 |
| oficial | 1,0 | | > 365 días | 0,5 |
| | | | fecha desconocida | 0,7 |

**Dominio común.** Evidencia con ID, criterio, identificador de proposición y alcance (sujeto sintético y período), fecha observada opcional y procedencia raíz opcional. Solo se combinan elementos cuyo alcance coincide con el evaluado y cuya fecha no es posterior a `as_of`; registrar exclusiones. La fecha ausente usa la fila de calidad «desconocida». Una evidencia derivada hereda su raíz conocida; si no puede resolverse, se marca desconocida. IDs con contenidos distintos se rechazan; duplicados exactos del mismo ID se canonicalizan como uno. Las puntuaciones de entrada `s`, `a`, `q` y pesos usan decimales finitos de hasta seis posiciones en [0,1]. Pesos cero se excluyen de **todos** los cálculos y banderas evaluativas, conservando su registro explicativo; debe quedar al menos un peso positivo. `q` se deriva de la rúbrica versionada en la demo; los vectores unitarios pueden suministrar directamente `q`.

### 4.2 Método de referencia `apollo.wm`

Es una instanciación de la media de ERS v0.4 §9.1. Por criterio sin evidencia usar `(0,1,0)`. Con evidencia, obtener `p = max(s·q)` favorable y `n = max(s·q)` contrario, con máximo vacío cero. Si `p > n`, usar `(p,1−p,0)`; si `n > p`, `(0,1−n,n)`; si empatan, usar `(0,a*,0)`, donde `a* = max(max a, 1−max q)` si el empate es en cero, y `a* = 1` si el empate es positivo. La reducción es simétrica, conserva abstención ante empate positivo y pierde la coexistencia intr criterio: las trazas conservan ambos máximos. Agregación: T = Σ ŵ_k t_k, I = Σ ŵ_k i_k, F = Σ ŵ_k f_k.

**Proposición 1 (restricción de independencia).** Bajo esa rúbrica, para todo criterio k:
- (a) t_k · f_k = 0, de modo que un mismo criterio no puede expresar apoyo y refutación a la vez;
- (b) si k no es neutro, t_k + i_k + f_k = 1;
- (c) en consecuencia, T + I + F = 1 − Σ_{k neutro} ŵ_k (1 − a_k) ≤ 1, y si no hay criterios neutros, I = 1 − T − F.

*Demostración:* directa por enumeración de los cuatro casos de la rúbrica y linealidad de la media ponderada. ∎

**Hallazgos de la revisión (punto 1 de la solicitud):**
1. La rúbrica restringe el dominio a T+I+F ≤ 1. I queda determinado por T y F solo si no hay reducción neutra de suma menor a uno. Esta restricción pertenece a la rúbrica, no a la media vectorial ni a la ERS v0.4.
2. **No representa contradicción intra-criterio**: T y F altos a la vez solo surgen de criterios distintos, y entonces se diluyen. Con k₁ en apoyo pleno y k₂ en refutación plena, con pesos iguales, se obtiene T = F = 0,5.
3. **Mezcla dos causas de indeterminación**: i = 1−q confunde «evidencia de baja calidad» con «ausencia de evidencia».
4. El máximo por signo evita multiplicar copias en la reducción, pero no recompensa corroboración ni permite rastrear con la tripleta el signo descartado.

**Decisión:** conservar `apollo.wm` como referencia con esta reducción explícita, identificada por versión en los registros.

### 4.3 Método candidato `apollo.nc` v0.2.0-exp (canales independientes)

**Paso 1: fuerza por grupo de procedencia y polaridad** (puntos 3 y 4 de la solicitud). Para cada grupo g ∈ G_k:

σ⁺_g = max{ s(e)·q(e) : e ∈ g, π(e)=+ }  (0 si no hay)  
σ⁻_g = max{ s(e)·q(e) : e ∈ g, π(e)=− }  (0 si no hay)

- **Deduplicación sin pérdida de contradicción:** dentro de un grupo se colapsan solo las evidencias de **igual polaridad** (máximo). Las polaridades opuestas dentro del mismo grupo se conservan ambas: un documento que se contradice a sí mismo aporta a t y a f, y además activa la bandera `internal_inconsistency(g)`.
- **Procedencia desconocida:** se agrupa en `unknown` y activa `unknown_provenance`; nunca se etiqueta ese grupo como una única fuente contradictoria. Ambas polaridades pueden contribuir a coexistencia si conciernen a la misma proposición y alcance. Una raíz conocida con máximos positivos en ambos signos sí activa `internal_inconsistency`.
- **Evidencia derivada:** hereda el grupo de su fuente (por ejemplo, un resumen de un documento).

**Paso 2: combinación entre grupos.** En 0.1 solo `max`: `t_k = max_g σ⁺_g`, `f_k = max_g σ⁻_g`, con máximo vacío cero. No presupone independencia estadística ni premia corroboración. `prob_sum` queda fuera de implementación y API hasta justificar independencia entre raíces y revisar sus cotas; con dos fuerzas 0,6 sumaría 0,84 y no satisface la cota `t_k ≤ max q` de `max`.

**Paso 3: indeterminación por canales propios** (independiente de la polaridad):
- m_k = 1 si E_k = ∅; 0 en otro caso (ausencia).
- a_k = max{ a(e) : e ∈ E_k } (ambigüedad; 0 si E_k = ∅).
- u_k = 1 − max{ q(e) : e ∈ E_k } (déficit de calidad; 1 si E_k = ∅).
- **i_k = max(m_k, a_k, u_k)**.

**Paso 4: agregación entre criterios** (la media ponderada de la ERS §9.1 se conserva):

T = Σ ŵ_k t_k  I = Σ ŵ_k i_k  F = Σ ŵ_k f_k

T, I, F ∈ [0,1] y 0 ≤ T+I+F ≤ 3; no se impone ninguna suma.

**Proposición 2 (alcanzabilidad abstracta).** En el modelo matemático continuo, con `q=1` y `s,a` libres, todo punto del cubo puede construirse para un criterio. Para entradas discretas solo se afirma para valores representables dentro del dominio y una rúbrica que los permita. Esto no demuestra independencia estadística ni alcanzabilidad de todo el cubo con una rúbrica aplicada.

*Construcción:*
- Si t = f = 0 e i = 1: sin evidencias.
- Si t = f = 0 e i < 1: una evidencia neutra con q = 1 y a = i.
- En otro caso: q = 1 en todas; una evidencia + con s = t (si t > 0), una − con s = f (si f > 0), en grupos distintos, y a = i en alguna de ellas. Entonces u = 0, m = 0, i_k = a = i. ∎

En particular, los ocho vértices del cubo, incluido (1,1,1), son alcanzables, a diferencia de `apollo.wm`.

**Acoplamiento residual:** con `max`, `t_k,f_k ≤ max q = 1−u_k` (máximo vacío cero). Si ninguna ambigüedad contribuye a I, las medias satisfacen `T+I ≤ 1` y `F+I ≤ 1`. Aun así, criterios distintos pueden producir valores moderados de apoyo e indeterminación simultáneamente. La rúbrica debe evitar contar una misma observación en varios criterios sin justificación.

**Proposición 3 (consistencia de la tripleta).** Si cada criterio de peso positivo está vacío o tiene una única evidencia direccional con `s=1` y `a=0`, WM y NC producen la misma tripleta. El vacío da `(0,1,0)` en ambos; un único signo da magnitud `q` y `i=1−q`, incluso si `q=0`. No se afirma igualdad de sus trazas. ∎

### 4.4 Contradicción: intensidad absoluta frente a equilibrio relativo (punto 5)

| Indicador | Definición | Rango | Interpreta |
|---|---|---|---|
| Intensidad global K_abs | min(T, F) | [0,1] | Cuánto apoyo y refutación coexisten en términos absolutos |
| Intensidad localizada K_peak | max_k min(t_k, f_k) | [0,1] | Contradicción más fuerte dentro de un criterio, sin dilución por pesos |
| Equilibrio B | min(T,F) / max(T,F); **indefinido** si max(T,F) = 0 | [0,1] | Cuán parejas son las fuerzas (1 = empate), con independencia de su magnitud |

El indicador C propuesto en la primera respuesta de ATHENA medía solo el equilibrio. Por ejemplo, (T,F) = (0,05; 0,05) y (0,9; 0,9) daban ambos C = 1, aunque el primero es un empate débil y el segundo un conflicto fuerte. La corrección consiste en **reportar siempre intensidad y equilibrio por separado**.

| Caso | T | F | K_abs | B | Lectura |
|---|---|---|---|---|---|
| Empate débil | 0,05 | 0,05 | 0,05 | 1,00 | Equilibrado pero poco intenso |
| Conflicto fuerte | 0,90 | 0,90 | 0,90 | 1,00 | Equilibrado e intenso |
| Predominio | 0,90 | 0,10 | 0,10 | 0,11 | Desequilibrado; contradicción menor |
| Sin evidencia direccional | 0 | 0 | 0 | indefinido | Nunca se reporta como 0 ni como 1 |

**K_abs y K_peak no se ordenan entre sí.** Con k₁ = (1,0,0) y k₂ = (0,0,1) a pesos iguales: K_peak = 0 y K_abs = 0,5 (contradicción entre criterios). Con un solo criterio (0,8; 0; 0,8) de peso 0,5 y otro ausente: K_peak = 0,8 y K_abs = 0,4. Por eso se reportan ambos.

### 4.5 Etiqueta epistémica y abstención

Parámetros **ilustrativos no calibrados** (versionados en `params`): τ_K = 0,50; τ_I = 0,50; τ_min = 0,30.

- Calcular banderas independientes: `conflict = K_peak ≥ τ_K o K_abs ≥ τ_K`; `insufficient = I ≥ τ_I`; `weak = max(T,F) < τ_min`; `ambiguous` indica ambigüedad positiva en algún criterio participante y no se deduce de la contradicción. Conservar los componentes `m,a,u` en trazas.
- `abstains` si hay conflicto, insuficiencia, debilidad o empate. Mostrar todas las causas simultáneamente. La etiqueta de presentación usa prioridad `conflict`, `insufficient`, `weak`, empate direccional (`conflict` con motivo `tie`), luego signo predominante. La etiqueta no cambia los hallazgos DIKE. Revisión humana para conflicto o empate; no se toman decisiones normativas.
- WM usa el mismo etiquetado a partir de sus puntuaciones; `K_peak` de WM vale cero por su reducción. Mostrar por separado la coexistencia que perdió la reducción, sin atribuirla al indicador de WM.

### 4.6 Líneas base (punto 7)

**B0 `baseline.kleene3` v0.1 (determinista, tres valores, con abstención).** Parámetro q_min = 0,5.
- pos_k = ∃ e ∈ E_k con π = + y `s(e)·q(e) ≥ q_min`; neg_k análogo. El identificador `kleene3` expresa tres valores por criterio; el voto ponderado no reclama implementar conectivos de Kleene.
- v_k = VERDADERO si pos_k ∧ ¬neg_k; FALSO si neg_k ∧ ¬pos_k; DESCONOCIDO en otro caso.
- W_V, W_F y W_D son las sumas de ŵ por valor. Etiqueta: si W_D ≥ ½ → `insufficient`; si W_V > W_F → `support_predominant`; si W_F > W_V → `refutation_predominant`; si no → `conflict`.

**B1 `baseline.fuzzy` v0.1 (grado único).** Parámetros δ = 0,10 y τ_c = 0,50.
- μ_k = ½ (1 + σ⁺_k − σ⁻_k), con σ^±_k = max sobre E_k de s·q por polaridad; si E_k = ∅, μ_k = ½.
- Certeza c_k = 0 si E_k = ∅; max q en otro caso.
- μ = Σ ŵ_k μ_k y c = Σ ŵ_k c_k.
- Etiqueta: si c < τ_c → `insufficient`; si μ ≥ ½ + δ → `support_predominant`; si μ ≤ ½ − δ → `refutation_predominant`; si no → `weak`.

### 4.7 Propiedades verificables

Se implementan como pruebas de propiedades con Hypothesis (D-10) y como pruebas de ejemplo.

| ID | Propiedad | Métodos |
|---|---|---|
| P1 | T, I, F, K_abs, K_peak ∈ [0,1]; B en el mismo intervalo solo si está definido | wm, nc |
| P2 | Sin evidencias en ningún criterio ⇒ (0,1,0), K = 0, B indefinido, etiqueta `insufficient` | wm, nc |
| P3 | Criterio sin evidencia ⇒ (t_k,i_k,f_k) = (0,1,0) | wm, nc |
| P4 | Invertir signos permuta T/F e invariantes I/K/B en WM y NC; en B0 permuta votos V/F y en B1 transforma μ en 1−μ y conserva c | todos |
| P5 | Sobre el mismo conjunto de criterios, pesos y corte, añadir evidencia + elegible sin rectificar otras entradas no disminuye T y no altera F. No implica monotonía de I ni de la etiqueta. | nc |
| P6 | Copiar el mismo contenido bajo otro ID y la misma raíz no altera puntuaciones ni banderas; trazas y hash pueden cambiar | nc |
| P7 | Preservación de contradicción: si un grupo contiene + con s·q = x y − con s·q = y, entonces t_k ≥ x y f_k ≥ y | nc |
| P8 | Invariancia de salida canónica ante permutaciones de entradas con las mismas claves estables | todos |
| P9 | Puntuaciones invariantes al reescalado por c > 0 si todos los pesos resultantes siguen en el dominio y la escala es exacta; no implica hash idéntico | todos |
| P10 | Alcanzabilidad abstracta como en Proposición 2; pruebas finitas con q=1 y s,a representables, incluidos los vértices | nc |
| P11 | B indefinido ⇔ T = F = 0 | wm, nc |
| P12 | Consistencia: en las condiciones de la Proposición 3, nc = wm | nc, wm |
| P13 | Misma entrada canónica, versión, corte y parámetros ⇒ cálculo serializado idéntico; no incluye metadatos operativos | todos |
| P14 | Cotas de agregación: min_k t_k ≤ T ≤ max_k t_k (análogo para I y F) | wm, nc |
| P15 | Con `max`, t_k y f_k no superan el máximo q del criterio | nc |
| P16 | Restricción de wm (Proposición 1): sin criterios neutros, T+I+F = 1 | wm |

### 4.8 Casos límite (punto 6)

| Caso | Comportamiento especificado |
|---|---|
| K vacío | Error de validación (método indefinido) |
| Todos los pesos 0 | Error de validación |
| Peso negativo, NaN o valor fuera de [0,1] | Error de validación |
| Evidencia de un criterio ajeno a la rúbrica | Error de validación |
| q(e) = 0 | Fuerza cero; `u=1` solo si no hay ninguna evidencia con q positivo. No es ausencia (`m=0`). |
| s(e) = 0 | Aporta 0 a t/f; sí cuenta para presencia y calidad |
| Un solo criterio | ŵ = 1; K_abs = K_peak |
| Grupo con + y − de máxima fuerza | t_k = f_k = 1; bandera `internal_inconsistency` |
| Todas las evidencias de procedencia desconocida | Un solo grupo `unknown`; bandera |
| Evidencia sin fecha | q_age = valor «desconocida» de la tabla |
| Evidencia posterior a `as_of` | Se excluye y se reporta como `future_evidence_excluded` |
| Valores en el límite de redondeo (p. ej. 0,99995) | Se cuantiza solo en la salida (4 decimales, ROUND_HALF_EVEN); comparaciones de umbral sobre el valor exacto |
| T = F > 0 con K bajo τ_K | Si no hay insuficiencia ni debilidad, etiqueta `conflict` por empate; si las hay, conservar motivo de abstención correspondiente. |

### 4.9 Aritmética y reproducibilidad
- Usar `fractions.Fraction` en la biblioteca estándar para operaciones y comparaciones exactas a partir de decimales finitos. Redondear solo al serializar, a cuatro decimales con mitad al par sobre el cociente exacto; cero se representa como `"0.0000"`. B nulo solo si los valores internos T y F son exactamente cero. No inferir las banderas ni el equilibrio a partir de números redondeados.
- Entrada canónica: JSON UTF-8 sin espacios de formato, claves ordenadas, fechas ISO y decimales normalizados sin exponentes ni ceros finales. Ordenar criterios por código, evidencia por ID y grupos por clave; mantener orden semántico donde exista. Incluir proposición, alcance, `as_of`, método/versión, rúbrica/hash y parámetros. Trazas ordenadas y salidas sin reloj; auditar inmutabilidad de entradas. Guardar `input_sha256` sobre esos bytes.
- Se persisten `method_code`, `method_version`, rúbrica (código, versión y hash), `params`, el detalle por criterio y las banderas.
- APOLLO no lee el reloj: la antigüedad se calcula contra `as_of`.

### 4.10 Limitaciones por método (punto 8)

| Método | Limitaciones |
|---|---|
| `apollo.wm` | Rúbrica restrictiva; pierde oposición intr criterio en la tripleta; confunde causas de indeterminación y diluye por pesos |
| `apollo.nc` | Calidad, relevancia, ambigüedad y pesos sin calibrar; `max` ignora corroboración; evidencia neutra de alta calidad puede reducir I sin añadir respaldo ni refutación; `weak` sigue obligando a abstenerse si no hay fuerza direccional; dependencia entre criterios y autoridad de procedencia requieren revisión; no es probabilidad |
| B0 `kleene3` | Sin gradación; un umbral duro q_min provoca saltos; confunde conflicto y ausencia dentro de DESCONOCIDO |
| B1 `fuzzy` | Un solo grado: μ = ½ no distingue ignorancia de conflicto; la certeza no recoge la ambigüedad |
| Teoría de la evidencia | Fuera de 0.1; evaluación bibliográfica y de pertinencia pendiente si se propone para RF-18. |

### 4.11 Cuestiones para la revisión científica independiente
**Punto de paso previo a APO-01…06:** el responsable registra una revisión científica de la rúbrica, reducción WM, comparabilidad de B0/B1, procedencia, dominio, umbrales ilustrativos y vectores §5. Puede aprobar un experimento de software para datos ficticios o pedir cambios; la aprobación no valida científicamente el método y no bloquea ATLAS. No iniciar implementación APOLLO antes de esta decisión (APO-07).
1. ¿Es adecuado `max` como operador intra-criterio para i_k, o debe ponderar ausencia, ambigüedad y calidad?
2. ¿Conviene mantener la media ponderada entre criterios o usar agregaciones con criterios críticos (por ejemplo, mínimo sobre criterios obligatorios)?
3. Validez de las tablas q_ver y q_age, y procedimiento de elicitación de expertos.
4. Elección entre `max` y `prob_sum` y criterios de independencia entre procedencias.
5. Definición operativa de ambigüedad a(e).
6. Formas alternativas de medir la contradicción (por ejemplo, divergencias entre distribuciones de apoyo) y su relación con K_abs y B.
7. Pertinencia de añadir una línea base de teoría de la evidencia o de lógica subjetiva.

## 5. Datos sintéticos

- Generador determinista con semilla, versionado en `research/synthetic/`, con *dataset card* (propósito, generador, semilla, distribución, limitaciones).
- Identificadores `SYN##########` y nombres «… SINTÉTICA …» (ADR-0010).
- **Escenarios APOLLO de referencia** (con etiqueta esperada por construcción, solo para pruebas de software, **no** como verdad experimental):

Salvo indicación, un criterio de peso 1, alcance coincidente, fecha igual a `as_of`, `s=1`, `a=0` y `q=1`. `+q`/`−q` indican signo y calidad; distintas evidencias tienen raíces distintas salvo indicación. Resultados exactos en orden `(T,I,F)`; `B` se redondea solo al serializar.

| Código | Entrada exacta | Resultado esperado NC |
|---|---|---|
| S01 | Sin evidencias | `(0,1,0)`; K_abs=K_peak=0; B nulo; `insufficient` |
| S02 | `+1` | `(1,0,0)`; B=0; `support_predominant` |
| S03 | `−1` | `(0,0,1)`; B=0; `refutation_predominant` |
| S04 | `+0.8` y `−0.8`, raíces distintas | `(0.8,0.2,0.8)`; K_abs=K_peak=0.8; B=1; `conflict` |
| S05 | Como S04, con misma raíz conocida y `a=1` en la primera evidencia | `(0.8,1,0.8)`; conflicto, insuficiencia, ambigüedad y `internal_inconsistency`; abstiene |
| S06 | Dos `+0.8` de misma raíz y con IDs distintos | `(0.8,0.2,0)`; mismas puntuaciones y banderas que un solo ítem |
| S07 | Pesos iguales: `+1` en k₁ y `−1` en k₂ | `(0.5,0,0.5)`; K_abs=0.5; K_peak=0; B=1; `conflict` |
| S08 | `+0.5` | `(0.5,0.5,0)`; `insufficient` por igualdad al umbral |
| S09 | `+1` con `a=0.9` | `(1,0.9,0)`; ambigüedad e insuficiencia; abstiene |
| S10 | Calidad oficial, fecha 366 días antes del corte | `(0.5,0.5,0)`; fecha posterior al corte, en vector separado, se excluye y da S01 con bandera |
| S11 | Como S04, ambas raíces desconocidas | Igual tripleta que S04; `unknown_provenance`, sin `internal_inconsistency` |
| S12 | `+1` y `−1`, ambos con `s=0.05` | `(0.05,0,0.05)`; K_abs=K_peak=0.05; B=1; etiqueta `weak` |
| S13 | k₁ de peso 1 con `+1`; k₂ de peso 0 con `+1` y `−1` | Igual a S02; k₂ no activa conflicto |
| S14 | `+1` con `s=0.00001` | `(0.00001,0,0)`; T se muestra `0.0000`, B se muestra `0.0000`, no nulo |
| S15 | `+1` de otro período, más un ítem neutro `q=1` de alcance válido | `(0,0,0)`; B nulo; `weak`, sin elevar la fuerza del otro período |

**Comparación exacta, misma entrada S04.** WM: `(0,1,0)`, B nulo, `insufficient`, conserva los dos máximos 0,8 en la traza. NC: como tabla. B0: `(W_V,W_F,W_D)=(0,0,1)`, `insufficient`. B1: `μ=0.5`, `c=0.8`, `weak`. En S02, los cuatro indican apoyo, con WM=NC=`(1,0,0)`, B0=`(1,0,0)` en su propio espacio de votos y B1=`(1,1)` en `(μ,c)`. No confundir representaciones ni tratar los vectores como etiquetas científicas.

**Ejemplo resuelto (`apollo.nc`, `combine = max`).** Proposición de afiliación con criterios k₁ (cobertura frente a trabajo, w = 0,5), k₂ (consistencia documental, w = 0,3) y k₃ (completitud de fechas, w = 0,2).

| e | k | π | s | q | a | g |
|---|---|---|---|---|---|---|
| e1 | k₁ | + | 1 | 0,5 | 0 | A |
| e2 | k₁ | − | 1 | 0,8 | 0 | B |
| e3 | k₁ | + | 1 | 0,5 | 0 | A (duplicado) |
| e4 | k₂ | − | 0,6 | 0,8 | 0,2 | B |

- k₁: t = 0,5 (e1 = e3 deduplicadas), f = 0,8, i = max(0, 0, 1−0,8) = 0,2.
- k₂: t = 0, f = 0,48, i = max(0, 0,2, 0,2) = 0,2.
- k₃: (0, 1, 0).
- T = 0,25; F = 0,544; I = 0,36.
- K_abs = 0,25; K_peak = 0,5; B = 0,4596.
- Etiqueta: `conflict`, porque K_peak ≥ τ_K. La contradicción localizada en k₁ no se diluye por los pesos.

## 6. Diseño experimental (0.3, RF-18: no se ejecuta en 0.1)

1. **Corpus:** escenarios sintéticos estratificados por tipo (completo, faltante, contradictorio, baja calidad, duplicado, procedencia desconocida), generados por un procedimiento distinto del usado para diseñar la rúbrica.
2. **Etiquetado:** al menos dos especialistas independientes asignan una etiqueta de {apoyo, refutación, conflicto, insuficiente}, sin ver las salidas. Acuerdo medido con κ de Cohen o α de Krippendorff (a fijar en el preregistro). Los desacuerdos se resuelven mediante un procedimiento documentado.
3. **Partición:** desarrollo (ajuste) y prueba (una sola evaluación), agrupando familias de escenarios y raíces antes de dividir. Registrar semilla, hashes y reglas contra contaminación entre variantes.
4. **Hipótesis (borrador, a preregistrar):**
   - H1: comparar error selectivo de NC, WM, B0 y B1 en coberturas comparables; si se formula no inferioridad, registrar margen, tamaño muestral y regla inferencial por adelantado.
   - H2: la concordancia de las etiquetas de `apollo.nc` con las de los especialistas es mayor que la de B0 y B1.
   - La detección de conflicto **no** se evalúa como ventaja, porque es parcialmente cierta por construcción (amenaza de validez reconocida).
5. **Métricas:** fijar antes de prueba la correspondencia entre etiquetas y abstenciones, denominadores, escenarios sin etiquetas direccionales y ordenamiento de confianza por método. Reportar cobertura sobre todos los ejemplos elegibles, error selectivo sobre los decididos y métricas por clase indicando cómo cuentan abstenciones. Comparar riesgo-cobertura en puntos alcanzables comunes, sin ajustar umbrales sobre prueba; registrar concordancia y resultados negativos.
6. **Análisis:** comparaciones pareadas sobre los mismos casos (por ejemplo, prueba de McNemar para errores pareados) e intervalos por bootstrap. El tamaño de muestra se justifica en el preregistro.
7. **Amenazas a la validez:** circularidad rúbrica-etiquetas; sesgo del generador sintético; transferencia limitada a datos reales; sobreajuste de umbrales; efecto del orden de las reglas de etiquetado.
8. **Datos reales autorizados** (si existen): se evalúan por separado, con base jurídica y revisión ética.

## 7. Registros y gestión de datos de investigación

| Artefacto | Ubicación | Contenido mínimo |
|---|---|---|
| Protocolo / preregistro | `research/protocols/` | Preguntas, hipótesis, métricas, análisis, fecha y versión |
| Dataset card | `research/synthetic/` | Generador, semilla, hash, distribución, limitaciones |
| Registro de experimento | `research/experiments/<id>/` | Commit, métodos, versiones, rúbrica (hash), parámetros, partición, resultados, errores y desviaciones del protocolo |
| Informe | `research/experiments/<id>/REPORT.md` | Resultados, incluidos los negativos, y limitaciones |

Los notebooks no contienen datos reales y se ejecutan de principio a fin antes de registrar resultados.

## 8. Ética

- En 0.1 no hay participantes humanos.
- Antes de RF-25 y RF-26: revisión ética y jurídica independiente, consentimiento específico, autorización separada para audio y retirada efectiva (ERS §14.1).
- Ningún dato de expedientes privados entra al corpus (RB-12).
- El conflicto de interés del responsable (posibles reclamaciones laborales propias) se declara y se separa (ERS §15).

## 9. Bibliografía pendiente de localización y verificación

Las siguientes obras o líneas se mencionan **solo como conceptos de referencia**. Deben localizarse, leerse y verificarse (autor, título, año, editorial o revista, páginas) **antes** de citarse en cualquier documento o publicación. No se aportan datos bibliográficos que no se hayan verificado.

| Concepto | Autoría asociada (a verificar) |
|---|---|
| Neutrosofía, lógica y conjuntos neutrosóficos | F. Smarandache |
| Conjuntos neutrosóficos de valor único | H. Wang, F. Smarandache, Y. Zhang, R. Sunderraman |
| Conjuntos difusos | L. A. Zadeh |
| Conjuntos difusos intuicionistas | K. T. Atanassov |
| Lógica de tres valores | S. C. Kleene |
| Lógica de cuatro valores | N. D. Belnap |
| Teoría de la evidencia y su crítica ante conflicto | A. P. Dempster; G. Shafer; L. A. Zadeh |
| Lógica subjetiva | A. Jøsang |
| Concordancia entre evaluadores | J. Cohen (κ); K. Krippendorff (α) |
| Prueba de McNemar | Q. McNemar |
| Clasificación selectiva y riesgo-cobertura | Literatura a identificar |

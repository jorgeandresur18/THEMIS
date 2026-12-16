# THEMIS — Protocolo científico MNEMOSYNE (v0.1, MNE-05)

**Estado: MNE-05 CERRADO — APROBADO DOCUMENTALMENTE PARA R0, VARIANTE S0.** Redactado en PROMPT 024-B.1 y corregido en 024-B.1.1, 024-B.1.3 y 024-B.1.5. El autor aceptó el dictamen **APROBADO CON OBSERVACIONES** de 024-B.1.4 y autorizó el cierre documental el 16 de diciembre de 2026 (TRABAJO), condicionado a las precisiones del [anexo B](#anexo-b-historial-de-correcciones). El [anexo C](#anexo-c-comprobaciones-documentales-con-casos-sintéticos) recoge los cotejos de escritorio. Es un documento **exclusivamente documental, con ejemplos sintéticos**: no autoriza formularios publicados, contacto con participantes, recopilación real, fase cognitiva, implementación, importación de catálogos reales, depósito del preregistro ni el cierre de las Puertas B o B-R. Las referencias normativas e institucionales están **pendientes de verificación**; nada aquí es dictamen jurídico ni ético. No existe convenio, acceso ni autorización institucional alguna.

**Base.** [ERS v0.8 vigente](THEMIS-ERS-v0.8.md) (SHA-256 `07CB5C8B…EA9C`), [acta de activación](ATHENA-ERS-v0.8-APPROVAL.md) (SHA-256 `CD02E35E…5E7F`), [registro de observaciones vinculantes](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md), [propuesta MNEMOSYNE](MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md), [borrador del cuestionario](MNEMOSYNE-QUESTIONNAIRE-DRAFT-v0.1.md), [especificación del UED](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md) y [DATA-GOVERNANCE §7](DATA-GOVERNANCE.md#7-datos-de-investigación-mnemosyne).

**Precedencia.** Prevalecen la ERS v0.8 y, para las condiciones de MNE-05 a MNE-07, el registro de observaciones vinculantes. Este protocolo **precisa** la propuesta y el borrador del cuestionario sin modificarlos (sus huellas se conservan). Las precisiones que afectan a variables o ítems son **propuestas** para MNE-06 y MNE-07.

**Decisiones del responsable.** En 024-B.1.3 el responsable **ratificó** PP-02, PP-07, PP-08, PP-09 y el traspaso de verificación de OV-05-02, 04, 06, 07, 08, 10 y 11; **adoptó provisionalmente** la alternativa A′ de PP-03; y mantuvo provisionales PP-01, PP-04, PP-05, PP-06 y pendiente PP-10 (§19). La autorización se transcribe literalmente en el [registro de cumplimiento](MNEMOSYNE-MNE-05-OBSERVATIONS-COMPLIANCE.md). Estas ratificaciones son **metodológicas para el diseño documental R0** y no autorizan ninguna actividad real.

**Documentos asociados de MNE-05.** [Borrador de preregistro R0](MNEMOSYNE-PREREGISTRATION-DRAFT-v0.1.md) y [registro de cumplimiento y traspaso](MNEMOSYNE-MNE-05-OBSERVATIONS-COMPLIANCE.md). Las tablas normativas de §§7.2, 7.3, 10.3, 12.2, 13.2, 13.3 y 20 se reproducen literalmente en el preregistro, donde sus referencias de sección (§) remiten a este protocolo; las reglas en prosa, de forma condensada sin cambio de contenido. Si difieren, rige este protocolo y se registra el conflicto.

**Notación.** Para evitar barras verticales en las tablas, las bases condicionadas se escriben `N_apl(Y; X = x)`: denominador de `Y` restringido a las respuestas con `X = x`.

**Independencia.** Redactado y corregido por la misma sesión. Las comprobaciones del anexo C son **autocomprobaciones documentales**, no una revisión independiente ni una validación funcional. El cierre exige una verificación independiente focalizada y la autorización expresa del responsable.

---

## 1. Planteamiento del problema

La [ERS v0.8](THEMIS-ERS-v0.8.md) §1 fija como prioridad de THEMIS el estudio de posibles irregularidades de afiliación a la seguridad social: ausencia, inicio posterior, discontinuidades y contradicciones entre declaraciones y condiciones de trabajo. El dominio A aborda estas cuestiones **caso por caso**, en expedientes privados con reglas deterministas. Falta una descripción **agregada** de lo que las personas trabajadoras declaran sobre su afiliación, su modalidad contractual y sus condiciones efectivas de trabajo.

El problema de investigación es **descriptivo y exploratorio**: ¿qué configuraciones de afiliación, contratación, jornada, remuneración, subordinación y beneficios **declaran** personas que trabajaron en Ecuador en los últimos 12 meses y responden voluntariamente a un instrumento sin identificación directa, y con qué grado de incertidumbre declarada?

El estudio **no** determina infracciones, no estima prevalencias nacionales ni evalúa empleadores, y no convierte respuestas en evidencia de expedientes (RB-12, RB-16).

## 2. Justificación

**Científica.** Una descripción estructurada de declaraciones permite (a) identificar qué conceptos jurídicos comprenden mal los participantes, (b) describir dentro de la muestra la coexistencia de indicios de dependencia con prestación de servicios, (c) medir el desconocimiento declarado y la no respuesta, y (d) producir instrumento, diccionario y análisis reproducibles (RF-41) reutilizables en un estudio con diseño probabilístico autorizado. El «no sé» es un resultado sustantivo.

**Social.** Una descripción agregada, con limitaciones explícitas y sin señalar a personas ni organizaciones, puede informar el debate público y académico, siempre que el estudio no genere daño: represalias, reidentificación, estigmatización o expectativas de asesoría jurídica individual.

**Proporcionalidad.** El beneficio esperado es informativo y metodológico. El diseño prioriza minimización (RNF-16), divulgación controlada (RNF-17) y voluntariedad, y acepta perder detalle antes que aumentar el riesgo.

## 3. Objetivos

**Objetivo general (OG).** Describir, dentro de una muestra voluntaria y sin identificación directa, las condiciones de afiliación a la seguridad social, contratación, jornada, remuneración, subordinación y beneficios que declaran personas que trabajaron en Ecuador en los últimos 12 meses, con su incertidumbre explícita y su distribución territorial agregada, sin generalizar a la población.

| ID | Objetivo específico | PI | Tablas (§13.3) |
|---|---|---|---|
| OE-1 | Describir el último estado y la trayectoria de afiliación declarados en el empleo de referencia | PI-1 | T-02, T-08 (CD-4) |
| OE-2 | Describir la ausencia de afiliación en el último estado según modalidad contractual, sector, jornada, remuneración y región | PI-2 | T-03 a T-07; T-08 (CD-3, complementario) |
| OE-3 | Describir la coexistencia de prestación de servicios con factura e indicios declarados de subordinación | PI-3 | T-08 (CD-1, CD-2) |
| OE-4 | Cuantificar el desconocimiento y la no respuesta por ítem y su efecto sobre las conclusiones | PI-4 | T-11; SA-03 |
| OE-5 | Describir la distribución territorial agregada, bajo control de divulgación | PI-5 | T-07, T-12, T-13 |
| OE-6 | Documentar la calidad del instrumento y el flujo de participación | Transversal | T-14, T-15; T-16 solo en S1 |

## 4. Preguntas de investigación

Todas se refieren a la **muestra alcanzada** y al **empleo de referencia** (§8.4); ninguna se refiere a la población ni a una organización concreta.

- **PI-1.** ¿Qué proporción de las respuestas declara, en el empleo de referencia, (a) ausencia de afiliación en el último estado (E1), (b) ausencia durante toda la relación (E2), (c) afiliación iniciada posteriormente (E3) y (d) interrupciones (E4)? ¿Con qué frecuencia se declara al menos uno de E3 y E4 (unión CD-4), y con qué frecuencia se observa la «coexistencia declarada» de ambos (solo P3 del desglose de CD-4)?
- **PI-2.** ¿Cómo se distribuye E1 según modalidad contractual (V04), sector (V03), jornada (V08), rango de remuneración (V09) y región derivada (V01), dentro de la muestra? Como análisis complementario, ¿con qué frecuencia se declara contrato con relación de dependencia sin afiliación en el último estado (CD-3)? En S1, también según naturaleza jurídica (V18), nunca según organización.
- **PI-3.** ¿Con qué frecuencia coexisten declaraciones de prestación de servicios con factura (V04, V10) con indicios declarados de subordinación: horario fijado (V11) y, adicionalmente, jornada habitual de 40 horas o más (V08) (CD-1, CD-2)?
- **PI-4.** ¿Qué proporción de las respuestas a las que se aplicó cada ítem contiene NS, PNR, OM o AB (§12.2), y entre qué límites quedarían los resultados cubiertos por SA-03 (§13.5.1): E1 a E4, CD-1 a CD-4 y E1 dentro de cada fila de T-03 a T-07a? La no aplicabilidad (NA y SE) se describe aparte y no es dato faltante.
- **PI-5.** ¿Cómo se distribuyen territorialmente, dentro de la muestra, E1 (por región, provincia y, excepcionalmente, cantón) y la modalidad contractual V04 (por región y provincia; **no** por cantón)? Las diferencias territoriales no se interpretan como poblacionales.

## 5. Niveles de afirmación

El estudio distingue cuatro niveles y **solo trabaja con los dos primeros**. Ninguna salida asciende de nivel.

| Nivel | Qué es | En este estudio | Ejemplo sintético |
|---|---|---|---|
| 1. Declaración del participante | Lo que una persona responde sobre su empleo de referencia | Única materia prima (RB-16) | `SYN-R0-0007` declara «No» en V05 |
| 2. Configuración declarativa | Combinación preregistrada de declaraciones que, **si fuera cierta**, merecería examen; o señal de revisión de calidad | Solo en agregados (§7.3) | Proporción con factura y horario fijado |
| 3. Evidencia verificable | Documento, registro o comprobación con procedencia | **No se recoge.** Corresponde al dominio A | — |
| 4. Infracción jurídicamente determinada | Conclusión de una autoridad competente | **Fuera del alcance de THEMIS** (ERS §1) | — |

Las salidas dicen «declaran», «en la muestra» y «configuración declarativa», nunca «incumple», «infringe», «evade» ni «es dependiente». No se formulan acusaciones contra empleadores, reales o hipotéticos, ni se elaboran rankings o perfiles (RB-19).

## 6. Hipótesis

**Expectativas descriptivas y exploratorias** sobre la muestra, preregistradas y **no confirmatorias** (OV-05-05, RB-17). No se contrastan con interpretación poblacional, no establecen causalidad y se informan con independencia de su sentido. Ningún resultado se formula como infracción ni como prevalencia.

| ID | Expectativa descriptiva | Operacionalización | Advertencias |
|---|---|---|---|
| HE-1 | E1 es más frecuente entre quienes declaran servicios con factura que entre quienes declaran contrato con relación de dependencia (V04) | Diferencia en puntos porcentuales de E1 entre ambos grupos, cada uno sobre `N_apl(V05; V04 = x)` (T-03) | La falta de afiliación de quien factura puede ser coherente con su régimen; no indica dependencia ni incumplimiento (RB-04, PA-05) |
| HE-2 | La proporción de CD-4 verdadero es mayor en antigüedad baja (B1 o B2) que en antigüedad no baja (B3, B4 o B5) | CD-4 verdadero sobre `N_apl(CD-4; V07 = b)` por banda y por grupo; E3 sobre `N_apl(V06b; V07 = b)` y E4 sobre `N_apl(V06c; V07 = b)`. Bandas en §6.1. V07 = PNR, OM o AB en fila «sin valor sustantivo» (T-09) | **Tiempo de exposición:** más antigüedad da más ocasión de interrupciones (E4), lo que actúa en sentido contrario a la expectativa. Se describe sin ajuste ni interpretación causal |
| HE-3 | E1 es más frecuente entre quienes declaran retrasos frecuentes o constantes (V12 en {Frecuente, Siempre}) que entre quienes declaran retrasos nunca u ocasionales (V12 en {Nunca, Ocasional}) | E1 sobre `N_apl(V05; V12 = x)` por categoría y por grupo; fila «V12 sin valor sustantivo»; V12 = NA y SE se excluyen y se cuentan **en nota** (T-10) | Coexistencia, no relación causal ni indicio sobre un empleador |
| HE-4 | La tasa de no respuesta informativa `m(v)` es mayor en ítems con conceptos jurídicos que en ítems fácticos | Definiciones y estados de evaluación en §6.2 (T-11) | Hipótesis metodológica: informa la revisión del instrumento |

### 6.1 Bandas de antigüedad (V07)

`d` es la duración declarada del empleo de referencia. Las bandas son exhaustivas y no se solapan; MNE-07 debe redactar las opciones de forma que reproduzcan estos límites.

| Banda | Límites | Grupo HE-2 |
|---|---|---|
| B1 | `0 ≤ d < 6 meses` | Baja |
| B2 | `6 meses ≤ d ≤ 12 meses` | Baja |
| B3 | `12 meses < d ≤ 3 años` | No baja |
| B4 | `3 años < d ≤ 5 años` | No baja |
| B5 | `d > 5 años` | No baja |

### 6.2 HE-4: definición y estados de evaluación

- **Conjuntos.** Jurídicos: V04, V06a, V06b, V06c y cada ítem de V14. Fácticos: V07, V08.
- **Medida.** `m(v) = (NS(v) + PNR(v)) / N_apl(v)`; OM y AB se informan aparte. Comparación con fracciones exactas, sin redondeo.
- **Comparabilidad de opciones.** Si todos los ítems comparados ofrecen NS y PNR, se usa `m(v)`. Si alguno no ofrece NS, se usa `m_PNR(v) = PNR(v) / N_apl(v)` para todos, y se declara. Si alguno no ofrece PNR, la comparación es **no evaluable**.
- **Base metodológica.** Un ítem entra en la comparación solo si `N_apl(v) ≥ 20` (base mínima propuesta, PP-12, pendiente de ratificación antes del depósito). Es un criterio **metodológico**, independiente del umbral de divulgación `k = 10`.
- **Estados:**

| Estado | Condición |
|---|---|
| No evaluable | Algún conjunto queda sin ítems elegibles (por `N_apl(v) = 0` o por base menor que la mínima), o las opciones no son comparables |
| Coherente | `min(m) de jurídicos > max(m) de fácticos` |
| No coherente | `max(m) de jurídicos ≤ min(m) de fácticos` |
| Mixto | Cualquier otro caso evaluable |

Los estados son mutuamente excluyentes y exhaustivos. La evaluación se hace internamente sobre valores no suprimidos; la supresión de celdas de T-11 por divulgación **no** cambia el estado y **no** lo convierte en no evaluable.

Las hipótesis experimentales sobre computación neutrosófica **no** se formulan en este protocolo (§14, RB-20, OV-05-09).

## 7. Dimensiones de investigación

### 7.1 Dimensiones y variables

Identificadores de la [propuesta §2](MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md#2-matriz-preliminar-de-variables), salvo la descomposición conceptual de V06 (§7.2), cuyos identificadores definitivos asigna **MNE-06**.

| Dimensión | Variables | Papel | Límite interpretativo |
|---|---|---|---|
| Afiliación: último estado | V05 | Resultado principal (E1) | Declaración; no verifica el registro institucional |
| Afiliación: trayectoria | V06a, V06b, V06c | Resultados (E2, E3, E4, CD-4) | El participante puede no conocer su historial |
| Duración del empleo | V07 | Contexto (HE-2) | Bandas amplias (§6.1) |
| Descuentos declarados | V13 | Señal de revisión CD-5 | Un descuento declarado no prueba aportación efectiva |
| Modalidad contractual declarada | V04, V10 | Agrupación; CD-1 a CD-3 | Categorías pendientes de revisión experta (OV-07-11) |
| Remuneración | V09 | Contexto | Rangos en múltiplos del salario básico con valor pendiente (D-28, OV-06-11) |
| Jornada laboral | V08 | Indicio adicional (CD-2) | Jornada habitual declarada |
| Subordinación | V11 (y V08 en CD-2) | Indicios declarados | No concluyen dependencia (RF-09, RB-04) |
| Beneficios declarados | V14 | Contexto; HE-4 | Lista pendiente de revisión jurídica |
| Pagos | V12 | Contexto (HE-3) | Frecuencia percibida |
| Contexto sectorial y territorial | V03, V17, V02, V16, V01 | Estratificación | Divulgación según §15 |
| Organización empleadora (solo S1) | V18, actividad registrada derivada, procedencia individual | Estratificación por tipo, nunca por organización | Afirmación del cliente (OV-05-11) |

Variables **excluidas**: V15 (D-21); edad y género (D-22); en S0, V18, V19, actividad registrada, selector institucional e identificadores empresariales (PP-09, ratificada); y todas las «Excluidas en la fase inicial» de la propuesta. No se recogen identificadores institucionales asociados a las respuestas científicas.

### 7.2 Clasificación de la afiliación declarada

**Componentes conceptuales** (propuesta para MNE-06; la descomposición de V06 atiende además OV-07-06):

| Componente | Contenido | Categorías propuestas | Período | Aplicabilidad |
|---|---|---|---|---|
| V05 | **Último estado** de afiliación en el empleo de referencia | Sí, No, NS, PNR | Hoy si el empleo continúa; al terminar si terminó | Siempre |
| V06a | Afiliación **en algún momento** de la relación | Sí, No, NS, PNR | Toda la relación | Siempre |
| V06b | **Momento de inicio** de la afiliación | Desde el inicio, Después del inicio, NS, PNR | Toda la relación | Solo si V06a = Sí; en otro caso, salto estructural |
| V06c | **Interrupciones** de la afiliación | Sí, No, NS, PNR | Toda la relación | Solo si V06a = Sí; en otro caso, salto estructural |
| V07 | **Duración** del empleo de referencia | Bandas B1 a B5 (§6.1) + PNR (NS a valorar en MNE-06) | Desde su inicio hasta hoy o hasta su término | Siempre |

**Estados analíticos:**

| Estado | Denominación | Verdadero | Falso | Indeterminado | No aplicable |
|---|---|---|---|---|---|
| E1 | Sin afiliación declarada en el último estado | V05 = No | V05 = Sí | V05 en NS, PNR, OM o AB | No se prevé |
| E2 | Sin afiliación declarada durante toda la relación | V06a = No | V06a = Sí | V06a en NS, PNR, OM o AB | No se prevé |
| E3 | Afiliación iniciada posteriormente | V06b = Después del inicio | V06b = Desde el inicio | V06b en NS, PNR, OM o AB | V06b = SE (V06a distinto de Sí) |
| E4 | Interrupciones de afiliación declaradas | V06c = Sí | V06c = No | V06c en NS, PNR, OM o AB | V06c = SE (V06a distinto de Sí) |

**Reglas:**

1. E3 y E4 pueden coexistir; su unión es CD-4 (§7.3), sin doble conteo.
2. **E2 no se infiere de E1.** V05 = No con V06a = Sí describe una afiliación que existió y no consta en el último estado.
3. **Ningún componente se completa a partir de otro**; las coherencias solo se marcan.
4. **Incoherencia lógica IL-1:** V05 = Sí y V06a = No. Se marca (RL-06) y no se corrige.
5. Un valor sustantivo en V06b o V06c con V06a distinto de Sí, o un SE en V06b o V06c con V06a = Sí, viola la regla de salto y se rechaza (RL-04). Por eso, en datos válidos, E3 y E4 son no aplicables **si y solo si** V06a no es Sí.
6. Los límites de SA-03 para E3 y E4 son **condicionales a V06a = Sí**.

### 7.3 Configuraciones declarativas preregistradas

Combinaciones definidas **antes** de ver datos. Se informan solo como agregados con su denominador y bajo control de divulgación. No se aplican a respuestas individuales con fines de decisión ni se comunican como hallazgo sobre una persona u organización. No son infracciones jurídicas.

**Cuatro estados lógicos.** Cada configuración y cada componente toma, en cada respuesta: **verdadero (V)**, **falso (F)**, **indeterminado (I)** o **no aplicable (NAp)**. Para componentes elementales: V o F según el valor sustantivo; I si el ítem está en NS, PNR, OM o AB; NAp si está en NA o SE.

**Conectores (lógica de Kleene ampliada).**

- `A OR B`: V si alguno es V; F si ambos son F; NAp si ninguno es V y alguno es NAp; I en otro caso.
- `A AND B`: aplica la **precedencia F > NAp > I > V**: F si alguno es F; si no, NAp si alguno es NAp; si no, I si alguno es I; V si ambos son V.

| ID | Denominación | Definición | PI |
|---|---|---|---|
| CD-1 | Factura y horario fijado | `(V04 = Servicios con factura OR V10 = Sí) AND V11 = Sí`. Componentes: `A = (V04 = Servicios con factura)`, `B = (V10 = Sí)`, `C = (V11 = Sí)`; V11 en {No, En parte} hace C falso | PI-3 |
| CD-2 | Factura, horario fijado y jornada de 40 h o más | `CD-1 AND J`, con `J = (V08 en {40 h, 41–48 h, >48 h})` según la matriz de §7.3.1 | PI-3 |
| CD-3 | Contrato con relación de dependencia sin afiliación declarada en el último estado | `(V04 = Contrato con relación de dependencia) AND E1`. **No mide subordinación**: combina modalidad declarada y último estado | PI-2 (complementario a T-03) |
| CD-4 | Afiliación tardía o interrumpida declarada | `E3 OR E4`, con la regla de aplicabilidad de §7.3.2 | PI-1 |
| CD-5 | **Señal de revisión:** descuento de aporte sin afiliación en ningún momento | `(V13 incluye «aporte a seguridad social») AND E2` | Calidad (T-15) |

#### 7.3.1 CD-2: matriz exhaustiva

**Estados de la jornada (V08) para el componente J:**

| Estado de jornada | Valores de V08 | Estado lógico de J | Indicador auxiliar |
|---|---|---|---|
| Satisface | 40 h, 41–48 h, >48 h | V | — |
| No satisface | <20 h, 20–39 h | F | — |
| Variable | Variable | I | **Jornada variable** |
| Desconocida | NS, PNR, OM, AB | I | — |
| No aplicable | NA (solo si MNE-06 la añade) | NAp | — |
| Salto estructural | SE | NAp | — |

**Resultado de CD-2 = CD-1 AND J** (precedencia F > NAp > I > V):

| CD-1 \ J | Satisface | No satisface | Variable | Desconocida | No aplicable (NA) | Salto estructural (SE) |
|---|---|---|---|---|---|---|
| V | **V** | F | **I** (con indicador «jornada variable») | I | NAp | NAp |
| F | F | F | F | F | F | F |
| I | I | F | I | I | NAp | NAp |
| NAp | NAp | F | NAp | NAp | NAp | NAp |

**Precisiones:**

- **«Jornada variable» no es un quinto estado**: es un indicador auxiliar descriptivo que se informa como «de los cuales, con CD-1 verdadero y jornada variable» dentro de los indeterminados de CD-2. Solo se marca cuando CD-1 es V y V08 = Variable. Con **CD-1 indeterminado y jornada variable**, CD-2 es I **sin** el indicador, porque la indeterminación no se debe solo a la jornada.
- **Combinaciones imposibles con las reglas actuales:** CD-1 = NAp (V04, V10 y V11 no prevén NA ni saltos) y J en NA o SE (V08 no tiene NA ni regla de salto en la propuesta). Sus resultados se definen por completitud; si MNE-06 introdujera esos estados, las reglas ya cubren el resultado.
- **Denominadores:** `N_apl(CD-2) = N_val − NAp(CD-2)`; `N_det(CD-2) = V + F`. Los indeterminados (incluidos los de jornada variable) pertenecen a `N_apl(CD-2)` y entran en el límite superior de SA-03 porque podrían ser verdaderos.

#### 7.3.2 CD-4: matriz exhaustiva y desglose

**Aplicabilidad.** CD-4 es NAp cuando V06a = No (corresponde a E2). Cuando V06a está en NS, PNR, OM o AB, V06b y V06c son SE por la regla de salto, pero CD-4 es **I**: la trayectoria es desconocida, no inexistente. Cuando V06a = Sí, E3 y E4 solo pueden ser V, F o I (regla 5 de §7.2).

| V06a | E3 | E4 | CD-4 | Desglose |
|---|---|---|---|---|
| Sí | V | F | **V** | P1: solo E3 |
| Sí | F | V | **V** | P2: solo E4 |
| Sí | V | V | **V** | P3: E3 y E4 |
| Sí | V | I | **V** | P4: E3 con E4 indeterminado |
| Sí | I | V | **V** | P5: E4 con E3 indeterminado |
| Sí | F | F | F | — |
| Sí | F | I | I | — |
| Sí | I | F | I | — |
| Sí | I | I | I | — |
| No | NAp (SE) | NAp (SE) | NAp | — |
| NS, PNR, OM o AB | NAp (SE) | NAp (SE) | **I** | — |
| Sí | NAp (SE) en E3 o E4 | — | Imposible | Rechazo por RL-04 |
| Distinto de Sí | V, F o I en E3 o E4 | — | Imposible | Rechazo por RL-04 |

**Garantías.** P1 a P5 son mutuamente excluyentes (difieren en el par de estados de E3 y E4) y exhaustivos: un CD-4 verdadero exige V06a = Sí y al menos un componente V, y los únicos pares con al menos un V son los cinco listados, porque con V06a = Sí ningún componente puede ser NAp. Por tanto `P1 + P2 + P3 + P4 + P5 = CD-4 verdadero`, sin doble conteo. El desconocimiento nunca se interpreta como ausencia.

**Denominadores:** `N_apl(CD-4) = N_val − (respuestas con V06a = No)`; `N_det(CD-4) = V + F`.

#### 7.3.3 CD-5 e incoherencias

- **CD-5 no es una incoherencia lógica.** Puede reflejar confusión conceptual o una posible discrepancia (descuento sin afiliación declarada). Se describe en T-15 y no excluye respuestas.
- **No** constituyen señal ni contradicción: V13 con aporte y V05 = No cuando V06a = Sí, porque V13 describe la situación habitual en los 12 meses y V05 el último estado (§8.6): el aporte pudo descontarse mientras hubo afiliación.
- **Incoherencias lógicas (RL-06):** solo IL-1. MNE-06 puede añadir otras solo si justifica su imposibilidad con los períodos de §8.6. SA-01 excluye únicamente las respuestas con incoherencias lógicas.

Cualquier configuración nueva tras ver datos es **exploratoria posterior** (§13.6).

## 8. Unidad de análisis, población y referencia

### 8.1 Unidad de análisis

La **respuesta válida** a una versión aprobada del instrumento (M01), que describe **un** empleo de referencia. No es la persona (no se verifica unicidad), ni el empleador, ni el territorio. Las unidades de divulgación son **celdas agregadas** que cumplen §15.

### 8.2 Población objetivo, población alcanzada y muestra

- **Población objetivo:** personas mayores de edad que, en los 12 meses anteriores a su respuesta, trabajaron en Ecuador para otra persona, empresa, institución u organización, mediante relación laboral o prestación de servicios a cambio de pago.
- **Población alcanzada:** quienes reciben la invitación por los canales declarados y deciden responder. **No** es la población objetivo (RB-17).
- **Muestra analítica:** respuestas válidas de la instantánea congelada, tras §12.1.

### 8.3 Criterios de inclusión y exclusión (OV-05-01)

Coherentes con los filtros F1 (mayoría de edad) y F2 (trabajo en Ecuador en los últimos 12 meses). La redacción de F2 deberá expresarlos en MNE-07.

| Situación | Tratamiento | Justificación y condiciones |
|---|---|---|
| 18 años o más (F1) | **Incluida** | Mayoría de edad declarada, no verificada |
| Menor de 18 años | **Excluida**: termina sin guardar respuesta | Protección reforzada |
| Trabajo en Ecuador en los últimos 12 meses, para otra parte, a cambio de pago | **Incluida** | Población objetivo |
| Trabajo exclusivamente fuera de Ecuador | **Excluida** | Fuera del ámbito |
| Sector público | **Incluida** | Los regímenes pueden diferir (pendiente de verificación); no se infiere el régimen (RB-23). En S0 no se separa por tipo de entidad |
| Trabajo doméstico remunerado | **Incluida** | Empleador persona natural nunca identificado (RB-22). Riesgo elevado de reidentificación y represalias: divulgación agregada superior (§15.2) |
| Cuenta propia **con** contratante principal identificable para la persona | **Incluida** | Núcleo de PI-3; el contratante no se identifica en el corpus |
| Cuenta propia **sin** contratante identificable | **Excluida** | Exclusión mediante F2, evaluada en la fase cognitiva |
| Prácticas y pasantías **remuneradas** | **Incluidas** con categoría propia en V04 (**PP-02, ratificada**) | La inclusión no determina por sí misma la naturaleza jurídica de la relación; revisión experta de la categoría (OV-07-11); SA-02 las excluye |
| Prácticas y pasantías **no remuneradas**, trabajo familiar no remunerado, voluntariado | **Excluidos** (PP-02) | Sin contraprestación |
| Pluriempleo | **Incluido** | Un único empleo de referencia (§8.5) |
| Empleo de referencia finalizado; persona hoy sin trabajo | **Incluida** | Ninguna pregunta presupone empleo actual (§8.6) |
| Persona en relación de subordinación con el investigador o captada en procesos de selección propios | **No se invita** | CP-13, CP-14 |

### 8.4 Empleo de referencia (IR-A1 y HR-A2 abiertos)

**Regla provisional (PP-01).** El empleo de referencia es **el trabajo con más horas acumuladas durante los últimos 12 meses**. Desempates, pluriempleo y comprensión se resuelven en MNE-07. Todas las preguntas sustantivas se refieren a ese único empleo.

**Organización de referencia (HR-A2).** Empleador, entidad contratante (incluida la intermediación o tercerización), organización donde se presta el trabajo y lugar efectivo de trabajo son conceptos distintos (RB-23). Insumo para MNE-07: (a) variables territoriales → **lugar efectivo de trabajo**; (b) V03 → **actividad del lugar donde trabaja**; (c) afiliación, jornada, pago, modalidad y subordinación → **relación con quien contrata**.

**Estado.** IR-A1 y HR-A2 **siguen abiertos** hasta su resolución coordinada en MNE-07 (OV-07-01 a OV-07-04 y OV-07-16), con validación en la fase cognitiva.

### 8.5 Pluriempleo

Quien tuvo varios trabajos aplica §8.4 y responde **solo** sobre el empleo de referencia. No se piden datos de los demás empleos y se omite provisionalmente el indicador de pluriempleo (PP-05).

### 8.6 Período de referencia (OV-05-02, IR-A1)

**Período único:** los **12 meses anteriores a la respuesta**. Delimita la elegibilidad (F2) y la elección del empleo de referencia. Las condiciones se describen como **situación habitual** en el empleo de referencia durante la parte de ese período en que se desempeñó. Excepciones declaradas: la trayectoria de afiliación y la duración, ancladas al empleo de referencia completo. V05 es el **último estado**; ninguna pregunta presupone empleo actual.

**Insumo obligatorio de MNE-06:**

| Variable | Período de referencia propuesto |
|---|---|
| V17, V02, V16 (y V01 derivada) | Lugar efectivo donde se desempeñó el empleo de referencia la mayor parte del tiempo dentro de los 12 meses |
| V03 | Actividad del lugar de trabajo del empleo de referencia, en el mismo período |
| V04, V10, V11 | Situación habitual en el empleo de referencia dentro de los 12 meses |
| V05 | Último estado en el empleo de referencia (hoy si continúa; al terminar si terminó) |
| V06a, V06b, V06c | **Toda la relación** del empleo de referencia, aunque haya comenzado antes de los 12 meses (excepción declarada) |
| V07 | Duración total del empleo de referencia hasta hoy o hasta su término (excepción declarada) |
| V08, V09, V12, V13, V14 | Situación habitual en el empleo de referencia dentro de los 12 meses |
| V18, actividad registrada, procedencia (solo S1) | Organización de referencia de §8.4 |
| M01 | Versión vigente al responder |
| M02 | Semana ISO de la respuesta (no se refiere al empleo) |

## 9. Alcance territorial

- **Ámbito:** Ecuador, implícito por F2.
- **Referencia:** lugar efectivo de trabajo, **nunca el domicilio** (D-20, RNF-16). V02 y V16 **opcionales**; V16 solo con lugar fijo; V01 derivada, no preguntada.
- **Remotos, itinerantes y sin lugar fijo:** sin cantón. En el trabajo remoto la provincia equivale en la práctica a la del domicilio: riesgo residual que evalúa PA-23 (OV-06-03).
- **Catálogo:** catálogo territorial oficial versionado, aportado por el responsable (requisitos en §21.2). Sin consultas automatizadas. Sin él, MNE-06 no se cierra (OV-06-04).
- **Geografías equivalentes (OV-06-05):** cuando un nivel contiene una sola unidad publicable del nivel inferior (ejemplo a verificar: región Insular y provincia de Galápagos), ambos niveles son **la misma celda** para la supresión y la reconstrucción por diferencia. La lista versionada se fija en MNE-06.
- **Nivel máximo por resultado:** E1, región, provincia si todas las celdas cumplen y cantón excepcionalmente en tabla de una dimensión (T-13); V04, región y provincia, **nunca cantón**.

## 10. Diseño metodológico

### 10.1 Tipo de estudio

**Observacional, transversal, descriptivo y exploratorio**, con muestra **voluntaria no probabilística**. Sin intervención, seguimiento ni análisis confirmatorio.

### 10.2 Muestreo (OV-05-03)

- **Estrategia:** conveniencia mediante **canales declarados y fechados** (`CH-01`, `CH-02`…), con descripción, fechas de apertura y cierre y texto de invitación aprobado (CP-14). Los canales concretos se aprueban antes de R1; no se supone colaboración institucional.
- **Captación (CP-14):** invitaciones neutrales; sin dirigirse a personas o empleadores concretos; sin captación mediante subordinación; sin incentivos que comprometan la voluntariedad; sin afirmar anonimato.
- **Canal (PP-04, provisional):** solo conteos **agregados** por canal, sin vincularlos con respuestas individuales.
- **Sin ponderación**; SA-05 desactivado (PP-08, ratificada).

### 10.3 Tamaño, duración y regla provisional de parada: alternativa A′ (PP-03)

**Adopción provisional del responsable** (024-B.1.3), pendiente de validación y ratificación definitiva antes del depósito y de CP-06. **No autoriza captación real.** Los valores son **objetivos operativos**, no resultados de un cálculo estadístico; ninguno garantiza tablas divulgables. Como aritmética mínima, una tabla de 4 regiones × 2 categorías requiere al menos 80 respuestas útiles incluso con un reparto perfectamente equilibrado: condición necesaria, no suficiente.

| Parámetro | Valor provisional |
|---|---|
| Meta operativa | 300 respuestas válidas |
| Límite `L` | **500 respuestas guardadas, máximo estricto** |
| Duración máxima | 56 días naturales |
| Ventana de gracia | **Ninguna** |

**Magnitudes distintas:**

| Magnitud | Definición | Uso |
|---|---|---|
| Eventos de participación | Aperturas de la información (si se pueden contar sin identificación), rechazos del consentimiento, terminaciones por F1 o F2, envíos rechazados por cierre | Conteos agregados (§12.3) |
| Consentimientos aceptados | Evento agregado | Describe la participación |
| Respuestas guardadas `C_g` | Envíos admitidos y almacenados | **Única** magnitud de parada |
| Respuestas válidas `N_val` | Guardadas que superan §12.1 en la instantánea | Análisis; no decide la parada |
| Respuestas útiles `U(Y)` | `N_sus(Y)` o `N_det(CD)` para cada resultado | Se informan; nunca deciden |
| Exposición total al instrumento | Todas las personas que ven la información o empiezan a responder | **No** está acotada por `L` ni se mide individualmente |

`C_g = 500` **no** equivale a 500 personas únicas (no se verifica unicidad) ni a un límite absoluto de exposición.

**Reglas que la futura implementación debe garantizar** (no se implementan en MNE-05):

| ID | Regla |
|---|---|
| PA′-1 | **Inicio:** 00:00 (`America/Guayaquil`) del día de apertura del primer canal aprobado; **vencimiento:** 23:59:59 del día 56 |
| PA′-2 | **Admisión atómica:** comprobar `C_g < 500` y el plazo vigente, almacenar e incrementar `C_g` en **una única operación atómica**; el orden de esa operación es el orden inequívoco de admisión de envíos simultáneos |
| PA′-3 | **Cierre por límite:** tras `C_g = 500`, todo envío se rechaza **sin almacenamiento sustantivo**; solo se cuenta el evento agregado |
| PA′-4 | **Cierre por plazo:** tras el vencimiento, todo envío se rechaza sin almacenamiento sustantivo, aunque la sesión se hubiera iniciado antes |
| PA′-5 | **Importaciones** (solo si se autorizan): se aplica el mismo límite. Un lote cuyas filas únicas excedan la capacidad restante (`500 − C_g`) se **rechaza completo** sin almacenamiento sustantivo, para no seleccionar filas por posición |
| PA′-6 | **Duplicados técnicos detectados antes de guardar** (misma clave de envío): no se almacenan ni incrementan `C_g` |
| PA′-7 | **Duplicados detectados después de guardar** y **retiros**: no reducen `C_g`, no se reponen y no reabren la captación |
| PA′-8 | **Meta de 300:** no detiene ni prolonga la captación |
| PA′-9 | **Pausas:** suspenden la admisión; el plazo **sigue corriendo**. La reanudación exige autorización documentada del aprobador independiente (CP-12) |
| PA′-10 | **Parada inmediata:** incidente de seguridad o privacidad; indicio de represalias o captación coercitiva; defecto del instrumento que altere el sentido de las respuestas. Reanudar exige versión corregida, desviación registrada (§17) y autorización |
| PA′-11 | **Pausa y revisión:** proporción anómala de marcas antiabuso o de duplicados técnicos, según el umbral de CP-17 (PP-10) |
| PA′-12 | **Sin reapertura automática ni reposición.** Terminación anticipada solo por motivos ajenos a los resultados, registrada |
| PA′-13 | **Prohibición:** ninguna decisión de parar, prolongar o reabrir se basa en los resultados ni en la divulgabilidad de las tablas |

Con PA′-2 a PA′-7, ningún escenario permite `C_g > 500` (anexo C, grupo E). CP-06 y CP-17 siguen pendientes.

**Antes del depósito:** precisar el instante exacto de corte de A′ y el tratamiento atómico de lotes concurrentes al ratificar PP-03. PP-10 sigue pendiente hasta resolver CP-17 y las condiciones previas al depósito.

**Alternativas no seleccionadas (antecedentes):** A, `L = 500` guardadas con ventana de gracia (`C_g` podía superar 500); B, `500 +` margen (aumenta la exposición); C, límite sobre consentimientos aceptados.

### 10.4 Validez del instrumento y fase cognitiva

Revisión experta laboral y jurídica (OV-07-11); pruebas de comprensión con respuestas sintéticas en R0. La **fase cognitiva** anterior al depósito tiene como finalidad **exclusiva** evaluar comprensión y usabilidad del instrumento: **no solicita, recibe ni almacena respuestas sustantivas** de la investigación, utiliza **ejemplos hipotéticos** y conserva únicamente **hallazgos agregados de comprensión** cuando estén expresamente autorizados. Requiere autorización específica mediante CP-10 y las condiciones aplicables; esa autorización **no autoriza el piloto**. Sus cambios producen versiones nuevas del instrumento y del diccionario (RF-29, RF-30). Secuencia completa en §20.

### 10.5 Organización empleadora: variantes S0 y S1 (OV-05-10)

| Variante | Contenido | Condición |
|---|---|---|
| **S0 — básica (PP-09, ratificada)** | Exclusivamente **Modalidad 3**. **Excluidos:** V18, V19, actividad económica registrada, selector institucional e identificadores empresariales asociados a respuestas | Variante científica básica |
| **S1 — futura condicionada** | Modalidades 1 y 3; la 3 siempre disponible y visible desde el inicio, sin penalización. D-36: tipo de organización declarado en categorías cerradas cuando no se encuentra | Solo si se aprueban D-38, D-41 y demás condiciones de C-02, y la Puerta B-R con CP-19 a CP-22. Privacidad del selector **no demostrada** (RNF-24, C-03) |
| Modalidad 2 | **Deshabilitada** | RB-22; requeriría D-39 |

La decisión PP-09 **no elimina** el UED ni el futuro desarrollo del selector institucional dentro de THEMIS. En S0 el sector público no se distingue por naturaleza jurídica; V03 describe la actividad del lugar de trabajo, no la naturaleza jurídica (RB-23).

**Solo para S1:**

- **Actividad registrada:** derivada del catálogo; **nunca** se copia ni se infiere de V03 (OV-06-14).
- **Procedencia individual:** `P18` (procedencia de V18) y `PAR` (procedencia de la actividad registrada), cada una con valores derivada, declarada o desconocida. Identificadores definitivos en MNE-06.
- **Prioridad:** selección confirmada → valores derivados; organización no encontrada o Modalidad 3 → V18 declarada o desconocida y actividad registrada desconocida; ambos valores para la misma variable → RL-08.
- **V19 como sesgo de cobertura:** la procedencia «derivada» se concentrará en organizaciones formales; T-16 la describe y SA-06 compara.
- **Valores derivados como afirmaciones del cliente (OV-05-11):** el servidor no verifica la selección ni la derivación; «derivada» no se rotula como verificada; toda salida con V18 o la actividad registrada incluye esta limitación.

Ninguna pregunta, tabla ni hipótesis por organización en ninguna variante.

## 11. Sesgos y amenazas a la validez (OV-05-07)

| Amenaza | Mecanismo | Mitigación | Cómo se informa |
|---|---|---|---|
| Selección y cobertura | Solo participa quien recibe la invitación; alcance digital desigual | Canales declarados y fechados | Población alcanzada, canales y fechas en toda salida |
| Cobertura digital | Instrumento en línea | RNF-21, CP-15 | Limitación declarada |
| Autoselección | Más participación de quien percibe problemas, o de quien desea mostrar que no los tiene | Invitación neutral; sin prevalencias poblacionales | Advertencia obligatoria (RB-17) |
| Canal | Cada canal alcanza perfiles distintos | Conteos agregados por canal | Descripción agregada |
| Recuerdo | Trayectoria de afiliación difícil de recordar | Componentes separados; NS explícito | `m(v)` por ítem (T-11) |
| Respuesta y deseabilidad social | Temor a represalias o a admitir informalidad | Sin identificación directa; PNR | PNR por ítem |
| Confusión de conceptos jurídicos | «Afiliación», «relación de dependencia», «beneficios» | Revisión experta; fase cognitiva; HE-4 | T-11; CD-5 como señal |
| Datos faltantes | NS, PNR, OM, AB (RB-18) | Estados distintos; sin imputación; SA-03 | Denominadores (§13.2) |
| Incoherencias | IL-1 | Marcado sin corrección; SA-01 | T-15 |
| Duplicados técnicos | Reenvío o fila repetida de un lote | RL-07, PA′-6 | T-14 |
| Duplicados no detectables | Una persona puede responder varias veces | No se añaden identificadores | Limitación declarada |
| Respuestas idénticas legítimas | Personas distintas con iguales respuestas | **No se eliminan ni se marcan** (OV-06-07) | — |
| Envíos fraudulentos o automatizados | Abuso | Controles sin identificación (CP-17); revisión documentada | T-15; SA-04 |
| Falta de verificación | Todo es declarativo | Niveles de §5 | Advertencia obligatoria |
| Cobertura del directorio (S1) | Formalidad sobrerrepresentada en «derivada» | T-16, SA-06 | Limitación declarada |
| Representatividad | Muestra voluntaria no probabilística | Sin prevalencias nacionales ni inferencia poblacional (PP-07) | Advertencia obligatoria |

## 12. Calidad, limpieza y exclusión

### 12.1 Reglas preregistradas

| ID | Condición | Tratamiento |
|---|---|---|
| RL-01 | Sin consentimiento afirmativo de la versión vigente | No se guarda nada (RF-31); evento agregado |
| RL-02 | No elegible por F1 o F2 | No se guarda; evento agregado (§12.3) |
| RL-03 | Versión de instrumento desconocida o retirada | Rechazo |
| RL-04 | Columnas o valores fuera del diccionario; columnas identificativas; violación de saltos (§7.2, regla 5; cantón con lugar no fijo); opciones excluyentes combinadas; cantón fuera de su provincia | Rechazo conforme a RF-33 y MNE-06 |
| RL-05 | Todos los ítems aplicables en NS, PNR, OM o AB | Se conserva y cuenta en `N_val`; no aporta valores sustantivos |
| RL-06 | Incoherencia lógica definida (IL-1) | Se marca, **no se corrige**; incluida en el principal, excluida en SA-01. CD-5 **no** es incoherencia |
| RL-07 | Duplicado técnico: el mismo envío repetido (misma clave de envío generada para ese envío, sin relación con la persona) o la misma fila de un lote importado (huella de lote y posición) | Se conserva una copia; las demás se descartan con traza. Las coincidencias de contenido entre envíos distintos **no** son duplicados (OV-06-07) |
| RL-08 | S1: valor derivado y declarado para la misma variable | Inconsistencia técnica; excluida de los análisis de organización |
| RL-09 | Marca de la revisión antiabuso documentada (CP-17, PP-10) | Se conserva marcada; se excluye **solo** si cumple un criterio aprobado antes de los datos; SA-04 compara |
| RL-10 | Retiro antes del congelamiento (si D-19 lo habilita) | Eliminación de la respuesta y derivados no agregados (RB-21) |
| RL-11 | Registro rotulado `SYN` en una instantánea real | Rechazo |

No se usan tiempos de respuesta: no se conservan marcas temporales más precisas que M02 (PA-24).

### 12.2 Estados de respuesta por ítem, guardado y abandono

| Estado | Código | Definición | Aplicable | Sustantivo |
|---|---|---|---|---|
| Valor sustantivo | — | Una categoría de la lista del ítem | Sí | Sí |
| Desconocimiento | NS | La persona eligió «No sé» | Sí | No |
| Preferencia de no responder | PNR | La persona eligió «Prefiero no responder» | Sí | No |
| Omisión | OM | Ítem **presentado** y aplicable, sin respuesta | Sí | No |
| No presentado por abandono | AB | Ítem aplicable que **no llegó a presentarse** porque la persona terminó antes de alcanzarlo | Sí | No |
| No aplica declarado | NA | La persona eligió «No aplica» | No | No |
| Salto estructural | SE | Ítem no presentado porque la regla de salto, evaluada con las respuestas guardadas anteriores, lo excluye | No | No |

**Regla de asignación.** Un ítem no presentado es **SE** si la regla de salto, aplicada a las respuestas anteriores guardadas, lo excluye; en otro caso es **AB**. Un ítem no presentado por abandono **nunca** se clasifica automáticamente como SE.

**Guardado y abandono (propuesta PP-11, a resolver en MNE-07):** una respuesta se guarda **solo por envío explícito**; el instrumento permite «terminar y enviar lo respondido» en cualquier momento posterior al consentimiento y los filtros. Efectos:

- **Abandono sin envío:** no se guarda respuesta y no afecta a `N_val`. La diferencia agregada entre consentimientos aceptados y respuestas guardadas no mide exclusivamente abandonos: también puede incluir, por ejemplo, exclusiones por filtros o envíos no admitidos. No se atribuye esa diferencia a causas individuales.
- **Envío anticipado:** los ítems presentados sin respuesta son OM; los no alcanzados son AB o SE según la regla de asignación.
- **Abandono después de presentar un ítem y antes de responderlo, con envío:** OM.
- Si MNE-07 adoptara un guardado progresivo, los ítems no alcanzados se codificarían igualmente como AB o SE, sin cambiar las definiciones estadísticas.

NA y SE **nunca** se convierten en valores sustantivos ni se imputan; NS, PNR, OM y AB tampoco, salvo en los supuestos rotulados de SA-03. La codificación detallada corresponde a MNE-06.

### 12.3 Participación y eventos (OV-05-08)

Solo **conteos agregados** por versión del instrumento, sin respuestas individuales de filtro o consentimiento, sin marcas de tiempo y sin vínculo con respuestas:

- **Eventos:** aperturas de la información (si se pueden contar sin identificación), rechazos del consentimiento, consentimientos aceptados, terminaciones por F1 y F2, envíos rechazados por cierre (límite o plazo), lotes rechazados por capacidad.
- **Respuestas:** guardadas (`C_g`), duplicados técnicos descartados antes y después de guardar, rechazadas por RL-03 o RL-04, retiradas, válidas (`N_val`) y útiles (`U(Y)`).

Los contadores se definen como metadatos en el diccionario de MNE-06 y se divulgan sujetos a §15.

## 13. Plan de análisis estadístico

### 13.1 Clases de análisis

| Clase | Definición | En este estudio |
|---|---|---|
| Descriptivo preregistrado (AD) | Frecuencias, proporciones y tablas definidas antes de los datos | Análisis principal |
| Exploratorio preregistrado (AE) | Comparaciones descriptivas de HE-1 a HE-4 | Expectativas, no contrastes |
| Sensibilidad preregistrada (SA) | Repeticiones bajo supuestos declarados | Internas |
| Confirmatorio | Contraste con inferencia poblacional | **Ninguno** |
| Exploratorio posterior (AP) | Cualquier análisis no preregistrado | Interno, separado y rotulado (§13.6) |
| Experimental (APOLLO) | Computación neutrosófica | Fuera de este protocolo (§14) |

### 13.2 Denominadores

| Símbolo | Definición |
|---|---|
| `N_val` | Respuestas válidas de la instantánea tras RL-01 a RL-11 |
| `NA(v)`, `SE(v)` | Respuestas con NA declarado o salto estructural en el ítem `v` |
| `N_apl(v)` | `N_val − NA(v) − SE(v)`: respuestas a las que se aplicó `v` |
| `NS(v)`, `PNR(v)`, `OM(v)`, `AB(v)` | Respuestas aplicables con desconocimiento, preferencia de no responder, omisión o no presentación por abandono |
| `N_sus(v)` | `N_apl(v) − NS(v) − PNR(v) − OM(v) − AB(v)` |
| `N_apl(CD)` | `N_val −` respuestas con CD no aplicable |
| `N_det(CD)` | Respuestas con CD verdadero o falso |
| `N_apl(Y; X = x)` | Base de `Y` restringida a las respuestas con `X = x` |
| `U(Y)` | Respuestas útiles para el resultado `Y`: `N_sus(Y)` o `N_det(CD)` |

**Usos:**

1. **Marginales completas (T-01):** cada estado de `v` (valores, NS, PNR, OM, AB, NA, SE) sobre `N_val`; la suma es `N_val`.
2. **Proporciones principales:** valores sobre `N_apl(v)`, con NS, PNR, OM y AB en filas propias.
3. **Proporciones secundarias:** sobre `N_sus(v)`, rotuladas «entre respuestas sustantivas».
4. **Configuraciones:** V sobre `N_apl(CD)`, con I en fila propia (y el indicador «jornada variable» de CD-2 como «de los cuales»); secundaria sobre `N_det(CD)`; NAp en nota.
5. **Tablas de contingencia `Y` por `X`:** una fila por categoría sustantiva de `X` y una fila «`X` sin valor sustantivo» (NS + PNR + OM + AB de `X`); **NA y SE de `X` se excluyen y se cuentan en nota**. Denominador de cada fila: `N_apl(Y; X = x)`.
6. **PI-4:** NS, PNR, OM y AB sobre `N_apl(v)`; NA y SE describen aplicabilidad sobre `N_val` y **no** son datos faltantes.

**Bases nulas.** Si un denominador vale 0, el resultado es **«no calculable (n.c.)»**: no se divide, no se informa 0 % y se indica «sin base». Esto es distinto de un recuento de 0 casos positivos sobre una base positiva (0/n = 0 %), que es una celda con `n < k` sujeta a §15. Con `N_val = 0`, las tasas basadas en respuestas válidas son n.c.; los conteos agregados de flujo de T-14 siguen siendo válidos y sujetos a las reglas de divulgación. «No calculable» es una imposibilidad metodológica; «suprimido» es una restricción de divulgación: se rotulan de forma distinta.

### 13.3 Matriz única: pregunta → análisis → tabla

Las tablas son **internas** en R1. Solo las tablas T pueden considerarse para una eventual divulgación externa en OBS, con autorización propia (§15.2).

| PI / HE | Análisis | Tabla | Variables | Denominador | Nivel territorial máximo | Variante |
|---|---|---|---|---|---|---|
| Transversal | AD-01 | T-01 Marginales completas | Todas las del diccionario de la variante | `N_val`, todos los estados | Nacional | S0, S1 |
| PI-1 | AD-02 | T-02 Último estado y trayectoria | E1 (V05); E2 (V06a); E3 (V06b); E4 (V06c) | `N_apl(V05)`; `N_apl(V06a)`; `N_apl(V06b)` y `N_apl(V06c)`, ambos iguales a las respuestas con V06a = Sí | Nacional; región si cumple | S0, S1 |
| PI-2; HE-1 | AD-03; AE-1 | T-03 E1 por modalidad | V05 × V04 | `N_apl(V05; V04 = x)` | Nacional | S0, S1 |
| PI-2 | AD-03 | T-04 E1 por sector | V05 × V03 | `N_apl(V05; V03 = x)` | Nacional | S0, S1 |
| PI-2 | AD-03 | T-05 E1 por jornada | V05 × V08 | `N_apl(V05; V08 = x)` | Nacional | S0, S1 |
| PI-2 | AD-03 | T-06 E1 por remuneración | V05 × V09 | `N_apl(V05; V09 = x)` | Nacional | S0, S1 |
| PI-2; PI-5 | AD-03; AD-06 | T-07 E1 y modalidad por región | T-07a: V05 × V01; T-07b: V04 × V01 | `N_apl(V05; V01 = r)`; `N_apl(V04; V01 = r)`; fila «región desconocida o varias» | Región | S0, S1 |
| PI-1; PI-2; PI-3 | AD-02; AD-04 | T-08 Configuraciones | CD-4 con P1 a P5 (PI-1); CD-3 (PI-2, complementario); CD-1 y CD-2 con indicador «jornada variable» (PI-3) | `N_apl(CD)` de cada configuración; secundaria `N_det(CD)` | Nacional; CD-1 y CD-4 por región si cumplen | S0, S1 |
| HE-2 | AE-2 | T-09 Trayectoria por duración | CD-4, E3, E4 × V07 (B1 a B5 y grupos baja y no baja) | `N_apl(CD-4; V07 = b)`; `N_apl(V06b; V07 = b)`; `N_apl(V06c; V07 = b)` | Nacional | S0, S1 |
| HE-3 | AE-3 | T-10 E1 por retrasos | V05 × V12 (categorías y grupos) | `N_apl(V05; V12 = x)`; fila «V12 sin valor sustantivo»; V12 NA y SE en nota | Nacional | S0, S1 |
| PI-4; HE-4 | AD-05; AE-4 | T-11 Estados de respuesta | NS, PNR, OM, AB y `m(v)` por ítem; NA y SE; estado de HE-4 | `N_apl(v)` para NS, PNR, OM, AB y `m(v)`; `N_val` para NA y SE | Nacional | S0, S1 |
| PI-5 | AD-06 | T-12 Provincia | T-12a: V05 × V02; T-12b: V04 × V02 | `N_apl(V05; V02 = p)`; `N_apl(V04; V02 = p)`; «Varias provincias» como categoría | Provincia, solo si todas las celdas cumplen; si no, se omite | S0, S1 |
| PI-5 | AD-06 | T-13 Cantón | Solo V05 × V16 (una dimensión) | `N_apl(V05; V16 = c)` entre respuestas con lugar fijo y V16 sustantivo | Cantón, excepcional | S0, S1 |
| OE-6 | AD-08 | T-14 Participación y flujo | Eventos y respuestas de §12.3, incluidas `C_g`, `N_val` y `U(Y)` de E1, E3, E4, CD-1 y CD-4 | Conteos | Nacional | S0, S1 |
| OE-6 | AD-07 | T-15 Calidad | IL-1; CD-5 (señal); RL-08 (solo S1); RL-09 | `N_val` para IL-1, RL-08 y RL-09; `N_apl(CD-5)` para CD-5 | Nacional | S0, S1 |
| PI-2; OE-6 | AD-09 | T-16 Organización por procedencia | T-16a: V18 por categoría; T-16b: actividad registrada por categoría; T-16c: P18 y PAR; T-16d: V05 × V18 por procedencia P18 | T-16a: `N_apl(V18; P18 = p)`; T-16b: `N_apl(ACT; PAR = p)`; T-16c: `N_val` para cada procedencia; T-16d: `N_apl(V05; V18 = t, P18 = p)` | Nacional; región si cumple | **Solo S1** |

Antes de habilitar S1, armonizar T-16c con RL-08, incluido el tratamiento en el denominador de las respuestas excluidas de los análisis de organización. No afecta a S0.

### 13.4 Medidas

Frecuencias absolutas, proporciones con su denominador, diferencias en puntos porcentuales y cocientes de proporciones **descriptivos**. **Sin valores p, pruebas de significación ni inferencias causales.** Si la base de alguna de las dos proporciones comparadas es n.c., la diferencia o el cociente es n.c.

### 13.5 Análisis de sensibilidad

| ID | Análisis | Tablas |
|---|---|---|
| SA-01 | Excluir respuestas con IL-1 (RL-06) | T-02, T-03, T-08 |
| SA-02 | Excluir prácticas y pasantías remuneradas (PP-02) | T-02, T-03, T-08 |
| SA-03 | Límites por resultado (§13.5.1) | T-02, T-03 a T-06, T-07a, T-08 |
| SA-04 | Con y sin respuestas marcadas en la revisión antiabuso (RL-09) | T-02, T-03, T-08 |
| SA-05 | **Desactivado** (PP-08, ratificada) | — |
| SA-06 | Solo S1: repetir T-02 y T-03 en cada subconjunto de P18 (derivada, declarada, desconocida) | T-02, T-03 (solo S1) |

**SA-05 (desactivado).** Su eventual activación requiere fuente oficial verificable; comparabilidad de categorías, temporal y de población y universo; justificación metodológica; y autorización expresa del responsable antes del depósito. No se consultan fuentes externas ni se aplican ponderaciones.

#### 13.5.1 SA-03: límites por resultado

| Resultado | Base | Límite inferior | Límite superior |
|---|---|---|---|
| E1, E2 | `N_apl(V05)`, `N_apl(V06a)` | V / base | (V + NS + PNR + OM + AB) / base |
| E3, E4 | `N_apl(V06b)`, `N_apl(V06c)`: **condicionales a V06a = Sí** | V / base | (V + NS + PNR + OM + AB) / base |
| CD-1, CD-2, CD-3, CD-4 | `N_apl(CD)` | V / base | (V + I) / base, incluidos en CD-2 los I con «jornada variable» |
| E1 dentro de cada fila de `X` (T-03 a T-07a) | `N_apl(V05; X = x)` | V / base | (V + NS + PNR + OM + AB) / base |

- **Alcance por tabla:** T-02, T-03, T-04, T-05, T-06, T-07a y T-08. **No** se aplica a T-01, T-07b, T-09 a T-15 ni a **T-16** (excluida también en S1).
- **Alcance por variante:** idéntico en S0 y S1; en S1 no se añaden límites para variables de organización.
- **Reglas:** solo se reasignan estados del resultado, nunca de la variable de agrupación; NA, SE y NAp **nunca** entran como posibles positivos; si la base es 0, ambos límites son n.c.; sin faltantes, los límites coinciden; si todos los aplicables son desconocidos, el intervalo es [0; 1]. Rótulo: «límites bajo supuestos extremos; no es estimación».

### 13.6 Exploración posterior

Todo análisis no preregistrado se conserva **internamente** en una sección separada «Exploración posterior, no preregistrada», con fecha y motivo. Genera preguntas, no respalda hipótesis, no se incorpora retroactivamente al preregistro y **su rotulación no autoriza su divulgación**.

### 13.7 Precisión e inferencia (OV-05-06, PP-07 ratificada)

Se omiten: intervalos de confianza de interpretación poblacional; errores estándar de interpretación poblacional; medidas de precisión inferencial no justificadas; y generalizaciones estadísticas a la población ecuatoriana. Se mantiene el análisis descriptivo y exploratorio de la muestra alcanzada (RF-37, RB-17).

### 13.8 Control de divulgación en el análisis

Todo resultado se calcula sobre la instantánea congelada en el almacenamiento separado. La supresión de §15 se aplica **antes** de cualquier exportación, también para informes internos.

## 14. Computación neutrosófica: función experimental

**Estado.** RF-39 queda **fuera de este protocolo** hasta que se aprueben APO-07 (pendiente) y APO-08 (propuesta), conforme a D-27 y OV-05-09.

**Posible función.** Representar, para una proposición sobre la **consistencia de un conjunto de respuestas declarativas** (ERS §9.2), tres componentes:

| Componente | Lectura conceptual en el dominio B | No significa |
|---|---|---|
| Evidencia favorable (T) | Respuestas relacionadas que concuerdan con la proposición | Probabilidad de que sea cierta |
| Indeterminación (I) | Desconocimiento o falta de información (por ejemplo, NS y PNR) | Error ni sospecha |
| Evidencia desfavorable (F) | Respuestas relacionadas que la contradicen | Probabilidad de que sea falsa ni falsedad del participante |

Los componentes no se equiparan con probabilidades, no tienen por qué sumar 1 y no miden la veracidad del participante.

**Separación (RB-20, PA-25).** Cualquier experimento tendrá protocolo y preregistro propios tras APO-07 y APO-08; se rotulará experimental y separado; no modificará estadísticas, indicadores ni tablas de este protocolo; no sustituirá el análisis convencional ni ninguna determinación jurídica; y no se aplicará a respuestas individuales con fines de decisión. **No se desarrollan modelos ni algoritmos en MNE-05.**

## 15. Privacidad, divulgación y ética

### 15.1 Decisiones aplicadas

| Decisión | Aplicación |
|---|---|
| D-20 | Provincia y cantón **opcionales**, del lugar efectivo de trabajo; región derivada; sin cantón para remotos, itinerantes y sin lugar fijo |
| D-21 | V15 (tamaño del lugar de trabajo) **excluida** |
| D-22 | Edad y género **excluidos** |
| D-23 | Umbral inicial **`k = 10`**: se suprime si `n < k`; `n ≥ k` es **necesario, pero no suficiente** ([DATA-GOVERNANCE §7.1](DATA-GOVERNANCE.md#71-control-de-divulgación), RNF-17) |

### 15.2 Divulgación por línea y reglas

| Línea | Alcance de resultados |
|---|---|
| **R0** | Solo datos y ejemplos sintéticos. Ninguna salida describe personas reales |
| **R1** | Análisis **interno** del piloto autorizado. Informes internos con la supresión aplicada; sin divulgación externa |
| **OBS** | Eventual divulgación externa, incluida la académica, solo con autorización expresa y bajo sus condiciones aplicables (RF-20, RF-21). **Este protocolo no la autoriza** |

**Reglas, aplicables también a los informes internos:**

1. Solo tablas preregistradas (T-01 a T-16) o exploración posterior rotulada e interna; sin consultas libres sobre microdatos ni exportación de microdatos (RNF-17).
2. **Supresión primaria:** toda celda con `n < 10`.
3. **Supresión complementaria:** ninguna celda suprimida puede recalcularse con totales marginales, otras tablas, geografías anidadas, geografías equivalentes (§9) o publicaciones sucesivas o actualizadas. Si no puede garantizarse, nivel superior.
4. **Divulgación de atributos:** si en un grupo todas o casi todas las respuestas tienen el mismo valor de una variable sensible, se agrega o se suprime aunque `n ≥ 10`. Criterio concreto en PA-23 (MNE-10).
5. **Categorías territoriales pequeñas:** se agregan en «otras provincias» o «resto de la provincia» sin permitir aislarlas; los mapas solo sombrean unidades divulgables.
6. **Represalias:** se evita toda tabla cuya combinación de territorio, sector, tipo de organización (S1) o trabajo doméstico pueda señalar a un empleador o a un grupo pequeño de trabajadores.
7. **Riesgo residual:** toda salida declara que cumplir el umbral no garantiza la anonimización.

### 15.3 Minimización e identificabilidad

- Sin identificación directa: sin nombres, documentos, contactos, empleadores, RUC, establecimientos, direcciones, parroquias, coordenadas, datos de red o de dispositivo, ni texto libre (RNF-16, RNF-22).
- **Ningún identificador institucional asociado a las respuestas científicas.** En S1, el identificador y el nombre de la organización no se envían con la respuesta ni se conservan; la búsqueda puede revelar información parcial (RNF-24).
- **No se promete anonimato.** Persiste un riesgo residual de reidentificación; si se aprueba un código de retiro (D-19), el corpus puede constituir un tratamiento de datos personales seudonimizados.
- **Separación total del dominio A (DIKE):** almacenamiento, roles, respaldos y registros propios; sin enlaces con expedientes, usuarios ni evidencias (RF-35, RB-12, RB-16). El selector no es requisito para participar.

### 15.4 Ética de la participación

- **Voluntariedad:** ningún ítem es obligatorio salvo el consentimiento y los filtros; PNR siempre disponible; abandono libre sin guardado (PP-11).
- **Información al participante (MNE-07):** finalidad, responsable, tratamiento, conservación (D-24), retiro y límites (D-19), ausencia de identificación directa y riesgo residual, sin afirmaciones absolutas (OV-07-08, OV-07-17).
- **Sin asesoría individual:** el estudio no evalúa el caso de nadie, no actúa en su nombre y no comunica nada a empleadores ni instituciones.
- **Conflicto de interés (CP-13)** y **separación de funciones (CP-12).**
- **Revisión ética y jurídica:** pendientes (D-25, D-26, CP-18).

## 16. Reproducibilidad

- **Preregistro:** depositado con huella **antes de la primera respuesta sustantiva** (RF-41, CP-04; secuencia en §20).
- **Manifiesto de cada análisis:** huellas del instrumento, diccionario, catálogo territorial, protocolo, preregistro, reglas de limpieza, versión de análisis e instantánea congelada.
- **Determinismo:** misma instantánea, protocolo y versión de análisis producen los mismos bytes de resultado agregado (RF-37, RNF-20, PA-21).
- **Validación sintética previa** con respuestas `SYN` (RF-42; MNE-08 y MNE-09, no autorizados).

## 17. Gestión de desviaciones del protocolo

- **Antes del depósito:** versión nueva con huella nueva y registro de cambios.
- **Tras el depósito y antes de la primera respuesta sustantiva:** enmienda fechada, con motivo y huella, aprobada por el aprobador independiente (CP-12).
- **Tras la primera respuesta sustantiva:** desviación `DV-nn` con fecha, descripción, motivo, análisis afectados, impacto y aprobación; resultados con y sin la desviación cuando sea posible; enumeración en toda salida (RF-41, PA-21).
- **Prohibido:** cambiar hipótesis, denominadores, reglas de exclusión, tablas o reglas de parada para ajustar resultados; presentar un análisis posterior como preregistrado.

## 18. Limitaciones

**Científicas.** No representatividad; sin prevalencias poblacionales; declaraciones sin verificar; sesgos de §11; duplicados no detectables; confusión de conceptos jurídicos; categorías amplias; sin fechas ni reconstrucción de tramos; un único empleo de referencia; supresión extensa previsible; configuraciones declarativas que no son discrepancias comprobadas; confusión por tiempo de exposición en HE-2.

**Técnicas.** Nada implementado: instrumento, guardado, almacenamiento separado (HER-04, D-18), importación, limpieza, contadores atómicos, análisis, supresión y retiro solo diseñados. Catálogo territorial sin verificar. En S1, privacidad de la búsqueda no demostrada y valores derivados no verificados.

**Jurídicas.** Referencias normativas sin verificar; categorías contractuales y de beneficios pendientes de revisión jurídica; régimen del sector público sin verificar; base de licitud, responsable del tratamiento, conservación, retiro y evaluación de impacto pendientes (D-19, D-24, D-26, CP-18).

**Éticas.** Vía ética no definida (D-25); riesgo residual de reidentificación y de represalias; riesgo de expectativas de ayuda individual; protocolo de la fase cognitiva no redactado (MNE-07, CP-10); redacción y corrección por la misma sesión, mitigada por la verificación independiente, CP-12 y CP-13.

## 19. Puntos PP-01 a PP-12

| ID | Punto | Estado (024-B.1.3) | Contenido | Se resuelve en |
|---|---|---|---|---|
| PP-01 | Empleo de referencia | **Provisional** | Más horas acumuladas en 12 meses; desempates, pluriempleo y comprensión en MNE-07 | MNE-07 (IR-A1, HR-A2) |
| PP-02 | Prácticas y pasantías | **Ratificada** | Remuneradas incluidas como categoría propia; no remuneradas excluidas; SA-02; sin determinar la naturaleza jurídica | — (categoría en MNE-06; revisión experta OV-07-11) |
| PP-03 | Tamaño, duración y parada | **Adopción provisional de A′** | 300 válidas como meta; 500 guardadas como máximo estricto; 56 días; sin ventana de gracia; sin reposición; sin extensión por resultados | Ratificación definitiva antes del depósito y de CP-06 |
| PP-04 | Registro del canal | **Provisional** | Conteos agregados, sin vínculo con respuestas | MNE-06 |
| PP-05 | Indicador de pluriempleo | **Provisional** | Omitido | MNE-06 |
| PP-06 | Indicios de subordinación | **Provisional** | V11 y V08 | MNE-06, MNE-07 |
| PP-07 | Precisión e inferencia | **Ratificada** | §13.7 | — |
| PP-08 | SA-05 | **Ratificada** | Desactivado; condiciones de activación en §13.5 | — |
| PP-09 | Variante S0 | **Ratificada** | S0 básica solo con Modalidad 3, sin V18, V19, actividad registrada, selector ni identificadores empresariales; S1 futura condicionada; Modalidad 2 deshabilitada; el UED y el selector se conservan como desarrollo futuro | — (S1 sujeta a D-38, D-41 y C-02) |
| PP-10 | Antiabuso | **Pendiente** | Revisión documentada; exclusión solo con criterio aprobado antes de los datos | CP-17, OV-07-12 |
| PP-11 **[024-B.1.3]** | Guardado y abandono | **Pendiente (propuesta)** | Guardado solo por envío explícito; abandono sin envío no guarda nada (§12.2) | MNE-07 |
| PP-12 **[024-B.1.3]** | Base metodológica mínima de HE-4 | **Pendiente (propuesta)** | `N_apl(v) ≥ 20` por ítem comparado (§6.2) | Antes del depósito |

Ninguna de estas decisiones modifica las decisiones D formalizadas en el acta ni autoriza actividades reales.

## 20. Secuencia científica y autorizaciones

Secuencia no circular. **Este incremento no habilita ninguna fase real.**

| Paso | Actividad | Requisito previo | Autorización |
|---|---|---|---|
| 1 | Diseño documental R0 (MNE-05 a MNE-07) | D-16 | Autorización expresa por incremento |
| 2 | Validación sintética (MNE-08, MNE-09, HER-04 a HER-06) | Paso 1; D-17, D-18; ADR HER-04 | Autorización de implementación sintética (acta, nivel 3) |
| 3 | Autorización específica de la fase cognitiva | Protocolo cognitivo revisado jurídica y éticamente; condiciones aplicables | CP-10; no autoriza el piloto |
| 4 | Fase cognitiva: solo comprensión y usabilidad, con ejemplos hipotéticos, **sin solicitar, recibir ni almacenar respuestas sustantivas**; solo hallazgos agregados autorizados | Paso 3 | — |
| 5 | Ajustes metodológicos | Paso 4 | Responsable |
| 6 | Congelación del instrumento y del protocolo | Paso 5 | Responsable y aprobador independiente (CP-12) |
| 7 | Cumplimiento de las condiciones del depósito | Paso 6; preregistro §16 | Ratificación por el responsable |
| 8 | **Depósito del preregistro con huella** | Paso 7 | Decisión del responsable |
| 9 | Autorización del piloto, que **verifica** CP-04 junto con CP-01 a CP-18 (y CP-19 a CP-22 en S1) | Paso 8 | Autorización expresa de R1 (CP-09) |
| 10 | Primera respuesta sustantiva | Paso 9 | — |
| 11 | Análisis interno | Congelamiento de la instantánea | — |
| 12 | Eventual divulgación externa en OBS | Paso 11; condiciones de OBS | Autorización expresa propia |

El depósito (paso 8) **antecede** a la autorización del piloto (paso 9), que solo **verifica** que se haya realizado: el depósito no depende de esa autorización. El depósito antecede a la primera respuesta sustantiva (paso 10). Si tras el depósito cambia algo antes del paso 10, se aplica §17.

## 21. Entrega a MNE-06 y MNE-07

### 21.1 Insumos consolidados para MNE-06

| Insumo | Fuente |
|---|---|
| Inventario de variables conceptuales por variante (S0 sin V18, V19, actividad registrada ni identificadores empresariales) | §7.1, §10.5 |
| V05, V06a, V06b, V06c y V07 con categorías, aplicabilidad y bandas B1 a B5 | §6.1, §7.2 |
| Período de referencia por variable (obligatorio, OV-05-02) | §8.6 |
| Estados de respuesta (valor, NS, PNR, OM, AB, NA, SE), regla de asignación SE/AB y matriz variable × estado (OV-06-08) | §12.2 |
| Reglas de aplicabilidad y saltos estructurales (incluida la regla 5 de §7.2) | §7.2, §12.1 |
| Reglas RL-01 a RL-11 e IL-1 | §7.3.3, §12.1 |
| Estados E1 a E4 y configuraciones CD-1 a CD-5 con sus matrices | §7.2, §7.3 |
| Denominadores, bases nulas y notación `N_apl(Y; X = x)` | §13.2 |
| Contadores agregados de eventos y respuestas (OV-05-08), incluidos rechazos por cierre | §10.3, §12.3 |
| Variables derivadas condicionadas a S1: V18, actividad registrada, P18 y PAR (OV-06-12, OV-06-14) | §10.5 |
| Geografías equivalentes (lista versionada, OV-06-05) y derivación de región para «Varias provincias» y NS/PNR (OV-06-02) | §9 |
| Categorías territoriales: provincias y cantones del catálogo, «Varias provincias», NS, PNR | §9, §21.2 |
| Clasificación de actividad económica para V03: grupos amplios de una clasificación oficial (candidata: CIIU adoptada por el INEC; pendiente de verificación) | §7.1 |
| Referencia salarial para V09: valor y año **pendientes de D-28** y de verificación en fuente oficial (OV-06-11) | §7.1 |
| PP-04, PP-05 y PP-06 | §19 |

### 21.2 Requisitos del catálogo territorial oficial de Ecuador

El responsable lo obtiene de la fuente oficial y lo aporta; **no** se descarga ni se importa en MNE-05. El cierre de MNE-06 sigue condicionado a OV-06-04.

| Requisito | Contenido |
|---|---|
| Cobertura | Nacional: todas las provincias y todos los cantones vigentes |
| Unidades especiales | Identificadas (por ejemplo, zonas no delimitadas) con regla de tratamiento, sin asignación por defecto |
| Códigos | Códigos oficiales de provincia y de cantón, conservados **como texto** (con ceros a la izquierda) |
| Jerarquía | Cantón → provincia según la versión; región derivada de la provincia mediante una tabla versionada aparte |
| Vigencia y versión | Fecha de vigencia o de corte y versión declarada por la fuente |
| Fuente | Entidad emisora, denominación del producto y referencia de obtención (candidato: clasificador geográfico del INEC; pendiente de verificación) |
| Reutilización | Condiciones de uso y reutilización verificadas y registradas |
| Huellas | SHA-256 del archivo original sin modificar y de la versión normalizada |
| Manifiesto | Fuente, fecha de obtención, huellas, transformaciones aplicadas y correspondencias por creaciones y fusiones |
| Formato deseable | Original conservado intacto; versión normalizada en CSV UTF-8 con LF y columnas `province_code`, `province_name`, `canton_code`, `canton_name`, `catalog_version`, `valid_from`; tabla aparte `province_code` → `region` |

### 21.3 Insumos para MNE-07

PP-01 y la resolución coordinada de IR-A1 y HR-A2; las preguntas de V05 como último estado y de V06a, V06b y V06c como trayectoria; las bandas B1 a B5 con sus límites; los criterios que debe expresar F2 (§8.3); las reglas de salto de §7.2; PP-11 (guardado y abandono); la fase cognitiva de §10.4; y las obligaciones de información de §15.4.

## Anexo A. Ejemplos sintéticos

Datos **ficticios**, con prefijo `SYN` y territorios rotulados «SINTÉTICA»; no corresponden a personas, organizaciones ni unidades territoriales reales.

### A.1 Empleo de referencia con pluriempleo

`SYN-R0-0101` tuvo dos empleos simultáneos en los 12 meses: 30 h semanales durante unas 43 semanas (unas 1 300 h) y 12 h semanales durante 52 semanas (unas 620 h). Según PP-01, el empleo de referencia es el primero.

### A.2 Empleo finalizado

`SYN-R0-0102` trabajó de enero a junio y hoy no trabaja. V05 describe el último estado al terminar; V06a, V06b y V06c, toda la relación; V07, su duración total.

### A.3 Denominadores de un ítem simple

`N_val = 120`. V05: Sí 61, No 29, NS 14, PNR 9, OM 5, AB 2; sin NA ni SE. `N_apl(V05) = 120`; `N_sus(V05) = 90`. E1 = 29/120 (24,2 %); secundaria 29/90 (32,2 %). SA-03: [29/120; 59/120] = [24,2 %; 49,2 %].

### A.4 Trayectoria, salto estructural y CD-4

V06a: Sí 80, No 22, NS 10, PNR 5, OM 3. V06b y V06c tienen SE = 40. Entre las 80 con V06a = Sí: P1 = 10, P2 = 7, P3 = 6, P4 = 2, P5 = 2 → CD-4 V = 27; F = 41; I = 12. Las 18 con V06a desconocida son I y las 22 con V06a = No son NAp. `N_apl(CD-4) = 98`: V = 27/98 (27,6 %); I = 30. `N_det(CD-4) = 68`: 27/68 (39,7 %). SA-03: [27/98; 57/98] = [27,6 %; 58,2 %].

### A.5 Reconstrucción por diferencia

Provincia SINTÉTICA-1 con Cantón SINTÉTICA-A (25) y Cantón SINTÉTICA-B (9). Se suprime B. Si se divulgaran A (25) y el total provincial (34), B se obtendría por diferencia: se suprime también A y se informa solo el total provincial, o solo la región.

### A.6 Divulgación de atributos con `n ≥ k`

Cantón SINTÉTICA-C: 12 respuestas, todas con V05 = No. Aunque `12 ≥ 10`, informar «100 %» revelaría el atributo: se agrega o se informa en un nivel superior.

### A.7 Duplicados técnicos y respuestas idénticas

`SYN-R0-0201` y `SYN-R0-0202` tienen respuestas idénticas y claves de envío distintas: se conservan ambas. En el lote `SYN-BATCH-07`, la fila 15 aparece dos veces con la misma huella de lote y posición: se conserva una copia (RL-07).

### A.8 Señal de revisión, incoherencia y jornada variable

- `SYN-R0-0302`: V06a = No y V13 incluye aporte → CD-5 V; sin marca de incoherencia.
- `SYN-R0-0303`: V05 = No, V06a = Sí y V13 incluye aporte → CD-5 F; compatible temporalmente.
- `SYN-R0-0304`: V05 = Sí y V06a = No → IL-1; se marca y SA-01 la excluye.
- `SYN-R0-0301`: V04 = Servicios con factura, V11 = Sí, V08 = Variable → CD-1 V; CD-2 I con indicador «jornada variable».

### A.9 Organización en S1

`SYN-R0-0401` selecciona `SYN0000000102` en un catálogo sintético: el corpus recibe V18 y la actividad registrada derivadas, con P18 y PAR = derivada, nunca el identificador. `SYN-R0-0402` elige la Modalidad 3 y declara el tipo: V18 declarada, actividad registrada desconocida; V03 se conserva. En S0 ninguna de estas variables existe.

## Anexo B. Historial de correcciones

| Incremento | Origen | Correcciones principales |
|---|---|---|
| 024-B.1.1 | 024-B.1-R, NO APROBADO (comunicado por el responsable; no versionado) | Último estado y trayectoria; CD-1 a CD-5 iniciales; denominadores; matriz única T-01 a T-16; divulgación por línea; regla de parada; S0 sin V18; secuencia; PP-01 a PP-10; propuesta de traspaso |
| 024-B.1.3 | 024-B.1.2, NO APROBADO (comunicado por el responsable; no versionado); decisiones del responsable | CD-2 con matriz exhaustiva y «jornada variable» como indicador auxiliar; CD-4 con desglose P1 a P5; estado AB y regla SE/AB; guardado y abandono (PP-11); bases nulas «n.c.»; SA-03 por resultado y tabla; bandas B1 a B5; HE-4 con cuatro estados y base mínima (PP-12); CD-3 vinculado a PI-2; T-13 solo E1 y PI-5 armonizada; T-16 con denominadores independientes; V12 NA en nota; notación sin barras verticales; alternativa A′; fase cognitiva y secuencia de 12 pasos; decisiones ratificadas; traspaso autorizado; anexo C |
| 024-B.1.5 | 024-B.1.4, APROBADO CON OBSERVACIONES, comunicado y aceptado por el autor | Cierre R0 solo para S0; precisión de CD-4 en PI-1, alcance de SA-03 en PI-4, bases nulas y flujo T-14, diferencia entre consentimientos y guardados, e inventario y cobertura de CD-2. Condiciones trasladadas en el registro de cumplimiento |

**Correspondencia de tablas (024-B.1 → 024-B.1.1):** T-01 → T-01; T-02 → T-03; T-03 → T-04; T-04 → T-05; T-05 → T-06; T-06 → T-07; T-07 → T-09; T-08 → T-08; T-09 → T-10; T-10 → T-11; T-11 → T-12; T-12 → T-13; T-13 → T-14 y T-15; T-14 → T-16. 024-B.1.3 conserva T-01 a T-16 y solo precisa su contenido; CD-4 deja de figurar en T-03 (sigue en T-08 y T-09).

## Anexo C. Comprobaciones documentales con casos sintéticos

**Naturaleza.** Comprobaciones **de escritorio** iniciadas en 024-B.1.3 y completadas en 024-B.1.5: se aplican a mano las reglas escritas a entradas sintéticas y se coteja el resultado con la sección indicada. **No** son pruebas de software, validación funcional, ejecución de PA ni revisión independiente. Estado «Conforme» significa que el texto produce un resultado único e igual al esperado.

**Inventario:** el recuento original comunicado de 77 se corrige a 80 filas para 024-B.1.3. Con A-21, el anexo contiene **81 casos sintéticos**.

### Grupo A — CD-2

| ID | Entradas sintéticas | Regla | Esperado | Cotejo | Sección | Estado |
|---|---|---|---|---|---|---|
| A-01 | `SYN-A-01`: V04 = Servicios con factura, V10 = Sí, V11 = Sí, V08 = 41–48 h | CD-1 V; J V | CD-2 V | Coincide con matriz | §7.3.1 | Conforme |
| A-02 | `SYN-A-02`: CD-1 V; V08 = 20–39 h | J F | CD-2 F | Coincide | §7.3.1 | Conforme |
| A-03 | `SYN-A-03`: CD-1 V; V08 = Variable | J I con indicador | CD-2 I; indicador «jornada variable» | Coincide | §7.3.1 | Conforme |
| A-04 | `SYN-A-04`: CD-1 V; V08 = NS | J I | CD-2 I, sin indicador | Coincide | §7.3.1 | Conforme |
| A-05 | `SYN-A-05`: CD-1 V; V08 = AB | J I | CD-2 I, sin indicador | Coincide | §7.3.1, §12.2 | Conforme |
| A-06 | `SYN-A-06`: CD-1 V; V08 = NA (hipotético) | J NAp | CD-2 NAp; fuera de `N_apl(CD-2)` | Coincide | §7.3.1 | Conforme (combinación imposible hoy) |
| A-07 | `SYN-A-07`: CD-1 V; V08 = SE (hipotético) | J NAp | CD-2 NAp | Coincide | §7.3.1 | Conforme (imposible hoy) |
| A-08 | `SYN-A-08`: V11 = En parte (CD-1 F); V08 = 41–48 h | F domina | CD-2 F | Coincide | §7.3 | Conforme |
| A-09 | `SYN-A-09`: CD-1 F; V08 = Variable | F domina | CD-2 F, sin indicador | Coincide | §7.3.1 | Conforme |
| A-10 | `SYN-A-10`: CD-1 F; V08 en NS, NA o SE | F domina | CD-2 F | Coincide (fila F completa) | §7.3.1 | Conforme |
| A-11 | `SYN-A-11`: V04 = NS, V10 = NS, V11 = Sí (CD-1 I); V08 = 40 h | I AND V | CD-2 I | Coincide | §7.3 | Conforme |
| A-12 | `SYN-A-12`: CD-1 I; V08 = <20 h | F domina | CD-2 F | Coincide | §7.3.1 | Conforme |
| A-13 | `SYN-A-13`: CD-1 I; V08 = Variable | I AND I | CD-2 I **sin** indicador | Coincide | §7.3.1 | Conforme |
| A-14 | `SYN-A-14`: CD-1 I; V08 = PNR | I AND I | CD-2 I | Coincide | §7.3.1 | Conforme |
| A-15 | `SYN-A-15`: CD-1 I; V08 NA o SE (hipotético) | NAp sobre I | CD-2 NAp | Coincide | §7.3.1 | Conforme (imposible hoy) |
| A-16 | `SYN-A-16`: CD-1 NAp (hipotético); V08 = <20 h | F sobre NAp | CD-2 F | Coincide | §7.3.1 | Conforme (imposible hoy) |
| A-17 | `SYN-A-17`: CD-1 NAp (hipotético); V08 en satisface, variable, desconocida, NA o SE | NAp domina sobre I y V | CD-2 NAp | Coincide | §7.3.1 | Conforme (imposible hoy) |
| A-18 | `SYN-A-18`: V04 = Acuerdo verbal, V10 = No, V11 = Sí | A F, B F → OR F → AND F | CD-1 F | Coincide | §7.3 | Conforme |
| A-19 | `SYN-A-19`: V04 = Acuerdo verbal, V10 = NS, V11 = Sí | OR I → AND I | CD-1 I | Coincide | §7.3 | Conforme |
| A-20 | Recuento: 10 respuestas `SYN` con CD-2 V 2, F 4, I 3 (1 con indicador), NAp 1 | Denominadores | `N_apl(CD-2) = 9`; `N_det = 6`; V = 2/9; SA-03 [2/9; 5/9] | Coincide | §7.3.1, §13.5.1 | Conforme |
| A-21 | `SYN-A-21`: CD-1 F; V08 = 20–39 h | CD-1 F y J F | CD-2 F, sin indicador | Coincide | §7.3.1 | Conforme |

Las **24 combinaciones** de CD-1 × jornada están cubiertas documentalmente. En el orden satisface, no satisface, variable, desconocida, NA y SE: CD-1 V → A-01, A-02, A-03, A-04/A-05, A-06, A-07; CD-1 F → A-08, A-21, A-09, A-10, A-10, A-10; CD-1 I → A-11, A-12, A-13, A-14, A-15, A-15; CD-1 NAp → A-17, A-16, A-17, A-17, A-17, A-17. Se incluyen las combinaciones hipotéticas de la matriz.

### Grupo B — CD-4

| ID | Entradas sintéticas | Esperado | Cotejo | Sección | Estado |
|---|---|---|---|---|---|
| B-01 | `SYN-B-01`: V06a Sí, V06b Después, V06c No | V; P1 | Coincide | §7.3.2 | Conforme |
| B-02 | `SYN-B-02`: V06a Sí, V06b Desde el inicio, V06c Sí | V; P2 | Coincide | §7.3.2 | Conforme |
| B-03 | `SYN-B-03`: V06a Sí, V06b Después, V06c Sí | V; P3 | Coincide | §7.3.2 | Conforme |
| B-04 | `SYN-B-04`: V06a Sí, V06b Después, V06c NS | V; P4 | Coincide | §7.3.2 | Conforme |
| B-05 | `SYN-B-05`: V06a Sí, V06b PNR, V06c Sí | V; P5 | Coincide | §7.3.2 | Conforme |
| B-06 | `SYN-B-06`: V06a Sí, V06b Desde el inicio, V06c No | F | Coincide | §7.3.2 | Conforme |
| B-07 | `SYN-B-07`: V06a Sí, V06b Desde el inicio, V06c OM | I | Coincide | §7.3.2 | Conforme |
| B-08 | `SYN-B-08`: V06a Sí, V06b AB, V06c No | I | Coincide | §7.3.2 | Conforme |
| B-09 | `SYN-B-09`: V06a Sí, V06b NS, V06c PNR | I (ambos indeterminados) | Coincide | §7.3.2 | Conforme |
| B-10 | `SYN-B-10`: V06a No; V06b y V06c SE | NAp; E2 V | Coincide | §7.3.2 | Conforme |
| B-11 | `SYN-B-11`: V06a NS; V06b y V06c SE | I (no se interpreta como ausencia) | Coincide | §7.3.2 | Conforme |
| B-12 | `SYN-B-12`: V06a Sí; V06b SE | Imposible: rechazo RL-04 | Coincide | §7.2 regla 5 | Conforme |
| B-13 | `SYN-B-13`: V06a No; V06c = Sí | Imposible: rechazo RL-04 | Coincide | §7.2 regla 5 | Conforme |
| B-14 | Recuento A.4: P1 10, P2 7, P3 6, P4 2, P5 2 | Suma 27 = CD-4 V | 10 + 7 + 6 + 2 + 2 = 27 | §7.3.2, A.4 | Conforme |

### Grupo C — Denominadores

| ID | Entradas sintéticas | Esperado | Cotejo | Sección | Estado |
|---|---|---|---|---|---|
| C-01 | Instantánea `SYN` vacía: `N_val = 0` | Tasas sin base n.c.; ningún 0 %; se conservan los conteos agregados de flujo de T-14 | Coincide | §13.2 | Conforme |
| C-02 | `N_val = 15`, ninguna con V06a = Sí | `N_apl(V06b) = 0`: E3 n.c. (no 0 %) | Coincide | §13.2 | Conforme |
| C-03 | `N_val = 12`, V05 todas NS | `N_apl = 12`, `N_sus = 0`: E1 = 0/12 principal; secundaria n.c. | Coincide | §13.2 | Conforme |
| C-04 | `N_val = 12`, CD-1 todas I | `N_det(CD-1) = 0`: secundaria n.c.; principal V = 0/12 | Coincide | §13.2 | Conforme |
| C-05 | V05: Sí 6, No 3, NS 2, OM 1 | `N_apl = 12`; `N_sus = 9`; E1 = 3/12 | Coincide | §13.2 | Conforme |
| C-06 | V12: Nunca 5, Frecuente 4, NA 3; V05 sustantivo en todas | T-10: filas por categoría; NA 3 en nota; T-01 muestra NA 3 | Coincide | §13.2 uso 5, T-10 | Conforme |
| C-07 | V06a No en 22 respuestas | V06b SE 22; fuera de `N_apl(V06b)` | Coincide | §12.2 | Conforme |
| C-08 | V08 presentado y sin respuesta | OM; aplicable no sustantivo | Coincide | §12.2 | Conforme |
| C-09 | Envío anticipado antes de alcanzar V12 | V12 AB (aplicable); V16 SE si V17 distinto de lugar fijo | Coincide | §12.2 regla de asignación | Conforme |
| C-10 | Envío anticipado antes de V06b con V06a = No | V06b SE (no AB), porque la regla de salto lo excluye | Coincide | §12.2 | Conforme |
| C-11 | Abandono sin envío | No se guarda; no cuenta en `N_val` ni en `C_g` | Coincide | §12.2 (PP-11) | Conforme |
| C-12 | Abandono tras presentar V09 sin responder, con envío | V09 OM | Coincide | §12.2 | Conforme |

### Grupo D — Sensibilidad y expectativas

| ID | Entradas sintéticas | Esperado | Cotejo | Sección | Estado |
|---|---|---|---|---|---|
| D-01 | A.3 | E1 [29/120; 59/120] | Coincide | §13.5.1 | Conforme |
| D-02 | V05: Sí 8, No 2 (sin faltantes) | Límites coincidentes [2/10; 2/10] | Coincide | §13.5.1 | Conforme |
| D-03 | V05: NS 6, PNR 4 | [0/10; 10/10] = [0; 1] | Coincide | §13.5.1 | Conforme |
| D-04 | E3 con 40 SE y 80 aplicables | Base 80 (condicional a V06a = Sí); SE nunca suma al límite superior | Coincide | §13.5.1 | Conforme |
| D-05 | V12 NA en T-10 | SA-03 no se aplica a T-10; NA nunca es posible positivo | Coincide | §13.5.1 | Conforme |
| D-06 | Duración 6 meses exactos | B2 (baja) | Coincide | §6.1 | Conforme |
| D-07 | Duración 12 meses exactos | B2 (baja) | Coincide | §6.1 | Conforme |
| D-08 | Duración 12 meses y 1 día | B3 (no baja) | Coincide | §6.1 | Conforme |
| D-09 | Duración 3 años exactos; 5 años exactos | B3; B4 | Coincide | §6.1 | Conforme |
| D-10 | HE-4: jurídicos `m` = 0,30; 0,25; fácticos 0,10; 0,05 | Coherente (0,25 > 0,10) | Coincide | §6.2 | Conforme |
| D-11 | HE-4: jurídicos 0,10; 0,05; fácticos 0,20; 0,10 | No coherente (0,10 ≤ 0,10) | Coincide | §6.2 | Conforme |
| D-12 | HE-4: jurídicos 0,30; 0,05; fácticos 0,10; 0,08 | Mixto | Coincide | §6.2 | Conforme |
| D-13 | HE-4: V07 y V08 con `N_apl < 20` | No evaluable (conjunto fáctico vacío) | Coincide | §6.2 | Conforme |
| D-14 | HE-4: V07 sin opción NS | Se compara `m_PNR` en todos y se declara | Coincide | §6.2 | Conforme |
| D-15 | HE-4 evaluable con celdas de T-11 suprimidas por `n < 10` | El estado se conserva; la supresión no lo vuelve no evaluable | Coincide | §6.2 | Conforme |

### Grupo E — Regla de parada A′

| ID | Escenario sintético | Esperado | Cotejo | Sección | Estado |
|---|---|---|---|---|---|
| E-01 | `C_g = 499`; llega un envío en plazo | Admitido; `C_g = 500`; cierre por límite | Coincide | PA′-2, PA′-3 | Conforme |
| E-02 | `C_g = 499`; llegan 3 envíos simultáneos | El primero en el orden atómico se admite; los otros 2 se rechazan sin almacenamiento; `C_g = 500` | Coincide | PA′-2, PA′-3 | Conforme |
| E-03 | `C_g = 500`; llega un envío | Rechazado sin almacenamiento; evento agregado | Coincide | PA′-3 | Conforme |
| E-04 | Día 56 a las 23:59:59 vence; `C_g = 320`; llega un envío de sesión iniciada antes | Rechazado sin almacenamiento | Coincide | PA′-1, PA′-4 | Conforme |
| E-05 | `C_g = 500`; luego 2 retiros | `C_g` sigue en 500; sin reposición ni reapertura | Coincide | PA′-7, PA′-12 | Conforme |
| E-06 | Duplicado técnico detectado antes de guardar con `C_g = 400` | No se almacena; `C_g = 400` | Coincide | PA′-6 | Conforme |
| E-07 | Duplicado detectado en la limpieza con `C_g = 500` | `C_g` sigue en 500; `N_val` menor; sin reposición | Coincide | PA′-7 | Conforme |
| E-08 | Pausa de 5 días a partir del día 30 | Plazo sigue venciendo el día 56; reanudación con autorización documentada | Coincide | PA′-9 | Conforme |
| E-09 | Envío posterior al cierre por límite o plazo | Rechazado sin almacenamiento | Coincide | PA′-3, PA′-4 | Conforme |
| E-10 | `C_g = 480`; importación autorizada de un lote con 30 filas únicas | Lote rechazado completo (30 > 20); `C_g = 480` | Coincide | PA′-5 | Conforme |
| E-11 | Meta de 300 alcanzada el día 20 | La captación continúa; no se prolonga más allá del día 56 | Coincide | PA′-8 | Conforme |

**Conclusión del grupo E.** En ningún escenario `C_g` supera 500: toda admisión exige `C_g < 500` dentro de la operación atómica (PA′-2), las importaciones no pueden exceder la capacidad (PA′-5) y no hay ventana de gracia.

### Grupo F — Correspondencia estadística

| ID | Comprobación | Resultado | Sección | Estado |
|---|---|---|---|---|
| F-01 | Cada PI tiene al menos un análisis y una tabla: PI-1 (T-02, T-08); PI-2 (T-03 a T-07, T-08 CD-3); PI-3 (T-08); PI-4 (T-11); PI-5 (T-07, T-12, T-13) | Completo | §4, §13.3 | Conforme |
| F-02 | Cada HE tiene AE y tabla: HE-1 T-03; HE-2 T-09; HE-3 T-10; HE-4 T-11 | Completo | §6, §13.3 | Conforme |
| F-03 | Cada CD tiene tabla: CD-1 a CD-4 en T-08; CD-5 en T-15 | Completo | §7.3, §13.3 | Conforme |
| F-04 | Cada AD (01 a 09) y AE (1 a 4) aparece en la matriz | Completo | §13.3 | Conforme |
| F-05 | Nivel territorial: V04 nunca por cantón; T-13 solo E1; PI-5 y §9 coinciden | Coherente | §4, §9, §13.3 | Conforme |
| F-06 | Variante: T-16 solo S1; ninguna tabla de S0 usa V18, P18, PAR ni actividad registrada | Coherente | §10.5, §13.3 | Conforme |
| F-07 | SA-03 aplicado solo a T-02 a T-07a y T-08; T-16 excluida | Coherente | §13.5.1 | Conforme |
| F-08 | Matrices del protocolo y del preregistro: estructura de columnas y contenido idénticos | Comprobado con el método del registro de cumplimiento §6 | Registro §6 | Conforme |

# THEMIS — Preregistro MNEMOSYNE: BORRADOR — R0 (v0.1)

> **BORRADOR — R0.** Este documento **no es un preregistro publicado, depositado ni aprobado** por ninguna institución académica, comité de ética ni autoridad. Se redactó en PROMPT 024-B.1 (MNE-05) y se corrigió en 024-B.1.1 y **024-B.1.3**, tras los dictámenes NO APROBADO de las verificaciones independientes 024-B.1-R y 024-B.1.2 (comunicados por el responsable; informes no versionados). No se ha visto ningún dato real porque **no existe ninguno**. Solo admite ejemplos sintéticos. Su depósito con huella debe hacerse **antes de la primera respuesta sustantiva**, cumplidas las condiciones de la §16; la autorización del piloto lo verifica como CP-04. La huella de este borrador se registra en el [registro de cumplimiento de MNE-05](MNEMOSYNE-MNE-05-OBSERVATIONS-COMPLIANCE.md).

El detalle, las justificaciones y las comprobaciones sintéticas están en el [protocolo científico v0.1](MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md). Este borrador fija los **compromisos** verificables: las tablas normativas se reproducen literalmente, y **dentro de ellas las referencias de sección (§) remiten al protocolo**; las reglas en prosa se reproducen de forma condensada sin cambio de contenido. Si difieren, rige el protocolo y se registra el conflicto. Las decisiones del responsable de 024-B.1.3 (PP-02, PP-07, PP-08 y PP-09 ratificadas; A′ de PP-03 provisional) son metodológicas para el diseño R0 y no autorizan actividades reales. Las referencias normativas e institucionales están **pendientes de verificación**.

**Notación.** `N_apl(Y; X = x)`: base de `Y` restringida a las respuestas con `X = x`.

**Cierre 024-B.1.5:** borrador aprobado exclusivamente como entregable documental de MNE-05 para R0, variante S0. El autor aceptó el dictamen 024-B.1.4, **APROBADO CON OBSERVACIONES**, y autorizó el cierre tras las precisiones finales. Sigue sin depositar.

## 1. Información del estudio

| Campo | Contenido |
|---|---|
| Título provisional | Afiliación a la seguridad social y condiciones de trabajo declaradas por personas que trabajaron en Ecuador: estudio descriptivo y exploratorio con muestra voluntaria |
| Línea | THEMIS — MNEMOSYNE, dominio B: R0 (diseño) → R1 (piloto, no autorizado) |
| Responsable | Ing. Jorge Andrés Urgilés, investigador independiente. Sin afiliación institucional ni convenios |
| Versión del borrador | 0.1 (R0), corregida en 024-B.1.3, 16 de diciembre de 2026 |
| Base | [ERS v0.8](THEMIS-ERS-v0.8.md), [acta](ATHENA-ERS-v0.8-APPROVAL.md), [observaciones vinculantes](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md), [protocolo v0.1](MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md) |
| Estado de los datos | Ningún dato recogido ni visto. Solo ejemplos sintéticos `SYN` |
| Financiación y conflictos | Sin financiación externa declarada. Declaración de conflictos de interés pendiente (CP-13); todo reclamo laboral propio y todo caso del dominio A quedan excluidos del estudio |

## 2. Preguntas de investigación

Referidas a la **muestra alcanzada** y al **empleo de referencia**:

- **PI-1.** Proporción que declara E1 (sin afiliación en el último estado), E2 (sin afiliación durante toda la relación), E3 (afiliación iniciada posteriormente) y E4 (interrupciones); frecuencia de al menos uno de E3 y E4 (unión CD-4), y «coexistencia declarada» de ambos (solo P3 del desglose de CD-4).
- **PI-2.** Distribución de E1 según V04, V03, V08, V09 y V01; complementariamente, CD-3. En S1, también según V18, nunca según organización.
- **PI-3.** Coexistencia de servicios con factura (V04, V10) con horario fijado (V11) y, adicionalmente, jornada de 40 h o más (V08) (CD-1, CD-2).
- **PI-4.** Proporción de NS, PNR, OM y AB sobre las respuestas a las que se aplicó cada ítem, y límites de los resultados cubiertos por SA-03 (§8.4): E1 a E4, CD-1 a CD-4 y E1 dentro de cada fila de T-03 a T-07a. NA y SE no son datos faltantes.
- **PI-5.** Distribución territorial de E1 (región, provincia y, excepcionalmente, cantón) y de V04 (región y provincia; **no** cantón), sin interpretación poblacional.

## 3. Hipótesis

Expectativas **descriptivas y exploratorias** sobre la muestra; **no confirmatorias**; se informan con independencia de su sentido. Ningún resultado se formula como infracción, prevalencia poblacional ni relación causal.

| ID | Expectativa | Comparación preregistrada |
|---|---|---|
| HE-1 | E1 más frecuente con servicios con factura que con contrato con relación de dependencia (V04) | Diferencia en puntos porcentuales de E1, cada grupo sobre `N_apl(V05; V04 = x)` (T-03) |
| HE-2 | CD-4 verdadero más frecuente en antigüedad baja (B1 o B2) que en no baja (B3, B4 o B5) | CD-4 V sobre `N_apl(CD-4; V07 = b)`; E3 y E4 por separado; V07 sin valor sustantivo en fila propia (T-09). Confusión por tiempo de exposición declarada |
| HE-3 | E1 más frecuente con V12 en {Frecuente, Siempre} que con V12 en {Nunca, Ocasional} | E1 sobre `N_apl(V05; V12 = x)`; fila «V12 sin valor sustantivo»; V12 NA y SE en nota (T-10) |
| HE-4 | `m(v)` mayor en ítems jurídicos que en fácticos | Estados de evaluación de §3.2 (T-11) |

### 3.1 Bandas de antigüedad (reproducido del protocolo §6.1)

| Banda | Límites | Grupo HE-2 |
|---|---|---|
| B1 | `0 ≤ d < 6 meses` | Baja |
| B2 | `6 meses ≤ d ≤ 12 meses` | Baja |
| B3 | `12 meses < d ≤ 3 años` | No baja |
| B4 | `3 años < d ≤ 5 años` | No baja |
| B5 | `d > 5 años` | No baja |

### 3.2 HE-4 (reproducido del protocolo §6.2)

Jurídicos: V04, V06a, V06b, V06c y cada ítem de V14. Fácticos: V07, V08. `m(v) = (NS(v) + PNR(v)) / N_apl(v)`, con fracciones exactas; OM y AB aparte. Si algún ítem no ofrece NS, se usa `m_PNR(v)` en todos y se declara; si alguno no ofrece PNR, no evaluable. Un ítem entra solo si `N_apl(v) ≥ 20` (propuesta PP-12), criterio metodológico independiente de `k = 10`.

| Estado | Condición |
|---|---|
| No evaluable | Algún conjunto queda sin ítems elegibles (por `N_apl(v) = 0` o por base menor que la mínima), o las opciones no son comparables |
| Coherente | `min(m) de jurídicos > max(m) de fácticos` |
| No coherente | `max(m) de jurídicos ≤ min(m) de fácticos` |
| Mixto | Cualquier otro caso evaluable |

La supresión de celdas de T-11 por divulgación no cambia el estado ni lo vuelve no evaluable. No se preregistran hipótesis neutrosóficas (RB-20).

## 4. Diseño del estudio

Observacional, transversal, descriptivo y exploratorio; muestra voluntaria no probabilística; instrumento en línea con preguntas cerradas y sin identificación directa; sin intervención, seguimiento ni análisis confirmatorio. Separado por completo de los expedientes del dominio A (RF-35, RB-12).

**Organización empleadora (PP-09, ratificada).**

- **S0 (variante científica básica):** exclusivamente Modalidad 3. Excluidos V18, V19, actividad económica registrada, selector institucional e identificadores empresariales asociados a respuestas.
- **S1 (futura condicionada):** Modalidades 1 y 3, solo si se aprueban D-38, D-41, las condiciones de C-02 y la Puerta B-R con CP-19 a CP-22. Privacidad del selector no demostrada.
- Modalidad 2 deshabilitada. Ninguna pregunta, tabla ni hipótesis por organización. La actividad registrada nunca se copia de V03. La decisión no elimina el UED ni el futuro selector.
- **El depósito declara la variante.**

## 5. Población objetivo y elegibilidad

- **Población objetivo:** personas de 18 años o más que, en los 12 meses anteriores a su respuesta, trabajaron en Ecuador para otra persona, empresa, institución u organización, mediante relación laboral o prestación de servicios a cambio de pago.
- **Incluidas:** sector público; trabajo doméstico remunerado; cuenta propia con contratante principal identificable; pluriempleo (un único empleo de referencia); empleo de referencia finalizado; prácticas y pasantías **remuneradas** como categoría propia (**PP-02, ratificada**; SA-02; sin determinar la naturaleza jurídica de la relación).
- **Excluidas:** menores de 18 años; trabajo exclusivamente fuera de Ecuador; cuenta propia sin contratante identificable; prácticas y pasantías no remuneradas, trabajo familiar no remunerado y voluntariado.
- **Filtros:** F1 y F2. Quien no los cumple termina sin que se guarde respuesta.
- **Empleo de referencia (PP-01, provisional; IR-A1 y HR-A2 abiertos hasta MNE-07):** el trabajo con más horas acumuladas en los 12 meses.
- **Período de referencia:** los 12 meses anteriores a la respuesta; V05 como último estado; V06a, V06b, V06c y V07 sobre toda la relación. El diccionario de MNE-06 declara el período de cada variable.

## 6. Muestreo y regla provisional de parada (alternativa A′)

Conveniencia mediante canales declarados y fechados (`CH-nn`), con invitaciones neutrales (CP-14); canales solo en conteos agregados (PP-04, provisional). **Adopción provisional de A′ por el responsable** (PP-03), pendiente de ratificación definitiva antes del depósito y de CP-06; **no autoriza captación real**. Los valores son objetivos operativos sin justificación estadística y no garantizan tablas divulgables.

Tablas reproducidas del protocolo §10.3:

| Parámetro | Valor provisional |
|---|---|
| Meta operativa | 300 respuestas válidas |
| Límite `L` | **500 respuestas guardadas, máximo estricto** |
| Duración máxima | 56 días naturales |
| Ventana de gracia | **Ninguna** |

| Magnitud | Definición | Uso |
|---|---|---|
| Eventos de participación | Aperturas de la información (si se pueden contar sin identificación), rechazos del consentimiento, terminaciones por F1 o F2, envíos rechazados por cierre | Conteos agregados (§12.3) |
| Consentimientos aceptados | Evento agregado | Describe la participación |
| Respuestas guardadas `C_g` | Envíos admitidos y almacenados | **Única** magnitud de parada |
| Respuestas válidas `N_val` | Guardadas que superan §12.1 en la instantánea | Análisis; no decide la parada |
| Respuestas útiles `U(Y)` | `N_sus(Y)` o `N_det(CD)` para cada resultado | Se informan; nunca deciden |
| Exposición total al instrumento | Todas las personas que ven la información o empiezan a responder | **No** está acotada por `L` ni se mide individualmente |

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

`C_g = 500` no equivale a 500 personas únicas ni a un límite absoluto de exposición. Ningún escenario permite `C_g > 500`. Alternativas A, B y C: antecedentes no seleccionados. CP-06 y CP-17 siguen pendientes.

## 7. Variables conceptuales

Definiciones, categorías y reglas de agregación definitivas en el diccionario de **MNE-06**.

| Grupo | Variables | Papel |
|---|---|---|
| Territorio | V17; V02 y V16 (opcionales); V01 (derivada) | Estratificación descriptiva |
| Contexto | V03 (actividad declarada del lugar de trabajo) | Estratificación |
| Contratación | V04, V10 | Agrupación; CD-1 a CD-3 |
| Subordinación y jornada | V11, V08 | Indicios declarados; CD-1, CD-2 |
| Afiliación | V05 (último estado); V06a, V06b, V06c (trayectoria) | Resultados principales |
| Duración | V07 (B1 a B5) | HE-2 |
| Pagos y descuentos | V09, V12, V13 | Contexto; HE-3; CD-5 |
| Beneficios | V14 | Contexto; HE-4 |
| Organización (solo S1) | V18; actividad registrada derivada; P18 y PAR (procedencias) | Estratificación por tipo y calidad |
| Metadatos | M01 (versión), M02 (semana ISO) | Reproducibilidad |

**Excluidas:** V15 (D-21); edad y género (D-22); en S0, V18, V19, actividad registrada e identificadores empresariales; identificadores directos, de red o de dispositivo; empleadores, RUC, establecimientos, direcciones, parroquias, coordenadas; texto libre; datos sensibles.

### 7.1 Afiliación (reproducido del protocolo §7.2)

| Componente | Contenido | Categorías propuestas | Período | Aplicabilidad |
|---|---|---|---|---|
| V05 | **Último estado** de afiliación en el empleo de referencia | Sí, No, NS, PNR | Hoy si el empleo continúa; al terminar si terminó | Siempre |
| V06a | Afiliación **en algún momento** de la relación | Sí, No, NS, PNR | Toda la relación | Siempre |
| V06b | **Momento de inicio** de la afiliación | Desde el inicio, Después del inicio, NS, PNR | Toda la relación | Solo si V06a = Sí; en otro caso, salto estructural |
| V06c | **Interrupciones** de la afiliación | Sí, No, NS, PNR | Toda la relación | Solo si V06a = Sí; en otro caso, salto estructural |
| V07 | **Duración** del empleo de referencia | Bandas B1 a B5 (§6.1) + PNR (NS a valorar en MNE-06) | Desde su inicio hasta hoy o hasta su término | Siempre |

| Estado | Denominación | Verdadero | Falso | Indeterminado | No aplicable |
|---|---|---|---|---|---|
| E1 | Sin afiliación declarada en el último estado | V05 = No | V05 = Sí | V05 en NS, PNR, OM o AB | No se prevé |
| E2 | Sin afiliación declarada durante toda la relación | V06a = No | V06a = Sí | V06a en NS, PNR, OM o AB | No se prevé |
| E3 | Afiliación iniciada posteriormente | V06b = Después del inicio | V06b = Desde el inicio | V06b en NS, PNR, OM o AB | V06b = SE (V06a distinto de Sí) |
| E4 | Interrupciones de afiliación declaradas | V06c = Sí | V06c = No | V06c en NS, PNR, OM o AB | V06c = SE (V06a distinto de Sí) |

Reglas: E3 y E4 pueden coexistir y se cuentan una vez en CD-4; E2 no se infiere de E1; ningún componente se completa a partir de otro; **IL-1** (V05 = Sí y V06a = No) se marca y no se corrige; un valor sustantivo en V06b o V06c con V06a distinto de Sí, o un SE con V06a = Sí, se rechaza (RL-04); los límites de E3 y E4 son condicionales a V06a = Sí.

### 7.2 Configuraciones declarativas (reproducido del protocolo §7.3)

Cuatro estados lógicos: **V**, **F**, **I** (componente en NS, PNR, OM o AB) y **NAp** (componente en NA o SE). `A OR B`: V si alguno es V; F si ambos son F; NAp si ninguno es V y alguno es NAp; I en otro caso. `A AND B`: precedencia **F > NAp > I > V**. Nivel 2: nunca determinaciones ni infracciones.

| ID | Denominación | Definición | PI |
|---|---|---|---|
| CD-1 | Factura y horario fijado | `(V04 = Servicios con factura OR V10 = Sí) AND V11 = Sí`. Componentes: `A = (V04 = Servicios con factura)`, `B = (V10 = Sí)`, `C = (V11 = Sí)`; V11 en {No, En parte} hace C falso | PI-3 |
| CD-2 | Factura, horario fijado y jornada de 40 h o más | `CD-1 AND J`, con `J = (V08 en {40 h, 41–48 h, >48 h})` según la matriz de §7.3.1 | PI-3 |
| CD-3 | Contrato con relación de dependencia sin afiliación declarada en el último estado | `(V04 = Contrato con relación de dependencia) AND E1`. **No mide subordinación**: combina modalidad declarada y último estado | PI-2 (complementario a T-03) |
| CD-4 | Afiliación tardía o interrumpida declarada | `E3 OR E4`, con la regla de aplicabilidad de §7.3.2 | PI-1 |
| CD-5 | **Señal de revisión:** descuento de aporte sin afiliación en ningún momento | `(V13 incluye «aporte a seguridad social») AND E2` | Calidad (T-15) |

**CD-2** (protocolo §7.3.1):

| Estado de jornada | Valores de V08 | Estado lógico de J | Indicador auxiliar |
|---|---|---|---|
| Satisface | 40 h, 41–48 h, >48 h | V | — |
| No satisface | <20 h, 20–39 h | F | — |
| Variable | Variable | I | **Jornada variable** |
| Desconocida | NS, PNR, OM, AB | I | — |
| No aplicable | NA (solo si MNE-06 la añade) | NAp | — |
| Salto estructural | SE | NAp | — |

| CD-1 \ J | Satisface | No satisface | Variable | Desconocida | No aplicable (NA) | Salto estructural (SE) |
|---|---|---|---|---|---|---|
| V | **V** | F | **I** (con indicador «jornada variable») | I | NAp | NAp |
| F | F | F | F | F | F | F |
| I | I | F | I | I | NAp | NAp |
| NAp | NAp | F | NAp | NAp | NAp | NAp |

«Jornada variable» es un indicador auxiliar dentro de los I de CD-2, no un quinto estado; solo se marca con CD-1 V y V08 = Variable (con CD-1 I y jornada variable, CD-2 es I sin indicador). CD-1 = NAp y J en NA o SE son imposibles con las reglas actuales y se definen por completitud. `N_apl(CD-2) = N_val − NAp(CD-2)`; `N_det(CD-2) = V + F`.

**CD-4** (protocolo §7.3.2):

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

P1 a P5 son mutuamente excluyentes y exhaustivos: `P1 + P2 + P3 + P4 + P5 = CD-4 verdadero`. El desconocimiento nunca se interpreta como ausencia. `N_apl(CD-4) = N_val − (respuestas con V06a = No)`; `N_det(CD-4) = V + F`.

**CD-5** no es incoherencia y no excluye respuestas; V13 con aporte y V05 = No cuando V06a = Sí no es señal. La única incoherencia lógica es IL-1; SA-01 solo excluye incoherencias.

## 8. Plan de análisis

### 8.1 Estados y denominadores (reproducido del protocolo §§12.2 y 13.2)

| Estado | Código | Definición | Aplicable | Sustantivo |
|---|---|---|---|---|
| Valor sustantivo | — | Una categoría de la lista del ítem | Sí | Sí |
| Desconocimiento | NS | La persona eligió «No sé» | Sí | No |
| Preferencia de no responder | PNR | La persona eligió «Prefiero no responder» | Sí | No |
| Omisión | OM | Ítem **presentado** y aplicable, sin respuesta | Sí | No |
| No presentado por abandono | AB | Ítem aplicable que **no llegó a presentarse** porque la persona terminó antes de alcanzarlo | Sí | No |
| No aplica declarado | NA | La persona eligió «No aplica» | No | No |
| Salto estructural | SE | Ítem no presentado porque la regla de salto, evaluada con las respuestas guardadas anteriores, lo excluye | No | No |

Un ítem no presentado es SE si la regla de salto lo excluye según las respuestas guardadas anteriores; en otro caso, AB; nunca se clasifica automáticamente como SE. **Guardado (PP-11, propuesta):** solo por envío explícito; el abandono sin envío no guarda nada y no afecta a `N_val`; con envío anticipado, los ítems presentados sin respuesta son OM y los no alcanzados, AB o SE.

La diferencia agregada entre consentimientos aceptados y respuestas guardadas no mide exclusivamente abandonos: también puede incluir, por ejemplo, exclusiones por filtros o envíos no admitidos. No se atribuye esa diferencia a causas individuales.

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

Usos: marginales completas sobre `N_val` (T-01); proporciones principales sobre `N_apl(v)` con NS, PNR, OM y AB en filas propias; secundarias sobre `N_sus(v)`, rotuladas; configuraciones con V sobre `N_apl(CD)`, I en fila propia y NAp en nota; contingencia con fila «`X` sin valor sustantivo» y **NA y SE de `X` en nota**; NA y SE no son datos faltantes.

**Bases nulas:** denominador 0 → **«no calculable (n.c.)»**, sin dividir ni informar 0 %; distinto de 0/n con base positiva (celda sujeta a §11) y distinto de «suprimido». Con `N_val = 0`, las tasas basadas en respuestas válidas son n.c.; los conteos agregados de flujo de T-14 siguen siendo válidos y sujetos a las reglas de divulgación.

### 8.2 Matriz pregunta → análisis → tabla (reproducida del protocolo §13.3)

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

### 8.3 Medidas

Frecuencias absolutas, proporciones con denominador, diferencias en puntos porcentuales y cocientes de proporciones **descriptivos**; n.c. si alguna base es nula. **PP-07 (ratificada):** se omiten intervalos de confianza y errores estándar de interpretación poblacional, medidas de precisión inferencial no justificadas y generalizaciones a la población ecuatoriana. Sin valores p ni inferencias causales.

### 8.4 Sensibilidad (reproducido del protocolo §13.5)

| ID | Análisis | Tablas |
|---|---|---|
| SA-01 | Excluir respuestas con IL-1 (RL-06) | T-02, T-03, T-08 |
| SA-02 | Excluir prácticas y pasantías remuneradas (PP-02) | T-02, T-03, T-08 |
| SA-03 | Límites por resultado (§13.5.1) | T-02, T-03 a T-06, T-07a, T-08 |
| SA-04 | Con y sin respuestas marcadas en la revisión antiabuso (RL-09) | T-02, T-03, T-08 |
| SA-05 | **Desactivado** (PP-08, ratificada) | — |
| SA-06 | Solo S1: repetir T-02 y T-03 en cada subconjunto de P18 (derivada, declarada, desconocida) | T-02, T-03 (solo S1) |

| Resultado | Base | Límite inferior | Límite superior |
|---|---|---|---|
| E1, E2 | `N_apl(V05)`, `N_apl(V06a)` | V / base | (V + NS + PNR + OM + AB) / base |
| E3, E4 | `N_apl(V06b)`, `N_apl(V06c)`: **condicionales a V06a = Sí** | V / base | (V + NS + PNR + OM + AB) / base |
| CD-1, CD-2, CD-3, CD-4 | `N_apl(CD)` | V / base | (V + I) / base, incluidos en CD-2 los I con «jornada variable» |
| E1 dentro de cada fila de `X` (T-03 a T-07a) | `N_apl(V05; X = x)` | V / base | (V + NS + PNR + OM + AB) / base |

SA-03 no se aplica a T-01, T-07b, T-09 a T-15 ni a T-16 (tampoco en S1); es idéntico en S0 y S1. Solo se reasignan estados del resultado; NA, SE y NAp nunca son posibles positivos; base 0 → ambos límites n.c.; rótulo «límites bajo supuestos extremos; no es estimación». **SA-05** solo podría activarse con fuente oficial verificable, comparabilidad de categorías, temporal y de población y universo, justificación metodológica y autorización expresa del responsable antes del depósito.

## 9. Tratamiento de datos faltantes

NS, PNR, OM y AB son estados aplicables no sustantivos; NA y SE son no aplicabilidad (RB-18). Ninguno se convierte en valor sustantivo ni se imputa en el análisis principal. El único tratamiento alternativo es SA-03, rotulado como supuesto extremo.

## 10. Criterios de exclusión, limpieza y participación

| ID | Regla |
|---|---|
| RL-01 | Sin consentimiento afirmativo de la versión vigente: no se guarda; evento agregado |
| RL-02 | No elegible por F1 o F2: no se guarda; evento agregado |
| RL-03 | Versión de instrumento desconocida o retirada: rechazo |
| RL-04 | Columnas o valores fuera del diccionario; columnas identificativas; violación de saltos; opciones excluyentes combinadas; cantón fuera de su provincia: rechazo |
| RL-05 | Todos los ítems aplicables en NS, PNR, OM o AB: se conserva y cuenta en `N_val` |
| RL-06 | IL-1: se marca, no se corrige; incluida en el principal, excluida en SA-01. CD-5 **no** es incoherencia |
| RL-07 | **Duplicados (OV-06-07):** solo el mismo envío repetido (misma clave de envío, sin relación con la persona) o la misma fila de un lote (huella de lote y posición); se conserva una copia. **Dos respuestas idénticas de envíos distintos no se eliminan ni se marcan** |
| RL-08 | S1: valor derivado y declarado para la misma variable: inconsistencia técnica, excluida de los análisis de organización |
| RL-09 | Marca de la revisión antiabuso documentada: conservada; excluida solo con criterio aprobado antes de los datos (PP-10, CP-17); SA-04 |
| RL-10 | Retiro antes del congelamiento (si D-19 lo habilita): eliminación de la respuesta y derivados no agregados |
| RL-11 | Registro rotulado `SYN` en una instantánea real: rechazo |

**Geografías equivalentes (OV-06-05):** cuando un nivel contiene una sola unidad publicable del nivel inferior (ejemplo a verificar: región Insular y provincia de Galápagos), ambos niveles son la misma celda para la supresión y la reconstrucción por diferencia; la lista versionada de MNE-06 se incorpora antes del depósito.

**Participación (OV-05-08):** solo conteos agregados por versión, sin registros individuales enlazables de filtros o consentimiento y sin marcas de tiempo: eventos (aperturas, rechazos del consentimiento, consentimientos aceptados, terminaciones por F1 y F2, envíos rechazados por cierre, lotes rechazados por capacidad) y respuestas (`C_g`, duplicados técnicos, rechazadas, retiradas, `N_val`, `U(Y)`).

## 11. Control de divulgación

| Línea | Alcance |
|---|---|
| R0 | Solo datos y ejemplos sintéticos |
| R1 | Análisis interno del piloto autorizado; informes internos con supresión aplicada |
| OBS | Eventual divulgación externa, incluida la académica, solo con autorización expresa y bajo sus condiciones (RF-20, RF-21); este preregistro no la autoriza |

- Umbral inicial **`k = 10`** (D-23): supresión de toda celda con `n < 10`. **`n ≥ k` es necesario, pero no suficiente** (RNF-17, DATA-GOVERNANCE §7.1).
- Supresión complementaria frente a totales, geografías anidadas o equivalentes, otras tablas y publicaciones sucesivas; si no puede garantizarse, nivel superior.
- Supresión o agregación ante divulgación de atributos, aunque `n ≥ 10` (criterio en PA-23).
- Agregación de categorías territoriales pequeñas; evaluación de represalias, en particular en trabajo doméstico y organizaciones pequeñas; riesgo residual declarado.
- Solo tablas T-01 a T-16 o exploración posterior interna rotulada (su rotulación no autoriza divulgarla); sin microdatos exportables ni consultas libres; reglas aplicables también a informes internos.

## 12. Reproducibilidad

El depósito incluirá las huellas del instrumento, diccionario, catálogo territorial, protocolo, este preregistro, reglas de limpieza y versión de análisis. Cada corrida registra la huella de la instantánea congelada. Misma instantánea, protocolo y versión producen los mismos bytes de resultado agregado (RF-37, RNF-20, PA-21). El flujo se ensaya antes con respuestas sintéticas (RF-42).

## 13. Limitaciones

Muestra voluntaria no probabilística: sin representatividad ni prevalencias poblacionales. Declaraciones sin verificar. Sesgos de selección, cobertura, autoselección, canal, recuerdo, respuesta y deseabilidad social. Confusión de conceptos jurídicos. Duplicados no detectables. Un único empleo de referencia. Categorías amplias. Supresión extensa previsible. Confusión por tiempo de exposición en HE-2. En S1, cobertura sesgada del directorio y valores derivados no verificados. Revisión jurídica y ética pendientes; referencias normativas sin verificar. Sin anonimato garantizado. Toda salida declara población alcanzada, tamaño, fechas, sesgos y desviaciones.

## 14. Gestión de desviaciones

- Antes del depósito: versión nueva con huella nueva.
- Tras el depósito y antes de la primera respuesta sustantiva: enmienda fechada, con motivo y huella, aprobada por el aprobador independiente (CP-12).
- Tras la primera respuesta sustantiva: desviación `DV-nn` con fecha, descripción, motivo, análisis afectados, impacto y aprobación; resultados con y sin la desviación cuando sea posible; enumeración en toda salida.
- Prohibido cambiar hipótesis, denominadores, exclusiones, tablas o reglas de parada para ajustar resultados.

## 15. Separación entre análisis previstos y exploratorios posteriores

- **Previstos:** AD-01 a AD-09, AE-1 a AE-4, SA-01 a SA-06 (SA-05 desactivado) y T-01 a T-16 (T-16 y SA-06 solo en S1).
- **Exploratorios posteriores:** cualquier otro análisis, conservado internamente en una sección «Exploración posterior, no preregistrada», con fecha y motivo; no respalda hipótesis, no se incorpora retroactivamente y su rotulación no autoriza su divulgación.
- **Experimentales:** ninguno. RF-39 está fuera hasta APO-07 y APO-08.

## 16. Secuencia y condiciones del depósito

Secuencia reproducida del protocolo §20:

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

El depósito no depende de la autorización del piloto y antecede a la primera respuesta sustantiva.

**Condiciones del depósito** (paso 7). Este borrador no puede depositarse mientras falte cualquiera de estos elementos:

- [ ] Diccionario aprobado (MNE-06) con versión, huella, período por variable y matriz variable × estado.
- [ ] Catálogo territorial oficial verificado (OV-06-04), con fuente, versión, huellas y lista versionada de geografías equivalentes.
- [ ] Instrumento y consentimiento congelados tras la fase cognitiva (MNE-07, CP-10), con IR-A1 y HR-A2 resueltos conjuntamente y PP-11 resuelto.
- [ ] Validación sintética del flujo y de las tablas (PA-16, PA-20, PA-21).
- [ ] Variante declarada (S0 ratificada; S1 solo con D-38 y D-41).
- [ ] Ratificación definitiva de PP-03 (A′), PP-01, PP-04, PP-05, PP-06, PP-10 y PP-12; D-19 y D-28 resueltos.
- [ ] Instante exacto de corte de A′ y tratamiento atómico de lotes concurrentes definidos para la ratificación de PP-03.
- [ ] Canales `CH-nn` aprobados y fechados (CP-14).
- [ ] Criterio antiabuso (CP-17) y criterio de divulgación de atributos (PA-23).
- [ ] Aprobador independiente designado y revisión independiente del preregistro (CP-12, CP-13; D-26).

Las demás condiciones de la Puerta B-R (por ejemplo, CP-05, CP-07, CP-08, D-24, D-29) se verifican en la autorización del piloto, no en el depósito.

## 17. Declaraciones

- No se ha recogido ni visto ningún dato real.
- No se ha contactado a ninguna persona, publicado ningún formulario ni ejecutado la fase cognitiva.
- No existe convenio, acceso ni autorización institucional.
- Este borrador no está aprobado por ningún comité ni institución académica y no está depositado en ningún registro.

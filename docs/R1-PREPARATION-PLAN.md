# THEMIS — Preparación técnica del piloto R1: diagnóstico y plan operativo (024-F.1)

**Estado:** propuesta de trabajo. El responsable, Ing. Jorge Andrés Urgilés, autorizó la etapa E0 exclusivamente para R0/S0 (024-F.1, 2026-12-23); las demás etapas siguen sin autorizar. Este documento **no habilita R1**, no acredita ningún criterio CP, no modifica ADR aceptados ni revisiones de la ERS y mantiene **cerradas las Puertas B y B-R**. Solo datos sintéticos. Resultados de E0 en el [registro E0](R1-PREPARATION-E0-RECORD.md).

**Base:** `main` en `8849947` (cierre de MNE-11). Fuentes: [ERS v0.8](THEMIS-ERS-v0.8.md) §15, [propuesta MNEMOSYNE §5 y §7](MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md#7-criterios-de-aceptación-de-la-recopilación-piloto), [protocolo §19 y §20](MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md#20-secuencia-científica-y-autorizaciones), [acta ERS v0.8](ATHENA-ERS-v0.8-APPROVAL.md), actas de cierre de HER-04 a HER-06 y MNE-07 a MNE-11, [RISK-REGISTER](RISK-REGISTER.md) y [BACKLOG](BACKLOG.md).

## 1. Conclusiones

1. **Ningún criterio CP-01 a CP-18 está acreditado.** Los mecanismos técnicos sintéticos están cerrados para R0/S0. Los bloqueantes reales son decisiones del responsable (D-24, D-25, D-26, D-29 y D-19 para uso real), revisiones jurídica y ética, la fase cognitiva y el congelamiento del instrumento.
2. **D-29 (infraestructura expuesta) es la decisión estratégica principal.** Sin ella no pueden verificarse CP-05 ni CP-17, ni PA-24 en el canal real.
3. **Corrección del diagnóstico inicial.** En la presentación oral de 024-F.1 se afirmó que el motor no publicaba nada con 300 respuestas. Esa lectura era **incorrecta**: el «universo de 300 registros» de MNE-10 es el universo sintético de identidades del verificador, no una instantánea de 300 respuestas, y la publicación previa de 300 respuestas de MNE-10 sí se publicó. El estudio E0.2 lo confirma: con 300 respuestas se publican cifras, proporciones y N_val (véase el [registro E0 §3](R1-PREPARATION-E0-RECORD.md#3-e02-estudio-de-utilidad-estadística)).

## 2. Matriz CP-01 a CP-18

Leyenda: **P** parcial (mecanismo R0/S0) · **No** sin evidencia · **T** requiere implementación · **D** decisión del responsable · **H** evaluación humana (J jurídica, E ética, C cognitiva, X experta o laboral).

| CP | Estado | T | D | H | Pendiente |
|---|---|---|---|---|---|
| 01 Decisiones D-14 a D-31 | P | – | ● | J | D-24, D-25, D-26 y D-29 pendientes; D-19 aceptada solo para lo sintético; D-28 con criterio, sin valor ni año del SBU de R1. D-27 y D-30 diferibles |
| 02 PA-16 a PA-22 y PA-24; PA-23 documentada | P | ● | – | – | PA-16 y PA-24 sin acreditar; PA-17 a PA-22 solo en su mecanismo R0/S0 ([consolidación E0.1](R1-PREPARATION-E0-RECORD.md#2-e01-consolidación-documental-pa-16-mecanismo-y-pa-17-a-pa-22)); PA-23 solo interna |
| 03 Criterios 1 a 12 de la propuesta §5 | P | – | ● | J E | 1 a 5 y 8 humanos; 7, 9, 11 y 12 con respaldo técnico parcial |
| 04 Preregistro con huella | No | – | ● | – | Tras el congelamiento; PP-03, PP-12 y PP-14; exclusión de M02; depositario |
| 05 Canal aprobado y verificado | No | ● | ● | – | D-17 decidida (A principal); D-29 pendiente; verificación en el canal real |
| 06 Tamaño, duración y parada | P | – | ● | – | A′ provisional (PP-03); PP-10 pendiente; insumo: estudio E0.2 |
| 07 B-07 | P | ● | ● | – | Roles de base existentes; faltan cuentas nominales, auditoría y designaciones (MNE-12) |
| 08 Conservación, purga e incidentes | No | ● | ● | J | D-24 y DH4-08; purga con respaldos; protocolo de incidentes y ensayo |
| 09 Autorización de R1 | No | – | ● | – | Último paso |
| 10 Fase cognitiva | No | (●) | ● | J E C | Protocolo diseñado (OV-07-10); revisión y autorización pendientes; material sin envío |
| 11 Decisiones no diferibles | No | – | ● | J | D-19 real, D-24, D-25, D-26, valor de D-28 y D-29 |
| 12 Operador y aprobador | No | (●) | ● | – | Aprobador independiente por escrito; verificación formal de CP-12 territorial |
| 13 Conflictos de interés | No | – | ● | E | Declaración y revisión independiente de los análisis |
| 14 Invitaciones | No | – | ● | E | Textos y canales fechados |
| 15 Accesibilidad | P | ● | – | C | E0.3 añade la región viva persistente; faltan lector de pantalla real (R-H6-4) y tiempo medido en la fase cognitiva |
| 16 Reidentificación | P | ● | ● | J | LIM-M10-7, LIM-M10-5, LIM-M10-6, RR-M11-5 |
| 17 Antiabuso sin rastreadores | P | ● | ● | – | E0.3 añade CSP y reintento con `Retry-After`; pendientes R-H6-3, RR-M11-2, retención de registros y PP-10 |
| 18 Evaluación de impacto | No | – | – | J | Determinación jurídica (pendiente de verificación) |

**Inconsistencia documental registrada, sin corregir:** [ATHENA-v0.8-PLANNING](ATHENA-v0.8-PLANNING.md) asigna a MNE-13 los criterios CP-01 a CP-09, mientras que la propuesta MNEMOSYNE, la ERS v0.8 §15 y el ROADMAP exigen CP-01 a CP-18. Se propone tener por vigente la propuesta y anotarlo en el próximo cambio documental autorizado.

## 3. Temas examinados

### 3.1 RR-M11-2 (bloqueo de retiros por un tercero)

Con 100 códigos desconocidos en una hora, toda solicitud de retiro responde `throttled` ([ADR-0026](adr/0026-retiro-sintetico-con-codigo.md)). Con 128 bits aleatorios el límite no protege el secreto y permite bloquear los retiros de todos.

| Alternativa | Consecuencia |
|---|---|
| **a) Recomendada:** sustituir el bloqueo por fallos por un límite de capacidad (concurrencia y frecuencia, con `Retry-After`) y conservar la cuenta de fallos como señal agregada para PP-10 y CP-06 | Elimina la denegación de servicio sin debilitar el secreto. Requiere un ADR nuevo que sustituya parcialmente a ADR-0026 |
| b) Prueba de trabajo en el navegador | Sin terceros, pero más compleja y perjudica móviles modestos y la accesibilidad |
| c) Canal alternativo con un contacto designado | Introduce identidad; solo como complemento si lo exige la revisión jurídica (RR-M11-4) |

### 3.2 RR-M11-3 y R-H6-1 (pérdida del código y de la K02)

| Alternativa | Consecuencia |
|---|---|
| a) Mantener el aviso de no recargar | Sin cambios; persisten los duplicados que inflan C_g y la pérdida del código |
| **b) Recomendada:** conservar la K02 en `sessionStorage` solo mientras el resultado sea incierto y derivar el código en el servidor como HMAC(secreto del perfil, K02); un reintento con la misma K02 devuelve el mismo código | Resuelve ambos riesgos. Requiere ADR nuevo, un secreto del perfil científico y evaluar los dispositivos compartidos. Contradice la regla actual de no usar almacenamiento del navegador en el canal A (AC-17), que tendría que revisarse expresamente |
| c) Recuperación por identidad | Descartada: contradice la recopilación sin identificación directa |

### 3.3 R-H6-2 a R-H6-4 (formulario)

- **R-H6-2:** reintento con `Retry-After` implementado en E0.3; los parámetros definitivos dependen de PP-10.
- **R-H6-3** (hora exacta del envío en el registro de la API): suprimir las líneas de registro de las rutas científicas (recomendado), degradarlas al día, o declararlas y acotar su retención. Decisión de E1.
- **R-H6-4:** región viva persistente y CSP implementadas en E0.3. Siguen pendientes la prueba con un lector de pantalla real, la aprobación jurídica y ética del texto de consentimiento y la purga del búfer antiabuso (D-24).

### 3.4 PA-16, PP-14 y congelamiento

PA-16 exige una versión aprobada e inmutable, que solo existe tras el congelamiento (paso 6 del protocolo §20). Se propone distinguir:

- **PA-16-M (mecanismo):** anclaje, compuerta, validación por la versión anclada y codificación de NS, NA, PNR y omisión. Evidencia consolidada en E0.1, **sin acreditar**: la declaración corresponde al responsable.
- **PA-16-F (final):** repetición ligera de esas pruebas sobre la versión congelada para R1.

Antes del congelamiento faltan la fase cognitiva, la revisión laboral y jurídica de Q5, Q10 a Q14 y V14, OV-06-04, el valor del SBU (D-28) y PP-01 validado cognitivamente. **PP-14 (V03-AGG):** ratificar la regla jerárquica (recomendado), fijar los grupos a priori o rechazarla; se decide con PP-03 y PP-12 antes del depósito, a la vista del estudio E0.2.

### 3.5 PA-23 y divulgación

PA-23 solo existe como evaluación interna sintética. Abiertos antes de R1: LIM-M10-7 (V02, V16 y V17 = remoto), LIM-M10-5 (independencia del verificador), LIM-M10-6 y RR-M11-5 (riesgo residual y atacante lineal), RR-M11-7 (la base confía en `publish`) y RR-M11-8 (TRUNCATE, corregible con una migración nueva sujeta a aprobación). Para R1 bastan **dos publicaciones por campaña**; RR-M11-6 y LIM-M10-1 no se abordan. La decisión sobre el cantón y el tamaño se toma después del estudio E0.2 (punto 4 de la autorización).

## 4. Secuencia mínima

| Etapa | Contenido | Tipo | Requisito |
|---|---|---|---|
| **E0** (autorizada) | E0.1 consolidación PA-16-M y PA-17 a PA-22; E0.2 estudio de utilidad; E0.3 `Retry-After`, región viva y CSP; E0.4 O-R3-1 y prueba inestable | T y documental | Ejecutada; véase el [registro](R1-PREPARATION-E0-RECORD.md) |
| E1 | Decisiones: D-26 y aprobador CP-12, D-25, D-29, D-19 real, PP-10, R-H6-3, RR-M11-2/3, tamaño, cantón, PP-14 | D | Autorización del responsable |
| E2 | ADR nuevo de envío y retiro (R-H6-1, R-H6-3, RR-M11-2, RR-M11-3); migración TRUNCATE (RR-M11-8); independencia del verificador (LIM-M10-5); verificación en CASA y revisión independiente | T | E1 |
| E3 (paralela a E2) | Revisión jurídica (D-24, RR-M11-1, RR-M11-4, CP-18, consentimiento); revisión ética y protocolo cognitivo (CP-10); prueba con lector de pantalla | H | – |
| E4 | Autorización de CP-10 y fase cognitiva sin respuestas almacenadas | H C | CP-10 |
| E5 | Ajustes, nueva versión, congelamiento con aprobador CP-12; PA-16-F; PA-23 sobre la versión congelada; SBU | D y T | E4 |
| E6 | MNE-12: purga según D-24 (DH4-08), cuentas nominales y auditoría (B-07), ensayo de incidentes; despliegue según D-29 con CP-05, CP-17 y PA-24 en el canal real | T D H | D-24, D-29 |
| E7 | Depósito del preregistro (CP-04); verificación de CP-01 a CP-18; autorización de R1 (CP-09, MNE-13) | D | Todo lo anterior |

Camino crítico: E1 → E3/E4 → E5 → E7. Las etapas técnicas no deben bloquearlo.

## 5. Decisiones pendientes y recomendación

| Decisión | Alternativas | Recomendación |
|---|---|---|
| D-29 / canal de R1 | Alojamiento propio mínimo con HTTPS · papel transcrito por el canal C · Google Forms | Propio con HTTPS: coherente con lo construido y con RNF-22; costo, superficie de ataque y operación; excepción a RNF-12 |
| D-19 real | A: código · B: sin retiro tras el envío | A, con RR-M11-2 y RR-M11-3 resueltos; B si la revisión jurídica concluye que el código impone cargas desproporcionadas (eliminaría RR-M11-1 a RR-M11-4) |
| D-26 y CP-12 | Persona investigadora externa · perfil jurídico · miembro de comité | Designar por escrito a una persona sin función operativa |
| D-25 | Comité aplicable · revisión independiente documentada | Verificar primero el mecanismo aplicable (pendiente de verificación) |
| D-24 | Plazos de la revisión jurídica | Llevar una propuesta técnica: huellas de retiro hasta el cierre del plazo de retiro; microdatos con plazo fijo tras el análisis; respaldos con purga demostrable; registros técnicos con retención mínima |
| PP-03 | A′ (300, 500, 56 días) · subir la meta · aceptar salidas reducidas | Según E0.2 |
| PP-14 | Ratificar · grupos a priori · rechazar | Ratificar antes del depósito |
| PP-10 / CP-17 | Parámetros y retención | Fijar en E1 con los valores actuales como base; pausa ante proporciones anómalas |
| Material cognitivo | Papel o maqueta · modo del formulario sin envío | Modo sin llamadas a la API |

### 5.1 Preferencias preliminares del responsable para E1 (024-F.1)

Registradas como **preferencias preliminares**, no como decisiones formales; no modifican el acta de la ERS v0.8 ni ningún ADR:

- **D-29:** formulario propio con HTTPS.
- **D-19:** conservar el retiro mediante código.
- **Publicaciones:** mantener dos publicaciones como máximo por campaña (D11-10).

Las decisiones sobre **tamaño de muestra, cantón y PP-14** se tomarán después de conocer los resultados del estudio E0.2.

**Actualización E1 (024-F.1):** tras el estudio, el responsable registró como preliminares la meta de 400 respuestas válidas con un máximo de 500, la provincia opcional y la propuesta de excluir el cantón, sujeta a la revisión del instrumento; PP-14 sigue pendiente. Detalle, ADR-0027 *Propuesto*, PP-10 y revisiones humanas en [R1-PREPARATION-E1](R1-PREPARATION-E1.md).

## 6. Indispensable para R1 y posterior

**Indispensable:** CP-01 a CP-18. En lo técnico: E0 (hecho), el ADR de envío y retiro, la migración TRUNCATE y LIM-M10-5, PA-16-F y PA-23 sobre la versión congelada, la purga según D-24, B-07 y el despliegue según D-29 con CP-05, CP-17 y PA-24 verificados. RR-M11-7 puede cubrirse con un control de procedimiento del aprobador CP-12 sobre cada `publish`.

**Posterior:** HER-07 a HER-10, el selector de organizaciones, el directorio unificado y la variante S1 (D-32 a D-41, CP-19 a CP-22); tres o más publicaciones (RR-M11-6, LIM-M10-1); APO-07, APO-08, RF-39 y PA-25; MNE-15 y RF-40; difusión externa; LIM-M10-3 y LIM-M10-4 salvo necesidad; M-1 a M-5 y C-01 a C-09; canal B; DIK-09 y la Puerta B.

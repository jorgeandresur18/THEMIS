# THEMIS — Etapa E1 de preparación de R1: decisiones preliminares y propuestas (024-F.1)

**Estado:** propuesta para aprobación del responsable, Ing. Jorge Andrés Urgilés. Rama `work/r1-preparation-e0`, desde `6cfff69`. Antecedentes en el [plan](R1-PREPARATION-PLAN.md) y el [registro E0](R1-PREPARATION-E0-RECORD.md).

**Límites:** solo diseño y documentación. **No se implementa** [ADR-0027](adr/0027-envio-y-retiro-robustos-con-minimizacion.md) (*Propuesto*). No hay cambios de esquema ni migraciones, ni se tocan DEV, DEMO o evidencias anteriores. Solo datos sintéticos. **No se da por satisfecha ninguna revisión humana**, jurídica o ética. R1 no está habilitado; Puertas B y B-R cerradas; dos publicaciones como máximo por campaña.

## 1. Decisiones preliminares registradas

El responsable las fijó en 024-F.1 (E1). Son **preliminares para el diseño del piloto**: no modifican el acta de la ERS v0.8, ningún ADR ni el protocolo, y cada una necesita la formalización indicada antes del depósito o de R1.

| Decisión preliminar | Relación con lo vigente | Formalización pendiente | Consecuencias |
|---|---|---|---|
| **Meta de 400 respuestas válidas y máximo estricto de 500 guardadas** | Sustituiría la meta de 300 de A′ (PP-03, adopción provisional); se mantienen 56 días, sin ventana de gracia, sin reposición y sin extensión por resultados | Ratificación de PP-03 antes del depósito y de CP-06 | Exige unas 7,1 respuestas válidas al día durante 56 días. El margen de 100 entre meta y máximo absorbe retiros, exclusiones aprobadas e incompletas. El estudio E0.2 muestra la mayor ganancia de utilidad entre 300 y 400 |
| **Provincia opcional** | Coincide con D-20 (autorizada) | Ninguna adicional | V02 se mantiene, con NS y PNR y sin domicilio |
| **Propuesta de excluir el cantón**, sujeta a la revisión del instrumento | Modificaría D-20 (autorizada: provincia y cantón opcionales) solo para R1 | Decisión expresa que modifique D-20 para R1. Versión nueva del instrumento y del diccionario sin V16, con sus casos y la trazabilidad (MNE-06 y MNE-07, sin editar las versiones protegidas). PA-23 sobre la versión nueva | T-13 (cantón) desaparece del plan de análisis y T-12 (provincia) se mantiene (corregido en E2, [propuesta](MNEMOSYNE-R1-INSTRUMENT-NO-CANTON-PROPOSAL.md)); PI-5 queda en provincia y región; menor riesgo de reidentificación y de custodia (RNF-16). El efecto exacto sobre la utilidad requiere el análisis de esa versión (E0.2 §3.3, punto 4) |
| **D-29: formulario propio con HTTPS** | D-29 pendiente en el acta | Decisión formal de D-29, con costo, proveedor y su condición de encargado del tratamiento (D-26) | Excepción a RNF-12; despliegue en E6; aplica las condiciones de ADR-0027 D27-01 al proxy inverso |
| **D-19: retiro mediante código**, condicionado a la revisión jurídica y ética | D-19 aceptada solo para el entorno sintético (024-E.8) | Revisión jurídica y ética (§4) y decisión formal para uso real | Mantiene RF-36 en R1; requiere ADR-0027 (RR-M11-2 y RR-M11-3); RR-M11-1 y RR-M11-4 siguen abiertos |
| **Máximo de dos publicaciones por campaña** | ADR-0026 D11-10 (aceptado) | Ninguna | RR-M11-6 y LIM-M10-1 no se abordan antes de R1 |

**Pendiente de las decisiones de E0:** PP-14 (V03-AGG) sigue sin decisión. La recomendación técnica es ratificarla y revisar antes del depósito la agregación de T-02, T-03 y T-09c, porque el tamaño no las mejora.

## 2. ADR-0027 (Propuesto)

[ADR-0027](adr/0027-envio-y-retiro-robustos-con-minimizacion.md) propone:

- **D27-01:** sin registro por petición en las rutas científicas (R-H6-3).
- **D27-02:** retiro sin bloqueo global, con la cuenta de fallos como señal (RR-M11-2).
- **D27-03:** código derivado de la K02 con un secreto del perfil, de modo que un reintento recupera el mismo código (RR-M11-3).
- **D27-04:** solo la K02 pendiente, durante 30 minutos, en `sessionStorage`, y una consulta de estado sin respuestas en el navegador (R-H6-1).
- **D27-05:** eventos de seguridad conservados como recuentos agregados por hora (abuso) y por día (admisiones), emitidos en ventanas fijas aunque sean cero.

Incluye 14 criterios de aceptación (AC27-01 a AC27-14) y declara los riesgos residuales: dispositivo compartido, duplicado por contenido, granularidad diaria y exposición de `K_ret`.

## 3. Propuesta de parámetros de PP-10

PP-10 (protocolo §19) y CP-17 exigen un criterio de revisión y parada por abuso, los tipos de registro, la configuración y la retención mínima, con controles que no identifiquen a personas. Los recuentos proceden de las ventanas de ADR-0027 D27-05 y de los contadores CNT. Las cifras son **propuestas**; la retención depende además de D-24.

### 3.1 Capacidad

| Parámetro | Actual (D6-06, provisional) | Propuesta R1 | Motivo |
|---|---|---|---|
| Concurrencia del limitador global por proceso | 4 | 8 | Ráfagas tras una invitación; cada operación es corta |
| Cubo de tokens | 10/s, ráfaga 30 | 10/s, ráfaga 30 | Suficiente para unos 7 envíos diarios previstos y sus aperturas |
| `Retry-After` del 429 | 2 s | 2 s | El cliente reintenta 2 veces con una espera de 1 a 10 s (E0.3) |
| Tamaño máximo del cuerpo | 16 KiB | 16 KiB | Sin cambios |
| Bloqueo por códigos de retiro desconocidos | 100/h, bloquea todo | Sin bloqueo; umbral de alerta U2 | ADR-0027 D27-02 |
| Límite por IP | No existe | Solo si D-29 lo decide: en memoria en el proxy inverso, sin registro | Evita introducir datos de red en el proceso científico |

### 3.2 Umbrales de revisión y de parada

**Revisión** es un análisis documentado del operador en un día hábil, con constancia para el aprobador de CP-12. **Pausa** es la transición de la campaña a `paused` por el operador, confirmada por el aprobador; solo el aprobador autoriza reanudar.

| ID | Señal (ventana) | Umbral de revisión | Umbral de pausa |
|---|---|---|---|
| U1 | 429 en rutas científicas (hora) | > 300, o > 20 % de las peticiones científicas de la hora | U1 en 3 horas seguidas |
| U2 | Retiros con código desconocido (hora) | > 100 | > 1 000 en un día |
| U3 | Envíos `admitted` (día) | > 60 en un día, o > 150 en 7 días | > 120 en un día |
| U4 | Admitidos frente a consentimientos aceptados (día: ΔCNT-06 frente a ΔCNT-02) | ΔCNT-06 > 1,2 × ΔCNT-02 + 5 | Se repite al día siguiente |
| U5 | `invalid` (CNT-09) frente a intentos (día) | > 20 % + 5 | > 50 % + 10 |
| U6 | `duplicate` frente a `admitted` (día) | > 10 % + 3 | – (solo revisión) |
| U7 | Rechazos 403, 413, 415 y 422 (hora) | > 50 | U7 en 3 horas seguidas |
| U8 | `storage_error` (hora) | ≥ 1 | ≥ 5, o cualquier fallo de la compuerta (incidente, RNF-23) |

**Ajuste 024-F.25 (RV-01, provisional solo para R0/S0).** U1 y U8 se evalúan por **día** (America/Guayaquil), porque el total de peticiones, el 429 y los errores de servidor ya no se cuentan por hora. U1: revisión con > 300 o > 20 % de las peticiones científicas del día; pausa si se repite al día siguiente. U8: los mismos valores, por día. U7 sigue siendo horario. Véase el [registro de correcciones](R1-PREPARATION-E2-REVIEW-CORRECTIONS.md).

**Tratamiento de los datos ante un incidente:**

- **Nunca se excluyen respuestas individuales** por señales técnicas: no hay datos que permitan atribuirlas, y crearlos contradiría la minimización.
- Al pausar se congela una instantánea. Si la revisión confirma abuso entre dos congelamientos, el bloque de respuestas añadido entre ambos se marca (RL-09) y SA-04 compara los resultados con y sin ese bloque.
- **Excluir el bloque** solo procede si el criterio se aprobó antes de los datos y lo confirma el aprobador de CP-12. La propuesta es el bloque añadido durante un intervalo con U3, U4 o U5 en nivel de pausa y abuso confirmado.
- La **parada** (CP-06) procede ante un incidente de seguridad confirmado o ante una segunda pausa por la misma señal.

### 3.3 Registros y retención (sujeta a D-24)

| Registro | Contenido | Retención propuesta |
|---|---|---|
| Líneas agregadas de la API (D27-05) | Recuentos por hora y por día | 30 días; después se purgan |
| Registro de errores del proxy inverso | Sin rutas con parámetros, cuerpos ni cabeceras | 7 días |
| Registro de accesos del proxy inverso para `/research*`, `/api/v1/research/*` y `/research-selector/*` (este último por D-R2, 024-F.26B) | Desactivado | – |
| Búfer antiabuso operativo | Solo los recuentos de las ventanas abiertas | En memoria; no se persiste |
| Contadores CNT y bitácora del dominio B | Sin cambios (ADR-0021 y ADR-0022) | Según D-24 |

### 3.4 Pruebas de aceptación de PP-10

| ID | Prueba (sintética) |
|---|---|
| P10-01 | El limitador aplica 8 concurrentes y el cubo de 10/s con ráfaga de 30; el 429 lleva `Retry-After: 2` y se emite antes de tocar la base (sin cambio en contadores) |
| P10-02 | El cliente reintenta un 429 como máximo dos veces con la misma petición y K02, y no reintenta 5xx, errores de red ni `throttled` (ya cubierto en E0.3) |
| P10-03 | Una batería sintética con tráfico conocido produce ventanas horarias y diarias cuyos recuentos coinciden exactamente con lo enviado |
| P10-04 | Las ventanas se emiten en su límite también con todo a cero; ninguna línea sale fuera de los límites de ventana (comprobado con un reloj simulado) |
| P10-05 | Cada umbral U1 a U8 se dispara exactamente al superar su valor, y no un caso antes, con series sintéticas; el disparo se expresa como un recuento y nunca contiene identificadores |
| P10-06 | Una pausa congela una instantánea; el bloque entre dos congelamientos se identifica por diferencia de instantáneas sin marcas de tiempo por respuesta; SA-04 compara con y sin el bloque |
| P10-07 | Ninguna exclusión se aplica sin la marca RL-09 y sin la confirmación registrada del aprobador |
| P10-08 | El barrido de patrones prohibidos no encuentra K01, K02, códigos, huellas, valores, IP ni agente de usuario en ninguna línea agregada |
| P10-09 | Con 1 000 retiros desconocidos en una hora, U2 se dispara y un retiro válido se acepta y se aplica (enlaza con AC27-04) |
| P10-10 | La purga de las líneas agregadas a los 30 días es verificable en el perfil desechable (cuando D-24 lo fije) |

## 4. Decisiones y revisiones humanas necesarias

**Ninguna se da por satisfecha.** Las referencias normativas concretas (LOPDP y su reglamento, régimen de comités de ética) están **pendientes de verificación** por el revisor jurídico.

### 4.1 D-26: responsable del tratamiento, revisor jurídico y atención de derechos (desbloquea D-24 y D-19)

| N.º | Decisión o revisión | Quién | Insumo técnico disponible | Resultado esperado |
|---|---|---|---|---|
| 26-1 | Designar al responsable del tratamiento del dominio B | Responsable | ERS §1 y §15; ADR-0021 | Designación escrita |
| 26-2 | Designar al revisor jurídico independiente | Responsable | – | Designación y alcance escritos |
| 26-3 | Calificar el corpus: seudonimizado por el código de retiro o no (ERS [024-A.4]) | Revisor jurídico | ADR-0021 §8.1, ADR-0026, ADR-0027 D27-03 | Dictamen escrito |
| 26-4 | Base de licitud y contenido mínimo de la información al participante | Revisor jurídico | [Consentimiento S0 v0.1](MNEMOSYNE-CONSENT-S0-v0.1.md) con sus marcadores | Texto aprobado y versionado |
| 26-5 | Encargados del tratamiento (proveedor de D-29) y posibles transferencias internacionales | Revisor jurídico y responsable | Arquitectura de D-29 (por definir) | Contrato o condiciones verificadas |
| 26-6 | Canal y procedimiento de atención de derechos, compatibles con la ausencia de identificación directa | Revisor jurídico | Variante A del consentimiento | Procedimiento escrito |
| 26-7 | Necesidad de una evaluación de impacto (CP-18) | Revisor jurídico | ADR-0021, ADR-0027 y este documento | Determinación escrita y, si se exige, evaluación aprobada |

### 4.2 D-24: conservación y eliminación (CP-08, RNF-19, DH4-08)

| N.º | Objeto | Decisión necesaria | Insumo técnico |
|---|---|---|---|
| 24-1 | Respuestas del corpus (microdatos) | Plazo tras el análisis y criterio de eliminación | ADR-0021 §4 y §9 |
| 24-2 | Huellas de los códigos (`withdrawal.codes`) y de la K02 (`submission_keys`) | Plazo; propuesta técnica: eliminar las de los códigos al cerrar el plazo de retiro | ADR-0021 §7.8 y §8.1 |
| 24-3 | Copias no agregadas en instantáneas congeladas de respuestas retiradas después (RR-M11-1) | Si se admiten y hasta cuándo | ADR-0026 |
| 24-4 | Registro de publicaciones, diario de retiro y bitácora | Plazo y relación con la reproducibilidad (PA-21) | ADR-0026 D11-06; ADR-0021 §8.2 |
| 24-5 | Respaldos (`research-backup`) | Plazo, cifrado en reposo y purga verificable, incluida la restauración | ADR-0021 §8.4 |
| 24-6 | Líneas agregadas, errores del proxy y búfer (PP-10 §3.3) | Ratificar o corregir 30 y 7 días | ADR-0027 D27-05 |
| 24-7 | Plazo de retiro y su anuncio | Fecha o criterio de congelamiento comunicado (RR-M11-4) | Protocolo y consentimiento |
| 24-8 | Textos versionados de consentimiento y versiones del instrumento | Conservación para la reproducibilidad | ADR-0021 §5.5 |

Tras la decisión hay que **implementar y ensayar** la purga (E6), con la relación con los respaldos, y documentar el protocolo de incidentes con un ensayo (CP-08, RNF-23).

### 4.3 D-25: vía de revisión ética (CP-10, CP-13, CP-14)

| N.º | Decisión o revisión | Quién | Resultado esperado |
|---|---|---|---|
| 25-1 | Verificar qué comité o mecanismo de ética de investigación con personas es aplicable a una investigación independiente, y su procedimiento | Responsable con el revisor jurídico | Constancia escrita (pendiente de verificación) |
| 25-2 | Elegir entre ese comité y una revisión independiente documentada, con su justificación | Responsable | Decisión escrita |
| 25-3 | Someter el protocolo cognitivo (CP-10) antes de involucrar a cualquier persona | Comité o revisor ético | Dictamen y autorización separados de CP-09 |
| 25-4 | Someter el protocolo, el consentimiento, las invitaciones (CP-14) y el retiro (D-19) | Comité o revisor ético | Dictamen |
| 25-5 | Declaración de conflictos de interés (CP-13) | Responsable | Declaración escrita y fechada |

### 4.4 CP-12: separación entre operador y aprobador

| N.º | Decisión o revisión | Resultado esperado |
|---|---|---|
| 12-1 | Designar por escrito a un aprobador independiente, sin funciones de operación ni de análisis | Designación y aceptación escritas |
| 12-2 | Fijar qué aprueba: apertura, pausa y reanudación de campañas; parámetros de PP-10; exclusiones (RL-09); congelamiento del instrumento; instantáneas para análisis; cada `publish` (lo que también cubre RR-M11-7) | Matriz de aprobaciones |
| 12-3 | Cuentas nominales y auditadas para los roles `research_operator`, `research_analyst`, `research_approver` y de respaldo, sin cuentas compartidas (B-07, CP-07) | Implementación en E6 y prueba |
| 12-4 | Procedimiento ante un desacuerdo o una ausencia del aprobador (sin aprobación no se publica ni se reanuda) | Procedimiento escrito |

**Ambigüedad de nombre:** «CP-12» también designa una verificación del manifiesto territorial (MNE-06), pendiente de verificación formal. Es distinta de este criterio de la Puerta B-R y debe resolverse al revisar el instrumento.

## 5. Viabilidad de `check_form.ps1` desde una exportación en C:

**Comprobado en TRABAJO, sin ejecutar nada pesado:**

- Docker 29.10.2 funciona y puede montar rutas de C:; las de H: fallan («stale file handle»).
- Están disponibles `themis-api:test` y la imagen fijada `postgres:17-alpine@sha256:69bacad2…`.
- **Faltan** `themis-web:test` y la imagen base de Node fijada en `apps/web/Dockerfile`.
- No hay `.env.dev` ni `.env.demo` en este equipo.
- Existen volúmenes `themis-research-m11s2h-*` de evidencias anteriores, que no se tocan.

**Requisitos para ejecutarlo:**

1. Exportar `6cfff69` a una carpeta temporal en C:.
2. Construir `themis-web:test`, lo que exige descargar la imagen base y ejecutar `npm ci` dentro de Docker (red externa).
3. Levantar dos pilas desechables (dominio científico y dominio A) con sus migraciones.
4. Ejecutar las fases `Up`, `Finish` y `Down`.

Además, `check_form.ps1` comprueba la API **por HTTP** a través del proxy (`check_form_http.py`). El recorrido en el navegador, que es donde actúa la CSP, es manual. Completar la verificación pendiente de E0 requeriría además un recorrido guiado en Edge.

**Conclusión:** técnicamente es viable, pero exige reconstruir la imagen web de prueba con descargas externas y levantar dos pilas completas, y aun así no cubre por sí solo la CSP en el navegador. **Queda pendiente para CASA**, donde existe la infraestructura de prueba, junto con un recorrido en Edge con la API real: envío admitido, reintento, retiro, sin violaciones de CSP. Si el responsable prefiere hacerlo en TRABAJO, el coste estimado es de 10 a 20 minutos, más las descargas.

## 6. Alcance mínimo propuesto para E2 (requiere aprobación)

| Bloque | Contenido | Requisitos |
|---|---|---|
| **E2-a** (núcleo) | Implementar ADR-0027 una vez aceptado:<br>• migración `r0005`: `withdrawal.request` sin bloqueo, `duplicate` con comprobación de la huella derivada y consulta de estado;<br>• API: exclusión del registro por petición, ventanas agregadas, derivación HMAC con `K_ret`, ruta `submissions/status`, contrato OpenAPI y tipos;<br>• web: clave pendiente en `sessionStorage` y vista «Comprobar mi envío anterior»;<br>• parámetros de PP-10 y su configuración;<br>• pruebas AC27 y P10; `scan_logs.py`; `DATA-MODEL`, `API-SPEC` y trazabilidad | Aceptación de ADR-0027 y de PP-10; autorización del cambio de esquema y de contrato |
| **E2-b** (opcional en E2) | Disparadores `BEFORE TRUNCATE` (RR-M11-8) en la misma `r0005`; independencia del verificador de divulgación (LIM-M10-5) | Autorización expresa; LIM-M10-5 puede ir en un incremento propio |
| **Verificación** | Pruebas unitarias y de la web en TRABAJO; en CASA, PostgreSQL 17.12 con `check_withdrawal.py`, `check_form.ps1` con el recorrido en Edge, la matriz de privilegios, la compuerta y el inventario; verificación independiente focalizada. Solo las baterías afectadas | – |
| **Fuera de E2** | Versión del instrumento sin cantón (autorización y revisión propias, MNE-06 y MNE-07); purga según D-24; despliegue (D-29, E6); revisiones humanas (§4) | – |

**Decisiones que se solicitan al responsable:**

1. Aceptar ADR-0027, aceptarlo con cambios o rechazarlo.
2. Aceptar o ajustar los parámetros de PP-10 (§3).
3. Autorizar E2-a y, si procede, E2-b.
4. Iniciar o no los trámites de §4: designaciones de D-26 y CP-12, y verificación de D-25.
5. Abrir o no un incremento documental para la versión del instrumento sin cantón.

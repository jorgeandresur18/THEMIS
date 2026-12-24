# THEMIS — Etapa E2 de preparación de R1: revisión independiente (024-F.24) y correcciones (024-F.25)

**Estado:** las correcciones RV-01, RV-02, RV-03, RV-07 y RV-09 están implementadas en `work/r1-preparation-e0`, **solo para R0/S0**, sin integrar en `main`. E2 sigue **sin cierre técnico**. [ADR-0027](adr/0027-envio-y-retiro-robustos-con-minimizacion.md) sigue *Propuesto*. Solo datos sintéticos; R1, DEV y DEMO no se tocaron; Puertas B y B-R cerradas.

**Base:** `4477297`. Las correcciones van en el commit de este documento.

## 1. Revisión independiente 024-F.24

- **Quién y cómo:** una sesión de agente nueva desde CPU-B, que no redactó E2, en solo lectura, sin red, sin Docker y sin ejecutar pruebas.
- **Dictamen:** favorable con observaciones para R0/S0, sin bloqueantes para R0/S0.
- **Aceptación (024-F.25):** el responsable lo aceptó como revisión técnica para R0/S0, reconociendo sus limitaciones de independencia. El modelo es de la misma familia que el que asistió en la redacción de E2.
- **Alcance revisado:**
  - la migración `r0005` (funciones, privilegios y disparadores contra TRUNCATE);
  - la derivación de códigos, la API y la telemetría;
  - la revisión de PP-10, la web (`sessionStorage`, recuperación del envío), la CSP y el proxy.

### 1.1 Hallazgos

| ID | Severidad | Hallazgo | Resolución |
|---|---|---|---|
| RV-01 | Significativo; bloqueante antes de R1 | El total horario de peticiones, menos los retiros y las consultas de estado, dejaba las aperturas, los eventos y los envíos de cada hora. Con poco tráfico, eso fechaba cada admisión a la hora, combinado con la línea diaria y el orden físico (ADR-0021 §6.1) | **Corregido** (§2.1) |
| RV-02 | Medio | `not_stored` es una foto del instante. Un envío que aún no ha llegado al bloqueo de la campaña puede guardarse después. La web borraba la K02, así que la persona perdía el código y podía duplicar el envío por contenido | **Corregido** (§2.2) |
| RV-03 | Medio-bajo | La comprobación solo se ofrecía con la campaña abierta, aunque ni la ruta ni la función dependen de su estado. Con una pausa de PP-10 no se podía recuperar el código | **Corregido** (§2.3) |
| RV-04 | Medio, para R1 | U1 a U8 y `failure_windows` no tienen operador: ningún comando lee las líneas ni llama a `evaluate` | Registrado: R-E2-1 |
| RV-05 | Bajo | `failed_attempts` solo se purga al registrar un fallo nuevo; el ADR decía «como máximo el día anterior» | Texto corregido; registrado: R-E2-2 |
| RV-06 | Bajo | La derivación del código no incluye la campaña, y la comprobación de su huella es global. Reutilizar una K02 en otra campaña da `invalid` | Registrado: R-E2-3 |
| RV-07 | Bajo | `FormService` generaba una clave aleatoria del proceso si no recibía `code_key` | **Corregido** (§2.4) |
| RV-08 | Bajo | Una excepción no controlada en una ruta científica no se cuenta, y Starlette escribe una línea con traza y fecha | Registrado: R-E2-4 |
| RV-09 | Documental | Textos que corregir: «tres funciones» en el registro de E2 §2.1; la primera viñeta de «Validación pendiente» de ADR-0027; la retención de RV-05. Además, el relevo del 24 de diciembre no está en el repositorio | **Corregido** (§2.5) |
| RV-10 | Bajo | AC27-08 se verificó recorriendo las filas, no sobre un volcado de `pg_dump` | Registrado: R-E2-5 |

## 2. Correcciones 024-F.25

### 2.1 RV-01: agregación diaria

La alternativa más sencilla: cada recuento que pueda producir una visita normal pasa a la ventana diaria (America/Guayaquil), que ya existía.

| Ventana | Recuentos |
|---|---|
| Hora (UTC) | Solo 403, 413, 415 y 422. Son rechazos que el formulario no produce en una visita normal: el origen, el tipo, el tamaño y la forma los fija la propia web |
| Día | El total de peticiones; 429 y 503; los demás 4xx y 5xx; `storage_error`; las solicitudes de retiro; las consultas de estado. Además, como antes, los consentimientos aceptados, los resultados de los envíos y las consultas `stored` y `not_stored` |

**Umbrales de PP-10:**

- **U1** (429) pasa a ser diario con los mismos valores: más de 300, o más del 20 % de las peticiones del día. La pausa se propone si se repite al día siguiente, como U4.
- **U8** (`storage_error`) pasa a ser diario con los mismos valores: 1 para revisar y 5 para proponer una pausa.
- **U7** sigue siendo horario: esos rechazos nunca proceden de una visita normal.

**Garantías que se conservan:**

- no hay ninguna línea por petición, y las listas de recuentos siguen cerradas;
- las ventanas se emiten en sus límites aunque estén a cero;
- el limitador global devuelve 429 antes de tocar la base;
- los recuentos de la base (CNT) no cambian.

**Lo que se pierde:** la detección horaria de la saturación (429) y de los fallos de almacenamiento se convierte en diaria. Ante un incidente, la señal inmediata siguen siendo el limitador, el fallo cerrado de la compuerta (RNF-23) y la observación directa del operador.

**Archivos:** `admission/telemetry.py`, `admission/review.py`. AC27-17 en ADR-0027.

### 2.2 RV-02: la misma K02 durante la recuperación y el reintento

- **`claimKey`** (`pending-submission.ts`) da la K02 del nuevo intento:
  - si hay una clave pendiente vigente, la devuelve sin prolongar su caducidad;
  - si no, crea una nueva y la deja pendiente.
- **`form.tsx`:**
  - obtiene la K02 de la compuerta de envío por medio de `claimKey`;
  - con `not_stored` y al «Empezar de nuevo», **ya no borra** la clave;
  - la clave solo se borra con un resultado definitivo o al caducar.
- **Texto de `not_stored`:** dice que el envío no se encontró, que podría guardarse en unos minutos si seguía en curso, y que responder de nuevo usa la misma clave sin guardar dos veces. Se añade «Comprobar de nuevo».
- **Efecto:** si el envío anterior se guarda después de la consulta, el nuevo intento recibe `duplicate` con el mismo código, y las respuestas nuevas se descartan. Prevalece la primera.
- **Prueba de concurrencia** `test_12_status_during_an_admission_in_flight` en `check_withdrawal.py` (PostgreSQL 17, **pendiente en CPU-A**):
  - **A.** Con el bloqueo de la campaña retenido, una admisión espera y la consulta de estado espera detrás de ella. Al liberarlo, la consulta responde `stored` con el mismo código.
  - **B.** La consulta responde `not_stored` y la admisión llega después. El reintento con la misma K02 da `duplicate` con el mismo código.
  - **C.** 30 admisiones y 30 consultas concurrentes:
    - cada consulta responde `not_stored`, o `stored` con el código de esa admisión;
    - cada reintento da `duplicate` con el mismo código;
    - en total quedan 32 respuestas con 32 códigos, CNT-06 = 32 y CNT-07 = 31, y las consultas no cuentan nada.
- **Pruebas web:** `claimKey` (reutilización, sin prolongar la caducidad, clave nueva al caducar o tras borrarla) y la secuencia `not_stored` → nuevo intento con la misma K02 → `duplicate` con el código.
- **AC27-15** en ADR-0027.

### 2.3 RV-03: comprobación con la campaña pausada o cerrada

- **`openingPhase`** (`pending-submission.ts`): si hay una clave pendiente, la vista inicial es la comprobación, sea cual sea el estado de la apertura. Sin clave pendiente, se responde solo con la campaña abierta.
- **`form.tsx`:** con la campaña no abierta, muestra un aviso y la comprobación, pero no «Empezar de nuevo» ni «Responder de nuevo».
- La API y la base no cambian:
  - la ruta de estado no dependía del estado de la campaña;
  - `admission.evaluate` sigue rechazando las admisiones con la campaña pausada o cerrada.
- **AC27-16** en ADR-0027.

### 2.4 RV-07: clave obligatoria

- `FormService(…, code_key=…)` es un argumento obligatorio y debe ser de tipo `bytes` y tener 32 bytes. Si falta, el constructor falla y el formulario no se construye: no hay clave de proceso de reserva.
- `FormSettings` ya exigía el secreto.
- Se actualizaron las llamadas de las pruebas, con una clave sintética.

### 2.5 RV-09: documentación

- **Registro de E2 §2.1:** «dos funciones» en lugar de «tres».
- **ADR-0027:**
  - la tabla de D27-05 y la retención de `failed_attempts` (RV-05);
  - el estado de la validación pendiente;
  - D27-04 (`not_stored` no definitivo; campaña pausada o cerrada);
  - AC27-15 a AC27-17 y la tabla de correcciones.
- **API-SPEC:** el canal A de E2.
- **R1-PREPARATION-E1 §3.2:** nota sobre U1 y U8.
- **Verificación en CASA §3:** AC27-13.
- **Relevo del 24 de diciembre:** está fuera del repositorio, en `H:\jorge\themis-relevo\2026-12-24-CPU-A\RELEVO.md`. Se consultó en 024-F.25 y no contradice este registro.

## 3. AC27-13

| Verificación | Dónde | Resultado |
|---|---|---|
| Sin cambios en `analysis/`, `intake/`, `withdrawal/` ni `research/mnemosyne` desde `8849947` | CPU-B, `git diff --stat` | Vacío |
| `check_analysis.py` (sin base de datos ni red) | CPU-B, Python 3.13.17, 53 s | **Conforme:** 44 grupos. Huellas idénticas a MNE-10 y MNE-11: JSON `c9217cafd46d357c7076906ea192317a51abdd9ce493d37c1f2f5ef01f58f612` y Markdown `f07d1ccec0de4ab99069df275cc251d6ced6283556bb19a21ceaf3f31cb9a1b2`. Instantánea `b4825fda067b24680b965032a77edd5b6e1c60c818551270cf0fd0eab87100e9` |
| Límite de dos publicaciones con la cabecera r0005 | TRABAJO (024-F.1), `check_withdrawal.py` `test_07` y `test_07b` | Conforme (registro de E2 §3) |
| `check_batches.py` con la cabecera r0005 | **Pendiente, CPU-A** | Referencia: 24/24 (HER-05); canal C con códigos aleatorios y `--codes-out` |
| `check_snapshots.py` con la cabecera r0005 | **Pendiente, CPU-A** | Referencia: 11/11; cabecera de la instantánea `r0004_withdrawal`; `test_05` igual a la referencia |

`check_disclosure.py` no se repite, porque el motor no cambió.

**AC27-13 sigue parcial** hasta las dos baterías de CPU-A.

## 4. Verificación en CPU-B (024-F.25)

CPU-B no tiene Docker en marcha, `node_modules` ni dependencias de Python. No se instaló nada.

| Verificación | Resultado |
|---|---|
| Pruebas web (`node --test tests/*.test.mjs`, Node 24) | **61 aprobadas**, 0 fallos. Incluye las cuatro nuevas de RV-02 y RV-03 y la prueba de la fuente de `form.tsx` actualizada |
| Pruebas Python puras de `test_research_robust_submission.py` | **17 de 17**, con un arnés temporal fuera del repositorio y simulaciones mínimas de `pytest`, FastAPI y SQLAlchemy. America/Guayaquil se sustituye por UTC−5, porque falta `tzdata` en Windows. Cubren: derivación, clave obligatoria, limitador, ventanas (también la nueva AC27-17) y U1 a U8 |
| Contraprueba con el código de `4477297` y las pruebas nuevas | **8 fallos**: clave obligatoria, ventanas, ventanas parciales, AC27-17, U1 y U8. Las pruebas detectan los defectos corregidos |
| `check_analysis.py` | §3 |

**Pendiente en CPU-A**, con el árbol de este commit:

1. `pytest` de `test_research_robust_submission.py`, `test_research_form.py`, `test_research_architecture.py` y la comprobación del contrato. Ruff (`check` y `format --check`) y mypy estricto sobre los archivos tocados. El contrato OpenAPI no cambia.
2. `check_withdrawal.py`, que incluye la nueva `test_12` (AC27-15), en PostgreSQL 17.12.
3. `check_batches.py` y `check_snapshots.py` (AC27-13).
4. ESLint, `tsc` y la compilación de la web.
5. `check_form.ps1` y la sonda de Edge, con dos escenarios modificados:
   - **B2:** `not_stored`, después «Responder de nuevo» con la misma K02, y la clave se borra con el resultado definitivo;
   - **campaña pausada con clave pendiente:** se ofrece la comprobación y no se puede responder.

## 5. PP-10

El responsable **ratifica provisionalmente** los parámetros existentes de PP-10, con el ajuste de U1 y U8 de §2.1, **exclusivamente para pruebas R0/S0**. Su validez para R1 sigue pendiente, igual que las decisiones 1 a 6 de la [verificación en CASA §6](R1-PREPARATION-E2-CASA-VERIFICATION.md#6-decisiones-pendientes-sobre-pp-10).

## 6. Hallazgos registrados y condiciones de resolución

Están en el [RISK-REGISTER](RISK-REGISTER.md) como R-E2-1 a R-E2-6.

| Riesgo | Origen | Condición de resolución | Plazo |
|---|---|---|---|
| R-E2-1 | RV-04 | Procedimiento o comando de operador que lea las líneas agregadas y `failure_windows` y aplique `evaluate`, con constancia para el aprobador de CP-12 | Antes de R1 (PP-10, CP-12) |
| R-E2-2 | RV-05 | Purga de `failed_attempts` también por tiempo, o retención fijada en D-24 | Antes de R1 (D-24) |
| R-E2-3 | RV-06 | Documentar que la K02 es por campaña, o incluir la campaña en una etiqueta `SYN-RET-v2` antes de reutilizar `K_ret` en varias campañas | Antes de R1 |
| R-E2-4 | RV-08 | Capturar en el middleware las excepciones de las rutas científicas, contarlas como `http_5xx_other` y evitar la línea con traza | Antes de R1 |
| R-E2-5 | RV-10 | Recorrer un volcado de `pg_dump` buscando `SYN-K02-` y `SYN-RET-` en la batería de archivo | Antes de R1 |
| R-E2-6 | Residual de RV-01 | Un reinicio de la API corta la ventana diaria: la línea `partial` al apagar y la siguiente línea diaria dividen el día en dos tramos, cuya frontera es la hora del reinicio, un acto del operador. Es una granularidad de medio día como mucho, y solo los días con reinicio. Debe valorarlo la revisión jurídica junto con la granularidad diaria (D-26) | Antes de R1 |

**Riesgos que siguen declarados en ADR-0027:**

- el dispositivo compartido durante 30 minutos;
- el duplicado por contenido si se responde con otra pestaña;
- la granularidad diaria;
- la exposición de `K_ret`.

## 7. Condiciones para cerrar E2 (R0/S0)

1. Las verificaciones pendientes de §4 en CPU-A, incluido AC27-13.
2. La aceptación definitiva de ADR-0027 por el responsable.
3. Un acta de cierre limitada a R0/S0, con E2-H03 y E2-H04 y los riesgos R-E2-1 a R-E2-6 registrados.

**Sigue abierto antes de R1:**

- R-E2-1 a R-E2-6;
- LIM-M10-5, P10-06 y P10-10;
- D-24, D-25 y D-26, y CP-12;
- RR-M11-1, RR-M11-4, RR-M11-6 y RR-M11-7;
- las revisiones jurídica y ética de los textos;
- PP-14 y el congelamiento del instrumento;
- PA-16;
- la reconciliación con HER-10b.

HER-11 no está autorizado.

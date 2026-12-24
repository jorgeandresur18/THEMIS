# THEMIS — Etapa E2 de preparación de R1: verificación en CASA y corrección de E2-H01

**Estado:** los cinco pendientes del [registro de E2 §5](R1-PREPARATION-E2-RECORD.md#5-pendientes-y-condiciones-de-cierre) están **ejecutados en CASA**. El defecto E2-H01 está **corregido y verificado**. E2 sigue **sin cierre técnico** y [ADR-0027](adr/0027-envio-y-retiro-robustos-con-minimizacion.md) sigue *Propuesto*. Solo R0/S0 y datos sintéticos.

**Autorizaciones:**

- **024-F.21:** crear el *worktree* `D:\THEMIS-E2` desde `origin/work/r1-preparation-e0` y ejecutar los pendientes 1 a 5 del registro de E2.
- **024-F.22:**
  - corregir E2-H01 con una prueba de regresión;
  - repetir solo `check_form.ps1` y el escenario de recarga en Edge;
  - documentar E2-H01 a E2-H04;
  - preparar el alcance de la revisión independiente de ADR-0027 y las decisiones de PP-10.

**Límites:** sin reconciliar las migraciones con HER-10b; sin `main`, DEV, DEMO ni el SSD; sin tocar los demás árboles de trabajo; sin aceptar ADR-0027.

**Base:** `13f593c`. La corrección va en el commit de este documento.

## 1. Verificaciones

Una sola batería pesada a la vez, en proyectos desechables nuevos, con imágenes derivadas sin red y Edge 159 sin interfaz con un perfil temporal.

| # | Pendiente del registro de E2 | Primera ejecución (024-F.21, `13f593c`) | Tras la corrección (024-F.22) |
|---|---|---|---|
| 1 | `check_form.ps1` completo | `Up`: **3 fallos**, los tres de la ruta de estado (E2-H01). El resto con `failures=0`, incluidos `Finish` y `Down` | **`failures=0`** en `Up`, `Finish` y `Down`. Comprobado en `Up` (HTTP): estado `stored` con el código, clave desconocida `not_stored`, clave mal formada rechazada antes de la base. Comprobado en `Finish`: AC-17 con el secreto de códigos (AC27-09), prueba 9, AC-18 y AC27-01 (ninguna línea por petición) |
| 2 | Recorrido integral en Edge | **A**, envío admitido con código: OK. **B**, resultado incierto, recarga y «Comprobar mi envío anterior»: **falla** (E2-H01). **C**, reintento con la misma K02 y el mismo código, sin duplicar: OK. **D**, retiro válido y código mal formado: OK. CSP con *nonce* en `/research` y `/research/retiro`, sin violaciones | **B: OK.** Tras recargar, se recupera el envío con el mismo código que calculó el servidor y la clave pendiente se borra. **B2: OK.** Un envío que no llegó al servidor da «Su envío anterior no quedó guardado» y también borra la clave. Sin violaciones de CSP; almacenamiento vacío al terminar |
| 3 | `check_history.ps1 -E1Commit 004b7bf -E1Revision r0004_withdrawal` | **8 de 8** (PRH-0 a PRH-7), `failures=0`: r0004 → r0005 con datos, respaldo y restauración en ambos sentidos | No se repitió: la corrección no toca el esquema ni la API |
| 4 | `check_archive.ps1` con la cabecera `r0005_robust_submission` | **`failures=0`**: E01 a E10 y los casos de fallo F01 a F13. Antes, `check_postgres_extended.py` (55 de 55) como requisito del archivo | No se repitió |
| 5 | ESLint, `tsc` y compilación web | Sin errores; 51 pruebas web | Sin errores; **53 pruebas web** (2 nuevas) |

## 2. Hallazgos

| ID | Severidad | Hallazgo | Resolución |
|---|---|---|---|
| **E2-H01** | **Bloqueante** | El proxy web (`apps/web/app/api/v1/[...segments]/route.ts`) no incluía `research/s0/submissions/status` en su lista de rutas de investigación y respondía 404 «Ruta no disponible». La API tenía la ruta, pero el navegador nunca llegaba a ella. En Edge, un envío admitido con resultado incierto terminaba, tras recargar, en «No pudimos comprobar su envío anterior»; la clave quedaba pendiente y bloqueaba la pestaña hasta «Empezar de nuevo». Incumplía D27-04 y AC27-11 desde el navegador | **Corregido en 024-F.22.** Se añade esa única ruta, solo por POST, con las mismas restricciones del canal anónimo: sin cookie ni token en ningún sentido, cuerpo de 16 KiB como máximo y sin `Set-Cookie`. Prueba de regresión `tests/research-proxy.test.mjs` (§2.1). Verificado con `check_form.ps1` y en Edge (§1) |
| E2-H02 | Media (proceso) | Las pruebas web simulan `fetch`, y ninguna prueba ejecutaba el proxy: por eso el defecto pasó las verificaciones de TRABAJO. Lo detectó `check_form_http.py` | **Corregido**: la prueba nueva ejecuta el manejador real del proxy y toma las rutas del propio cliente, así que cualquier ruta nueva del cliente sin reenvío falla la prueba |
| E2-H03 | Baja | `check_form.ps1` de E2 siempre construye `themis-*:testher06` y sobrescribe esa etiqueta. La rama HER-10b ya tiene un parámetro `-Tag` | **Pendiente para la reconciliación**: unificar con `-Tag`. En 024-F.21 las imágenes anteriores se conservaron como `themis-*:testher06-pre-e2` |
| E2-H04 | Informativo | `check_history.ps1` deja por diseño sus recursos detenidos como evidencia | **Conservados:** 7 contenedores y 7 volúmenes `themis-research-e2prh-*`. Se retiran solo con autorización |

### 2.1 Prueba de regresión de E2-H01

`apps/web/tests/research-proxy.test.mjs` importa el manejador real del proxy, sustituye `fetch` y comprueba:

1. **Cada ruta del cliente se reenvía.** Las rutas se leen de las llamadas `send("…")` de `research-service.ts`, incluida `submissions/status`. Cada una se reenvía por POST a `http://api:8000/v1/research/s0/…`, solo con `content-type` y `origin`, aunque la petición traiga cookie y token, y sin devolver `Set-Cookie`.
2. **La corrección no abre más acceso:**
   - las mismas rutas responden 404 por GET, PATCH, PUT y DELETE, sin llegar a la API;
   - rutas cercanas responden 404 por POST: `withdrawals/status`, `submissions/status/x`, `research/s0/status`, `submissions/x`, `research/s1/submissions/status` y `opening/status`.

**Contraprueba:** con el proxy original, la prueba falla exactamente en `research/s0/submissions/status`.

## 3. Estado de los criterios AC27 tras CASA

Solo cambian estos; el resto sigue como en el [registro de E2 §4.1](R1-PREPARATION-E2-RECORD.md#41-ac27).

| ID | Estado |
|---|---|
| AC27-01 | **Verificado sobre el registro real** (`Finish`: ninguna línea por petición; AC-18 sin patrones prohibidos) |
| AC27-09 | **Verificado sobre los contenedores** (AC-17 en `Finish`) |
| AC27-10 | **Verificado en Edge** (escenarios B, B2 y C) |
| AC27-11 | **Verificado de extremo a extremo**: `check_form_http.py` por el proxy y Edge |
| AC27-13 | Sigue **parcial**: `check_batches.py`, `check_snapshots.py` y `check_analysis.py` no se han ejecutado con la cabecera de E2. No estaban entre los pendientes autorizados (§5). **024-F.25:** `check_analysis.py` conforme en CPU-B; véase el [registro de correcciones](R1-PREPARATION-E2-REVIEW-CORRECTIONS.md#3-ac27-13) |
| AC27-14 | **Verificado**: ruta histórica r0004 → r0005 con respaldo y restauración (`check_history.ps1`) y archivo con la cabecera r0005 (`check_archive.ps1`) |

## 4. Evidencias

Se conservan fuera del repositorio, en `C:\Users\Jorge\AppData\Local\Temp\opencode\e2-casa\` (CASA), con su índice `SHA256SUMS`, cuya huella es `006932b4…7423`. No contienen secretos, K02 ni códigos de retiro: se buscaron los patrones de contraseña, secreto y `SYN-RET-` y no se encontró ninguno.

| Archivo | SHA-256 |
|---|---|
| `e2-archive.log` | `ab31dd4a…dc94` |
| `e2-edge.json` | `d231e0c8…6255` |
| `e2-edge2.json` | `39bd1699…9668` |
| `e2-form-Down.log` | `8f3e7b1c…fb9a` |
| `e2-form-Finish.log` | `63a2ed27…0ff5` |
| `e2-form-up.log` | `e3697b97…0d49` |
| `e2-h01-edge.json` | `0bb64999…d34e` |
| `e2-h01-form-Down.log` | `79691f08…c0e0` |
| `e2-h01-form-Finish.log` | `7f484fa8…a2a9` |
| `e2-h01-form-up.log` | `f0a44efc…6729` |
| `e2-h01-node.log` | `b2ba8c81…0682` |
| `e2-h01-web.log` | `9ecdefa6…a098` |
| `e2-history.log` | `76bc147f…bdc0` |
| `e2-web.log` | `79613f1d…3f99` |
| `e2-web-build.log` | `5303c180…92ce` |
| `probes/e2_archive.ps1` | `29895d89…9be4` |
| `probes/e2_edge_probe.mjs` | `81280e67…fd94` |

Los registros `e2-*` son de la primera ejecución (024-F.21) y los `e2-h01-*`, de la repetición tras la corrección (024-F.22). La primera ejecución de Edge usó una versión anterior de la sonda (`ea4d3a0c…d0b6`), sin B2 ni el modo `B`.

**Recursos conservados:**

- `themis-research-e2prh-*` (E2-H04);
- las imágenes `themis-*:testher06-pre-e2` (E2-H03).

`check_form.ps1` y el ejecutor de archivo retiraron sus proyectos y solo los volúmenes etiquetados con su ejecución.

## 5. Alcance propuesto de la revisión independiente de ADR-0027

Una revisión focalizada, hecha por un agente distinto del autor, con el repositorio en solo lectura, sin red y con datos sintéticos.

| Bloque | Qué revisar | Pruebas mínimas |
|---|---|---|
| D27-01 Registros | Que ninguna ruta `/v1/research/*` deje una línea por petición; lista cerrada de recuentos de las ventanas; cierre `partial` al apagar; aviso de hueco | `scan_logs.py` sobre un registro real con carga sintética; una muestra de ventanas sin valores ni claves |
| D27-02 Retiro sin bloqueo | Que `withdrawal.request` no tenga bloqueo global y que `failed_attempts` solo sea una señal | 1 000 códigos desconocidos seguidos de uno válido (AC27-04); lectura de `failure_windows` solo por `research_operator` |
| D27-03 Código derivado | HMAC-SHA256 con etiqueta y la K02 de 128 bits; secreto de 64 hexadecimales como única excepción de AC-17; formato y grupo de control; que la K02 y el código no queden en ninguna tabla ni registro | Estabilidad y dependencia del secreto; un cambio de secreto invalida la derivación; `duplicate_coded` → `duplicate` con el mismo código |
| D27-04 K02 pendiente y estado | Que `pending-submission.ts` sea el único acceso a `sessionStorage`, con 30 minutos de vida, solo `{k02, version, expires}` y borrado con un resultado definitivo; que la ruta de estado tenga las protecciones del envío (origen, tamaño, tipo, limitador); que `stored` y `not_stored` no revelen nada más; **el proxy (E2-H01)** | La prueba de regresión del proxy; la sonda de Edge (B, B2 y C); la enumeración: el estado solo responde ante una K02 exacta |
| D27-05 Ventanas y revisión | Que U1 a U8 solo produzcan `review` o `pause_proposed`, nunca acciones sobre datos; zona `America/Guayaquil` para el día | Reloj simulado en los límites de hora y día |
| Esquema `r0005_robust_submission` | Concesiones nuevas (`admission.submission_status` a `research_app`, `withdrawal.failure_windows` a `research_operator`); disparadores contra `TRUNCATE` (E2-b); compuerta con la cabecera r0004 anterior | `check_gate.ps1`, la batería ampliada y `check_history.ps1` (ya aprobados) |
| Web y CSP | *Nonce* por petición, `strict-dynamic`, `connect-src 'self'`, sin `unsafe-eval` en producción; anuncios de las fases sin el código | `research-csp.test.mjs` y Edge sin violaciones |
| AC27-13 | Que no haya regresiones del canal C ni del análisis con la cabecera de E2 | `check_batches.py`, `check_snapshots.py` y `check_analysis.py` (**requiere autorización**) |

**Fuera de alcance:** la reconciliación con HER-10b (`r0006_campaign_selector`), LIM-M10-5 y el análisis de SA-04 (P10-06).

## 6. Decisiones pendientes sobre PP-10

Las cifras propuestas están en [R1-PREPARATION-E1 §3](R1-PREPARATION-E1.md#3-propuesta-de-parámetros-de-pp-10). Las pruebas sintéticas (P10-01 a P10-05 y P10-07 a P10-09) muestran que el mecanismo funciona, **no que los umbrales sean adecuados**. Decisiones del responsable:

1. **Capacidad:** ratificar 8 concurrentes, 10/s, ráfaga de 30, `Retry-After` de 2 s y 16 KiB. Decidir si se quiere un límite por IP en el proxy inverso (D-29) o ninguno.
2. **Umbrales U1 a U8:** ratificar o ajustar las cifras de revisión y de pausa. Las de U3 y U4 dependen del tamaño previsto del piloto.
3. **Quién decide:** quién revisa y quién confirma una pausa, y que solo el aprobador de CP-12 autorice reanudar (matriz de aprobaciones, 12-2).
4. **Exclusión de bloques:** aprobar **antes de los datos** el criterio para excluir un bloque añadido entre dos congelamientos. La propuesta es un intervalo con U3, U4 o U5 en nivel de pausa y abuso confirmado. P10-06 sigue pendiente porque SA-04 necesita su propio incremento de análisis.
5. **Retención:** 30 días para las líneas agregadas, 7 días para los errores del proxy y sin registro de accesos de las rutas de investigación. Depende de D-24 (P10-10).
6. **Textos:** el marcador `[advertencia aprobada sobre dispositivos compartidos]`, que se muestra sin resolver, requiere revisión jurídica y ética.

## 7. Bloqueantes técnicos para R0/S0

**Ninguno.** E2-H01 está corregido y verificado, y los cinco pendientes del registro de E2 están ejecutados.

Lo que falta para el cierre técnico de E2 son condiciones de gobierno, no defectos:

- la revisión independiente de §5;
- la aceptación definitiva de ADR-0027;
- la ratificación de PP-10 (§6);
- y, si el responsable lo autoriza, AC27-13.

La reconciliación de las migraciones con HER-10b sigue sin ejecutar. Para R1 siguen abiertos LIM-M10-5, P10-06, P10-10, D-24 a D-26, CP-12 y los demás puntos del [registro de E2 §5](R1-PREPARATION-E2-RECORD.md#5-pendientes-y-condiciones-de-cierre).

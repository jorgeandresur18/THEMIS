# THEMIS — Etapa E2 de preparación de R1: verificación final en CPU-A y dictamen (024-F.26)

**Estado:** todas las verificaciones pendientes del [registro de correcciones §4](R1-PREPARATION-E2-REVIEW-CORRECTIONS.md#4-verificación-en-cpu-b-024-f25) y del relevo CPU-B → CPU-A del 24 de diciembre (§3, pasos 1 a 4) están **ejecutadas y conformes**, solo para R0/S0. Se encontró y corrigió un defecto de tipos (E2-H05). D-R2 está incorporada en ADR-0027. **Dictamen técnico: favorable para el cierre de E2 en R0/S0** (§5). ADR-0027 sigue *Propuesto* hasta que el responsable lo acepte, y el [acta de cierre](R1-PREPARATION-E2-CLOSURE.md) está preparada como borrador pendiente de esa aceptación. Solo datos sintéticos. R1, DEV y DEMO no se tocaron, las ramas no se integraron y las Puertas B y B-R siguen cerradas.

**024-F.27:** el responsable acepta este dictamen con sus limitaciones de independencia, acepta ADR-0027 solo para R0/S0 y firma el [acta de cierre de E2](R1-PREPARATION-E2-CLOSURE.md). Esta nota prevalece sobre los rótulos «*Propuesto*» y «borrador» del texto de 024-F.26.

**Base:** `8bc164a`, en el *worktree* `D:\THEMIS-E2` (rama `work/r1-preparation-e0`). Los cambios de esta etapa (§3) van en el commit de este documento.

**Relevo:** `RELEVO-RECONCILIACION.md` de CPU-B, en el SSD portátil (montado en CPU-A como `F:\jorge\themis-relevo\2026-12-24-CPU-B\`). Su huella SHA-256 `31bcf7a4…fc1b3f` coincide con la de `SHA256SUMS.txt`, y lo mismo ocurre con `LEEME.txt` y `git-refs.txt`. La cabecera local coincide con la del relevo: `8bc164a0843636d6459aff6ecc8c2b34f48fc749`. El relevo no concede permisos: el alcance lo fija 024-F.26.

## 1. Entorno

- CPU-A con Docker Engine 29.10.1 (Docker Desktop, arrancado para esta verificación).
- Imágenes de dependencias `themis-api:test` (Python 3.13) y `themis-web:test` (Next.js 16.5.1), con el árbol montado en solo lectura o copiado dentro del contenedor, y **sin red**.
- `postgres:17-alpine@sha256:69bacad2…`, Edge 159.0.4402.78 sin interfaz con perfiles temporales (ya eliminados), Node 24.18.1 y Python 3.12.0 en el anfitrión.
- **Una sola batería pesada a la vez**, en proyectos desechables nuevos (`themis-research-e2f26-*`, `themis-research-her06-fe263c16` y `themis-her06-a-fe263c16`), todos retirados al terminar. Se comprobó que no quedan contenedores, volúmenes ni redes suyos.
- No se tocaron los recursos conservados de E2-H04 (`themis-research-e2prh-*`), las imágenes `*-pre-e2` ni `themis-*:testher06` (E2-H03, §3.2).

## 2. Verificaciones

Se ejecutó cada una **una sola vez**, sin las ejecuciones duplicadas que señala el relevo (§6): `check_batches.py`, `check_snapshots.py`, `check_archive.ps1`, `check_gate.ps1` y `check_withdrawal.py` no se ejecutaron por separado. Tampoco se repitieron `check_history.ps1` ni `check_analysis.py`.

| # | Ejecución | Resultado |
|---|---|---|
| 1 | Pytest de `test_research_robust_submission.py`, `test_research_form.py` (incluye `test_contract_file_is_current` y la separación OpenAPI) y `test_research_architecture.py`; Ruff `check` y `format --check`; mypy `--strict` sobre `src` y `tests` | **62 aprobadas**, 0 omitidas. Ruff sin hallazgos y 135 archivos ya formateados. **mypy: 1 error en la primera ejecución** (E2-H05, §3.1); tras corregirlo, **sin errores en 117 archivos**. Con la corrección se repitieron pytest, Ruff y mypy, no las baterías |
| 2 | `node --test tests/*.test.mjs`, ESLint, `tsc` (`next typegen && tsc --noEmit`) y `next build` | **61 pruebas: 60 aprobadas en la imagen web y 1 omitida**, el oráculo del validador del backend, porque esa imagen no tiene Python. El oráculo se ejecutó aparte en el anfitrión, con Python 3.12 (`research-prototype.test.mjs`: 25 de 25). En total, **61 de 61**. ESLint, `tsc` y la compilación terminaron sin errores |
| 3 | **`check_withdrawal.ps1 -Regression`**, una sola vez (`-Prefix themis-research-e2f26`, ejecución `2e05fafe`) | **`failures: 0`** (detalle en §2.1) |
| 4 | `check_form.ps1 -Tag teste2f26` (`Up`, `Finish` y `Down`), con la sonda de Edge durante `Up` y la fase P después de la pausa de `Finish` | **`failures=0`** en las tres fases. Sonda de Edge conforme en todos los escenarios (detalle en §2.2) |

### 2.1 `check_withdrawal.ps1 -Regression` sobre la cabecera r0005

| Batería | Resultado |
|---|---|
| `check_withdrawal.py` | **14 pruebas, 13 OK y 1 omitida**: `test_08`, la auditoría pesada, que solo se activa con `-Heavy`. Duración: 308 s. Incluye `test_11` (TRUNCATE rechazado en las 13 tablas inmutables), **`test_12_status_during_an_admission_in_flight` (AC27-15): OK**, y `test_99` (AC27-04) |
| Servicio real `research-withdraw` | El primer pase aplica 1 retiro, el segundo no aplica ninguno y el diario de otro entorno se rechaza. `verify-service` OK |
| `check_postgres.py` | 5 aprobadas |
| `check_postgres_extended.py` | 55 aprobadas |
| **`check_batches.py`** (AC27-13) | **24 de 24**, igual que la referencia de HER-05 |
| `check_gate.ps1` | 18 manipulaciones rechazadas (T01 a T15, con T10b a T10d); `failures=0` |
| `check_archive.ps1` | E01 a E10 y F01 a F14 conformes; `failures=0` |
| **`check_snapshots.py`** (AC27-13) | **11 de 11**, igual que la referencia, incluido `test_04` (contadores y cabecera congelados). 724 s |

### 2.2 Formulario y Edge

**`Up`** (imágenes derivadas `themis-*:teste2f26`, compiladas sin red):

- `check_form_http.py` `main`: aperturas, eventos, `admitted` con código `SYN-RET`, el mismo código con `duplicate`, estados `stored` y `not_stored`, K02 mal formada rechazada antes de la base, retiros y rechazos de sobre, de origen y de ruta;
- `outage` (503 sin resultado) y `retry` con la misma K02.

Todo con 0 fallos.

**Sonda de Edge**, fase 1 con la campaña abierta. Solo registra formas y coincidencias, nunca la K02 ni el código:

| Escenario | Resultado |
|---|---|
| A. Envío admitido | Código con la forma `SYN-RET`; almacenamiento vacío después |
| B. Incierto (el servidor lo admitió), recarga y «Comprobar mi envío anterior» | Vista pendiente, con el marcador de dispositivo compartido y con «Empezar de nuevo» (campaña abierta). Devuelve el **mismo código que calculó el servidor** y borra la clave |
| **B2** (RV-02). El envío no llega al servidor; recarga | `not_stored` («Envío anterior no encontrado»). **La clave se conserva** con los tres campos `{expires, k02, version}` y se ofrece «Comprobar de nuevo». **«Responder de nuevo» reenvía la misma K02**, el resultado es `admitted` y la clave se borra con él |
| **B3** (RV-02 de extremo a extremo). Tras `not_stored`, el envío anterior llega tarde | Se simuló reenviando por el proxy el mismo cuerpo cortado: `admitted`. Después, «Responder de nuevo» envía **la misma K02** y obtiene `duplicate` («ya estaba guardado») con **el mismo código que el envío tardío**. No se creó una segunda fila (§2.3). La clave se borra |
| **E** (RV-02). «Empezar de nuevo» desde la vista pendiente | La clave se conserva y el nuevo envío reutiliza la misma K02; después se borra |
| C. Incierto y «Reintentar el mismo envío» | `duplicate` con el mismo código que el primer intento, distinto del de A |
| D. Retiro | Los códigos de A y de C dan «Solicitud recibida» y vacían el campo; un código mal formado da el aviso de formato |
| CSP | `/research` y `/research/retiro` con *nonce*, `strict-dynamic` y `connect-src 'self'`; **0 violaciones** |

**Fase P (AC27-16)**, con la campaña pausada por `research_operator` en `Finish`:

- con la clave pendiente se muestra «Envío anterior sin confirmar», con el aviso «no admite respuestas nuevas en este momento»;
- **no se ofrece «Empezar de nuevo»**;
- la comprobación responde `not_stored`, con el aviso, «Comprobar de nuevo» y **sin «Responder de nuevo»**;
- la clave se conserva y no se muestra el consentimiento.

Al terminar, el almacenamiento queda vacío: `localStorage`, `sessionStorage`, IndexedDB, *service workers* y cookies, todos a 0.

**Incidencia de procedimiento, sin efecto en el resultado.** En el primer intento de P, un error de parámetro de PowerShell (`Tee-Object -Encoding`) impidió ejecutar `Finish`, pero la señal se creó igualmente. P se ejecutó con la campaña **abierta**: se ofrecieron «Empezar de nuevo» y «Responder de nuevo», como corresponde a una campaña abierta. Ese resultado se conserva como control (`f26-edge-phase1-open-control.json`). Se repitió **solo P**, en una sesión de Edge nueva y con la señal condicionada a que `Finish` terminara con `exit=0` y la campaña en `paused`. Esa repetición es la evidencia de AC27-16. `Finish` se ejecutó una sola vez.

**`Finish`:**

- pausa por `research_operator` y `check_form_http.py closed` conformes;
- K02 guardadas solo como huellas de 32 bytes;
- AC-17 con los cuatro nombres esperados en `api` (AC27-09), ningún `RESEARCH_*` en `web` y `web` fuera de la red científica;
- prueba 9 con los tres secretos;
- AC-18 sin patrones prohibidos en `api`, `web` y la base;
- **AC27-01: ninguna línea por petición** en el registro de la API.

Como las consultas de la fase P llegaron después del barrido de `Finish`, se repitió solo el barrido antes de `Down`: AC-18 conforme en los tres registros (74, 9 y 103 líneas) y AC27-01 con 0 líneas. **`Down`** retiró los dos proyectos con sus volúmenes y los archivos de estado de `.verify/`.

### 2.3 Contadores de la ejecución del formulario

Leídos con el rol de arranque antes de pausar: CNT-06 = 8 admitidas y 8 huellas K02, y CNT-07 = 4 duplicados. Los duplicados son 2 de `check_form_http.py` (reintento y segundo reintento) y 2 de Edge (B3 y C). Cuadran con la sonda: el nuevo intento de B3 **no** añadió una fila.

## 3. Cambios de esta etapa

### 3.1 E2-H05: error de tipos en `review.py` (corregido)

| ID | Severidad | Hallazgo | Resolución |
|---|---|---|---|
| **E2-H05** | Baja (calidad; sin efecto en ejecución) | En `8bc164a` (RV-01), el bucle diario de U1 y U8 de `admission/review.py` reutilizaba la variable `moment` del bucle horario de U7, que es de tipo `datetime`, para valores `date`. mypy `--strict` lo rechaza (`Incompatible types in assignment`). En ejecución no fallaba, porque `emit` admite los dos tipos y las 17 pruebas puras de CPU-B pasaban. CPU-B no ejecutó mypy por falta de dependencias | **Corregido:** la variable del bucle diario pasa a llamarse `day`. No cambia el comportamiento: las mismas 62 pruebas pasan y mypy queda sin errores. Como el cambio es de nombres, no se repitieron las baterías: ni `check_withdrawal.ps1` ni `check_form.ps1` importan `review.py` en su ruta de verificación, y ambas se ejecutaron ya sobre el árbol corregido |

### 3.2 E2-H03 resuelto en la rama de E2

`check_form.ps1` acepta `-Tag`, con la misma firma que en HER-10b: `[ValidatePattern('^test[a-z0-9]+$')]`, valor por defecto `testher06`. Así esta ejecución usó `teste2f26` y **no sobrescribió** `themis-*:testher06`. `Finish` y `Down` leen la etiqueta del archivo de entorno de `Up`. En la reconciliación (SC-06), el conflicto de esta línea se resuelve con la versión de HER-10b, que es equivalente.

### 3.3 D-R2 (024-F.26B), incorporada antes de la aceptación

- [ADR-0027](adr/0027-envio-y-retiro-robustos-con-minimizacion.md) D27-01: la condición de despliegue del proxy inverso incluye `/research-selector/*`, con una nota sobre su origen (la instantánea estática del selector de HER-10b, que no pasa por la API) y su vigencia (desde la reconciliación).
- [R1-PREPARATION-E1 §3.3](R1-PREPARATION-E1.md#33-registros-y-retención-sujeta-a-d-24): la misma ruta en el registro de accesos desactivado de la retención de PP-10.

Se editó ADR-0027 porque sigue *Propuesto*. Ningún ADR aceptado se modificó.

## 4. Estado de los criterios

| ID | Estado tras 024-F.26 |
|---|---|
| AC27-01 | Verificado sobre el registro real (de nuevo, también tras la fase P) |
| AC27-09 | Verificado sobre los contenedores |
| AC27-10 | Verificado en Edge: solo `{expires, k02, version}`, se borra con el resultado definitivo y el almacenamiento queda vacío al final |
| AC27-11 | Verificado de extremo a extremo: HTTP y Edge |
| **AC27-13** | **Verificado:** `check_batches.py` 24 de 24 y `check_snapshots.py` 11 de 11 con la cabecera r0005 (CPU-A). Con lo ya conforme, `check_analysis.py` con las huellas de MNE-10 (CPU-B, 024-F.25), el límite de dos publicaciones (`test_07` y `test_07b`) y `git diff` vacío en `analysis/`, `intake/` y `withdrawal/`, queda completo |
| AC27-14 | Verificado (024-F.21; esta etapa no toca el esquema) |
| **AC27-15** | **Verificado:** `test_12` en PostgreSQL 17, más B2, B3 y E en Edge |
| **AC27-16** | **Verificado en Edge** (fase P) |
| **AC27-17** | Verificado en las pruebas de la API (`test_research_robust_submission.py`, 62 de 62 en la imagen de referencia) |
| Demás AC27 y P10 | Sin cambios respecto al [registro de E2 §4](R1-PREPARATION-E2-RECORD.md#4-criterios-de-aceptación) y a la [verificación en CASA §3](R1-PREPARATION-E2-CASA-VERIFICATION.md#3-estado-de-los-criterios-ac27-tras-casa). P10-06 y P10-10 siguen pendientes |

## 5. Dictamen

**Favorable para el cierre técnico de E2 exclusivamente para R0/S0, sin bloqueantes.**

- Las correcciones RV-01, RV-02, RV-03, RV-07 y RV-09 de 024-F.25 funcionan en PostgreSQL 17.12, en la API real y en el navegador.
- AC27-13 queda completo.
- El único defecto nuevo, E2-H05, es de tipos, ya está corregido y no tuvo efecto en ejecución.

**Limitaciones del dictamen:**

- Lo emite el mismo agente que ejecutó las pruebas. **No es una revisión independiente**: la revisión independiente de E2 es la de 024-F.24, con las limitaciones que ya aceptó el responsable.
- B3 simula la llegada tardía reenviando el cuerpo capturado, no con un retraso real de red. La carrera real con el bloqueo de la campaña la cubre `test_12`.
- La no prolongación de la caducidad de la clave se verifica en las pruebas web unitarias, no en Edge.

**Para cerrar E2 falta**, como condiciones de gobierno y no como defectos:

1. la aceptación definitiva de ADR-0027 por el responsable, ya con D-R2;
2. la firma del [acta de cierre](R1-PREPARATION-E2-CLOSURE.md);
3. el commit y el push en `work/r1-preparation-e0`.

La reconciliación con HER-10b (relevo §5 y §7) no se ha ejecutado y requiere su propia autorización.

## 6. Evidencias

Se conservan fuera del repositorio, en `C:\Users\Jorge\AppData\Local\Temp\opencode\e2-f26\` (CPU-A), con su índice `SHA256SUMS`, cuya huella es `508264af68dc688bd9da20cc5729994749e3ef2c92fc54fd37b726aad089f635`. No contienen K02, códigos de retiro ni secretos: se buscaron `SYN-RET-`, `SYN-K02-`, `PASSWORD=` y `CODE_SECRET=` y no se encontró ninguno.

| Archivo | SHA-256 |
|---|---|
| `f26-api.log` (repetición tras E2-H05) | `db3a7c81…c729` |
| `f26-web.log` | `1591123b…db4e` |
| `f26-web-oracle.log` | `21bec899…9c4e` |
| `f26-withdrawal-regression.log` | `7ab55c04…d704` |
| `f26-form-up.log` | `83704aaa…b056` |
| `f26-edge-phase1-open-control.json` | `d7ab766e…9a84` |
| `f26-edge-P.json` | `837fdbb9…b2ae` |
| `f26-form-Finish.log` | `833f94ee…b0ce` |
| `f26-form-rescan.log` | `3537ef45…f0dd` |
| `f26-form-Down.log` | `88869329…e367` |
| `probes/e2f26_edge_probe.mjs` | `d901717c…b637` |

El registro de la primera ejecución de mypy, la que tenía el error, se sobrescribió con la repetición. Su resultado se transcribe en §2 y §3.1.

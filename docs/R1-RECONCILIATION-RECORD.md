# THEMIS — Reconciliación de E2 y HER-10b: registro, verificación y dictamen (024-F.28)

**Estado:** `work/r1-preparation-e0` (cierre de E2, `d9462f1`) y `work/her-07-design` (HER-10b, `058fd67`) se reconciliaron en la rama `work/r1-reconciliation`. Se siguió el plan aceptado del relevo CPU-B del 24 de diciembre (§5 a §7), y se ejecutaron las nueve verificaciones del §7, cada una **una sola vez** sobre la cabecera fusionada. Todas son conformes. Una de ellas (`check_history.ps1`) falló en su primer intento por una laguna del propio guion (REC-02, §3), que se corrigió antes de repetirla. **Dictamen técnico: favorable a la rama reconciliada para R0/S0** (§6). Se usaron solo datos sintéticos. No se tocaron `main`, DEV, DEMO, R1, HER-11 ni los *worktrees* originales. Puertas B y B-R cerradas.

**Rama y commits** (ninguno reescribe historia; sin *rebase* ni *squash*):

| Commit | Contenido |
|---|---|
| `8849947` → `d9462f1` | Avance rápido desde `main` hasta el cierre de E2 |
| `5aa39ef` | `merge --no-ff` de `058fd67`, con los dos padres. Incluye SC-01 a SC-14, D-R4, el renombrado a r0006 y su protección contra TRUNCATE |
| `1971833` | SC-09: contrato OpenAPI y tipos web regenerados una sola vez desde la aplicación |
| `86d32e1` | REC-02: `check_history.ps1` aprovisiona el inventario S1 después de migrar |
| (este documento) | Documentación |

**Relevo:** `F:\jorge\themis-relevo\2026-12-24-CPU-B\RELEVO-RECONCILIACION.md`. El relevo no concede permisos: el alcance lo fija 024-F.28.

## 1. Entorno

- CPU-A con Docker Engine 29.10.1, en el *worktree* `D:\THEMIS-RECONCILIATION`.
- Imágenes de dependencias `themis-api:test` (Python 3.13) y `themis-web:test`, con el árbol en solo lectura o copiado, y **sin red**.
- `postgres:17-alpine@sha256:69bacad2…`, Edge 159.0.4402.78 sin interfaz con perfiles temporales (ya eliminados), Node 24.18.1 y Python 3.12.0 en el anfitrión.
- **Una sola batería pesada a la vez**, en proyectos desechables nuevos, todos retirados al terminar (no queda ningún contenedor, volumen ni red suyos):
  - `themis-research-rec-*`, `themis-research-recprh-*` y `themis-research-recprh2-*`;
  - `themis-research-recdbg`;
  - `themis-research-her06-04e68ab8` con `themis-her06-a-04e68ab8` (S0), y `themis-research-her06-094f1b38` con `themis-her06-a-094f1b38` (S1).
- Se conservan las imágenes derivadas `themis-*:testrecs0` y `themis-*:testrecs1`. No se tocaron los recursos de E2-H04 (`themis-research-e2prh-*`) ni las imágenes `testher06`, `testher06-pre-e2` y `teste2f26`.

## 2. Resolución de conflictos

Hubo 21 conflictos: los 20 previstos en el relevo y además `AGENTS.md`. Se resolvieron según el §5.3 y el §5.4.

| Punto | Resolución |
|---|---|
| **SC-01** | `git mv` de `r0005_campaign_selector` a **`r0006_campaign_selector`**, con `down_revision = r0005_robust_submission` y el mismo contenido. `SCHEMA_REVISION = r0006`. `alembic heads` da una sola cabeza científica, r0006, y la historia es lineal: r0001 → … → r0004 → r0005 → r0006 |
| **SC-02** (R10B-06) | `no_truncate` en `admission.campaign_selectors`. r0006 falla en cerrado si no hay exactamente **14** registros protegidos. `check_withdrawal.py` `test_11` incluye la tabla |
| **SC-03** | La clave pendiente guarda la versión realmente enviada (`sentVersion`, que pasa a S1 cuando la apertura trae selector). Al abrir la página, `loadPending` acepta las dos versiones conocidas, así que una clave S1 se recupera aunque la campaña esté pausada y la apertura no traiga selector |
| **SC-04, SC-05 y SC-07** | `FormService` y `FormSettings` reciben a la vez la clave de derivación (`code_key`) y el instrumento. Las respuestas solo se validan para la versión servida, y los códigos derivados se aplican a las dos variantes. `postgres.py` conserva `duplicate_coded` y `selector_pin` |
| **SC-06** | AC-17 con cinco nombres `RESEARCH_*` (`…_APP_PASSWORD`, `…_CAMPAIGN`, `…_CODE_SECRET`, `…_INSTRUMENT` y `…_MODE`). `check_form.ps1` admite `-Variant` y `-Tag` a la vez |
| **SC-09** | §4 |
| **SC-11** | `check_gate.ps1`: T10 a T10d restauran r0006, y la nueva T10e rechaza r0005 como cabecera anterior |
| **SC-12** | `check_history.ps1 -E1Revision r0005_robust_submission`. El ejercicio registra la instantánea de una campaña S1 sintética en borrador y la abre. El marcador de paridad es `selector` (§3) |
| Guiones | Cabecera r0006 en `check_batches.py`, `check_snapshots.py`, `check_withdrawal.py` y `check_withdrawal.ps1`. `check_postgres_extended.py` con la unión de los permisos de las dos migraciones |
| Documentos | Se conservaron las filas de las dos ramas (`AGENTS.md`, `adr/README.md` con 0027 y 0028, DATA-MODEL, API-SPEC y TRACEABILITY). En RISK-REGISTER se mantuvieron las cuatro filas comunes que E2 había actualizado y HER-10b dejó intactas, y se añadieron las filas nuevas de HER-10b |
| **D-R4** | La prueba de aplicación de AC27-01 en `test_research_form.py` se parametriza para S0 y S1, y comprueba además AC27-17 (`hourly == 2`) por las rutas reales |
| **REC-01** | `test_route_matrix.py` no tenía la ruta de estado de E2 (`POST /v1/research/s0/submissions/status`, `anonymous+origin`). Es un fallo que ya existía en E2 y que aflora en el pytest completo. Se añadió la fila |

## 3. REC-02: aprovisionamiento después de migrar a r0006

**Hallazgo.** En el primer intento de `check_history.ps1`, PRH-4 falló en cerrado: la compuerta (`research-gate`) detuvo la apertura con «operación no verificada». Las demás etapas fueron conformes.

**Causa.**
- El inventario científico lo registra `research-provision`, y la compuerta exige que la base coincida con el inventario anclado del código.
- El código de r0006 ancla además el diccionario y el instrumento S1.
- Un clúster aprovisionado en r0005 y migrado a r0006 no los tiene.
- Las rutas históricas anteriores no cambiaban el inventario, por eso el guion no repetía el aprovisionamiento.

Se comprobó aparte, en un clúster nuevo migrado directamente a r0006 (`recdbg`), que el mismo ejercicio abre la campaña S1.

**Corrección** (`86d32e1`, solo el guion de verificación). En la ruta r0005 → r0006 se ejecuta `research-provision` después de migrar. El aprovisionamiento admite repetirse: solo registra las entradas que faltan y rechaza las incompatibles. Segunda ejecución: PRH-0 a PRH-7 conformes.

**No es un defecto del producto.** El fallo es cerrado y no se pierden datos. Pero el procedimiento operativo para migrar un clúster existente debe incluir ese paso. Queda registrado en DATA-MODEL y como R-REC-1 en el RISK-REGISTER.

## 4. Contrato (SC-09)

- `openapi.json` se exportó una sola vez desde la aplicación (`themis.core.export_openapi`, imagen de referencia, sin red).
- `api-types.ts` se generó a partir de él con `openapi-typescript` 7.13.0, la versión declarada. Ninguno de los dos se fusionó a mano.
- El contrato incluye la ruta de estado de E2 y `selector` en la apertura de HER-10b. `throttled` sigue fuera del resultado del retiro.
- `test_contract_file_is_current` pasa.

## 5. Verificaciones del §7 del relevo

| # | Ejecución | Resultado |
|---|---|---|
| 1 | Marcadores, `git diff --check` y `alembic heads` | Sin marcadores ni avisos. Una sola cabeza científica, `r0006_campaign_selector` |
| 2 | Pytest completo de la API, Ruff `check` y `format --check`, y mypy `--strict` | Ruff sin hallazgos y 158 archivos formateados. mypy sin errores en 138 archivos. Pytest: **308 aprobadas, 2 fallidas y 47 omitidas**, con 175 subpruebas aprobadas. Las dos fallidas eran el contrato, pendiente hasta SC-09, y REC-01. Tras corregirlas, `test_route_matrix.py` y `test_research_form.py` dan **34 de 34**. Las 47 omitidas son las pruebas del dominio A con base de datos (`test-dike.ps1`), que el relevo excluye (§7) |
| 3 | `node --test tests/*.test.mjs`, ESLint, `tsc` y `next build` | 80 pruebas en la imagen web: 78 aprobadas y 2 omitidas (los oráculos, porque la imagen no tiene Python). Los oráculos dan **43 de 43** en el anfitrión. ESLint, `tsc` y la compilación terminan sin errores |
| 4 | `check_analysis.py` | 44 grupos conformes. Huellas nuevas de D-R1: JSON `f6560c9c…d4e778f`, Markdown `23db18d2…98d7e7` e instantánea `a40c722a…b84b37` |
| 5 | **V-R1** (`git archive` en directorios temporales) | (a) Árbol fusionado con el `inventory.py` de `8849947`, sin las dos entradas S1: **huellas históricas** `c9217caf…f612`, `f07d1cce…b1b2` y `b4825fda…00e9`. (b) Árbol de E2 con `inventory.py`, `instrument.py` y `rules.py` de la fusión: **huellas nuevas**. La diferencia se debe solo al inventario, y E2 no toca `domain/`, `analysis/` ni `research/mnemosyne` |
| 6 | `check_withdrawal.ps1 -Regression` (`-Prefix themis-research-rec`) | **`failures: 0`**. `check_withdrawal.py`: 14 pruebas, 13 OK y 1 omitida (`test_08`, solo con `-Heavy`, como en E2), con `test_11` sobre 14 tablas y `test_12`. Servicio real `research-withdraw`. Integración 5, extendida 55, lotes 24 y instantáneas 11. `check_gate.ps1` conforme, con T10e. `check_archive.ps1` conforme |
| 7 | `check_history.ps1 -E1Commit d9462f1 -E1Revision r0005_robust_submission` | Primer intento: PRH-4 falló (REC-02, §3). Segundo intento, con `-Prefix themis-research-recprh2`: **PRH-0 a PRH-7 conformes**. Migración con datos, campaña S1 con instantánea, respaldo y restauración con el selector, reversión a B0 sin el selector, y respaldos de HER-04 cotejados en solo lectura |
| 8 | `check_form.ps1 -Variant S0 -Tag testrecs0`, con la sonda de Edge | `failures=0` en `Up`, `Finish` y `Down`. Detalle en §5.1 |
| 9 | `check_form.ps1 -Variant S1 -Tag testrecs1`, con la sonda de Edge S1 | `failures=0` en `Up` (fases `main`, `s1`, `outage` y `retry`), `Finish` y `Down`. Detalle en §5.1 |

### 5.1 Formulario y Edge

Las dos sondas siguen los escenarios de 024-F.26: A, B, B2, B3, E, C, D y P. La de S1 añade el selector real de Q16 en cada envío: búsqueda local con el ejemplo sintético, elección y «Sí, confirmar». Solo registran formas y coincidencias, nunca la K02 ni el código.

| Comprobación | S0 | S1 |
|---|---|---|
| A, B, B2, B3, E, C y D | Conformes, como en 024-F.26. Mismo código que el servidor en B y C, misma K02 en B2, B3 y E, `duplicate` con el código del envío tardío en B3, y retiros recibidos o mal formados | Igual que en S0 |
| P (AC27-16, SC-03) con la campaña pausada y la clave pendiente | Vista pendiente y aviso de campaña cerrada. Sin «Empezar de nuevo» ni «Responder de nuevo». «Comprobar mi envío anterior» da `not_stored`, la clave se conserva y no se muestra el consentimiento | Igual, **con una clave S1** (`version = SYN-INSTR-S1-v0.1` en las cuatro claves pendientes) |
| Selector | — | Diez selecciones: la instantánea se carga, aparecen la pista y los resultados, y se elige y confirma. **La confirmación no muestra el nombre** |
| Cuerpos enviados | — | 11 POST (10 envíos y el reintento de C), todos con `SYN-INSTR-S1-v0.1` y solo V18, P18, V20 y PAR (`SYN-V18-PRIV`, `derived`, `act_g02`, `derived`). **Ningún nombre ni identificador** |
| Almacenamiento | Solo `{expires, k02, version}` mientras está pendiente. Al final, todo vacío: local, sesión, IndexedDB, *service workers* y cookies | Igual |
| CSP | `/research` y `/research/retiro` con *nonce* y `strict-dynamic`. **Sin violaciones** | Igual, también con la descarga de la instantánea |
| `Finish` | 8 admitidas y 8 huellas K02 de 32 bytes. CNT-07 = 4, igual que en 024-F.26 | 15 admitidas y 15 huellas K02. CNT-07 = 4 |
| AC-17 y prueba 9 | Cinco nombres `RESEARCH_*` en `api` y ninguno en `web`. `web` fuera de la red científica. Se rechazan las tres credenciales ajenas | Igual |
| AC-18 y AC27-01 (D-R4 en S1) | AC-18 conforme en `api`, `web` y la base. **0 líneas por petición**, también en el nuevo barrido después de P | Igual. Además, 0 líneas del registro de `web` con la instantánea o con identificadores |

## 6. Dictamen

**Favorable a `work/r1-reconciliation` para R0/S0.**

Se acreditan las comprobaciones que pedía 024-F.28:
- **recuperación de envíos en S1:** escenarios B, B2, B3, C, E y P en Edge, y SC-03;
- **garantías de privacidad:** sin registro por petición (AC27-01, también en S1), sin nombres ni identificadores en los cuerpos ni en los registros, y almacenamiento mínimo;
- **protección de las tablas inmutables:** 14 tablas contra TRUNCATE y fallo cerrado de r0006;
- **compatibilidad de S0 y S1:** las dos variantes de extremo a extremo, migración con datos y reversión.

Las huellas nuevas de D-R1 proceden solo del inventario (V-R1).

**Limitaciones:**
- La reconciliación, la verificación y este dictamen los hizo el mismo agente. No es una revisión independiente.
- Las verificaciones 1 a 6 se ejecutaron sobre `5aa39ef` y `1971833`, y las 7 a 9 sobre `86d32e1`, que solo cambia el guion `check_history.ps1`.
- El pytest completo se ejecutó una vez. Tras corregir sus dos fallos esperados, solo se repitieron los dos archivos afectados.

**No autoriza:** la integración en `main`, HER-11, R1, datos reales, DEV ni DEMO.

## 7. Mejoras no bloqueantes para la auditoría integral

| ID | Mejora |
|---|---|
| REC-02 / R-REC-1 | Incluir el aprovisionamiento después de migrar en el procedimiento operativo de migración antes de R1 |
| REC-03 | `check_history.ps1` descarta la salida de Compose. Ante un fallo solo queda el nombre de la etapa. Conservar la salida de los pasos fallidos acortaría el diagnóstico |
| REC-04 | `compose down` con el perfil `form` interpola las variables `:?` aunque solo retire recursos. Con `recdbg`, desde una sesión sin esas variables, no retiró nada y hubo que borrar los recursos uno a uno |
| REC-05 | La matriz de rutas (`test_route_matrix.py`) no se actualiza junto con las rutas nuevas (REC-01). Convendría una regla o una prueba que lo recuerde |

Siguen pendientes para la auditoría integral, sin cambios: R10B-07, R10B-10, R-E2-1 a R-E2-6, V-04, V-06 a V-14, R-H10-1, R-H10-2, UX-05, LIM-M10-5 y RR-M11-1 a RR-M11-8. Antes de R1: D-24 a D-26, CP-12, PP-10 definitivo (P10-06 y P10-10), PP-14, el congelamiento del instrumento y PA-16.

## 8. Evidencia

Está fuera del repositorio, en `C:\Users\Jorge\AppData\Local\Temp\opencode\recon\evidence\`, con su `SHA256SUMS`. Son 20 archivos: registros de cada verificación y JSON de las sondas, sin K02, códigos ni valores. Huellas de los archivos principales:

| Archivo | SHA-256 |
|---|---|
| `rec-withdrawal-regression.log` | `e791241ee202ba8eef2d1725783de086b597e7521bcd2f17fc13aab2bbb43f60` |
| `rec-history.log` | `b156e36a9dd020ab8cc46c5f50d4dcb5f3437b546b46bba7abbe60ed4b4ea970` |
| `rec-history-attempt1-fail.log` | `3c192a4a717dc2b245d4a112c0ba25b6d767e1d027bc203972953a1aca757730` |
| `rec-analysis-vr1.log` | `db507adc12b06435b5187051f07cfb52599c2e5c39506e3aa1539711ed086377` |
| `rec-edge-s0.json` | `acf9ab56b0d78c0c0f25a454d123671f6bda31f8947ed20e7164da735d672ec3` |
| `rec-edge-s1.json` | `27fe1456f31c85871980c02e6390dd5da8444a1613c733c3e1303eece60bf6ba` |
| `rec-form-s1-finish.log` | `e44f7e1b2d0632392e0aecc49896fc299382c186374cc068e533582b8c55bd75` |

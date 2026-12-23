# THEMIS - Cierre técnico de MNE-11 para R0/S0

**024-E.10.8 · 2026-12-23 · CASA (computadora secundaria).** El Ing. Jorge Andrés Urgilés:
- **acepta [ADR-0026](adr/0026-retiro-sintetico-con-codigo.md) (D11-01 a D11-10) exclusivamente para R0/S0**, con el límite de **dos publicaciones como máximo por campaña** (D11-10);
- autoriza el **cierre técnico de MNE-11 exclusivamente para R0/S0** sobre el commit verificado `98adf9c`, y su integración en `main` por avance rápido.

El último cotejo independiente focalizado (024-E.10.7) fue **FAVORABLE**, sin hallazgos bloqueantes. El detalle técnico, los tiempos y la evidencia previa están en el [registro de implementación](MNEMOSYNE-MNE-11-IMPLEMENTATION.md). Esta acta prevalece sobre sus rótulos «sin cierre» y «Propuesto».

## 1. Declaraciones

1. **PA-16 queda sin acreditar.**
2. **El instrumento no está congelado para R1.**
3. **R1 no está autorizado**, tampoco los datos reales ni ninguna publicación de producción. Las Puertas B y B-R siguen cerradas.
4. **Tres o más publicaciones por campaña no están habilitadas ni acreditadas** (hallazgo B-1; RR-M11-6). LIM-M10-1 sigue abierta para ellas.
5. **LIM-M10-2 queda resuelta para R0/S0** mediante el registro inmutable de publicaciones (D11-06), con la confianza en el comando `publish` declarada en RR-M11-7.
6. **D-19 y PA-22 se acreditan solo en su mecanismo sintético** (retiro con código, aplicación con diario, exclusión de instantáneas futuras). El consentimiento, el canal y el plazo del retiro siguen sin aprobación jurídica ni ética (RR-M11-4).

RF-36 y RB-21 se acreditan en su mecanismo para R0/S0. RF-42 sigue parcial. Todo usa datos SINTÉTICOS (`SYN`). Sin dependencias nuevas; sin migraciones en DEV ni DEMO. HER-07, el selector de empleador y ningún otro módulo se inician.

## 2. Alcance cerrado

- Código de retiro `SYN-RET-` (128 bits y grupo de control); solo su SHA-256 cruza la base (D11-01).
- Canal A: código entregado una vez; solicitud uniforme con límite global (D11-02). Canal C: un código por K02, entregado dentro de la transacción (D11-03).
- Solicitud y aplicación con el diario del dominio B y el servicio de un solo uso `research-withdraw` (D11-04).
- Congelamiento negado con retiros pendientes; instantáneas previas intactas (D11-05).
- Registro inmutable de publicaciones y comando `publish` con reproducción byte a byte (D11-06).
- Auditoría conjunta con retiros entre **dos** publicaciones y su certificación (D11-07, D11-09). El código para tres o más publicaciones se conserva **inalcanzable**.
- Migración `r0004_withdrawal`, sin bajada; la reversión es la restauración de un respaldo previo (D11-08).
- **Límite de dos publicaciones por campaña** (D11-10) en el motor, en los comandos y en el registro (función con bloqueo de campaña y `CHECK (position BETWEEN 1 AND 2)` con `UNIQUE (campaign, position)`).
- Se conservan el fallo cerrado, el determinismo y el presupuesto `MAX_AUDIT_WORK`.

## 3. Dictámenes y evidencia consolidada

| Etapa | Commit | Resultado |
|---|---|---|
| 024-E.10.3 y 024-E.10.4 (CASA principal) | `6bf4a6f` | `check_disclosure.py` completo sin fugas y 4 mutaciones detectadas; `check_withdrawal.ps1 -Heavy -Regression` con 0 fallos; `check_history.ps1` (r0003 → r0004) PRH-0 a PRH-7 conformes **sobre el texto anterior de r0004**; `check_form.ps1` con 0 fallos ([registro §4.1 y §4.2](MNEMOSYNE-MNE-11-IMPLEMENTATION.md#41-verificación-en-casa-tras-024-e103-código-de-24)) |
| 024-E.10.5, verificación independiente | `6bf4a6f` | **Hallazgo bloqueante B-1:** falta D = wd(a,b) + wd(b,c) − wd(a,c) ≥ 0 con tres o más publicaciones ([registro §6.1](MNEMOSYNE-MNE-11-IMPLEMENTATION.md#61-hallazgo-b-1-verificación-independiente-024-e105)) |
| 024-E.10.6, corrección (CASA principal) | `98adf9c` | Alcance reducido a dos publicaciones (D11-10). Ruff y mypy sin hallazgos; pytest 145 aprobadas y 40 omitidas; `test_research_analysis.py` 39/39 más `SuccessiveWithdrawalTest` 5/5; `check_withdrawal.ps1` 0 fallos con `test_07` y `test_07b`; escenario de tres publicaciones de `check_disclosure.py` con la tercera rechazada; `check_analysis.py` con huellas de MNE-10 ([registro §6.3](MNEMOSYNE-MNE-11-IMPLEMENTATION.md#63-verificación-focalizada-casa-sobre-el-árbol-de-024-e106)) |
| **024-E.10.7, cotejo independiente final (CASA secundaria)** | `98adf9c` | **FAVORABLE**, detalle en §3.1 |

### 3.1 Cotejo 024-E.10.7

Entorno: Python 3.13.17, Docker Engine 29.10.2, Compose v5.8.1, PostgreSQL 17 con el digest fijado `69bacad2…`, imagen `themis-api:test` construida con la base y `uv.lock` fijados. Docker Desktop no pudo montar la unidad portátil (`stale file handle`): las comprobaciones se ejecutaron sobre una exportación `git archive` del commit `98adf9c` en un directorio temporal, ya eliminado.

| Comprobación | Resultado |
|---|---|
| `check_withdrawal.ps1 -Prefix themis-research-m11s2` (sin `-Heavy` ni `-Regression`) | **0 fallos:** 12 pruebas (11 OK; la pesada `test_08` omitida), incluidas `test_07` y `test_07b` (tercera rechazada por la función, con intentos concurrentes, por el `CHECK` y por los comandos; de dos segundas concurrentes solo se registra una; registro y auditoría intactos); servicio real `research-withdraw` y `verify-service`. Proyectos retirados |
| `check_history.ps1 -E1Commit 5580b50 -E1Revision r0003_snapshots -Prefix themis-research-m11s2h` | **PRH-0 a PRH-6 conformes, 0 fallos**, con el texto modificado de r0004: migración r0003 → r0004, batería de retiro sobre la base migrada, respaldo y restauración, reversión a B0 |
| **PRH-7** | **No ejecutada en CASA secundaria:** no hay volúmenes de respaldo de HER-04 en esa computadora y el script la omite. No se presenta como ejecutada allí. Su última ejecución conforme es la de CASA principal (024-E.10.4) |
| Base migrada (r0004) | `CHECK (position >= 1 AND position <= 2)` y `UNIQUE (campaign, position)` presentes; `research_analyst` solo con `SELECT` en `snapshot.publications`; los roles de aplicación, operador, aprobador, importador y respaldo sin `EXECUTE` sobre `record_publication` |
| Motor, comprobación focalizada | Rechazo con dos o tres previas, con dos trazas previas y por `analyse()`; ningún efecto antes del rechazo (validación, reproducción ni cálculo) |
| `check_analysis.py` | 44 grupos conformes; huellas idénticas a MNE-10: JSON `c9217cafd46d357c7076906ea192317a51abdd9ce493d37c1f2f5ef01f58f612`, Markdown `f07d1ccec0de4ab99069df275cc251d6ced6283556bb19a21ceaf3f31cb9a1b2` |
| Correspondencia documental | ADR-0026 D11-10, código, pruebas, BACKLOG, TEST-PLAN, DATA-MODEL y registro §6 coinciden |

Observación no bloqueante: `research_migrator` también puede ejecutar `record_publication`, por pertenencia al propietario. El límite de dos publicaciones se aplica igual.

Después de `98adf9c` solo cambia la documentación de estado. Por eso no se repitieron las baterías.

## 4. Limitaciones y riesgos conservados (pendientes)

| Id | Limitación | Cuándo debe resolverse |
|---|---|---|
| RR-M11-1 | Copias no agregadas de respuestas retiradas en instantáneas anteriores | Antes de R1: revisión jurídica (ADR-0021 §8.3) y regla de conservación |
| RR-M11-2 | El límite global de solicitudes fallidas permite bloquear los retiros durante una hora | Antes de R1: otro control |
| RR-M11-3 | Quien pierde la primera confirmación no recupera el código | Antes de R1 |
| RR-M11-4 | Canal, plazo del retiro y tratamiento de los respaldos como marcadores del consentimiento | Antes de R1: aprobación jurídica y ética |
| RR-M11-5 | INT-1 es lineal; no se modela un atacante que razone sobre respuestas completas | Antes de R1 |
| RR-M11-6 · B-1 | Tres o más publicaciones sin habilitar ni acreditar | Antes de habilitarlas: celda D por terna y recuento en el motor y en el verificador, mutación que la suprima, nuevas cadenas de tres publicaciones, autorización expresa y verificación independiente |
| RR-M11-7 | La base solo comprueba huellas y orden; confía en el comando `publish` | Antes de R1 |
| RR-M11-8 | Los disparadores de inmutabilidad no cubren TRUNCATE (solo el propietario) | Antes de R1 |
| LIM-M10-1 | Publicaciones sucesivas más allá de dos | Junto con RR-M11-6 |
| LIM-M10-3 a LIM-M10-7 | Las del [acta de MNE-10](MNEMOSYNE-MNE-10-CLOSURE.md#4-limitaciones-registradas-pendientes) | Según esa acta |

Observaciones no bloqueantes del [registro §6.5](MNEMOSYNE-MNE-11-IMPLEMENTATION.md#65-observaciones-no-bloqueantes-y-limitaciones-conservadas-024-e105) (n.º 1 a 5), entre ellas la prueba inestable `test_single_typing_errors_are_detected`. Siguen abiertos los riesgos R-H6-1 a R-H6-4 del [cierre de HER-06](HERMES-HER-06-CLOSURE.md).

## 5. Integridad

El cierre integra en `main`, por avance rápido, la rama `work/mne-11-r0`. El código verificado es el de `98adf9c`. Después solo cambian esta acta, ADR-0026 y su índice, `AGENTS.md`, BACKLOG, ROADMAP, la matriz, el plan de pruebas, seguridad y el registro de implementación.

Evidencia conservada, detenida: `themis-research-m11h-*` (CASA principal, 024-E.10.4) y `themis-research-m11s2h-*` (CASA secundaria, 024-E.10.7). No se elimina.

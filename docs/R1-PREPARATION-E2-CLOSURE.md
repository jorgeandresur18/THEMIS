# THEMIS — Acta de cierre técnico de la etapa E2 de preparación de R1 para R0/S0

**024-F.27 · 2026-12-24 · CASA (CPU-A).** Acta preparada en 024-F.26 y aceptada formalmente en 024-F.27. El Ing. Jorge Andrés Urgilés:

- **acepta [ADR-0027](adr/0027-envio-y-retiro-robustos-con-minimizacion.md) (D27-01 a D27-06) exclusivamente para R0/S0**. Incluye las correcciones de 024-F.25 y la extensión **D-R2** (024-F.26B) a `/research-selector/*`, incorporada antes de la aceptación;
- autoriza el **cierre técnico de la etapa E2 exclusivamente para R0/S0** sobre el commit verificado de 024-F.26 en `work/r1-preparation-e0`, **sin integrarlo en `main`**. La integración depende de la reconciliación con HER-10b (D-R3), que requiere su propia autorización.

- **acepta el [dictamen de verificación 024-F.26](R1-PREPARATION-E2-FINAL-VERIFICATION.md) con sus limitaciones de independencia** (§5 del dictamen);
- **mantiene PP-10 con carácter provisional**, junto con todos los riesgos y requisitos pendientes antes de R1 (§5).

La verificación final de CPU-A es **favorable, sin bloqueantes**. La revisión independiente 024-F.24 fue favorable con observaciones, y el responsable la aceptó como revisión técnica para R0/S0 con limitaciones de independencia. Esta acta prevalece sobre los rótulos «sin cierre» y «Propuesto» de los registros de E2.

## 1. Declaraciones

1. **PA-16 queda sin acreditar.**
2. **El instrumento no está congelado para R1.** PP-14 sigue sin ratificar.
3. **R1 no está autorizado**, ni tampoco los datos reales ni las publicaciones de producción. Las Puertas B y B-R siguen cerradas.
4. **PP-10 está ratificado solo provisionalmente para las pruebas R0/S0**, con U1 y U8 diarios (024-F.25). Las decisiones 1 a 6 de la [verificación en CASA §6](R1-PREPARATION-E2-CASA-VERIFICATION.md#6-decisiones-pendientes-sobre-pp-10) siguen pendientes para R1.
5. **R-H6-1, R-H6-3, RR-M11-2, RR-M11-3 y RR-M11-8 quedan resueltos solo en su mecanismo sintético R0/S0.** Los textos al participante (dispositivo compartido, código que se vuelve a mostrar) y la granularidad diaria siguen sin revisión jurídica ni ética.
6. **El límite de dos publicaciones por campaña (D11-10) no cambia.** Tres o más publicaciones siguen sin habilitar.
7. La condición de despliegue D27-01, con D-R2, **no está satisfecha**: es un requisito para cuando exista el proxy inverso (D-29, E6).

Solo datos SINTÉTICOS (`SYN`). Sin dependencias nuevas. Sin migraciones en DEV ni DEMO. HER-11 no se inicia.

## 2. Alcance cerrado

- **Migración `r0005_robust_submission`:**
  - sustituye `admission.evaluate` (`duplicate_coded`) y `withdrawal.request` (sin bloqueo global);
  - añade `admission.submission_status` (`research_app`) y `withdrawal.failure_windows` (`research_operator`);
  - añade disparadores `no_truncate` en las 13 tablas inmutables (RR-M11-8).
- **Código de retiro derivado de la K02** (HMAC-SHA256, `SYN-RET-v1|`), recuperable con `duplicate` y con la consulta de estado. La base solo guarda huellas. El canal C no cambia.
- **Clave pendiente en `sessionStorage`**, solo con `{k02, version, expires}` y 30 minutos de vida:
  - se conserva tras `not_stored` y al empezar de nuevo (RV-02);
  - se puede comprobar con la campaña pausada o cerrada (RV-03).
- **Consulta de estado** `POST /v1/research/s0/submissions/status`, con el proxy web corregido (E2-H01).
- **Sin línea por petición** en `/v1/research/*`. Las ventanas agregadas son horarias solo para 403, 413, 415 y 422, y diarias para todo lo demás (RV-01). Los umbrales U1 a U8 solo producen `review` o `pause_proposed`.
- **`FormService` con la clave de derivación obligatoria** (RV-07).

## 3. Dictámenes y evidencia consolidada

| Etapa | Commit | Resultado |
|---|---|---|
| 024-F.1 E2 (TRABAJO) | `13f593c` | Implementación. Pytest afectado 105, `check_withdrawal.py` 12 OK y 1 omitida, regresión 5, 55 y 18 ([registro §3](R1-PREPARATION-E2-RECORD.md#3-verificación-ejecutada-en-trabajo)) |
| 024-F.21 y 024-F.22 (CASA) | `13f593c` → `4477297` | `check_form.ps1`, Edge, `check_history.ps1` (PRH-0 a PRH-7) y `check_archive.ps1`. El defecto bloqueante E2-H01 quedó corregido ([verificación en CASA](R1-PREPARATION-E2-CASA-VERIFICATION.md)) |
| 024-F.24, revisión independiente (CPU-B) | `4477297` | Favorable con observaciones, RV-01 a RV-10 |
| 024-F.25, correcciones (CPU-B) | `8bc164a` | RV-01, RV-02, RV-03, RV-07 y RV-09. 61 pruebas web; `check_analysis.py` con las huellas de MNE-10 ([registro de correcciones](R1-PREPARATION-E2-REVIEW-CORRECTIONS.md)) |
| **024-F.26, verificación final (CPU-A)** | `8bc164a` + E2-H05 | **Favorable.** Pytest 62; Ruff y mypy estricto sin errores; web 61 de 61, ESLint, `tsc` y build; `check_withdrawal.ps1 -Regression` con 0 fallos, incluidos `test_12`, `check_batches.py` 24 de 24 y `check_snapshots.py` 11 de 11; `check_form.ps1` con 0 fallos; Edge con A, B, B2, B3, E, C, D, P y CSP conformes ([dictamen](R1-PREPARATION-E2-FINAL-VERIFICATION.md)) |

Los criterios AC27-01 a AC27-17 están verificados para R0/S0 según el [dictamen §4](R1-PREPARATION-E2-FINAL-VERIFICATION.md#4-estado-de-los-criterios). En PP-10, P10-06 y P10-10 siguen pendientes.

## 4. Hallazgos de proceso

| ID | Estado al cierre |
|---|---|
| E2-H01 | Corregido y verificado (024-F.22; de nuevo en 024-F.26) |
| E2-H02 | Corregido (prueba del proxy real) |
| **E2-H03** | **Resuelto en la rama de E2** (024-F.26): `check_form.ps1 -Tag`, con la misma firma que en HER-10b. En la reconciliación queda una sola definición (SC-06). Se conservan las imágenes `themis-*:testher06` y `themis-*:testher06-pre-e2`; las `themis-*:teste2f26` son de esta verificación |
| **E2-H04** | **Recursos conservados**: 7 contenedores y 7 volúmenes `themis-research-e2prh-*`, detenidos. Solo se retiran con autorización expresa |
| E2-H05 | Corregido (024-F.26): error de tipos en `review.py`, sin efecto en ejecución |

## 5. Riesgos y limitaciones conservados (pendientes)

| ID | Riesgo | Condición de resolución | Plazo |
|---|---|---|---|
| R-E2-1 | U1 a U8 y `failure_windows` sin operador (RV-04) | Procedimiento o comando de operador que aplique `evaluate`, con constancia para el aprobador de CP-12 | Antes de R1 (PP-10, CP-12) |
| R-E2-2 | `failed_attempts` solo se purga al registrar un fallo (RV-05) | Purga por tiempo, o retención fijada en D-24 | Antes de R1 (D-24) |
| R-E2-3 | La derivación no incluye la campaña (RV-06) | Documentar que la K02 es por campaña, o `SYN-RET-v2` con la campaña | Antes de R1 |
| R-E2-4 | Una excepción no controlada en una ruta científica deja una línea con traza (RV-08) | Capturarla en el middleware y contarla como `http_5xx_other` | Antes de R1 |
| R-E2-5 | AC27-08 sin volcado de `pg_dump` (RV-10) | Recorrer un volcado buscando `SYN-K02-` y `SYN-RET-` | Antes de R1 |
| R-E2-6 | Un reinicio de la API parte la ventana diaria (residual de RV-01) | Valoración jurídica junto con la granularidad diaria (D-26) | Antes de R1 |

Siguen declarados en ADR-0027:

- el dispositivo compartido durante 30 minutos;
- el duplicado por contenido si se responde desde otra pestaña;
- la granularidad diaria;
- la exposición de `K_ret`.

**Sigue abierto antes de R1:**

- LIM-M10-5, P10-06 y P10-10;
- D-24 a D-26 y CP-12;
- RR-M11-1, RR-M11-4, RR-M11-6 y RR-M11-7;
- las revisiones jurídica y ética de los textos;
- PP-14 y el congelamiento del instrumento;
- PA-16;
- la auditoría integral prevista en el relevo §8.

## 6. Integridad y siguiente paso

- El código verificado es el de `8bc164a` más la corrección E2-H05 y `check_form.ps1 -Tag`, verificados en 024-F.26. El commit de cierre de 024-F.27 incluye ese código y la documentación: esta acta, el dictamen, ADR-0027 y su índice, `AGENTS.md`, BACKLOG, la matriz y R1-PREPARATION-E1 §3.3. Después de la verificación no cambia ningún código, así que no se repitieron las pruebas.
- **No se integra en `main`.** Siguiente paso previsto (D-R3, sin autorizar): la reconciliación con `work/her-07-design` según el relevo §5 y §7. En ella se repite una sola vez cada prueba de la cabecera fusionada.
- Evidencia de 024-F.26: `C:\Users\Jorge\AppData\Local\Temp\opencode\e2-f26\` (índice `508264af…f635`).

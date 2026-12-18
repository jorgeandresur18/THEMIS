# THEMIS — Cierre técnico de HER-04 para R0/S0

**024-C.17 · 2026-12-18.** El Ing. Jorge Andrés Urgilés aceptó el dictamen independiente 024-C.16.2 y autorizó el **cierre técnico de HER-04 exclusivamente para R0/S0**. Base normativa: [ERS v0.8](THEMIS-ERS-v0.8.md), [ADR-0021](adr/0021-almacenamiento-cientifico-independiente.md) ([acta 024-C.5](HERMES-ADR-0021-ACCEPTANCE.md)) con las sustituciones de [ADR-0022](adr/0022-armonizacion-contadores-admision.md) y del complemento S0 v0.3 ([acta 024-C.10](HERMES-ADR-0022-ACCEPTANCE.md), que autorizó HER-04 con A-1 y A-2).

Los registros del paquete verificado conservan sus huellas y su redacción histórica, con rótulos como «sin cierre», «pendiente de verificación independiente» o «pendiente de aceptación». Esos registros son el [registro de integración](HERMES-HER-04-CASA-INTEGRATION.md), la [precisión AC-10](HERMES-AC-10-PLPGSQL-PRECISION.md) y el [procedimiento de continuación](HERMES-HER-04-LOCAL-CONTINUATION.md). **Esta acta registra las decisiones posteriores y prevalece sobre esos rótulos.**

## 1. Declaraciones de AC-22

En cumplimiento de ADR-0021 AC-22, esta acta declara:

1. **PA-16 queda sin acreditar** mientras no lo declare el responsable. Ninguna evidencia de HER-04 ni de MNE-08 la acredita.
2. **El instrumento no está congelado para R1** (`FROZEN_FOR_R1 = False`).
3. **R1 no está autorizado.** Las Puertas B y B-R siguen cerradas.

Además, RF-42 sigue **parcial**. Todo lo cerrado usa exclusivamente datos SINTÉTICOS con prefijo `SYN`, en perfiles desechables locales. No hay datos reales, servicios externos, dependencias nuevas ni cambios en DEV o DEMO.

## 2. Alcance cerrado

Almacenamiento científico del dominio B en un clúster PostgreSQL 17 propio, implementado en `themis.research`:

- migración independiente `r0001_scientific_storage` y aprovisionamiento del inventario anclado;
- compuerta de arranque `gate → storage-ready`, incluida la comprobación de extensiones;
- admisión individual con contadores (ADR-0022 y complemento S0 v0.3), máquina de estados de campaña, segregación operador/aprobador y matriz de privilegios;
- adaptador de admisión validado por la versión aprobada y anclada, sin recurrir a S0 v0.2 (AC-19 y R-AC19-01);
- diario de retiro, respaldo lógico y restauración aislada con la disposición de volúmenes de ADR-0021 §8.2, §8.4 y §9 (A-2);
- confidencialidad de los registros del clúster (`log_error_verbosity=terse` y `scan_logs.py`).

**No se cierra ni se integra:** ningún proceso `api` ni `web` consume el almacenamiento científico (HER-06). Tampoco hay importación por lotes (HER-05), análisis (MNE-09) ni retiro extremo a extremo (MNE-11).

## 3. Dictámenes independientes y remediaciones

Los informes de los dictámenes se comunicaron al responsable y no están versionados en el repositorio. Las remediaciones constan en el [registro de integración](HERMES-HER-04-CASA-INTEGRATION.md).

| Actividad | Resultado |
|---|---|
| 024-C.12 y 024-C.13 | Integración local en PostgreSQL 17.12; defectos D-01 a D-05 corregidos; compuerta reforzada ante extensiones (AC-10); AC-01, AC-02 y AC-11 completados |
| 024-C.14 (dictamen independiente) | Bloqueantes: disposición de volúmenes de A-2 y admisión restringida a S0 v0.2 (AC-19) |
| 024-C.15 (remediación) | Volúmenes externos `research-lifecycle-data` y `research-backup`, y `check_archive.ps1`. Adaptador `AnchoredVersions` y reanudación con un segundo instrumento sintético de prueba |
| 024-C.16 (verificación independiente) | **A-2 satisfecho para R0/S0**, aceptado por el responsable. Hallazgo R-AC19-01 (V13 validado con la lista fija de S0 v0.2). Observaciones O-1 a O-4 |
| 024-C.16.1 (remediación) | V13 por versión y rechazo explícito (`UnsupportedInstrument`) de las estructuras no representables, en el validador, el resolvedor y el inventario de arranque |
| 024-C.16.2 (verificación independiente final) | **R-AC19-01 resuelto; procede el cierre técnico; sin bloqueantes.** Observaciones O-A a O-D |

## 4. Evidencia

### 4.1 Verificación independiente final (024-C.16.2)

| Comprobación | Resultado |
|---|---|
| Pruebas de HER-04 (`-k research`) | **51/51**, 93 subcasos, en Python 3.12.0 (venv) y 3.13.18 (`themis-api:test`) |
| `test_research_version_rules.py` | 9/9, 70 subcasos |
| MNE-08 | **167/167**, en 3.12 y 3.13 |
| Puerto frente al oráculo de MNE-08 (AC-14) | **433 filas**, 8 mutaciones, 2 huellas históricas reproducidas y 1 alteración detectada |
| `apps/api` completa | **66 aprobadas y 40 omitidas.** Las omitidas requieren la base del dominio A, que no se arrancó |
| Sondeo independiente | **45/45 casos**: códigos de V13 eliminados y añadidos, exclusividad de estados y de `none`, estados restringidos por la versión, cinco variantes no representables y ausencia de vuelta a S0 v0.2 |
| Mutaciones | **7/7 detectadas**: lista fija de V13; falta del rechazo en el validador, en el resolvedor o en el inventario; estados no excluyentes; `none` nunca excluyente; `submit()` sin los ítems de la versión |
| Integración AC-19 en PostgreSQL 17.12 | **13/13 pasos**, en un proyecto propio desechable: migración, aprovisionamiento, `BeforeRestart`, compuertas (con anclajes científicos se niega; con los de prueba abre), `storage-ready`, `AfterRestart`, `VersionRules` y las dos compuertas finales negadas. Además, la compuerta real se niega ante un instrumento de prueba no representable, con `UnsupportedInstrument`. `scan_logs.py`: 84 líneas sin patrones prohibidos |
| Ruff y mypy estricto | `ruff check` y `ruff format --check` sin errores; `mypy src tests` sin errores (81 archivos) |

### 4.2 Evidencia acreditada en actividades anteriores, no repetida en 024-C.16.2

| Comprobación | Resultado |
|---|---|
| A-2 (`check_archive.ps1`) | **36/36**, acreditado por la verificación independiente 024-C.16. El código de respaldo y restauración no cambió después |
| `check_postgres.py` / `check_postgres_extended.py` | 5/5 / 55/55 (024-C.15) |
| `check_gate.ps1` / `check_domain_separation.ps1` | 15/15 / 18/18 (024-C.15) |
| Negativas y fallos de restauración | 11 negativas y 4 fallos inyectados (024-C.12); 14 casos de fallo cerrado F01–F14 (024-C.15) |

## 5. Estado de los criterios (ADR-0021 con las sustituciones de ADR-0022)

Ninguna marca acredita PA-16, CP-12 ni B-07.

| Estado | Criterios |
|---|---|
| **Satisfechos para R0/S0** | AC-01 a AC-06, AC-08, AC-09, AC-11 [A-2], AC-12, AC-13, AC-14, AC-15, AC-16, **AC-19** (R-AC19-01 resuelto), AC-20, AC-21, AC-23 (AC22-01, AC22-05), AC22-02, AC22-03, AC22-04, AC22-06, AC22-08, AC-24, AC-27, N22-01 a N22-04, y las pruebas negativas 1 a 29 salvo la 9 y la 26 |
| **Satisfecho con precisión aceptada** | **AC-10**, con P-AC10-01 a P-AC10-03 aceptadas en esta acta (§6) |
| **Satisfecho con esta acta** | **AC-22**: rechazo del prefijo distinto de `SYN` y de `r1`, más las declaraciones de §1 |
| **Parciales** | AC-07 (`500 − C_g` verificado; el lote, en HER-05) · AC-18 (bitácora y registros de los clústeres verificados; la aplicación se traslada a HER-06) · AC-26 (compuerta y no reaparición verificadas [A-2]; el retiro extremo a extremo, en MNE-11) · V-05 (casos de `reject_invalid` y `record_event` verificados; la separación OpenAPI se traslada a HER-06) |
| **Condicionados a otro incremento** | HER-05: AC-07 (lote), AC22-09, prueba 26 y casilla de versión de CNT-13 · MNE-09: AC-25 y AC22-07 · MNE-11: retiro extremo a extremo (AC-26), prueba 30 y tratamiento de la huella de K02 de las respuestas retiradas |
| **Trasladados a HER-06** | AC-17, AC-18 en su parte de aplicación, prueba 9 y separación de esquemas OpenAPI (V-05). **Son condiciones de aceptación de HER-06, no criterios satisfechos** |

## 6. Decisiones del responsable (024-C.17)

| Decisión | Alcance |
|---|---|
| Aceptación del dictamen 024-C.16.2 y cierre técnico de HER-04 | Exclusivamente R0/S0 |
| **Aceptación de P-AC10-01 a P-AC10-03** ([precisión AC-10](HERMES-AC-10-PLPGSQL-PRECISION.md)) | Exclusivamente R0/S0. Rige como precisión interpretativa de ADR-0021 §6.1, §10 y AC-10, cuyo texto no se modifica. Conserva las cinco limitaciones de su §3 y el riesgo residual T15. Incorporar otra extensión, incluso *trusted*, requiere un ADR nuevo |
| Traslado a HER-06 de AC-17, AC-18 (aplicación), prueba 9 y separación OpenAPI | Condiciones de aceptación de HER-06 |
| Aceptación de O-1 a O-4 y O-A a O-D como no bloqueantes | Con los compromisos de §7 |

## 7. Observaciones aceptadas como no bloqueantes

| ID | Observación | Compromiso registrado |
|---|---|---|
| O-1 | Los nombres de los volúmenes de evidencia, del origen y de los destinos de `check_archive.ps1` están fijados, así que solo cabe una evidencia de A-2 por instalación de Docker | **Parametrizar los recursos de evidencia antes de HER-06 o MNE-11**, con valores por omisión iguales a los actuales y sin poder reinicializar evidencia ajena. Hasta entonces, toda reproducción usa nombres propios y no se borra evidencia anterior |
| O-2 | `check_archive.ps1` emite 36 comprobaciones, no 35 | Corregido en 024-C.16.1 |
| O-3 | `down -v` sin perfiles deja detenidos los auxiliares `gate` y `storage-ready` | Cosmético; sin cambio |
| O-4 | F13 recrea el volumen del diario a partir de una copia temporal | Comportamiento previsto por la prueba; sin cambio |
| O-A | `derive()` y `_others()` siguen fijados a S0 v0.2. El almacenamiento no los usa | **Revisarlos antes de analizar instrumentos con códigos nuevos** (MNE-09 o MNE-11) |
| O-B | `validate_record(items=…)` recorre las claves del mapeo, pero comprueba la estructura con `item.variable`. El resolvedor construye ambas de forma coherente | **Reforzar la coherencia del mapeo de variables** (rechazar claves distintas de `item.variable`) |
| O-C | En V13, todo código nuevo es acumulable y solo `none` es exclusivo, porque la carga canónica no declara otra exclusividad | **La convención se restringe a instrumentos sintéticos compatibles con las reglas existentes** y **debe revisarse antes de R1** o de cualquier instrumento no sintético |
| O-D | `test_research_restore_inputs.py` crea sus temporales dentro de `tests/`, de modo que con el árbol en solo lectura fallan 11 pruebas (con una copia escribible pasan todas) | **Mejorar el manejo de temporales en las pruebas** (directorio temporal del sistema) |
| — | `mypy --strict` sobre `scripts/research` muestra **cuatro errores preexistentes** en `check_postgres_extended.py` (líneas 566, 806, 807 y 1033). No los introdujo la remediación de R-AC19-01 | Corregirlos en el próximo cambio que toque ese script. No afectan a `mypy src tests` |

## 8. Limitaciones y riesgos residuales

1. **Solo verificación local.** Un único equipo con Docker Desktop, sin CI alojada ni réplica en TRABAJO.
2. **AC-10.** La comprobación de extensiones solo se hace en el arranque. Además:
   - `research_owner` puede crear extensiones *trusted* (T15);
   - el control no protege frente al superusuario de arranque;
   - no se inspeccionan `postgres` ni `template1`;
   - los servidores remotos y las publicaciones se verifican en la integración, no en la compuerta.
3. **Superusuario de arranque.** Las pruebas complementarias lo usan solo como accesorio de plazo, bloqueo y fallo.
4. **Inflado de contadores (V-03).** Puede sesgar las tasas descriptivas y las señales de duplicación. La garantía no cubre admisiones fabricadas por la vía normal.
5. **Huella de K02.** Tras reaplicar un retiro, la huella de K02 de la respuesta retirada se conserva en `admission.submission_keys`. Su tratamiento corresponde a MNE-11.
6. **Constancia de restauración.** `ops.restore_verification` solo existe en los destinos restaurados.
7. **Evidencia.** Solo cabe una evidencia de A-2 por instalación de Docker (O-1). Los destinos y proyectos de las rondas se conservan detenidos, sin datos reales.
8. **Convención de V13 y derivaciones.** Siguen las limitaciones O-A y O-C.
9. **Decisiones abiertas.** Siguen pendientes:
   - DH4-08 (D-24), PP-03 y PROP-CNT-03 (antes de HER-05);
   - DH4-02, DH4-03 y CNT-18 (antes de R1).

## 9. Integridad

- **Paquete verificado:** [manifiesto](HERMES-HER-04-IMPLEMENTATION-SHA256.txt) de 61 archivos, SHA-256 `0cc254c5e90df4a8f76034fb618e327bdc08b604a63eaf31ef28ad53bc741d29`. Se conserva sin cambios. Se versiona tal como se verificó en el commit `2a83dac9f646469825c1ed95338a41784c17be35` (padre `cbe2674`), en el que las 61 huellas coinciden.
- **Modificaciones documentales de cierre:** se registran por separado en el [manifiesto de cierre](HERMES-HER-04-CLOSURE-SHA256.txt), en un commit posterior. Seis archivos del paquete se actualizan en el cierre, de modo que en ese commit sus huellas difieren de las del paquete:

| Archivo | Huella en el paquete verificado |
|---|---|
| `AGENTS.md` | `6b0f83dc…bddb` |
| `docs/BACKLOG.md` | `c79a8f06…cc01` |
| `docs/TEST-PLAN.md` | `d5a7025a…a971` |
| `docs/THEMIS-SAD-v0.1.md` | `7fadd7ec…26fd` |
| `docs/SECURITY.md` | `93abaefc…4bb1` |
| `docs/TRACEABILITY-MATRIX.md` | `c3de8c0f…df8c` |

`docs/ROADMAP.md` no pertenece al paquete. Su versión anterior al cierre es la de `af97da5`, con huella `1fb5746b…6bb1`.

Este cierre no introduce cambios funcionales: no modifica código, migraciones, anclajes, fixtures, ADR, ERS ni documentos cerrados de MNE-05 a MNE-08.

## 10. Estado posterior y condiciones para continuar

- **HER-04 cerrado técnicamente para R0/S0.**
- **Siguiente incremento recomendado: HER-05**, previa resolución de PROP-CNT-03 y autorización expresa.
- **HER-06** sigue sin autorización; su aceptación incluye los traslados de §5 y requiere antes la parametrización O-1.
- **MNE-09 y MNE-11** siguen sin autorización. MNE-11 requiere antes la parametrización O-1, y MNE-09 la revisión O-A.
- PA-16 sigue sin acreditar, RF-42 parcial y el instrumento sin congelar para R1. R1 no está autorizado. Puertas B y B-R cerradas.

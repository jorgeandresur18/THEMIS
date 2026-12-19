# MNE-09: registro de implementación (R0/S0)

- **Autorización:** PROMPT 024-E.3 §7 (alcance del BACKLOG). Decisiones del responsable: implementación completa de una vez, supresión complementaria «menor celda compañera», JSON canónico con vista Markdown y SHA-256.
- **Diseño:** [ADR-0024](adr/0024-analisis-descriptivo-instantaneas-supresion.md), *Propuesto*.
- **Estado:** implementado en la rama `work/mne-09-r0`, **sin integrar en `main` ni cerrar**. Pendiente de verificación independiente y aceptación.
- **Ámbito:** solo datos sintéticos y perfiles científicos desechables. Sin cambios en DEV ni DEMO, sin dependencias nuevas, ninguna ruta de `api` ni `web`. R1, MNE-10 y MNE-11 no autorizados; Puertas B y B-R cerradas.

## 1. Cambios

| Área | Archivos |
|---|---|
| Motor de análisis | `apps/api/src/themis/research/analysis/` (`snapshot`, `tables`, `disclosure`, `report`) |
| O-A | `apps/api/src/themis/research/domain/rules.py`: `derive()` y `_others()` usan los ítems de la versión congelada; `require_derivable()` |
| Migración | `apps/api/research_migrations/versions/r0003_snapshots.py` y `r0003_snapshots/01_snapshots.sql`; `SCHEMA_REVISION = "r0003_snapshots"` |
| Adaptadores | `apps/api/src/themis/research/storage/snapshots.py` (`SnapshotFreezer` del operador; `SnapshotReader` del analista, REPEATABLE READ y solo lectura) |
| Rol de análisis | `infra/postgres/init-research.sh` (valores por defecto en clústeres nuevos); `scripts/research/add_analyst_defaults.sql` (clústeres existentes) |
| Comando local | `scripts/research/analyse_snapshot.py` (`freeze`, `analyse`); servicios `research-freeze` y `research-analyse` (perfil `analysis`) en `compose.integration.yaml`; salidas en `scripts/research/analysis-out/` (ignorado por Git) |
| Pruebas | `apps/api/tests/test_research_analysis.py`, regla nueva en `test_research_architecture.py`; `scripts/research/check_analysis.py`, `check_snapshots.py` (perfil `integration-snapshots`) |
| Arneses ampliados | `check_postgres_extended.py` (matrices de funciones y tablas de `r0003`, columnas AC-09; sesión del analista sin solo lectura para evaluar privilegios), `check_gate.ps1` (T10 con `r0003`, T10b con la cabeza anterior), `check_batches.py`, `check_history.ps1` (`-E1Revision r0002_batch_intake`) |

## 2. Verificación (CASA, 19-12-2026)

**Estática y unitaria**, en el anfitrión (Python 3.12) y en la imagen de referencia `themis-api:testher06` (Python 3.13), con red desactivada:
- Ruff y formato sin hallazgos; mypy estricto sin errores (104 archivos).
- pytest: 158 aprobadas, 40 omitidas (requieren PostgreSQL).
- `check_analysis.py`: conforme con los oráculos de MNE-08 en 44 grupos de comprobaciones. Huellas idénticas en ambas versiones de Python con la instantánea de referencia (`b4825fda…7100e9`):
  - JSON `ecdc09ea7f37ed10b881064f62287f0389af08b27c2b0d1a4dbf91aa989c6d39`;
  - Markdown `1e2220ed49b52f3cd659e6b7fc3240397f8abb4c74275856aa134a60e94831d3`.

**PostgreSQL 17.12** (`postgres:17-alpine@sha256:69bacad2…`), proyectos desechables `themis-research-mne09-r2-a` y `-b`, retirados al terminar:

| Paso | Resultado |
|---|---|
| Migración y aprovisionamiento | Correctos en ambos proyectos |
| `check_postgres.py` (integración) | 5 pruebas, OK |
| `check_postgres_extended.py` | 55 pruebas, OK |
| `check_gate.ps1` | T01 a T15 y T10b, 0 fallos |
| `check_batches.py` | 24 pruebas, OK |
| `check_snapshots.py` | 9 pruebas, OK |
| `research-analyse` sobre `SYN-SNAP-REF-M09` | Salida escrita: JSON `9403d1e8…ba61638`, Markdown `c0096a74…f043d4b` (difieren de la referencia solo por el código y las fechas de la instantánea; `check_snapshots` test 05 verifica que el documento coincide con el de la referencia) |
| Segundo análisis con el mismo código | Rechazado (sin sobrescritura); sin salida |
| Congelar una campaña abierta | Rechazado; sin salida |
| Analizar una instantánea inexistente | Rechazado; sin salida |

**Historia y respaldos:**
- `check_history.ps1 -E1Commit 8e8b4b2 -E1Revision r0002_batch_intake` (prefijo `themis-research-prh-m09`): PRH-0 a PRH-7 correctos, 0 fallos. El primer intento falló en PRH-4 porque el clúster `r0002` carecía de los valores por defecto del analista; se corrigió con `add_analyst_defaults.sql`.
- `check_archive.ps1` como regresión (proyecto `themis-research-mne09-arch`, entorno `SYN-CASA-MNE09`): 0 fallos.

Inventario de volúmenes: 70 antes y después de cada ejecución, sin contenedores residuales.

## 3. Resultado sobre el lote de referencia (sustituido en §4)

Con el commit `2bc5f1a`: 404 filas admitidas (29 duplicados de 433); 1 611 de 2 163 celdas suprimidas, 1 047 de ellas primarias; T-12, T-13, SA-01 y SA-02 omitidas; N_val publicado.

Las huellas de §2 (`ecdc09ea…`, `1e2220ed…`) correspondían a la referencia **en memoria** de 433 filas, no al lote de 404 (precisión de 024-E.4). Esas cifras y huellas quedan sustituidas por las de §4.

## 4. Correcciones de 024-E.5 (dictamen 024-E.4)

**Defectos corregidos**

| Defecto | Corrección | Prueba |
|---|---|---|
| DB-1 (bloqueante) | `snapshot.freeze` escribe las filas ordenadas por `sort_key` | `check_snapshots.py` test 03: ρ(clave) = 1,0000; ρ(llegada) = −0,0762 (era 0,995); 1 fila en la misma posición; `xmin` único |
| DB-2 | Lectores exactos de la sal en el SQL, las pruebas, ADR-0024, DATA-MODEL y SECURITY | test 03: `has_table_privilege` solo para `research_backup` y `research_migrator` entre los roles de acceso |
| DB-3 | `_write_all_or_nothing`: creación exclusiva y borrado de lo creado si algo falla | Fallo simulado de la segunda escritura: el primer archivo no queda; un archivo existente no se toca |
| SDC-1 (bloqueante) | Relación CNT-06 = N_val + CNT-10 por versión y en total | `test_counter_invariants_are_registered_relations` |
| SDC-2 (bloqueante) | Cada recuento conserva sus filas; los recuentos sobre las mismas filas se registran como iguales | `test_counts_over_the_same_rows_are_registered_and_share_their_fate` (CD-3 V = T-03) |
| SDC-3 (bloqueante) | Supresión antes que «n.c.» | `test_a_suppressed_null_base_is_shown_as_suppressed_not_as_not_calculable` (categoría vacía) |
| SDC-4 | CNT-01 = Σ CNT-01c registrada cuando se cumple | Prueba unitaria de contadores y variante de dos canales |
| SDC-5 y cifras | Documentales (ADR-0024 D9-04 y Consecuencias; este registro) | — |

**Cambios en la auditoría** (ADR-0024 D9-03)
- Dos pasadas: con identidades, exceptuando solo las celdas fijadas por las relaciones solas, que son ceros por definición; y solo con las relaciones explícitas, sin excepciones.
- A igual recuento, la compañera es la celda presente en menos relaciones.

**Verificador independiente** `scripts/research/check_disclosure.py`
- **Resultado:** sin fugas en la referencia ni en las variantes (retiros CNT-10 = 3, categoría vacía V03 = act_g11, dos canales).
- **Prueba de mutación**, revirtiendo en memoria cada corrección:
  - detecta SDC-2, SDC-3 y SDC-4;
  - SDC-1 no es observable porque N_val está siempre suprimido (F-01), y la cubre la prueba unitaria.

**F-01** (aceptado en 024-E.4 como limitación provisional exclusivamente para R0/S0)
- Con la identidad N_apl(CD-1) = N_val, la regla de compañera suprime N_val en toda salida.
- El responsable trasladó a MNE-10 los ceros estructurales, la supresión excesiva, la protección frente a la reconstrucción mediante totales, intervalos y tablas relacionadas, y PA-23.

**Cifras y huellas vigentes**
- Referencia en memoria (433 filas):
  - JSON `c1919fe6112ba329ded254007f5aed95b863a78b8fab4ae5d16a70951aaa88b2`;
  - Markdown `6e778e9da0151eab11e8d6e6811db71d1172edc7410eaa08738181243134f6a4`;
  - idénticas en Python 3.12 y 3.13;
  - 1 833 de 2 165 celdas suprimidas, 1 009 de ellas primarias.
- Lote admitido en PostgreSQL 17.12 (404 filas, `SYN-SNAP-REF-M09`):
  - 1 843 de 2 163 celdas suprimidas, 1 047 de ellas primarias;
  - 411 fijadas por las relaciones;
  - T-12, T-13, SA-01 y SA-02 omitidas;
  - N_val suprimido.

**Regresiones** (proyectos desechables nuevos, retirados al terminar; 70 volúmenes antes y después)

| Comprobación | Resultado |
|---|---|
| Anfitrión e imagen `themis-api:testher06` | Ruff, formato y mypy sin hallazgos; pytest 161 aprobadas, 40 omitidas |
| `check_analysis.py` | 44 grupos, conforme |
| `check_disclosure.py` | Conforme |
| `check_postgres.py` | 5 pruebas, OK |
| `check_postgres_extended.py` | 55 pruebas, OK |
| `check_gate.ps1` | 0 fallos |
| `check_batches.py` | 24 pruebas, OK |
| `check_snapshots.py` | 9 pruebas, OK |
| Análisis y sus tres negativas | Correcto; las tres negativas, sin salida |
| `check_history.ps1 -E1Revision r0002_batch_intake` | PRH-0 a PRH-7, 0 fallos |
| `check_archive.ps1` | 0 fallos |

## 5. Pendiente

- Verificación focalizada de 024-E.5 y aceptación de ADR-0024.
- MNE-10: F-01 (ceros estructurales y supresión excesiva), protección frente a la reconstrucción mediante totales, intervalos y tablas relacionadas, y PA-23.
- MNE-11: D-19, la exclusión de retiros en `snapshot.freeze` (y la comprobación de funciones en `withdrawal`).
- No bloqueante: la comparación PRH-5 cubre `snapshot.rows`, no sales, cabeceras, versiones ni contadores.
- La huella del preregistro corresponde al borrador v0.1.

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

## 3. Resultado sobre el lote de referencia

- 404 filas admitidas (29 duplicados de 433).
- 1 611 de 2 163 celdas suprimidas: 1 047 primarias, el resto complementarias.
- T-12, T-13, SA-01 y SA-02 se omiten por la regla de todo o nada.
- N_val y las bases principales se publican.

**Hallazgo F-01 (para decisión del responsable):** los ceros son primarios según la regla 2 de §15.2, y eso obliga a suprimir totales grandes. Por ejemplo, NAp(CD-1) = 0 arrastra N_apl(CD-1) = 404. El protocolo no distingue los ceros estructurales. No se relajó la regla. Se propone resolverlo en MNE-10, junto con PA-23.

## 4. Pendiente

- Verificación independiente de la rama y aceptación de ADR-0024.
- Decisión sobre F-01.
- PA-23 (divulgación de atributos) y la auditoría por intervalos (MNE-10).
- D-19 y la exclusión de retiros en `snapshot.freeze` (MNE-11).
- La huella del preregistro corresponde al borrador v0.1.

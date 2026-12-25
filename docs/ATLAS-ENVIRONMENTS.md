# ATLAS — Entornos y gobierno de migraciones

**PROMPT 023-A · corrige A-04 y B-01 de la auditoría HEPHAESTUS (PROMPT 022).** Rige la operación local de DEV, DEMO y TEST. No modifica la ERS ni los documentos aprobados.

**024-C.10 · perfil científico en preparación.** `scripts/research/compose.yaml` declara el proyecto fijo `themis-research-test`, clúster PostgreSQL 17 con la imagen fijada y sin descarga automática, volumen y red interna propios y sin puertos publicados. `infra/postgres/init-research.sh` inicializa roles exclusivos del clúster y restringe `PUBLIC`. Las variables `RESEARCH_DB_*_PASSWORD` deben ser desechables, diferentes entre sí y de las del dominio A; ninguna se versiona. El perfil todavía no tiene migración ni proceso científico y no fue arrancado en este equipo. No forma parte de DEV, DEMO ni del procedimiento de migración del dominio A.

**024-C.12 · perfil científico ejecutado en CASA:** se arrancaron `themis-research-test` y destinos de restauración `themis-research-restore-*`, con `COMPOSE_PROJECT_NAME` propio, `network_mode: none`, sin acceso de aplicación y detenidos al terminar. Su único proceso de migración es `research-migrate` (Alembic independiente, revisión `r0001_scientific_storage`). DEV y DEMO no se arrancaron ni modificaron. El volumen del perfil de prueba es desechable y puede eliminarse con `docker compose -f scripts/research/compose.yaml down -v`; esta excepción no se aplica a DEV ni a DEMO.

**024-C.15 · evidencia científica:**
- El diario y los respaldos del dominio B viven en los volúmenes externos `themis-research-lifecycle-data` y `themis-research-backup`. Los crea solo `scripts/research/archive.py init` (con etiqueta `themis.domain=research`), sobreviven a `down -v` del perfil y se eliminan solo de forma explícita con `docker volume rm`, una operación propia del perfil desechable.
- La restauración se ejecuta en proyectos `themis-research-restore-*` sin red.
- `check_archive.ps1` termina con `down -v` del proyecto `themis-research-test`.
- La prueba de reanudación usa el proyecto `themis-research-resume`.

**024-D.6 · HER-05 (en curso):**
- Los nombres de evidencia, origen, destinos y entorno son parámetros de `archive.py` y de los scripts `check_*.ps1`, con los valores de HER-04 por omisión (O-1).
- `check_archive.ps1` aborta antes de actuar si un recurso que crearía ya existe, y ya no tiene `-ResetEvidence`.
- Las reproducciones usan nombres propios (`themis-research-h05*`, `themis-research-prh-*`) y no inician, modifican ni eliminan evidencias de HER-04 (inventario de solo lectura con `inventory_evidence.ps1`).
- Secretos desechables nuevos: `RESEARCH_DB_IMPORTER_PASSWORD` y `RESEARCH_RESTORE_IMPORTER_PASSWORD`.
- El entorno compatible con `r0001` es el commit E1 (`c7b9bc4`) con la imagen PostgreSQL fijada y `themis-api:test`, etiquetada además como `themis-api:her04-r0`.
- DEV y DEMO no cambian. Véase el [registro de implementación](HERMES-HER-05-IMPLEMENTATION.md).

## 1. Estado de referencia

| Elemento | Valor |
|---|---|
| Cabeza Alembic del código (`main`) | `0011_temporal_attribution` (PROMPT 023-B) |
| Cabeza Alembic de la rama `work/her-07-design` | `0012_ued_directory` (HER-09, sin integrar en `main`). Solo se ha aplicado en perfiles desechables (`scripts/test-ued.ps1`); nunca en DEV ni en DEMO sin autorización expresa |
| DEV habitual (`themis-dev`, puerto 3000) | `0008_case_periods`, verificado el 2026-12-14 sin arrancar `migrate`, `api` ni `web`. Imagen `themis-api:prompt013` / `themis-web:prompt013` |
| DEMO habitual (`themis-demo`, puerto 3010) | `0008_case_periods`, verificado igual que DEV |
| Política de reinicio de contenedores | `no` (ningún contenedor habitual se reinicia solo al abrir Docker) |

La cabeza del código y la revisión efectiva de un entorno son cosas distintas. Un entorno habitual solo cambia de revisión mediante el procedimiento autorizado del §4.

## 2. Mecanismos de protección

1. **Revisión e imagen declaradas por entorno.** Cada archivo de entorno debe declarar `THEMIS_SCHEMA_REVISION` y `THEMIS_IMAGE_TAG`. Compose rechaza el arranque si faltan. Las imágenes son `themis-api:<tag>` y `themis-web:<tag>`; TEST usa etiquetas `test*` y nunca las de DEV o DEMO.
2. **`schema-gate` independiente de la imagen.** Antes de `migrate`, un contenedor con la imagen oficial de PostgreSQL compara la revisión real con la declarada. Solo continúa si coinciden o si la base está vacía. Nunca migra.
3. **Arranque sin migraciones.** `operator startup` (código desde 0010+): exige que la cabeza de la imagen sea igual a la revisión declarada. Instala una base **vacía** hasta esa revisión, inicializa el registro de DIK-12 y, en cualquier otro caso, falla sin tocar la base. Las imágenes anteriores (0008) solo podían «actualizar» a su propia cabeza, que coincide con la base declarada, y `schema-gate` cubre el resto.
4. **Autorización en Alembic.** En una base con tablas, `upgrade`, `downgrade` y `stamp` exigen `THEMIS_AUTHORIZED_MIGRATION=<comando>:<revisión>` idéntico al comando ejecutado (`migrations/env.py`). Las degradaciones nunca son automáticas. La restauración de un respaldo de otra revisión deja la instalación cerrada salvo autorización explícita.
5. **Recursos separados.** Proyecto Compose, volúmenes, redes y credenciales distintos para DEV (`themis-dev`), DEMO (`themis-demo`) y cada TEST (`themis-dike-test-<hex>`). Las credenciales de TEST se generan en `.verify/` (ignorado por Git) y se borran al terminar.

Ninguna barrera depende solo de la etiqueta de imagen.

## 3. Condiciones para levantar DEV o DEMO

```powershell
python -B scripts/check-local.py status        # no arranca nada; informa cabezas y revisiones
docker compose --env-file .env.dev up --wait --wait-timeout 180
docker compose --env-file .env.demo up --wait --wait-timeout 180
python -B scripts/check-local.py
```

Requisitos: `.env.<perfil>` declara la revisión real y una imagen cuya cabeza coincide (hoy: `0008_case_periods` y `prompt013`). No usar `--build` en un entorno habitual: construir con otra etiqueta y migrar por el §4. Nunca ejecutar `docker compose down -v` sobre DEV o DEMO.

## 4. Migración autorizada de un entorno persistente

Requiere autorización expresa del responsable para ese entorno y revisión.

1. Construir la imagen nueva con una etiqueta nueva (`docker build -t themis-api:<tag> apps/api`, ídem web) y comprobar `docker run --rm --network none themis-api:<tag> alembic heads`.
2. Detener `api` y `web` (`docker compose --env-file .env.dev stop api web`); `db` puede seguir activa.
3. Ejecutar:
   ```powershell
   python -B scripts/lifecycle.py dev upgrade --target <revisión> --image-tag <tag> --confirm-upgrade
   ```
   El comando rechaza servicios activos, una base distinta de la declarada o una imagen cuya cabeza no sea el objetivo. Hace un respaldo DIK-12, verifica su SHA-256 y solo entonces aplica `alembic upgrade <revisión>` con la autorización explícita. Comprueba la revisión resultante.
4. Declarar en `.env.dev` la nueva `THEMIS_SCHEMA_REVISION` y `THEMIS_IMAGE_TAG`, arrancar y ejecutar `check-local.py`.

**Recuperación.** Si la migración falla, PostgreSQL revierte la transacción y la base conserva la revisión anterior. Para revertir una migración completada: detener `api`/`web`, ejecutar la degradación autorizada con la imagen nueva (`docker compose --env-file .env.dev run --rm --no-deps -e THEMIS_AUTHORIZED_MIGRATION=downgrade:<anterior> migrate alembic downgrade <anterior>`), volver a declarar la revisión e imagen anteriores y arrancar. La degradación descarta lo que la revisión deshecha añadió: **tablas y también columnas nuevas**. En el caso de `0011_temporal_attribution`, si se degrada a `0010` se pierden sin aviso los estados temporales y de atribución de evidencias (`observed_state`, `issued_state`, `validity_state`, `validity`, `observation_of`, `emission_of`, `change_kind`, `recorded_by`, `checked_at`, `approval_id`), la regla de vigencia del catálogo y la tabla `casework_employer_history`. Si existen períodos o evidencias con fechas fuera del catálogo de `0010`, la degradación **se rechaza** sin cambios (corrección de N-03, PROMPT 024-A.1).

En ese caso, o cuando la información anterior deba conservarse, la única vía prevista es restaurar el respaldo verificado del paso 3 con `scripts/lifecycle.py ... restore` **en una base vacía o desechable de la misma revisión que el respaldo**, y no sobre la base ya migrada. **Esta restauración todavía no está probada** (N-03 sigue abierto): debe ensayarse en un proyecto desechable antes de migrar cualquier entorno habitual. Restaurar sobre una base ya migrada no elimina las tablas nuevas y no debe usarse como vía de recuperación.

## 5. Pruebas desechables

```powershell
& .\scripts\test-dike.ps1 -Build        # construye themis-*:test (requiere red la primera vez)
& .\scripts\test-dike.ps1 -Http         # usa themis-*:test existentes
```

Las verificaciones de A-04 (arranque sin migrar, `schema-gate`, autorización de Alembic, migración con respaldo y recuperación) se repiten con `python -B scripts/check-environments.py` sobre un proyecto desechable.

Desde `0011`, las escrituras del registro de reglas requieren el login dedicado `themis_rules`, provisto por el administrador local igual que los roles de evidencia (`infra/postgres/rules-role-grants.sql`); `test-dike.ps1` lo crea solo en sus bases desechables.

El script rechaza etiquetas que no empiecen por `test` o que coincidan con un entorno habitual. Crea un proyecto y credenciales propias, migra solo dentro de él con autorización explícita y elimina proyecto, volúmenes y archivos de entorno al terminar. En Windows PowerShell 5.1 no redirigir su salida de error (`2>&1`, `*>`): convierte los avisos de Docker en errores terminales.

La batería de pytest se ejecuta en la imagen de prueba, pero con el repositorio montado en solo lectura en `/src` (D-01, 024-F.13). Varias pruebas del dominio B leen `docs/` y `packages/contracts/`, que la imagen no contiene. Por eso el código probado es el del árbol de trabajo, no el copiado en la imagen: la imagen solo aporta Python y las dependencias fijadas. Para no omitir ninguna prueba, el árbol debe estar en el commit que se quiere verificar.

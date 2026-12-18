# THEMIS — Procedimiento de verificación de HER-05 en CASA (PostgreSQL 17.12)

- **Estado:** procedimiento definitivo preparado en 024-D.6.1. **No ejecutado.** Lo autoriza 024-D.6 para la rama `work/her-05-r0`. No integra nada en `main`.
- **Ámbito:** perfiles científicos desechables con datos SINTÉTICOS `SYN`. **No se tocan DEV, DEMO ni recursos del dominio A**, y **no se inician, modifican ni eliminan las evidencias de HER-04**. Puertas B y B-R cerradas.
- **Regla de parada:** ante cualquier `FAIL`, error o diferencia de inventario, **se detiene la secuencia** sin borrar ni rehacer recursos y se informa. No se corrige evidencia a mano.

Todas las órdenes son de PowerShell y se ejecutan desde la raíz del repositorio en CASA.

## 0. Preparación

```powershell
git fetch origin
git switch work/her-05-r0
git merge --ff-only origin/work/her-05-r0
git log --oneline -4          # debe mostrar el commit de 024-D.6.1, 664a850 y c7b9bc4
git status --short            # vacío
```

1. **Verificar los manifiestos** de la rama sobre el contenido versionado: `docs/HERMES-HER-05-IMPLEMENTATION-SHA256.txt` (todas sus entradas) y `docs/HERMES-HER-05-REVIEW-SHA256.txt` (3/3), con el mismo método de 024-D.1, es decir, `git cat-file blob` más `Get-FileHash`.
2. Imágenes locales: `postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67` y `themis-api:test`, ambas con `pull_policy: never`.
3. Entorno local de CASA: `apps/api/.venv` con Python 3.12.0, el de HER-04.

## 1. Conservación del entorno compatible con `r0001`

```powershell
docker tag themis-api:test themis-api:her04-r0
docker image inspect themis-api:test themis-api:her04-r0 postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67 --format '{{.Id}}'
(Get-FileHash -Algorithm SHA256 apps/api/uv.lock).Hash
```

Registrar los tres identificadores y la huella de `uv.lock`. No se reconstruye ninguna imagen (IMP-06).

## 2. Confirmación de T-03 antes de ejecutar `r0002` (obligatoria)

```powershell
Select-String -Path apps/api/research_migrations/versions/r0002_batch_intake/01_batches.sql -Pattern 'themis_research_restore'
Select-String -Path apps/api/src/themis/research/lifecycle/pg_archive.py -Pattern "research_importer', datname, 'CONNECT'"
Select-String -Path scripts/research/check_archive.ps1 -Pattern "research_importer') AND has_database_privilege"
```

- La primera orden **no debe devolver nada**.
- Las otras dos deben devolver una línea cada una.
- Si no se cumple, **no se ejecuta `r0002`**.

## 3. Inventario inicial de evidencias (H5-17)

```powershell
$out = Join-Path $env:USERPROFILE 'themis-her05-evidence'
New-Item -ItemType Directory -Path $out | Out-Null      # fuera del repositorio; debe ser nuevo
& scripts/research/inventory_evidence.ps1 -Output "$out/before.txt" -ExcludePrefix themis-research-h05,themis-research-prh
```

## 4. Secretos desechables (solo en el proceso, nunca en disco)

```powershell
foreach ($role in 'ADMIN','MIGRATOR','APP','OPERATOR','APPROVER','ANALYST','BACKUP','IMPORTER') {
    [Environment]::SetEnvironmentVariable("RESEARCH_DB_${role}_PASSWORD", [guid]::NewGuid().ToString('N'), 'Process')
    [Environment]::SetEnvironmentVariable("RESEARCH_RESTORE_${role}_PASSWORD", [guid]::NewGuid().ToString('N'), 'Process')
}
```

Repetir este paso en cada sesión de PowerShell nueva. `check_history.ps1` (paso 7) genera los suyos.

## 5. Etapa E1: A-2 con nombres propios, sobre `r0001`

```powershell
$e1 = Join-Path ([IO.Path]::GetTempPath()) ('themis-e1-' + [guid]::NewGuid().ToString('N').Substring(0,8))
New-Item -ItemType Directory -Path $e1 | Out-Null
git archive --format=tar -o "$e1.tar" c7b9bc4; tar -xf "$e1.tar" -C $e1
# The export has no virtual environment: use the repository one (same dependencies, IMP-06).
$env:PATH = (Resolve-Path apps/api/.venv/Scripts).Path + ';' + $env:PATH
Push-Location $e1
$f = @('-p','themis-research-h05e1-src','-f','scripts/research/compose.yaml','-f','scripts/research/compose.integration.yaml')
docker compose @f up -d --wait research-db
docker compose @f --profile migration run --rm --no-deps research-migrate
docker compose @f --profile provision run --rm --no-deps research-provision
docker compose @f --profile integration run --rm research-integration
docker compose @f --profile integration-extended run --rm research-integration-extended
& scripts/research/check_archive.ps1 -Source themis-research-h05e1-src -Environment SYN-CASA-H05E1 `
    -LifecycleVolume themis-research-h05e1-journal -BackupVolume themis-research-h05e1-backup `
    -TargetPrefix themis-research-h05e1-restore
Pop-Location
```

- **Esperado:** `PREFLIGHT: OK`, 36 comprobaciones `OK` y `failures=0`.
- El script elimina con `down -v` solo el origen `themis-research-h05e1-src`.

## 6. Etapa E2: `r0002` y regresión completa

```powershell
$f = @('-p','themis-research-h05e2-src','-f','scripts/research/compose.yaml','-f','scripts/research/compose.integration.yaml')
docker compose @f up -d --wait research-db
docker compose @f --profile migration run --rm --no-deps research-migrate          # r0001 -> r0002
docker compose @f --profile provision run --rm --no-deps research-provision
docker compose @f --profile integration run --rm research-integration             # check_postgres.py
docker compose @f --profile integration-extended run --rm research-integration-extended
docker compose @f --profile integration-batches run --rm research-integration-batches  # check_batches.py
& scripts/research/check_gate.ps1 -Project themis-research-h05e2-src
& scripts/research/check_domain_separation.ps1 -ResearchProject themis-research-h05e2-src
docker logs themis-research-h05e2-src-research-db-1 2>&1 | & apps/api/.venv/Scripts/python.exe -B scripts/research/scan_logs.py
& scripts/research/check_archive.ps1 -Source themis-research-h05e2-src -Environment SYN-CASA-H05E2 `
    -LifecycleVolume themis-research-h05e2-journal -BackupVolume themis-research-h05e2-backup `
    -TargetPrefix themis-research-h05e2-restore
```

**Esperado:**
- **Migración:** termina sin error. Si falla por la falta del rol, se detiene la secuencia, porque el arranque de E2 sí crea el rol.
- **`check_postgres.py` y `check_postgres_extended.py`:** todo `OK`, con la matriz de privilegios y la lista de columnas ampliadas.
- **`check_batches.py`:** todas las pruebas `OK`. En particular:
  - SYN-C4-44, la guarda de una decisión por transacción;
  - SYN-C4-31, LIM-01;
  - SYN-C4-52, `lock_timeout`;
  - SYN-C4-REF, la decisión 433/404/29 y la huella de oro.
- **`check_gate.ps1`:** todo `OK`, con T10 usando `r9999_unexpected`.
- **`check_domain_separation.ps1`:** todo `OK`, incluido el importador.
- **`scan_logs.py`:** sin patrones prohibidos.
- **`check_archive.ps1`:** 36 `OK`, con paridad de `batches` y de la bitácora por acción.
- El orden importa: `check_archive.ps1` va al final porque elimina el origen.

**Si SYN-C4-44 falla** porque PostgreSQL no admite la tabla temporal dentro de `admit_batch`, se detiene la secuencia y se informa. El mecanismo debe sustituirse antes del cierre (ADR-0023 §5.4).

## 7. Recuperación histórica (PRH, B-04)

```powershell
& scripts/research/check_history.ps1 -E1Commit c7b9bc4
```

- **Esperado:** de PRH-0 a PRH-6 `OK`, PRH-7 `OK` (o «skipped» si no existe el volumen de HER-04) y `failures=0`.
- **PRH-7 acredita solo la integridad** de los respaldos de HER-04, no su recuperación (T-11).

## 8. Inventario final (H5-17)

```powershell
& scripts/research/inventory_evidence.ps1 -Output "$out/after.txt" -ExcludePrefix themis-research-h05,themis-research-prh -Compare "$out/before.txt"
```

- **Esperado:** `H5-17: existing evidence unchanged: OK`.

## 9. Regresión en Python 3.12 (H5-12, H5-13)

```powershell
Push-Location apps/api; .venv/Scripts/python.exe -B -m pytest -q -k research; Pop-Location
apps/api/.venv/Scripts/python.exe -I -B scripts/research/build_reference_batch.py
```

- **Esperado:** las mismas pruebas aprobadas que en TRABAJO (89 en `-k research`), y la transformación T terminada con éxito y la misma huella de oro, `9bffd2912a92d9e1590d29cd27700ce27a746b1d595beadd60ea102fc2d9b8b9`.

## 10. Registro y relevo

1. Anotar en un **documento nuevo** `docs/HERMES-HER-05-CASA-INTEGRATION.md` los identificadores del paso 1, las salidas resumidas de los pasos 5 a 9 y cualquier defecto encontrado.
2. Detener los proyectos `themis-research-h05*` y `themis-research-prh-*` que sigan en marcha y conservarlos detenidos, sin `down -v`.
3. Hacer commit y push normal solo en `work/her-05-r0`.
4. Solicitar la verificación independiente final (H5-16). El acta de cierre requiere además el cotejo de R-01 y R-02 y la aceptación del complemento y de ADR-0023.

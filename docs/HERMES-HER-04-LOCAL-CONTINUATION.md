# HER-04 · continuación local del WIP para CASA

> **024-C.12:** este procedimiento se ejecutó en CASA. Los resultados, los defectos corregidos (D-01 a D-05) y el estado de cada criterio están en el [registro de integración](HERMES-HER-04-CASA-INTEGRATION.md). Las tablas siguientes conservan el estado del relevo 024-C.11-C. **024-C.15:** los parámetros `--journal`, `--dump` y `--manifest` de la sección 3 ya no existen. El diario y los respaldos viven en los volúmenes de `compose.archive.yaml`; véase la reproducción del registro de integración.

**Base:** `work/her-04-r0` en `d39244db423a6f4a8ffb9ebcc9eb4755aac4ac4c`. Continuación local 024-C.11-A y 024-C.11-B, R0/S0. El conjunto no está operativo, cerrado ni publicado. Las decisiones vigentes siguen en el [acta 024-C.10](HERMES-ADR-0022-ACCEPTANCE.md).

| Área | Código incorporado | Verificación pendiente |
|---|---|---|
| Migraciones y permisos | Entorno Alembic independiente; guardas de base, usuario, propietario y versión del servidor; migración inicial y restricciones de rol | Revisar el SQL y ejecutar la migración únicamente en un clúster desechable tras la autorización correspondiente. AC-10 sigue abierto: el código usa el lenguaje de fábrica `plpgsql` y no instala extensiones; queda por resolver la interpretación del inventario de extensiones. |
| Versionado | Inventario determinista con dos algoritmos, dos diccionarios ejecutables, catálogo y consentimiento de prueba, e instrumentos v0.1 y v0.2. Aprovisionamiento reintentable por roles distintos y registro histórico de códigos retirados. Compuerta de solo lectura con cotejo de huellas, referencias, ciclo de vida y códigos retirados, como dependencia de la comprobación de arranque del almacenamiento desechable | Ejecutar y verificar aprovisionamiento y reintento en PostgreSQL. Probar alteraciones de contenido, relaciones y estado y confirmar que bloquean el arranque. El consentimiento de prueba no sustituye ningún texto científico aprobado. |
| Admisión y contadores | Bloqueo por campaña, hora posterior al bloqueo, matriz compartida, almacenamiento de K02 solo al admitir, casilla residual con unicidad, roles operativos y adaptador SQLAlchemy. Q01 determinista; Q02 sin valor hasta metodología aplicable | Validar la precedencia y las transiciones en PostgreSQL 17, conteos al vencer el plazo y al llegar a 500, confidencialidad y reversión ante fallos. El validador de valores admite solo el instrumento S0 v0.2 portado. |
| Respaldo/restauración | `pg_dump` lógico con rol de respaldo y manifiesto; `pg_restore` transaccional hacia clúster sin red ni acceso de aplicación. Cotejo de identidad, huella, cadena y cabeza del diario bajo custodia; reaplicación idempotente de intenciones y verificación de ausencia antes de registrar éxito. Nunca habilita tráfico al destino | Probar respaldo y restauración reales con un diario en almacenamiento separado. Simular truncamiento, corrupción y fallo de reaplicación y verificar que no haya constancia de éxito ni acceso de aplicación. El retiro extremo a extremo queda en MNE-11. |

## Evidencia local

- Regresión de MNE-08: **167/167**. Pruebas unitarias de HER-04: **24/24** (incluyen inventario y clientes PostgreSQL simulados). Puerto: **433 filas, ocho variantes mutadas, dos huellas históricas reproducidas y una alteración detectada**.
- Se usó el Python 3.15 disponible, fuera del rango de la API. Se comprobó también sintaxis Python con la gramática 3.12. No hay respaldo de ejecución en Python 3.12/3.13 en este equipo.
- No se ejecutaron las migraciones, el SQL, el arranque Compose ni los clientes PostgreSQL. `scripts/research/check_postgres.py` prepara precedencia, casilla residual, concurrencia (duplicados y último cupo), denegación de privilegios y recorrido del adaptador SQLAlchemy sobre inventario aprovisionado.

## Procedimiento de integración en CASA (solo tras autorización de ejecución)

1. Verificar el [manifiesto de implementación](HERMES-HER-04-IMPLEMENTATION-SHA256.txt), disponer localmente de `themis-api:test` (Python 3.12/3.13 y dependencias fijadas) y de la imagen PostgreSQL 17 fijada. Desde la raíz, definir secretos desechables y distintos por rol en el entorno autorizado. No usar los de DEV/DEMO. En PowerShell:

   ```powershell
   $files = @('-f', 'scripts/research/compose.yaml',
              '-f', 'scripts/research/compose.integration.yaml')
   docker compose @files up -d --wait research-db
   docker compose @files run --rm --no-deps research-migrate
   docker compose @files run --rm --no-deps research-provision
   ```

2. En un proyecto desechable sin campañas previas, ejecutar `research-integration` con sus dependencias. El perfil declara `research-gate → research-storage-ready → research-integration`. La compuerta y la comprobación de disponibilidad son servicios de una sola ejecución; para repetir la secuencia, recrearlos o ejecutar explícitamente cada paso en el orden indicado y detenerse si uno falla. Solo la comprobación de disponibilidad usa exclusivamente credenciales de aplicación. Confirmar que una huella alterada impide continuar; no reutilizar una salida exitosa previa como evidencia de apertura.

   ```powershell
   docker compose @files --profile integration run --rm --no-deps research-gate
   docker compose @files --profile integration run --rm --no-deps research-storage-ready
   docker compose @files --profile integration run --rm --no-deps research-integration
   ```

3. Para A-2, usar también `scripts/research/compose.restore.yaml` y un volumen de destino nuevo, sin red. Definir `RESEARCH_RESTORE_*_PASSWORD` distintos de los de origen. Preparar archivos de diario separados de los volúmenes PostgreSQL, en almacenamiento local reservado a la prueba; detener escrituras durante cada operación. Con `PYTHONPATH=apps/api/src` y `RESEARCH_ARCHIVE_MODE=synthetic_test`, `python -B scripts/research/archive.py --help` muestra los parámetros. El manifiesto del respaldo usa un archivo nuevo; un volcado sin manifiesto válido no es restaurable. Aprobar por separado el arranque del destino y las operaciones:

   ```powershell
   $restore = @('-f', 'scripts/research/compose.yaml', '-f', 'scripts/research/compose.restore.yaml')
   docker compose @restore --profile restore up -d --wait research-restore-db
   python -B scripts/research/archive.py --environment SYN-CASA-HER04 `
     --journal $journal --dump $dump --manifest $manifest backup
   python -B scripts/research/archive.py --environment SYN-CASA-HER04 `
     --journal $journal --dump $dump --manifest $manifest restore --journal-head $custodyHead
   ```

   `$journal`, `$dump` y `$manifest` son rutas del perfil desechable; `$custodyHead` debe obtenerse por separado de la creación y custodia del diario, no del archivo que se pretende comprobar. Para la prueba de no reaparición, después del respaldo incorporar una intención sintética posterior, fijar su cabeza por separado y comprobar que la fila no reaparece y que `C_g` no cambia. La tabla `ops.restore_verification` acredita solo el resultado de esa restauración aislada. Si hay fallo o interrupción, conservar la evidencia, mantener el destino inaccesible y repetir únicamente en otro destino vacío autorizado. Ningún paso concede acceso al destino restaurado.

Quedan sin acreditar los AC aplicables de ADR-0021, AC22-01 a AC22-06 y AC22-08, N22-01 a N22-04 y V-05, incluidos rollback, versiones retiradas y vencimiento durante la espera del bloqueo. En AC-10 se requiere decisión expresa sobre si «ninguna extensión» admite exclusivamente `plpgsql` preinstalado en PostgreSQL 17; no se ha cambiado ningún ADR. El retiro extremo a extremo, los lotes y el formulario propio quedan fuera de alcance. PA-16 no se acredita, RF-42 sigue parcial y las Puertas B y B-R siguen cerradas.

# Eliminación y recuperación local — DIK-12

Alcance: cuentas y expedientes sintéticos de DIKE. La política es provisional (ADR-0020); no constituye una política jurídica ni una validación operativa de la Puerta B.

**Dependencia para nuevos artefactos D2:** la [ERS v0.7](THEMIS-ERS-v0.7.md) conserva la baja de caso/cuenta y difiere la baja individual de evidencia. La futura extensión debe proteger derivados y superar [OBS-02](ATHENA-ERS-v0.7-APPROVAL.md#2-observaciones-obligatorias-para-el-contrato-ejecutable) antes de exponer evidencias privadas, SSR, reproducción o descargas. Los procedimientos y garantías ya verificados abajo no acreditan esa extensión.

**PROMPT 020:** la [base interna](DIKE-AFFILIATION-EVIDENCE.md) queda bajo el diario independiente de DIK-12. Los servicios mantienen el bloqueo durante la transacción; después de una baja, una autorización anterior no confirma ni repite escrituras. La purga por caso borra sus dependencias en cascada. Un respaldo `0008_case_periods` se migra a `0009_affiliation_evidence` con la instalación cerrada antes de reaplicar marcas. La rotación de época invalida las autorizaciones de siembra anteriores. La baja lógica y la purga física conservan la retención existente.

**PROMPT 021:** el restaurador exige `0010_versioned_rules` al reabrir y puede actualizar una copia de `0009_affiliation_evidence` con el diario cerrado. El [registro de reglas](DIKE-VERSIONED-RULES.md) no contiene contenido de expedientes; las operaciones administrativas mantienen el bloqueo hasta el cierre de su transacción.

**PROMPT 023-B:** `atlas.casework_employer_history` y las columnas temporales y de atribución nuevas dependen del expediente y se purgan en cascada con él; las pruebas verifican que no quedan filas tras la purga.

**PROMPT 023-A (sustituye la actualización automática descrita en PROMPT 020/021):** al reabrir, el restaurador exige que la copia esté en la revisión declarada del entorno y en la cabeza de su imagen. Una copia de revisión anterior solo se actualiza con autorización explícita (`THEMIS_AUTHORIZED_MIGRATION=upgrade:<revisión>`); sin ella la instalación permanece cerrada. Procedimiento en [ATLAS-ENVIRONMENTS](ATLAS-ENVIRONMENTS.md).

## Registro y confirmación

Compose crea `lifecycle-data` por proyecto. Solo la API y el operador local de migración lo montan; PostgreSQL y la web no lo montan. El directorio del contenedor es privado para el usuario de aplicación (`0700`) y los archivos se crean con `0600`. `journal.json` conserva perfil, identidad aleatoria de instalación, época de apertura y marcas con tipo, UUID, fecha UTC, secuencia y hashes encadenados. La escritura reemplaza el archivo atómicamente tras sincronizar los bytes y sincroniza el directorio del volumen. El dump de PostgreSQL incluye **solo el punto de control**, no el registro.

Las peticiones de la API mantienen un bloqueo compartido del registro hasta emitir su respuesta. La eliminación y las operaciones de mantenimiento toman el bloqueo exclusivo. La API verifica fase, identidad, época, longitud y huella contra PostgreSQL; un archivo ausente, corrupto, truncado o de otro perfil, o un punto de control divergente, deja el entorno cerrado (`503`). Las huellas detectan corrupción y divergencia; no protegen contra un operador con control simultáneo del registro y la base, ni contra pérdida física de ambos volúmenes.

1. El usuario confirma mediante `{"confirm":"DELETE"}`. Se comprueban sesión, origen y CSRF, y rol `worker` y propiedad para un expediente.
2. Se sincroniza la intención en el registro. PostgreSQL aplica el borrado lógico y avanza el punto de control en la transacción que audita la operación. Una cuenta marca sus expedientes y revoca sesiones e invitaciones asociadas. El `204` se emite después del commit.
3. Una repetición no añade otra intención. Un expediente ajeno, borrado o inexistente devuelve `404`; tras la baja de cuenta, una sesión anterior recibe `401`. Si la intención se guardó pero PostgreSQL falló, las solicitudes se bloquean hasta reconciliar todas las marcas pendientes.

## Operación local

Desde la raíz de THEMIS, con el perfil local elegido y las imágenes construidas:

```powershell
python -B scripts/lifecycle.py dev backup
python -B scripts/lifecycle.py dev recover
python -B scripts/lifecycle.py dev purge
python -B scripts/lifecycle.py dev expire
```

`backup` cierra temporalmente el perfil, crea un dump de PostgreSQL y un manifiesto con SHA-256, identidad de instalación, época, secuencia y fecha UTC en `.recovery/<proyecto>/SYN-BACKUP-…`, e inicia una época nueva al reabrir. Protege esta carpeta con las ACL del operador Windows; los archivos de respaldo contienen los datos sintéticos y las referencias de autenticación respaldadas. No copies el registro dentro de ese directorio ni lo sustituyas por la versión de una copia antigua.

`recover` reconcilia una intención pendiente en el perfil existente. Requiere registro íntegro, época actual y que el punto de control de PostgreSQL pertenezca a la cadena. Mantiene la fecha original y no repite una transacción ya aplicada. Si un respaldo se interrumpe con el perfil cerrado y sin dump verificable, el operador puede comprobar el estado y usar el comando interno `finish-backup` para descartar ese intento; no sirve para reabrir una fase de restauración.

`purge` elimina los objetos y dependientes implementados cuando vence el plazo operativo provisional de 30 días; `expire` retira los archivos de respaldo gestionados que cumplen 30 días desde su creación. No elimina archivos ajenos ni caduca las marcas independientes. En operación, estas tareas requieren una programación y supervisión que respeten sus plazos; esta fase implementa y ensaya los comandos, no configura una planificación permanente. El plazo derivado de 60 días para la última copia con el objeto no equivale a una purga simultánea.

## Restauración

No uses una base habitual para ensayar la restauración. `test-dike.ps1 -Http` utiliza proyectos Compose y volúmenes desechables.

1. Selecciona un respaldo del mismo perfil e identidad de instalación. El operador rechaza copias vencidas y puntos de control que no pertenezcan a la cadena.
2. Ejecuta `python -B scripts/lifecycle.py dev restore --backup SYN-BACKUP-… --confirm-restore` sobre el entorno local que corresponda. El comando cierra el acceso antes de restaurar, coteja el SHA-256 de los bytes y aplica el dump en una sola transacción. El registro permanece en su volumen independiente.
3. El cierre se mantiene hasta verificar Alembic y el punto de control restaurado, reaplicar las marcas, invalidar **todas** las sesiones e invitaciones recuperadas, purgar lo vencido, verificar el catálogo y comprobar que no queden objetos marcados visibles. Se audita la restauración y se rota la época.
4. Ante un fallo no se reabre el entorno. Corrige la causa y repite `restore` con un respaldo válido. `recover` no abre una restauración incompleta.

Los ensayos comprobados corresponden a una instalación sintética y al conjunto de tablas actual. La purga se ejecuta con el operador local `themis_migrator`; la aplicación no tiene esos permisos. Los hijos futuros deben añadir su política de purga antes de entrar en uso. La separación de un rol exclusivo de purga, cifrado, custodia independiente fuera del equipo, RPO/RTO, validación de plazos y ensayo operativo completo siguen pendientes antes de la Puerta B.

Con `0007_case_finance`, las obligaciones, los abonos y sus asignaciones requieren un expediente visible. Al reaplicar una baja, los hijos quedan inaccesibles; al purgar el expediente, las claves foráneas los eliminan en cascada. Un respaldo de `0006_deletion_recovery` con punto de control válido se migra en fase cerrada antes de la reaplicación y reapertura.

**Evidencia de PROMPT 012:** el humo creó obligaciones, abonos y asignaciones en dos expedientes desechables. Tras la baja directa del primero y la baja de la cuenta titular del segundo, las consultas de ambos hijos devolvieron `404` incluso al restaurar un dump anterior. En la purga con reloj simulado se comprobó que las tres tablas quedaron sin filas de esos expedientes. El ensayo conservó el registro independiente y repitió la restauración después de purgar. Otro ensayo aislado restauró una copia de `0006_deletion_recovery` y verificó su actualización a `0007_case_finance`. Las bases habituales no se restauraron.

**PROMPT 013:** `0008_case_periods` aplica el mismo control a los períodos de trabajo, los de afiliación y todas sus revisiones. Dos ensayos aislados restauraron respaldos válidos de `0006_deletion_recovery` y `0007_case_finance` y verificaron su migración con acceso cerrado antes de reaplicar las marcas. Retirar un período dentro de un expediente activo rectifica su historial; las marcas independientes garantizan la baja del expediente o de la cuenta.

El humo `scripts/test-dike.ps1 -Http` creó y rectificó ambas clases de períodos en los dos expedientes desechables antes del respaldo de `0008_case_periods`. Tras restaurarlo antes y después de la purga simulada, comprobó en PostgreSQL que ninguno de los expedientes volvía a estar visible y por HTTP que ambas colecciones devolvían `404`. La purga eliminó físicamente todas las revisiones de los dos expedientes. El ensayo no restauró ni purgó las bases habituales.

## Evidencia — PROMPT 011

- `scripts/test-dike.ps1 -Http`: **28 pruebas aprobadas con PostgreSQL 17.12**. Alembic subió a `0006_deletion_recovery`, revirtió a `0001_atlas` y reaplicó sobre un volumen desechable. `test_lifecycle.py` cubrió borrado con RLS desactivado y con `ENABLE`/`FORCE`, denegación ajena, dos confirmaciones concurrentes, fallo antes de persistir, rollback después de persistir, reconciliación repetida, purga con reloj simulado y registro ausente, corrupto o truncado.
- `scripts/check-identity-http.py`: tomó un dump real **antes** de borrar un expediente y dar de baja una cuenta que tenía otro expediente. Un dump alterado dejó desarrollo de prueba cerrado (`503`) y su demo siguió operativa. Se restauró el dump íntegro dos veces: antes y después de ejecutar la purga con reloj simulado. Las credenciales de la cuenta eliminada y las sesiones de la copia fallaron; la invitación pendiente fue invalidada. El usuario superviviente pudo iniciar una sesión nueva sin acceder a los expedientes eliminados.
- El ensayo ejecutó la expiración de una copia desechable con antigüedad simulada, y preservó la copia vigente. Se eliminaron únicamente los respaldos y recursos de los proyectos de prueba; las bases habituales no se restauraron.
- Pasaron las regresiones HTTP/SSR de ATLAS, DIK-01, DIK-03, DIK-04, HER-01 y HER-02; también Ruff, mypy, ESLint, TypeScript, compilación de Next.js y OpenAPI. Persiste el aviso heredado de deprecación de `httpx` en el cliente de pruebas.

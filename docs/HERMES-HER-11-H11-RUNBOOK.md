# HER-11: modo H11 implementado y procedimiento de ejecución (025-C)

**Estado:** el modo H11 está implementado y probado **solo con datos sintéticos**, en la rama `work/her-11-sri`, sin integrar en `main`. **No está autorizado ejecutarlo con el archivo real.** El [ADR-0029](adr/0029-modo-h11-prueba-local-fuente-real.md) sigue *Propuesto* y el [acta H11-0](HERMES-HER-11-H11-0-ACT.md), sin firmar. Las órdenes del §4 solo se ejecutan cuando se hayan cerrado los pendientes del §5.

## 1. Qué se implementó

| Pieza | Comportamiento |
|---|---|
| `themis.hermes.ued.h11` | `activate()` es la única forma de habilitar el modo. Exige la opción `--h11-act ‹ID›` **y** la variable `THEMIS_H11_ACT` con el mismo valor. Sin la opción, el modo ordinario no cambia. Con la opción pero sin la variable (o con otro valor), responde `refused: not_activated` |
| Identificador | Tipo `h11_ruc`, opaco: 13 dígitos, con el prefijo `SYN` opcional para que las pruebas sigan siendo sintéticas (ADR-0010). No se deduce nada de sus dígitos |
| Códigos | Versión `H11-UED-x.y.z`, instantánea `H11-UED-SEL-x.y.z` y precedencia `H11-PREC-0.1` (una sola fuente). Los consumidores ordinarios los rechazan |
| Fuente | Solo `SRI-RUC`: licencia `permitted`, contrato minimizado `SRI-RUC-CONTRACT-1` y modo P1. No figura en `PROVIDERS`: una construcción ordinaria la rechaza (`descriptor_source_code`) |
| Separación de modos | Una construcción ordinaria rechaza los registros `h11_ruc`, y una H11, los sintéticos (`id_kind`). La instantánea y su verificación aplican las reglas del modo; la regla RB-14 solo se omite en el modo H11 |
| Vocabulario | Formato `H11-SRI-RUC-VOCABULARY v1`, compartido con el minimizador. Añade `status_values` (valor → `active`, `suspended` o `closed`). Se exige `enabled: true`, un archivo fuera del repositorio y una asignación completa. Cualquier valor desconocido rechaza la entrega. El antecedente `scripts/h11/sri_ruc_vocabulary.json` sigue deshabilitado y, como está dentro del repositorio, se rechaza siempre (`inside_repository`) |
| Establecimientos (025-E) | Regla exclusiva del modo H11. Las filas de un mismo RUC con los mismos datos esenciales (clase, nombre y estado) se consolidan en una organización. Si solo difieren las actividades CIIU, la organización se conserva con la actividad no determinada (sin código ni esquema, la representación existente: V20 no se deriva) y se cuenta en `activity_undetermined`, en la salida y en el manifiesto. Cualquier otra diferencia sigue siendo `conflicting_duplicate`. El modo ordinario no cambia |
| Línea de órdenes | En el modo H11 rechaza las rutas dentro del repositorio y las opciones `--root`, `--previous` y `--precedence`. Admite una sola entrada. Solo imprime recuentos y códigos cerrados |
| Web | `/research-prototype?variante=H11` usa la instantánea H11 solo si el servidor tiene `THEMIS_H11_ACT` y `THEMIS_H11_SELECTOR_PIN` (`CÓDIGO:HUELLA`). En otro caso muestra S0. La ruta `/research-selector-h11/‹código›.json` responde 404 salvo que existan `THEMIS_H11_ACT` y `THEMIS_H11_SNAPSHOT_DIR`, una carpeta absoluta fuera del repositorio; además, la petición debe llegar por `127.0.0.1` o `localhost` y el código debe ser H11. El navegador solo pide la instantánea H11 si `location.hostname` es de bucle local. El aviso indica que el listado contiene organizaciones reales sin personas naturales y lleva la atribución provisional (L-1) |
| Medición | `scripts/h11/measure_search.mjs` usa el mismo código que el navegador (`parseSnapshot` y `searchPage`). Solo imprime agregados: tamaño, entradas, tiempos p50, p95 y máximo, y consultas con y sin resultados. Nunca imprime consultas, nombres, identificadores ni rutas |

Sin PostgreSQL, campañas, envíos, persistencia científica ni proveedores P2 o P3. Por eso V-04 y V-11 (`ued_store`) no intervienen.

## 2. Verificación (solo datos sintéticos)

- API, en el contenedor `themis-api:test` (Python 3.13, Unicode 15.1, sin red): 123 pruebas aprobadas en `test_hermes_ued.py`, `test_hermes_ued_her09.py`, `test_hermes_ued_her10a.py`, `test_hermes_ued_sri_ruc.py`, `test_h11_sri_ruc_minimize.py` y la nueva `test_hermes_ued_h11.py` (10). Las huellas fijadas del modo ordinario no cambian. Ruff (lint y formato) y mypy estricto, sin errores.
- Web: 93 pruebas de Node aprobadas, incluida la nueva `tests/research-h11.test.mjs` (7; en 025-C se indicó 8 por error). `npm run lint`, `npm run typecheck` y `next build` correctos, ejecutados en una imagen `themis-web` existente y sin red.
- No se ejecutó ninguna prueba con el archivo real ni con la red.
- El formato que escribe el minimizador (CSV UTF-8 con comas y las cinco columnas del contrato) es el que leen las pruebas del importador. No se probó la cadena completa con el mismo archivo.

## 3. Cifrado y custodia en CPU-A (consulta de solo lectura, 25-12-2026)

| Comprobación | Resultado |
|---|---|
| Sistema | Windows 11 Home (compilación 26300). No incluye BitLocker completo |
| Cifrado de volúmenes | `System.Volume.BitLockerProtection = 0` en C:, D:, E: y F:, es decir, **sin cifrado**. `BitLockerStatus\BootStatus = 0`. `Win32_EncryptableVolume` no respondió sin privilegios de administrador; no se ejecutó `manage-bde` con elevación |
| TPM | 2.0 (Intel), inicializado y listo. Permitiría el cifrado de dispositivo de Windows Home si el equipo cumple sus requisitos; **no se comprobó ni se activó** |
| Sincronización | OneDrive (`%OneDrive%`, en el perfil de usuario de C:) y Google Drive (G: a J:) están en ejecución. Escritorio, Documentos y Descargas **no** están redirigidos a OneDrive |
| Herramientas | GnuPG 2.4.5 (de Git for Windows) disponible. No están instalados 7-Zip ni VeraCrypt |
| Contraseña local | La política no exige longitud mínima (`net accounts`: 0) |

**Conclusión:** hoy ningún volumen de CPU-A está cifrado. El responsable decide C-1 a C-3; aquí no se decide nada. Opciones, sin aplicar ninguna:

1. **Activar el cifrado de dispositivo** de Windows Home en C: (Configuración → Privacidad y seguridad → Cifrado del dispositivo), si aparece la opción, y custodiar en C:. Es la opción más sencilla; requiere guardar la clave de recuperación, que Windows asocia a la cuenta Microsoft.
2. **Custodia cifrada con GnuPG** (`gpg --symmetric --cipher-algo AES256`) del ZIP y de la entrega minimizada. Se descifra solo durante la ejecución en una carpeta de trabajo, que se borra al terminar. La copia en claro queda temporalmente en un disco no cifrado; mitigación parcial.
3. **Instalar VeraCrypt** y crear un contenedor cifrado. Requiere autorizar una instalación nueva.

Sea cual sea la opción, la carpeta de custodia debe estar **fuera del repositorio** y **fuera de OneDrive y de Google Drive** (G: a J:). Se propone `D:\H11-CUSTODIA` (SSD local, no sincronizado), o una carpeta en C: si se elige la opción 1.

## 4. Órdenes exactas (solo tras la autorización del §5)

Variables de PowerShell. `‹ACTA›` es el identificador del acta que autorice la ejecución (mayúsculas, dígitos, `.` y `-`; por ejemplo, `H11-0`).

```powershell
$repo = "D:\THEMIS-RECONCILIATION"
$h11  = "D:\H11-CUSTODIA"          # C-1: carpeta de custodia decidida por el responsable
$act  = "‹ACTA›"
$zip  = "$h11\SRI_RUC_Los_Rios.zip"
```

**4.1. Descarga manual (T-2).** El responsable descarga el ZIP desde la ficha de datos abiertos con el navegador, lo guarda en `$h11` y anota la fecha, la URL y la huella:

```powershell
Get-FileHash -Algorithm SHA256 $zip
```

**4.2. P-FMT (solo agregados).** Si responde `refused: encoding`, repetir con `--encoding cp1252`.

```powershell
python -I -B "$repo\scripts\h11\sri_ruc_minimize.py" profile --act $act --input $zip
```

**4.3. Vocabulario habilitado (M-1 y M-2).** Copiar el antecedente fuera del repositorio y completarlo **solo con valores acreditados** por P-FMT y por la fuente vigente: `enabled: true`, `natural_person_values`, `organization_values`, `status_values` y una `reference` que cite el documento que acredita los valores.

Guardar el archivo en **UTF-8 sin BOM**. En el Bloc de notas, elegir «UTF-8», no «UTF-8 con BOM». No usar `Set-Content -Encoding UTF8` de Windows PowerShell 5.1, que añade BOM; el minimizador respondería `vocabulary_unreadable` (ensayo 025-D, H-4).

```powershell
Copy-Item "$repo\scripts\h11\sri_ruc_vocabulary.json" "$h11\vocabulario.json"
notepad "$h11\vocabulario.json"
```

**4.4. Minimización.**

```powershell
python -I -B "$repo\scripts\h11\sri_ruc_minimize.py" minimize --act $act --input $zip --output "$h11\entrega-minimizada.csv" --vocabulary "$h11\vocabulario.json"
```

**4.5. Importación, instantánea y verificación** (contenedor sin red; el repositorio se monta en solo lectura y la custodia, en `/h11`). `‹VERSIÓN›` es la versión de la entrega del SRI y `‹AAAA-MM-DD›`, la fecha de obtención.

```powershell
$run = @("run","--rm","--network","none","-v","${repo}:/src:ro","-v","${h11}:/h11","-w","/tmp",
  "-e","PYTHONPATH=/src/apps/api/src","-e","PYTHONDONTWRITEBYTECODE=1","-e","THEMIS_H11_ACT=$act",
  "themis-api:test","python","-B","-m","themis.hermes.ued")
docker @run build --h11-act $act --release H11-UED-0.1.0 --input SRI-RUC /h11/entrega-minimizada.csv ‹VERSIÓN› ‹AAAA-MM-DD› --vocabulary /h11/vocabulario.json --out /h11/release
docker @run snapshot --h11-act $act --release /h11/release --code H11-UED-SEL-0.1.0 --out /h11/H11-UED-SEL-0.1.0.json
docker @run verify-snapshot --h11-act $act --file /h11/H11-UED-SEL-0.1.0.json --fingerprint ‹HUELLA›
```

`‹HUELLA›` es el campo `fingerprint` que imprime `snapshot`.

**4.6. Medición agregada del buscador.** El responsable escribe sus consultas, una por línea, en `$h11\consultas.txt`.

```powershell
node --no-warnings "$repo\scripts\h11\measure_search.mjs" --snapshot "$h11\H11-UED-SEL-0.1.0.json" --fingerprint ‹HUELLA› --queries "$h11\consultas.txt"
```

**4.7. Buscador en el navegador (solo bucle local, sin salida a la red; 025-E).** Se reutiliza una imagen `themis-web` existente y se compila la rama dentro del contenedor, sin `npm ci`.

- El contenedor que tiene la instantánea (`h11-web`) está solo en una red Docker **interna** (`--internal`): no tiene ruta por defecto ni puerto publicado, así que no puede salir a la red.
- El único puerto publicado, y solo en `127.0.0.1`, es el de un reenviador TCP (`scripts/h11/loopback_forward.mjs`, biblioteca estándar). Tiene el sistema de archivos en solo lectura, no registra nada y solo conecta con `h11-web`.
- La instantánea se monta en solo lectura.

```powershell
docker network create --internal h11-internal
docker run -d --name h11-web --network h11-internal -v "${repo}\apps\web:/src:ro" -v "${h11}:/h11:ro" `
  -e THEMIS_WEB_PORT=3000 -e THEMIS_H11_ACT=$act -e THEMIS_H11_SNAPSHOT_DIR=/h11 `
  -e "THEMIS_H11_SELECTOR_PIN=H11-UED-SEL-0.1.0:‹HUELLA›" themis-web:testrecs1 `
  sh -c "cd /src && tar --exclude=./node_modules --exclude=./.next -cf - . | tar -xf - -C /app && cd /app && npx next build && npx next start --hostname 0.0.0.0"
docker run -d --name h11-forward --read-only -p 127.0.0.1:3000:3000 `
  -v "${repo}\scripts\h11\loopback_forward.mjs:/forward.mjs:ro" themis-web:testrecs1 node /forward.mjs
docker network connect h11-internal h11-forward
```

**Comprobación de aislamiento, antes de abrir el navegador:**

```powershell
docker network inspect h11-internal --format "internal={{.Internal}}"     # internal=true
docker exec h11-web cat /proc/net/route                                    # sin fila de destino 00000000
docker inspect h11-web --format "{{json .NetworkSettings.Ports}}"          # {}
```

Abrir `http://127.0.0.1:3000/research-prototype?variante=H11`. Al terminar, `docker rm -f h11-web h11-forward` y `docker network rm h11-internal`.

**4.8. Cierre.** Registrar solo agregados: recuentos de la versión, tamaño, huellas y tiempos. Después, borrar o cifrar según C-3 la entrega minimizada, la versión, la instantánea y las consultas. Ningún archivo de `$h11` se copia al repositorio, a `public/`, a Drive ni a un evento de la memoria.

## 5. Pendientes antes de ejecutar el §4

Siguen abiertos los pendientes del acta H11-0 §3:

- M-1 y M-2: valores oficiales de `TIPO_CONTRIBUYENTE` y `ESTADO_CONTRIBUYENTE`; el modo exige `status_values` completos.
- T-1: excepción a la Puerta B.
- T-2: autorización de la descarga manual.
- T-4: aplazamiento de la revisión jurídica D-26 a R1.
- C-1 a C-3: custodia y cifrado (§3).
- L-1: texto de la atribución; el actual es provisional.
- La firma del acta y la aceptación del ADR-0029.

Sin estos pendientes, ninguna orden del §4 se ejecuta con el archivo real.

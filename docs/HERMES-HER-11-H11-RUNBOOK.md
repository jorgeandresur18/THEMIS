# HER-11: procedimiento único de incorporación del directorio del SRI

**Revisión 025-G.** Sustituye las revisiones 025-C a 025-F de este documento, que siguen en el historial de Git.

**Estado:** la cadena está implementada y medida **solo con datos sintéticos**, a escala provincial y nacional, en la rama `work/her-11-sri`, sin integrar en `main`. **No se ha descargado ni procesado ningún archivo real.** Ejecutarla con el catastro exige firmar la [autorización única](HERMES-ADR-0029-ACCEPTANCE.md). Primero se hace con Los Ríos y después con las demás provincias.

## 1. Qué hace la cadena

| Paso | Herramienta | Qué hace |
|---|---|---|
| P-FMT | `scripts/h11/sri_ruc_minimize.py profile` | Para cada archivo provincial informa del separador, la codificación, la cabecera (DD-08-2022-V01), las filas malformadas y las etiquetas de tipo y estado que aparecen al menos 10 veces. **Nunca** muestra nombres, RUC ni filas |
| Minimización | `… minimize --input P1.zip P2.zip …` | Lee cada ZIP sin extraerlo. Lee el tipo antes que nada y descarta las personas naturales; un tipo desconocido aborta todo sin salida. Escribe **una** entrega con 6 columnas (`SRI-RUC-CONTRACT-2`): RUC, razón social, tipo, estado, CIIU y nombre comercial |
| Importación | `python -m themis.hermes.ued build --h11-act` | Contenedor sin red. Consolida por RUC (ADR-0029 D29-11): las actividades distintas quedan «no determinadas» y los nombres comerciales distintos se descartan, y ambos casos se cuentan. Cualquier otra diferencia rechaza ese RUC. Una persona natural rechaza la entrega entera |
| Instantánea | `… snapshot` y `… verify-snapshot` | Formato `UED-SEL v1`, código `H11-UED-SEL-x.y.z` y tope de 160 MiB, solo en H11 |
| Medición | `scripts/h11/measure_search.mjs` | Tiempos de carga y búsqueda, y memoria. Solo agregados |
| Buscador | `/research-prototype?variante=H11` | Busca por razón social, nombre comercial o RUC (con o sin espacios). Se sirve solo en `127.0.0.1`; el contenedor que tiene la instantánea está en una red Docker interna, sin salida |

Fuera de la cadena: PostgreSQL, campañas, respuestas científicas, R1, DEV y DEMO. El directorio y las respuestas siguen separados: la instantánea H11 no es válida para ninguna campaña.

## 2. Custodia proporcional (decisión de 025-G)

Sin cifrado completo del equipo ni infraestructura nueva:

1. **Carpeta local** `D:\H11-CUSTODIA`, fuera del repositorio, de OneDrive y de Google Drive. El minimizador y la CLI rechazan las rutas del repositorio y las sincronizadas conocidas. Acceso solo para el usuario:
   `icacls D:\H11-CUSTODIA /inheritance:r /grant:r "${env:USERNAME}:(OI)(CI)F"`.
2. **Originales** (ZIP del SRI, con personas naturales):
   - se conservan solo hasta comprobar la minimización;
   - después se borran y se registra su SHA-256;
   - si hace falta, se vuelven a descargar de la fuente pública.
3. **Derivados** (entrega minimizada, versión e instantánea):
   - contienen solo organizaciones;
   - cada actualización sustituye a la anterior, que se borra tras verificar la nueva;
   - todos se borran al cerrar HER-11.
4. **Nunca** en GitHub, Google Drive, OneDrive, la memoria de la colmena ni los registros. La CLI, el minimizador, la medición y el servidor solo emiten recuentos, huellas y tiempos.
5. **Opcional, para conservar más tiempo:** `gpg --symmetric --cipher-algo AES256` (GnuPG ya está instalado).

## 3. Procedimiento

Variables de PowerShell. `‹ACTA›` es el identificador fijado en la autorización.

```powershell
$repo = "D:\THEMIS-RECONCILIATION"; $h11 = "D:\H11-CUSTODIA"; $act = "‹ACTA›"
$env:THEMIS_H11_ACT = $act
New-Item -ItemType Directory -Force "$h11\originales", "$h11\servir" | Out-Null
```

**3.1. Descarga manual.**
- El responsable descarga con el navegador el ZIP de cada provincia desde su ficha en `datosabiertos.gob.ec`, conjunto «Registro Único de Contribuyentes (RUC)». El nombre exacto se toma de la ficha.
- Etapa de validación: solo Los Ríos. Etapa nacional: las 24 provincias.
- Guardar en `$h11\originales` y registrar la fecha, la URL y la huella:

```powershell
Get-ChildItem "$h11\originales\*.zip" | Get-FileHash -Algorithm SHA256 | Select-Object Hash, @{n="Archivo";e={Split-Path $_.Path -Leaf}}
```

**3.2. P-FMT por provincia** (formato, codificación, separador y valores). Si responde `refused: encoding`, repetir con `--encoding cp1252`. Si responde `refused: header`, el SRI cambió el formato: **detenerse**.

```powershell
Get-ChildItem "$h11\originales\*.zip" | ForEach-Object {
  python -I -B "$repo\scripts\h11\sri_ruc_minimize.py" profile --act $act --input $_.FullName }
```

**3.3. Vocabulario.**
- Copiar `scripts/h11/sri_ruc_vocabulary.json` a `$h11\vocabulario.json`.
- Completarlo **solo** con las etiquetas que mostró P-FMT y su correspondencia acreditada (autorización §3, M-1 y M-2):
  - `natural_person_values`, `organization_values` y `status_values` (cada valor → `active`, `suspended`, `closed` o `inactive`; este último, cuando la fuente no acredita ni suspensión ni cierre, como `PASIVO`);
  - `encoding` y `delimiter`, tal como los informó P-FMT;
  - `reference`, con el respaldo;
  - `enabled: true`.
- Guardarlo en UTF-8 **sin BOM**: en el Bloc de notas, «UTF-8».
- Si una etiqueta no puede asignarse sin dudas, **no** se incluye. El minimizador abortará (`unknown_type`) y no se continúa.

**3.4. Minimización** de todas las provincias en una entrega. Después, borrar los originales.

```powershell
$zips = (Get-ChildItem "$h11\originales\*.zip" | Sort-Object Name).FullName
python -I -B "$repo\scripts\h11\sri_ruc_minimize.py" minimize --act $act --input @zips --output "$h11\entrega-minimizada.csv" --vocabulary "$h11\vocabulario.json"
Remove-Item "$h11\originales\*.zip"   # solo si el paso anterior terminó con estado 0
```

**3.5. Importación, instantánea y verificación** (contenedor sin red). `‹N›` es el número de versión: 1 en la primera ejecución, y sube en cada actualización. `‹VERSIÓN›` es la fecha de actualización que indica la ficha del SRI; `‹AAAA-MM-DD›`, la de descarga.

```powershell
$run = @("run","--rm","--network","none","-v","${repo}:/src:ro","-v","${h11}:/h11","-w","/tmp",
  "-e","PYTHONPATH=/src/apps/api/src","-e","PYTHONDONTWRITEBYTECODE=1","-e","THEMIS_H11_ACT=$act",
  "themis-api:test","python","-B","-m","themis.hermes.ued")
docker @run build --h11-act $act --release H11-UED-0.‹N›.0 --input SRI-RUC /h11/entrega-minimizada.csv ‹VERSIÓN› ‹AAAA-MM-DD› --vocabulary /h11/vocabulario.json --out /h11/release-‹N›
docker @run snapshot --h11-act $act --release /h11/release-‹N› --code H11-UED-SEL-0.‹N›.0 --out /h11/servir/H11-UED-SEL-0.‹N›.0.json
docker @run verify-snapshot --h11-act $act --file /h11/servir/H11-UED-SEL-0.‹N›.0.json --fingerprint ‹HUELLA›
```

`build` informa de las organizaciones, los rechazos, `activity_undetermined` y `trade_name_undetermined`. Si sale `natural_person_present`, el vocabulario está mal: detenerse. `‹HUELLA›` es el `fingerprint` que imprime `snapshot`.

**3.6. Medición.** Escriba en `$h11\consultas.txt` (UTF-8 sin BOM) unas 20 consultas reales: razones sociales, nombres comerciales y RUC.

```powershell
node --no-warnings "$repo\scripts\h11\measure_search.mjs" --snapshot "$h11\servir\H11-UED-SEL-0.‹N›.0.json" --fingerprint ‹HUELLA› --queries "$h11\consultas.txt"
```

**3.7. Buscador en Edge (bucle local, sin salida a la red).** Solo se monta `servir`.

```powershell
docker network create --internal h11-internal
docker run -d --name h11-web --network h11-internal -v "${repo}\apps\web:/src:ro" -v "${h11}\servir:/h11:ro" `
  -e THEMIS_WEB_PORT=3000 -e THEMIS_H11_ACT=$act -e THEMIS_H11_SNAPSHOT_DIR=/h11 `
  -e "THEMIS_H11_SELECTOR_PIN=H11-UED-SEL-0.‹N›.0:‹HUELLA›" themis-web:testrecs1 `
  sh -c "cd /src && tar --exclude=./node_modules --exclude=./.next -cf - . | tar -xf - -C /app && cd /app && npx next build && npx next start --hostname 0.0.0.0"
docker run -d --name h11-forward --read-only -p 127.0.0.1:3000:3000 `
  -v "${repo}\scripts\h11\loopback_forward.mjs:/forward.mjs:ro" themis-web:testrecs1 node /forward.mjs
docker network connect h11-internal h11-forward
docker exec h11-web cat /proc/net/route      # debe faltar la fila de destino 00000000 (sin salida)
```

- **Escritorio:** abrir `http://127.0.0.1:3000/research-prototype?variante=H11` y avanzar hasta la pregunta de organización.
- **Móvil:** en el mismo Edge, F12 → «Alternar emulación de dispositivo» (Ctrl+Mayús+M).
- Un teléfono físico **no** puede usarse sin abrir el puerto a la red local, lo que no está autorizado.

Al terminar, `docker rm -f h11-web h11-forward` y `docker network rm h11-internal`.

**3.8. Evidencia y limpieza.**
- Registrar solo recuentos (`build`), huellas, tamaños, tiempos y memoria (`measure_search`).
- Borrar `consultas.txt` y la `release-‹N›` anterior.
- No copiar nada de `$h11` a otro lugar.

## 4. Etapas y actualización

1. **Los Ríos (validación).** Pasos 3.1 a 3.8 con un solo ZIP. Criterios para continuar:
   - P-FMT con cabecera DD-08-2022-V01 y 0 filas malformadas;
   - vocabulario completo sin etiquetas dudosas;
   - minimización con estado 0;
   - `build` sin `natural_person_present`;
   - búsquedas reales por razón social, nombre comercial y RUC con resultados correctos, comprobadas por el responsable.
2. **Nacional.** Los mismos pasos con las 24 provincias en una sola minimización, de modo que el mismo RUC presente en varias provincias se consolida. Se puede avanzar por grupos de provincias: cada ejecución incluye todas las ya validadas.
3. **Actualización mensual** (la frecuencia del metadato PM-08-2022-V01): repetir 3.1 a 3.8 con `‹N›+1`. Antes de minimizar, comparar el P-FMT con el anterior; si aparece una etiqueta nueva, el minimizador aborta hasta asignarla. Borrar la versión anterior tras verificar la nueva.

## 5. Rendimiento medido (solo datos sintéticos, 25-12-2026, CPU-A)

Escenario de escala sintético, **no una estimación del SRI**: 400 000 organizaciones (623 908 filas de establecimientos) y 2,4 millones de filas de personas naturales, repartidas en 24 ZIP (44 MB comprimidos).

| Paso | Resultado |
|---|---|
| P-FMT, 1 provincia (125 580 filas) | 1,3 s |
| Minimización, 24 provincias (3 023 908 filas) | 16,8 s (Python 3.12 del equipo). Salida: 623 908 filas y 74,6 MB. Personas naturales descartadas: 2 400 000 |
| Importación (contenedor) | 96 s; memoria máxima 1,69 GB. 400 000 organizaciones, 0 rechazos, 55 710 con actividad no determinada y 11 927 con nombre comercial descartado |
| Instantánea | 52 s; memoria máxima 1,86 GB. 109,1 MB (11,7 MB comprimidos) |
| Verificación | 14 s; memoria máxima 0,65 GB |
| Transferencia local | 11,8 MB comprimidos (gzip de `next start`) |
| Node (`measure_search`) | Carga y análisis en 1,6 s; memoria residente 847 MB. Búsqueda en 20 consultas: p50 71 ms, p95 84 ms (antes de la selección acotada de 025-G, p95 784 ms) |
| Edge 159, escritorio | Catálogo listo en 3,5 s; montículo JS de 126 MB usado y 215 MB reservado. Latencia percibida de 56 a 112 ms |
| Edge 159, móvil **emulado** (390×844, táctil, CPU 4 veces más lenta) | Catálogo listo en 8,3 s y latencia de 371 a 550 ms, sin desbordamiento horizontal. No es un dispositivo real: un teléfono de gama baja puede tener menos memoria |

Con el volumen real de Los Ríos, cuyas cifras aún no se conocen, los valores serán proporcionalmente menores. Si el catálogo nacional real supera los 160 MiB, la instantánea se rechaza (`too_large`), y esa sería la señal para decidir un formato más compacto, no para relajar el tope en silencio.

## 5 bis. Ejecución real: Los Ríos (025-H, acta `H11-025H`)

Solo agregados. Archivo `SRI_RUC_Los_Rios.zip` del SRI, versión del 2026-08-07: 22 493 406 bytes, SHA-256 `75f2496e16f508bd106e9c5cb6e274ab150c2a83f6bc95de955f9f43858ad59b`. Se borró tras la minimización.

| Paso | Resultado |
|---|---|
| P-FMT | UTF-8 sin BOM, separador `|`, 21 columnas, 327 764 filas y 0 malformadas. RUC de 13 dígitos en todas las filas. **Cabecera nueva:** la columna 3 se llama `CODIGO_JURISDICCION` (antes `PROVINCIA_JURISDICCION`), y se descarta. Se admite como cabecera `SRI-2026-08`, junto a la DD-08-2022-V01 y solo en esas dos formas exactas |
| Tipo | Solo dos etiquetas, sin valores ocultos: `PERSONA NATURAL` (313 485) y `SOCIEDAD` (14 279) |
| Estado | `ACTIVO` (149 287), `SUSPENDIDO` (151 324) y `PASIVO` (27 153), sin valores ocultos. Por decisión del responsable (025-H), `PASIVO` se asigna a `inactive`: inactivo, sin atribuirle una suspensión ni un cierre que la fuente no acredita. Es un estado nuevo, que solo admite el vocabulario H11. Versión rehecha: `H11-UED-0.2.0` y `H11-UED-SEL-0.2.0` (huella `2e3fbac1ac32d1772a2a4b5846fe65e45f4a656a46b5c09b9ea9c069dbf14cb3`), con los mismos recuentos; la 0.1.0 se borró |
| CIIU | El archivo escribe el código sin punto (`A999999`); se normaliza a `A9999.99`. Hay 2 filas con otra forma, que quedan sin actividad |
| Minimización | 3,5 s. 313 485 personas naturales descartadas; 14 279 filas escritas (1,3 MB) |
| Importación | 4,8 s y 66 MB. 11 070 organizaciones, 0 rechazos, 0 con actividad no determinada y 306 con nombre comercial descartado |
| Instantánea | 3,0 MB (0,5 MB comprimidos). 5 354 inactivas y 2 089 con nombre comercial. Huella `4930fe1c2ee0fe34aad9e5764a4163d40bdb35a067f2180eb1def35f83b30402`; verificada |
| Búsqueda (Node, 16 consultas genéricas) | Carga en 79 ms; p50 3,2 ms y p95 6,9 ms; 101 MB de memoria residente |
| Edge, escritorio | Encuentra por razón social, nombre comercial y RUC, con y sin espacios; latencia de 6 a 17 ms. 16 peticiones, 0 a otros orígenes. Sin almacenamiento local ni cookies. La captura de pantalla se borró porque muestra nombres reales |

## 5 ter. Ejecución real: catálogo nacional (025-H, acta `H11-025H`)

Solo agregados. 24 ZIP del SRI descargados manualmente por el responsable el 2026-12-25 desde las fichas de datosabiertos.gob.ec. Fecha de actualización en la ficha: 2026-08-07 para 22 provincias y **2025-08-04 para Guayas y Pichincha**. La versión publicada se registra como `SRI-2025-08-04_2026-08-07`. Los ZIP se borraron tras la minimización.

**Procedencia** (filas del archivo y SHA-256 del ZIP):

| Provincia | Filas | SHA-256 |
|---|---|---|
| Azuay | 415 319 | `1deb71f7022ef6d585fc646b41085414eaae166a652cae5d296269533b98764f` |
| Bolívar | 87 159 | `67e581c20ec83e8a3afb8726c94f99b3d39e40da09d7a0247906c280696f2b9a` |
| Cañar | 105 864 | `70689a0039e99f0fe6381aefe560aa2739461cfd7af19afb212cdb6e1b4a8212` |
| Carchi | 82 504 | `a7e593b9120bef33c624402d399d55a6d26b2f37d4ac9dccecaccced3fd9ea54` |
| Chimborazo | 238 673 | `95e061f7d70a86d4fb7268b8ebcfc216927c0b6fa411009221b0bf4182ce67b4` |
| Cotopaxi | 195 671 | `b29381d20b802802b0974aaaac82505186405897094f0c7560820a6f1b99e6c3` |
| El Oro | 345 813 | `e9071afb659b99e07603806385b1317e7bcd33df4a1dd5a3cd5a704dd3219767` |
| Esmeraldas | 233 924 | `96fe31c38270601413c8604e0a44f466b23f3e1c91d1646749ef3dd996f49248` |
| Galápagos | 28 033 | `2cc9e65d8efbdb188a0dbc73e0906b2c74dbfc55bdb67d6f920cc4f9bf658cbc` |
| Guayas (2025-08-04) | 1 993 060 | `78a96d149e7e98e2b3ccee92b29a8b9584fe450a88aac2fb89c414a40f73d153` |
| Imbabura | 241 719 | `0d5c1ae6c9771a196c701445032e5ac8f3508d8f42a16a2957b46db133adf02e` |
| Loja | 265 281 | `8ff7794fb53d29318aae08f87c4f369dd800e0f6031e458c159df9a81bf53d15` |
| Los Ríos | 327 764 | `75f2496e16f508bd106e9c5cb6e274ab150c2a83f6bc95de955f9f43858ad59b` (igual al de la validación) |
| Manabí | 658 072 | `5a9d4b04d1a9fa8b1d70c16029c65061c5085c24c46fe9d2d910abc69e59dec6` |
| Morona Santiago | 80 880 | `94658a13905838403362fec42a79e83e67bfab2734a4c6c94ad20b38de6eb552` |
| Napo | 58 803 | `1b1e0d80774d92831ab5c4b4e3e6b40363b8eda3ac22306175760709885ab9fd` |
| Orellana | 87 435 | `06e31a0e365ebef071fd3863c0a6de503098c52b48ac7f1b67ea80707469cd24` |
| Pastaza | 61 793 | `ac9d8a8a515983113ba752895be9392f5dd399d9e38e64a923215cc8ad58a800` |
| Pichincha (2025-08-04) | 2 171 518 | `7b560761eb41dadf48d958d9296d7a6ca79f3f5728aa078b60b46be78144fe38` |
| Santa Elena | 131 301 | `66e687d4c6176f93397127278a1a146a1ec027fe4b75094b91cb5e2c91828096` |
| Santo Domingo | 267 118 | `d2002d57af3b9a03ce9f0614c53dec32a3a69c5e1a6837e2f0df220fc882c11e` |
| Sucumbíos | 109 149 | `468cf4c94985f00b8305d146c75d07f83197f0acc2745c159a8971a35857a3f8` |
| Tungurahua | 305 725 | `306086b2da4f5c55a01bf5c67ed7b0228244abd13f96076f3edfba6f12d5814a` |
| Zamora Chinchipe | 65 104 | `1914a1bb170b9fe23e0deb16d87f40a563a6c2ec505f93025ba69822f96d1eab` |

| Paso | Resultado |
|---|---|
| P-FMT, 24 provincias | Todas con la cabecera `SRI-2026-08`, incluidas Guayas y Pichincha. UTF-8, separador `|` y 0 filas malformadas. RUC de 13 dígitos en todas. Tipo: solo `PERSONA NATURAL` y `SOCIEDAD`. Estado: solo `ACTIVO`, `SUSPENDIDO` y `PASIVO`. Ninguna etiqueta oculta. Vocabulario sin cambios |
| Minimización (una entrega) | 61 s. 8 557 682 filas leídas; 7 751 100 de personas naturales descartadas; 806 582 escritas (70,1 MB) |
| Importación | 265 s; memoria máxima 2,4 GB. **576 201 organizaciones**, 0 rechazos, 0 con actividad no determinada y 21 466 con nombre comercial descartado. Estados: 302 425 activas, 86 127 suspendidas y 187 649 inactivas (`PASIVO`) |
| Instantánea `H11-UED-SEL-1.0.0` | 87 s; memoria máxima 2,6 GB. 145,7 MB, dentro del tope de 160 MiB; 28,6 MB comprimidos. 187 558 con nombre comercial y 273 776 no activas. Huella `a28c224d489c0a2f89fd213f03c44f447f528f245a578cf3232bf735d581e4ee`; verificada en 21 s |
| Búsqueda (Node, 20 consultas genéricas) | Carga en 3,3 s; p50 119 ms y p95 149 ms; 974 MB de memoria residente |
| Edge, escritorio | Catálogo listo en 7,0 s; montículo JS de 220 MB. Latencia de 70 a 137 ms. Encuentra por razón social, nombre comercial y RUC, con y sin espacios. 16 peticiones, 0 a otros orígenes, sin almacenamiento ni cookies |
| Edge, móvil emulado | Catálogo listo en 13,3 s; latencia de 409 a 657 ms; sin desbordamiento horizontal |

**Correcciones indispensables de 025-H, con pruebas:**
1. **Razones sociales de más de 300 caracteres** (hasta 812): dejaban fuera a 104 RUC. En H11 el límite es de 1 000 caracteres (`MAX_NAME_H11`); el ordinario sigue en 300.
2. **Nombres que se normalizan como cadena vacía** (solo signos): 1 razón social y 11 nombres comerciales. HERMES los aceptaba y el cargador web rechazaba la instantánea entera. En H11, el cargador web los admite: no coinciden con ninguna búsqueda por nombre, y la organización se encuentra por su RUC.

El primer intento de importación, con 104 RUC menos, se borró sin usarse.

## 6. Verificación del código (025-G)

- **Python** (contenedor, Python 3.13): 126 pruebas aprobadas en `test_hermes_ued.py`, `_her09`, `_her10a`, `_sri_ruc`, `test_h11_sri_ruc_minimize.py` y `test_hermes_ued_h11.py`.
  - Incluyen las huellas fijadas del UED R0/S0, que no cambian.
  - Pruebas nuevas o ajustadas: varias provincias en una entrega, consolidación del nombre comercial y contrato de 6 columnas con el nombre comercial opcional.
  - Ruff y mypy estricto, sin errores.
- **Web:** 50 pruebas de Node aprobadas (`research-selector`, `research-h11` y `research-prototype`, que cubren el orden de resultados de la búsqueda). `npm run lint` y `npm run typecheck`, correctos.
- **Edge:** escritorio y móvil emulado sobre el escenario nacional, con la topología aislada. Peticiones de la página: 16, con 0 a otros orígenes. Sockets del contenedor web: solo el reenviador. Registros sin datos.

# HERMES HER-10a — Instantánea del selector `SYN-UED-SEL`: registro

**Estado:** **cerrado técnicamente, exclusivamente para R0/S0** ([acta 024-F.15](HERMES-HER-10A-CLOSURE.md), que prevalece sobre este registro). Implementado con datos exclusivamente sintéticos en la rama `work/her-07-design` sobre `a95d6b2`, con las correcciones de la revisión en `c306c92`; sin integrar en `main`. Lo autorizó el responsable en 024-F.14 tras cerrar HER-08 y HER-09 ([acta de HER-09 §7 y §8](HERMES-HER-09-CLOSURE.md#7-decisiones-del-responsable-024-f14)).

**Límites:**

- Solo HERMES y el dominio A. Sin `web`, sin el dominio B, sin campañas, sin rutas HTTP y sin red.
- Sin base de datos nueva, migraciones ni dependencias.
- Sin fuentes reales. Sin DEV ni DEMO.
- **HER-10b (selector) no está autorizado.** R1 no está autorizado; Puertas B y B-R cerradas.

## 1. Decisiones aplicadas

| Decisión | Contenido | Alcance |
|---|---|---|
| **O-15 resuelta: `UED-NORM-3`** | La normalización compartida usa solo operaciones que un navegador tiene con el mismo significado: minúsculas Unicode por defecto (`str.lower` / `toLowerCase`) en lugar de `casefold`, y eliminación de **toda** la categoría `M` (`\p{M}`) en lugar de los caracteres con clase combinante. Sigue convirtiendo en espacio las categorías `P`, `S`, `Z` y `C` y colapsando los espacios. La definición literal para el dispositivo está en `normalize.py` | D28-06 (ya aceptada), sin ampliarla |
| **DU-10: formato propio `UED-SEL v1`** | §2. MNEMOSYNE solo admitirá los formatos que conozca, y uno desconocido falla de forma cerrada (AC28-40) | R0/S0 |
| **D28-07, solo en lo que afecta a la instantánea** | La instantánea lleva los grupos V18 y V20 ya calculados, para que la derivación se haga en el dispositivo y la respuesta solo lleve V18, V20, P18 y PAR. **No se aceptan** las rutas, los estados ni la validación en el servidor, que son de HER-10b | R0/S0 |
| **D28-10, solo en lo que afecta a la instantánea** | Cada instantánea es un único archivo con código propio, cuya huella es su SHA-256. Así una campaña puede fijar exactamente una (código y huella), y el dominio B nunca guarda su contenido. Registrarla en la campaña es de HER-10b | R0/S0 |
| **Solo entregas P1** | Mientras sigan abiertas V-06 y V-07, se rechaza la proyección de una versión con alguna fuente P2 o P3 (`not_p1`) | Vinculante ([acta de HER-09 §7](HERMES-HER-09-CLOSURE.md#7-decisiones-del-responsable-024-f14)) |

El texto de ADR-0028 no se modifica (AGENTS.md §4.3). D28-07 y D28-10 siguen *Propuestas* en todo lo demás, igual que D28-08 (D-41).

**Efecto de `UED-NORM-3` en las huellas.** Con los datos sintéticos actuales, la regla nueva da exactamente las mismas formas normalizadas; solo cambia la versión que registra el manifiesto. Con la etiqueta antigua, la regla nueva reproduce `51447a48…7354` (HER-08) y `427dc8ff…fd2f` (HER-09, versión 1.0.0). Las nuevas huellas de referencia son:

- datos de prueba de HER-08: `fee84cc68e0b6b5511de24b5feba1b102138a5478a08cde7f66b1cf00db2c95c`;
- versión 1.0.0 de 200 organizaciones de HER-09: `46855785b70f3b9ed5f7a278c3c096b861148ded6e32980c5ef8bc688483c1f3`.

**Actualización de la huella de referencia de HER-08 (R10-07, resuelta en 024-F.17).** Esta sección es el único registro de la sustitución de `UED-NORM-2` por `UED-NORM-3`. La huella de referencia **vigente** de los datos de prueba de HER-08 es `fee84cc6…c95c`. `51447a48…7354` sigue siendo la huella del alcance cerrado en el [acta de HER-08](HERMES-HER-08-CLOSURE.md), que con la etiqueta `UED-NORM-2` se reproduce igual. Por decisión del responsable, la nota posterior que se había añadido al acta de HER-08 se retiró, y el acta vuelve al contenido exacto que aceptó (`a95d6b2`).

La huella del generador no cambia (`6990e98b…8707`). Una versión almacenada o escrita con `UED-NORM-2` ya no se reconstruye byte a byte con el código actual, igual que ocurre con otra versión de Unicode. En R0/S0 solo hay perfiles desechables.

## 2. Formato `UED-SEL v1` (DU-10)

Un único archivo JSON canónico: claves ordenadas, sin espacios, UTF-8, salto de línea final y ninguna marca de reloj. **Su huella es el SHA-256 del archivo completo.** Contiene:

| Clave | Contenido |
|---|---|
| `format` | `"UED-SEL v1"` |
| `snapshot` | Código `SYN-UED-SEL-x.y.z` |
| `catalog` | `release` y `fingerprint` de la versión del catálogo proyectada |
| `normalization` | `version` (`UED-NORM-3`) y `unicode` del generador |
| `groups` | Grupos V18 admitidos y regla V20 (`SYN-MAP-0.1`) |
| `seed` | 32 dígitos hexadecimales que fijan el orden |
| `counts` | `entries`, `inactive` y `former_names` |
| `entries` | Lista de entradas (tabla siguiente) |

**Entrada**, con exactamente estas claves (diseño §6.2):

| Clave | Contenido |
|---|---|
| `id` | Identificador `SYN` + 10 dígitos (DU-07) |
| `name`, `name_norm` | Razón social y su forma normalizada |
| `trade`, `trade_norm` | Nombre comercial y su forma, o `null` |
| `former` | Nombres anteriores `{name, norm}` (DU-05, rotulados como «nombre anterior» en la interfaz) |
| `v18`, `v20` | Grupos para la derivación (`v20` puede ser `null`) |
| `province` | Provincia registral, solo para distinguir homónimos; nunca alimenta V02 ni V16 |
| `status` | `active` o `inactive` (suspendida, cerrada o ya no declarada por ninguna fuente) |

**No contiene:** identificador interno, establecimientos (AC28-10), cantón, fechas, fuentes, afirmaciones, conflictos, historial, código de actividad, clase de origen ni ninguna persona natural.

**Orden.** Las entradas se ordenan por `SHA-256(seed ‖ identificador)`. La posición cambia con cada semilla y no sirve de identificador. El orden es reproducible con la misma semilla e independiente del lenguaje. Si el operador no da semilla, el comando genera una aleatoria y la imprime.

**Comprobación (`verify_snapshot`).** Es la que debe hacer cualquier consumidor antes de usar el archivo, y falla de forma cerrada si:

- la huella no es la esperada (`fingerprint_mismatch`);
- el formato es desconocido (`unknown_format`, AC28-40);
- sobra o falta alguna clave, un grupo no es admitido o un nombre no es sintético;
- la versión de normalización no es `UED-NORM-3`;
- el orden o los recuentos no corresponden;
- los bytes no son la representación canónica de su propio contenido (`malformed`).

Con la misma versión de Unicode, recalcula también las formas normalizadas.

**Tamaño.** Hay un umbral configurable (`--max-bytes`). El valor por omisión, 32 MiB, es un tope técnico y **no la decisión DU-02**, que sigue abierta.

## 3. Contrato de consumo para HER-10b (preparado, no implementado)

El formato está pensado para que el navegador lo use sin enviar ningún nombre, identificador ni búsqueda al dominio de investigación:

1. **Descarga completa y común (opción L de D-41, pendiente).** Se pide el archivo estático al mostrar el ítem, a todas las personas que llegan a él, con `credentials: "omit"`, `referrerPolicy: "no-referrer"` y sin K02 ni ningún identificador, desde una ruta estática distinta de la de envío.
2. **Comprobación local.** SHA-256 del archivo con WebCrypto, comparado con la huella fijada en la campaña, más el formato `UED-SEL v1`. Si algo falla, el selector queda sin catálogo y se ofrecen las demás rutas, sin enviar nada (AC28-25).
3. **Búsqueda local.** Se normaliza la consulta con la definición literal de `UED-NORM-3` y se busca por subcadena sobre `name_norm`, `trade_norm` y `former[].norm`, o por igualdad sobre `id`. La consulta tiene entre 3 y 100 caracteres, y se devuelven hasta 20 resultados ordenados por forma normalizada y posición. Consulta, resultados y selección solo están en memoria.
4. **Derivación en el dispositivo.** De la entrada confirmada solo salen `v18` y `v20` hacia la respuesta, con P18 y PAR. El servidor del dominio B no recibe nada que permita reconstruir la entrada y nunca recibe el archivo: solo conoce el código y la huella que fija la campaña.

## 4. Implementación

| Elemento | Contenido |
|---|---|
| `themis/hermes/ued/normalize.py` | `UED-NORM-3` |
| `themis/hermes/ued/snapshot.py` | Proyección pura (`project`), lectura de una versión escrita y verificada (`from_release`), comprobación (`verify_snapshot`) y escritura sin sobrescribir (`write_snapshot`, con `fsync`). Solo biblioteca estándar; errores con códigos cerrados y sin encadenar valores |
| `themis/hermes/ued/__main__.py` | `snapshot` y `verify-snapshot`. Solo imprimen códigos, recuentos, tamaños, semilla y huellas, nunca nombres ni identificadores |
| `tests/fixtures/ued/normalization-vectors.json` | Cuatro vectores nuevos que distinguen `UED-NORM-2` de `UED-NORM-3`: `ẞ`, una marca envolvente (`Me`), una marca espaciadora con clase combinante 0 (`Mc`) y un espacio de anchura cero (`Cf`) |
| `tests/test_hermes_ued_her10a.py` | Seis pruebas (§5) |

La instantánea solo se genera desde una versión **escrita** del catálogo, comprobada con sus `SHA256SUMS`. Generarla desde la base exige el almacén del perfil desechable y no se necesita en HER-10a.

## 5. Pruebas y resultados

| Ejecución | Resultado |
|---|---|
| Ruff (`check` y `format --check`) y mypy estricto en `apps/api` | Sin errores (152 archivos; 134 con mypy) |
| `test_hermes_ued.py`, `test_hermes_ued_her09.py`, `test_hermes_ued_her10a.py` y `test_research_architecture.py`, sin base de datos ni red | **94 aprobadas** |
| Cobertura de líneas | `snapshot.py` 95,0 %; `normalize.py` 97,0 %; `__main__.py` 80,1 % |
| `scripts/test-ued.ps1` (el almacén usa la normalización) | **7 de 7 aprobadas**; migraciones 0011 > 0012 > 0011 > 0012; degradación con datos rechazada y 10 942 afirmaciones intactas |
| Equivalencia de O-15 en el navegador (sonda fuera del repositorio, `node:24.18.1-alpine` por digest, sin red) | La definición literal en JavaScript da las **20 salidas esperadas de 20**, con Unicode 17.0 / ICU 78.3. Como control, la regla `UED-NORM-2` discrepa en 3 de 20 |
| Regla nueva con la etiqueta antigua | Reproduce `51447a48…7354` y `427dc8ff…fd2f`: los datos no cambian |

**Qué prueba cada caso de `test_hermes_ued_her10a.py`:**

1. **Proyección minimizada (AC28-13, AC28-10):** las mismas organizaciones que la versión, con exactamente las claves de §2. Las inactivas y los nombres anteriores están presentes. No aparece nada de establecimientos, cantones, fuentes, conflictos, historial, fechas, actividad, clase ni personas naturales.
2. **Reproducible y verificable:** los mismos bytes con la misma semilla; otro orden con otra semilla; la huella del catálogo coincide con la del directorio verificado.
3. **Rechazos de la proyección:** `not_p1`, `not_synthetic`, `duplicate_identifier`, `too_large`, `snapshot_code`, `seed` e `invalid_release` (versión manipulada), sin encadenar la excepción.
4. **Comprobación de cierre (AC28-40):** formato desconocido, huella distinta y diez alteraciones (clave extra, grupo de persona natural, forma alterada, nombre no sintético, orden, recuentos, versión de normalización, clave de cabecera, bytes no canónicos y UTF-8 inválido).
5. **Comandos:** escriben exactamente los bytes de la proyección y no sobrescriben (salida 3). `verify-snapshot` acepta la huella correcta y rechaza otra. Ninguna salida contiene un identificador `SYN` ni un nombre.
6. **AC28-42:** el contrato OpenAPI no contiene rutas de UED, instantánea, empleador ni selector.

AC28-26 y AC28-36 siguen cubiertos por las pruebas de arquitectura del paquete: solo biblioteca estándar, red solo en `simulated.py` y nada fuera del paquete lo importa. Ahora incluyen `snapshot.py`.

## 6. Mediciones (DU-02)

Una ejecución por tamaño, en `themis-api:testher09`, sin red. Versión 1.0.0 con seis fuentes y `SYN-PREC-0.2`.

| Organizaciones | Instantánea (bruta) | gzip -9 | Proyección | Comprobación | Memoria máxima del proceso |
|---|---|---|---|---|---|
| 9 440 | 2,45 MB | 203 kB | 0,42 s | 0,31 s | 113 MiB |
| 47 076 | 12,19 MB | 1,03 MB | 3,15 s | 1,44 s | 488 MiB |

- Unos 259 bytes por organización sin comprimir y unos 22 con gzip. Extrapolando, 100 000 organizaciones darían unos 26 MB brutos y 2,2 MB comprimidos.
- La estimación de HER-09 (11 bytes comprimidos por organización) no incluía las formas normalizadas ni los nombres anteriores.
- La memoria incluye la construcción del catálogo.
- Los nombres reales serán más largos. **DU-02 y D-41 siguen pendientes de decisión.**

## 7. Estado de los criterios

| AC | Estado |
|---|---|
| AC28-13 | **Verificado** para R0/S0 (instantánea) |
| AC28-10 | **Verificado** en la instantánea: no contiene establecimientos |
| AC28-40 | **Verificado en HERMES** (comprobación pura). La apertura de la campaña es de HER-10b |
| AC28-26, AC28-36 y AC28-42 | Verificados para la instantánea |
| AC28-06 | **Verificado del lado de HERMES y con la definición literal del navegador en Node.** La prueba en el navegador real es de HER-10b |
| AC28-14 a AC28-25, AC28-27 y AC28-28 | HER-10b |

## 8. Limitaciones

1. **Unicode del dispositivo.** El navegador puede tener otra versión de Unicode que el generador; la instantánea registra la del generador. Con caracteres poco frecuentes, una consulta podría normalizarse distinto y no encontrar una entrada. No afecta a la privacidad. HER-10b debe ejecutar el vector compartido en los navegadores objetivo.
2. **Tamaño y análisis en el dispositivo** (§6). Con catálogos reales, la descarga y el análisis del JSON en dispositivos modestos están por medir (DU-02, D-41).
3. **Integridad, no autenticidad.** La huella fijada en la campaña garantiza que el archivo es el esperado, pero no hay firma.
4. **Solo P1** hasta resolver V-06 y V-07.
5. La instantánea no se genera desde la base de datos.

## 9. Condiciones de cierre técnico

1. Revisión independiente de HER-10a y aceptación del responsable.
2. Sin migraciones, DEV ni DEMO. Integrar en `main` requiere una autorización aparte.

# HERMES HER-09 — Persistencia, catálogo sintético y proveedores simulados del UED: registro

**Estado:** **implementado con datos exclusivamente sintéticos**, en la rama `work/her-07-design` a partir de `1f697f3`, sin integrar en `main` y **sin cierre técnico**. El responsable autorizó los bloques 1 a 6. Durante la verificación apareció un defecto bloqueante (L-H9-1, §2); el responsable autorizó la solución A con condiciones, que está aplicada. **La [verificación focalizada](HERMES-HER-09-VERIFICATION.md) sobre `65c1009` la declara incompleta (V-01 y V-02): NO CONFORME para el cierre técnico.** Las condiciones de cierre vigentes están en el acta, §6. V-01, V-02, V-03 y V-05 se corrigieron después (acta §8); el incremento sigue **sin cierre técnico**. La revisión independiente de CPU-A (024-F.12) y las correcciones D-01, V-03b, V-16, V-17 y V-18 (024-F.13) constan en el acta, §9 a §11. El estado vigente y las condiciones de cierre están en el [acta de cierre propuesta](HERMES-HER-09-CLOSURE.md), que prevalece sobre este registro.

- [ADR-0028](adr/0028-directorio-unificado-empleadores.md): aceptado parcialmente, solo para R0/S0 (D28-01 a D28-06 y D28-11 a D28-14); D28-07 a D28-10 siguen *Propuestas*.
- HER-08 sigue conforme para R0/S0. Su huella de referencia `f903fea5…ed7f` no cambia.
- El texto de ADR-0028 no se modifica (AGENTS.md §4.3). La regla de L-H9-1 (§2) concreta el fallo cerrado de D28-04 sin ampliarlo. Si el responsable quiere dejarla en el ADR, tendrá que hacerlo con un ADR nuevo o con su autorización expresa.

**Límites:**

- Solo datos sintéticos: identificadores `SYN` y nombres «SINTÉTICA».
- La única red es la de bucle local (`127.0.0.1`) de los simuladores P2 y P3, dentro de las pruebas. Sin conexiones externas ni consultas a servicios del Estado.
- Sin rutas HTTP de producción, sin selector ni instantánea (HER-10) y sin cambios en MNEMOSYNE ni en el dominio B.
- Sin DEV ni DEMO: la migración `0012` solo se aplicó en perfiles desechables. `main` sigue en `0011_temporal_attribution`.
- Sin dependencias nuevas: `themis.hermes.ued` usa solo la biblioteca estándar. El almacén `themis.hermes.ued_store` usa SQLAlchemy, que ya era dependencia de la API.
- R1 no autorizado; Puertas B y B-R cerradas.

## 1. Qué se implementó

| Bloque | Implementación |
|---|---|
| 1. Persistencia y migración | `0012_ued_directory` (cadena del dominio A, después de `0011`). Tablas en §3. Almacén `themis/hermes/ued_store.py`. Rol dedicado `themis_ued_importer` (`infra/postgres/ued-role-grants.sql`) |
| 2. Historial de versiones | Con una versión anterior verificada, cada organización registra `renamed`, `status_changed` o `absent_from_sources`, acumula sus nombres anteriores y guarda `last_seen_in`. Las organizaciones que ninguna fuente declara ya se arrastran como cerradas. El manifiesto incluye `previous` y `counts.history`. La versión anterior nunca se reescribe |
| 3. Fuentes sintéticas nuevas | Todas minimizadas: `SYN-EPS`, `SYN-NFL`, `SYN-PUB` y `SYN-HEALTH`. Los establecimientos sin titular se cuentan con el motivo `unlinked_establishment` y no se enlazan. Para la transición, `SYN-TAX2` (otro vocabulario) y `SYN-SOC2` (registro societario minimizado, §2). Generador determinista `SYN-UED-GEN-1` (ediciones `1.0.0` y `1.1.0`) |
| 4. Medición | `measure.py`: tiempos, tamaños, memoria máxima y **estimación** del tamaño de la instantánea (DU-02). No es el formato de HER-10. Resultados en §5 |
| 5. P2 y P3 simulados | `simulated.py`, el único módulo con red: solo `http.client` y solo `127.0.0.1`. P2 rechaza redirecciones, controla tamaño, tipo, expansión de gzip y huella publicada (`.sha256`) y detecta respuestas incompletas. P3 envía solo identificadores `SYN` canónicos, en lotes, con intervalo mínimo, y rechaza filas no pedidas. Fuera de `127.0.0.1`, P2 y P3 siguen desactivados (`mode_not_enabled`) |
| 6. Cambio de proveedor y vuelta atrás | Conjuntos de precedencia versionados: `SYN-PREC-0.1` (HER-08), `SYN-PREC-0.2` (seis fuentes) y `SYN-PREC-0.3` (todas minimizadas: `SYN-TAX2` y `SYN-SOC2` sustituyen a `SYN-TAX` y `SYN-SOC`). La comparación en sombra (`transition.compare`) devuelve solo recuentos agregados |

CLI: subcomandos `generate` y `measure` y opciones `--precedence` y `--previous`. El almacén no tiene CLI en HER-09: solo se usa en las pruebas del perfil desechable.

## 2. Defecto bloqueante L-H9-1 y su corrección

**Hallazgo:** con `SYN-PREC-0.3` original (`SYN-TAX2` minimizada junto con `SYN-SOC` sin minimizar) llegaron al almacén valores marcados como «PERSONA NATURAL». La exclusión de personas naturales dependía de que la fuente clasificadora (`SYN-TAX`) entregara esas filas y las declarara como tales. Una fuente minimizada no las entrega, y los identificadores que `SYN-SOC` publica como sociedades dejaban de excluirse. La prueba los detectaba por marcador, sin mostrar valores.

**Corrección autorizada (solución A con condiciones).** La verificación desmiente las filas 2 y 3 de la tabla siguiente (V-01 y V-02): un identificador que solo declara una fuente no minimizada que no es clasificador se sigue admitiendo, y una fila excluyente con un identificador ilegible no excluye a nadie. `pipeline.classification()` se aplica en `build()` antes de adquirir ninguna fuente y otra vez en `assemble()`.

| Condición del responsable | Cómo se cumple |
|---|---|
| Fallo cerrado antes de persistir | La publicación se rechaza entera (`no_classifier`) antes de leer ninguna fuente. La prueba de base de datos comprueba que los recuentos de las tablas no cambian |
| Clasificación positiva como organización por una fuente admitida | Cada registro admitido lleva una clase de organización explícita de su propia fuente. `OrganizationClass` no tiene clase de persona natural ni valor por defecto. La base rechaza otra clase. Prueba: cada organización tiene al menos una afirmación de clase |
| La ausencia de personas naturales no prueba que el resto sean organizaciones | Si hay alguna fuente no minimizada, la autoridad de clase (primera fuente de la precedencia de `organization_class`) debe ser un **clasificador declarado**: un contrato sin minimizar cuyo vocabulario declara personas naturales fila a fila (`NATURAL_PERSON_CLASSIFIERS`). La declaración se vincula al significado del contrato (código, versión, columnas y minimización), no a sus límites de tamaño. Se rechazan: `SYN-SOC` sola, `SYN-SOC` por delante de `SYN-TAX`, un contrato de `SYN-TAX` con otra versión u otras columnas, y una autoridad minimizada con una fuente no minimizada |
| Fuentes previamente minimizadas para cualquier importación real | Sin cambios: una licencia no sintética exige un contrato minimizado (`not_minimized`). Lo comprueba una prueba |
| Sin listas, huellas ni identificadores de personas naturales entre versiones | Los identificadores excluidos solo existen en memoria durante una publicación. Una prueba comprueba que ninguna versión publicada contiene esos identificadores, sus SHA-256 ni el marcador |
| El xfail pasa a prueba normal; rechazo de fuentes incompatibles y transición válida | `test_x_provider_switch_l_h9_1` (base de datos) y `ClassificationTest` (sin base de datos). La transición `SYN-PREC-0.2` → `SYN-PREC-0.3` conserva exactamente las mismas organizaciones y los mismos grupos V18/V20 |

## 3. Esquema `0012_ued_directory`

Tablas en el esquema `atlas`, todas inmutables: los disparadores rechazan `UPDATE`, `DELETE` y `TRUNCATE`.

| Tabla | Contenido |
|---|---|
| `ued_sources` | Fuente, institución, conjunto de datos y licencia (`synthetic` o `revoked`). Solo admite un cambio, una única vez: la revocación |
| `ued_source_releases` | Entrega de una fuente: modalidad, origen (solo bucle local para P2 y P3), versión publicada, huellas de entrada, contrato y registros, filas leídas y admitidas. Única por (fuente, entrada, contrato, registros): almacenar otra vez la misma entrega no duplica nada |
| `ued_rejection_counts` | Recuentos por motivo cerrado, nunca valores |
| `ued_organizations`, `ued_establishments` | Identificador `SYN` y códigos de establecimiento |
| `ued_claims` | Afirmación por versión de fuente, organización y atributo, con valor normalizado para los nombres (resuelve O-8). La clase solo admite las cinco clases de organización |
| `ued_precedence_sets` | Conjuntos de precedencia versionados |
| `ued_catalog_releases` | Versión del catálogo con su manifiesto; la base comprueba que `sha256(manifest)` coincide con la huella. Enlace a la versión anterior |
| `ued_catalog_sources`, `ued_catalog_carried` | Entregas que componen cada versión y organizaciones arrastradas como cerradas |

- Una fuente revocada no admite nuevas entregas ni nuevas versiones de catálogo (`ued_source_revoked`).
- La degradación se rechaza si hay datos.
- `themis_app` no tiene ningún privilegio sobre estas tablas. `themis_ued_importer` puede leer, insertar y revocar.
- `persist()` reconstruye la versión desde la base y la compara byte a byte con lo publicado antes de confirmar (`rebuild_mismatch`).

## 4. Pruebas y resultados

| Conjunto | Resultado |
|---|---|
| `tests/test_hermes_ued.py` (HER-08) y `tests/test_hermes_ued_her09.py`, más la arquitectura de investigación | **83 aprobadas**, 5 omitidas (las de base de datos, fuera de su perfil). Ruff y mypy estricto sin errores en 18 archivos |
| Cobertura de `themis.hermes.ued` | 88–99 % por módulo; `__main__.py` 74 % |
| `scripts/test-ued.ps1`: PostgreSQL 17 desechable (imagen anclada por digest), red Docker interna, credenciales propias, sin DEV ni DEMO | **5 de 5 aprobadas**. Migraciones 0011 → 0012 → 0011 → 0012 sobre una base vacía; con datos, la degradación se rechaza y las 10 942 afirmaciones quedan intactas |

Huellas fijadas (Unicode 15.1.0):

- HER-08: `f903fea54b5d3a4f78bb427daf456ff27b0d31c9fca671f3be0ba87148c6ed7f`, sin cambios.
- Entregas generadas, 200 organizaciones y siete fuentes: `6990e98b8fb7cc7c69db703ae55fbcae232d4c096440e15e08e75ff16e088707`.
- Versión 1.0.0, 200 organizaciones, `SYN-PREC-0.2`: `427dc8ff6f7bdcd55fb3da4e215a5fb19e7377b81b2748ff77f6e33f78f3fd2f`.

## 5. Mediciones (DU-02)

Cada tamaño se midió una vez, en su propio proceso, en un contenedor `themis-api:test` sin red del equipo TRABAJO. Proceso en memoria con seis fuentes y `SYN-PREC-0.2`, sin persistencia. Las cifras son orientativas y no sirven como referencia de rendimiento.

| Tamaño | Organizaciones | Afirmaciones | Tiempo total (generar / ingerir / ensamblar / escribir) | Memoria máxima | `organizations.jsonl` | Instantánea estimada (bruta / gzip) |
|---|---|---|---|---|---|---|
| 10 000 | 9 440 | 113 349 | 3,7 s (0,4 / 1,8 / 0,7 / 0,7) | 113 MiB | 5,6 MB | 1,12 MB / 109 kB |
| 50 000 | 47 076 | 564 115 | 18,4 s (2,1 / 8,7 / 3,9 / 3,7) | 487 MiB | 28,1 MB | 5,60 MB / 539 kB |
| 100 000 | 94 124 | 1 127 029 | 38,8 s (4,3 / 18,4 / 8,4 / 7,7) | 954 MiB | 56,1 MB | 11,2 MB / 1,08 MB |

Huellas: 10 000 `c8e51578…abc9`; 50 000 `77969261…5b7d`; 100 000 `305fe15c…508a`.

- El crecimiento es lineal. La estimación sale a unos 11 bytes comprimidos por organización.
- Los nombres sintéticos son cortos, así que un catálogo real ocuparía más.
- La memoria, en torno a 10 KiB por organización, obliga a procesar por flujo antes de volúmenes reales.
- DU-02 y D-41 siguen pendientes de decisión.

## 6. Estado de AC28 en HER-09

| AC | Estado | Nota |
|---|---|---|
| AC28-07 | Verificado | Seis fuentes; organizaciones con tres o más afirmaciones |
| AC28-08, AC28-09, AC28-12 | Verificados en HER-08 | El generador produce además homónimos y conflictos de actividad, sin prueba específica por volumen |
| AC28-10 | Verificado (parte HERMES) | `SYN-HEALTH` cuenta y no enlaza los establecimientos sin titular. La exclusión de la instantánea es de HER-10 |
| AC28-11 | Verificado | Cambio de nombre, cambio de estado y organización arrastrada como cerrada, en memoria y en la base. Desde 024-F.13 (V-17), solo se arrastra como cerrada una organización que ya no declara ninguna fuente, y la versión anterior debe coincidir con la reconstruida desde la base (V-16) |
| AC28-13 | HER-10 | Instantánea |
| AC28-29 | Verificado | P1 y P2 (plano y gzip) dan las mismas organizaciones, afirmaciones y rechazos; P1 y P3 dan las mismas organizaciones y afirmaciones |
| AC28-32 | Verificado | Redirección, tipo, expansión, huella publicada, respuesta incompleta, estado HTTP y tiempo agotado. Solo orígenes de bucle local |
| AC28-33 | **Parcial** | Verificado: solo identificadores, lotes, frecuencia y rechazo de filas no pedidas. Falta: (a) que el proveedor compruebe que los identificadores ya están en el UED, que hoy depende de quien llama; (b) detectar las filas pedidas que faltan (V-06); (c) probar en la base el almacenamiento de una entrega P3, que la base admite |
| AC28-34 | **Parcial** | **Verificado en P1** (HER-08, bloque 0) y, en P2 y P3, para el tiempo agotado, la respuesta incompleta y el estado HTTP: no hay versión. **No verificado:** en P3, un resultado al que le faltan filas pedidas produce una versión que cierra esas organizaciones (V-06); en P2, un cuerpo truncado sin longitud declarada o sin huella publicada se acepta (V-07). Hasta corregir V-06 y V-07, las versiones con entregas P2 o P3 no pueden servir de base a una instantánea (HER-10a) |
| AC28-37 | Verificado (parte HERMES) | `SYN-TAX2` y `SYN-SOC2` con otros vocabularios: las mismas organizaciones y grupos V18/V20, sin cambios en MNEMOSYNE. La versión anterior guardada conserva su huella. La instantánea es de HER-10 |
| AC28-38 | Verificado | Solo recuentos; ningún identificador ni nombre |
| AC28-39 | Verificado | Volver a `SYN-PREC-0.2` reproduce exactamente organizaciones y afirmaciones |
| AC28-40 | HER-10 | Formato de la instantánea |
| AC28-41 | Verificado (R0/S0) | La revocación impide nuevas importaciones, en el almacén y en la base, y las versiones anteriores siguen verificándose. Qué hacer con lo ya publicado depende de D-24 |

## 7. Limitaciones

1. **Clasificadores declarados en el código.** La lista `NATURAL_PERSON_CLASSIFIERS` solo contiene el contrato sintético de `SYN-TAX`. Solo afecta a fuentes sintéticas no minimizadas, que no pueden ser reales.
2. **La minimización previa es una garantía del proveedor.** THEMIS no puede detectar una persona natural publicada como sociedad por una fuente minimizada. La lista de comprobación de D-40 debe exigirlo por escrito.
3. **Inmutabilidad.** Si una fuente declara más tarde persona natural un identificador, sus afirmaciones anteriores siguen guardadas. Las versiones posteriores lo excluyen; cualquier purga espera a D-24.
4. **Proceso en memoria** (§5). El límite por defecto de 200 000 filas por contrato se supera hacia las 155 000 organizaciones en `SYN-TAX`; la medición lo eleva solo para sí misma.
5. **`test-dike.ps1` no se ha ejecutado con la cabeza `0012`.** La imagen de prueba no se reconstruyó, porque reconstruirla requiere red externa. Alembic ejecuta toda la degradación en una sola transacción, de modo que el rechazo de `0011` también deshace el paso por `0012`, pero no está probado con la suite de DIKE.
6. No se midió la cobertura de `ued_store.py`, que solo se ejecuta en el perfil desechable.
7. Siguen abiertas O-9, O-11 y O-13 (documentada); O-15 corresponde a HER-10. O-8 queda resuelta.

## 8. Condiciones de cierre técnico

1. Verificación independiente y focalizada de HER-09, incluida la corrección de L-H9-1, y aceptación del responsable.
2. Ejecutar `scripts/test-dike.ps1 -Build` con una imagen que contenga `0012`, donde la construcción esté autorizada, para confirmar la suite de DIKE y su ciclo de degradación con esa cabeza.
3. Cierre técnico formal de HER-08, pendiente del responsable.
4. Ninguna migración en DEV o DEMO sin autorización expresa. Integrar en `main` requiere una autorización aparte.

**Antes de cualquier fuente real** (fuera del cierre de HER-09): D-40, D-33 y D-34, revisión jurídica (D-26), D-24 para revocaciones y purgas, una cláusula de minimización previa que excluya expresamente a las personas naturales, y procesamiento por flujo.

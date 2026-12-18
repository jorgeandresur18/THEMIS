# Cotejo final y acta de aceptación documental del complemento S0 v0.4 y ADR-0023

**024-D.7 · 2026-12-18 · TRABAJO · R0/S0 exclusivamente.** La sesión 024-D.7 hizo el cotejo final en la rama `work/her-05-r0` y en una sesión distinta de las que redactaron los documentos (024-D.2 a 024-D.6.1). Por autorización expresa del Ing. Jorge Andrés Urgilés (PROMPT 024-D.7), y con resultado favorable, esta acta da vigencia **exclusivamente para R0/S0** al [complemento S0 v0.4](MNEMOSYNE-S0-v0.4-BATCH-COUNTERS-ADDENDUM.md) y al [ADR-0023](adr/0023-importacion-atomica-lotes-canal-c.md), ambos en su revisión 4. Siguiendo el precedente de 024-C.10, los textos evaluados **no se modifican**: se conservan sus rótulos de borrador y de propuesta como parte del [paquete histórico de revisión](HERMES-HER-05-REVIEW-PACKAGE.md), y esta acta prevalece sobre esos rótulos.

**HER-05 no queda cerrado técnicamente.** Su cierre exige verificar PostgreSQL 17.12 en CASA según el [procedimiento](HERMES-HER-05-CASA-PROCEDURE.md), con las correcciones de §4.

## 1. Integridad

| Elemento | Valor | Resultado |
|---|---|---|
| Rama y HEAD cotejados | `work/her-05-r0` en `d085c40f084e3170e752fd2d28c3eef573aa5546`, igual en local y en `origin` | Conforme |
| `main` | `54473a3fc85bc873e400ace7e224c9984ec421bc`, igual en local y en `origin` | Conforme, sin cambios |
| Manifiesto de revisión, [HERMES-HER-05-REVIEW-SHA256.txt](HERMES-HER-05-REVIEW-SHA256.txt) | SHA-256 `ce1328e5aa4e5f71e79b87a8ed148b5d8b37196d41064d5f22bbc0c4c9ff84c1` | **3/3** |
| Manifiesto de implementación, [HERMES-HER-05-IMPLEMENTATION-SHA256.txt](HERMES-HER-05-IMPLEMENTATION-SHA256.txt) | SHA-256 `3658470b06ac564c7c9258530b785ba5ae9bd6ed38bb4d51f41873f537ca13a6` | **49/49** |
| Complemento S0 v0.4, revisión 4 | `615315b1e91f6b589a629b6f94083fb3c6563cd7df2efd75e57eaf42aed30f96` | Texto aceptado |
| ADR-0023, revisión 4 | `14af374c5ec8973f4400995bc111206f02d9758a979083f6f0fd03d2f04a561f` | Texto aceptado |

Cada entrada se verificó por dos vías: en el árbol de trabajo y en el contenido versionado en `d085c40` (`git show HEAD:<ruta>`). En total, 52 entradas sin discrepancias. El manifiesto de implementación incluye la huella del de revisión. **Ambos manifiestos se conservan sin cambios.** Los archivos que modifica 024-D.7 se enumeran en §6.

## 2. Alcance del cotejo

Por instrucción de 024-D.7, el cotejo se limitó a:
- R-01;
- R-02;
- la resolución de T-01 a T-11;
- la correspondencia entre el diseño y la implementación publicada.

**No se repitieron** la auditoría general de HER-04 ni las pruebas que requieren PostgreSQL. Las pruebas de `scripts/research/check_batches.py` **se leyeron, pero no se ejecutaron**. La única ejecución fue una regresión unitaria sin base de datos, con Python 3.13.17 (`%LOCALAPPDATA%\THEMIS\venv-py313`):
- archivos `tests/test_research_intake.py`, `tests/test_research_batches.py` y `tests/test_research_architecture.py`;
- resultado: **35 aprobadas, 43 subcasos**.

El dictamen 024-D.5 no está versionado. R-01, R-02 y T-01 a T-11 se identificaron por su formulación en el paquete, en ADR-0023 (historial, revisiones 3 y 4) y en el [registro de implementación](HERMES-HER-05-IMPLEMENTATION.md) §6.

## 3. Dictamen

**Resultado: FAVORABLE, con observaciones no bloqueantes para la aceptación documental (OC-01 a OC-06).** OC-01 y OC-02 se deben aplicar en CASA antes de ejecutar `r0002` (§4).

### 3.1 R-01: niveles de procesamiento y comprobaciones previas sin interpretar respuestas

| Requisito de diseño | Implementación verificada | Resultado |
|---|---|---|
| `batch_status` y `batch_capacity` reciben la versión y el código de lote (ADR-0023 §5.1) | Las firmas de `01_batches.sql` son `(campaign, file_digest, batch_code, instrument)` y, en `batch_capacity`, además `k02 bytea[]`. Ninguna recibe cabecera, filas ni valores | Conforme |
| E-01 y E-04 se deciden en N0 y cuentan CNT-20 (S0 v0.4 §3.2 y §5.3) | `batch_precheck` devuelve `invalid` en estos casos: versión no reconocida, no elegible o no aprobada; código de lote ya usado. Lo hace después de L1 a L6 y de la defensa del límite. `admit_batch` lo decide como CNT-20 en la versión reconocida o en la casilla residual | Conforme |
| Si el resultado previo es L1 a L6 o `invalid`, el CSV no se abre (DC4-06, IB-06) | `service.py`: con un estado distinto de `proceed`, llama a `decide(None, None, None)` sin invocar el analizador. La prueba `test_rejecting_status_never_splits_the_csv` lo comprueba con un espía, incluido `invalid` | Conforme |
| `columns` del manifiesto: en L0 solo la forma; la comparación con la cabecera es N1, en L7 (E-02) | `manifest.py` comprueba tipo, longitud y que no haya repeticiones. `parse_structure` compara la cabecera con la lista de permitidas y con `columns` (E-02). Lo cubren las pruebas `test_columns_are_only_shape_checked_at_l0` y C4-56 | Conforme |
| Con `capacity`, no se pasa de N2 (DC4-09) | La base solo recibe `{"k02_digest"}` por fila y `content_ok` nulo. El validador N3 no se invoca (`test_capacity_never_interprets_values`) | Conforme |
| Una versión no anclada en `intake` se rechaza como E-01 sin abrir el CSV | `versions.resolve` falla antes de llamar a `parse`, y se envía `decide(None, False, None)` | Conforme |
| LIM-01 | Si el plazo vence después de la comprobación previa, `batch_capacity` o `admit_batch` devuelven `deadline` y la decisión cuenta CNT-19 | Conforme (C4-31 queda pendiente de CASA) |

### 3.2 R-02: incorporación de DV-13

- DV-13 está en el complemento S0 v0.4, §9.1, con su equivalencia exigida.
- También lo recogen PL-05 y E-05, y el caso SYN-C4-57.
- Implementación:
  - `validation.py` rechaza con E-05 toda fila cuya M01a difiera de la del manifiesto o de la versión anclada;
  - la base vuelve a comprobar en L9 que `instrument_version` sea la del lote;
  - `check_batches.py` incluye el caso `c57`: una fila v0.2 y otra v0.1, que debe dar `invalid` con CNT-20 en la versión del manifiesto.
- `build_reference_batch.py` declara DV-01 a DV-13.
- **Conforme.**

### 3.3 T-01 a T-11

| ID | Verificación | Resultado |
|---|---|---|
| T-01 | Fundamento de PL-08 en RF-33 y PA-18 (S0 v0.4 §5.4) | Resuelta |
| T-02 | Propuestas enumeradas en S0 v0.4 §1.2 y marcadas **[propuesta]** en el texto | Resuelta |
| **T-03** | Al ejecutar `Select-String` sobre `01_batches.sql` y `r0002_batch_intake.py`, no aparecen `themis_research_restore`, `CONNECT` ni `restore`. Están presentes la comprobación del destino de restauración en `pg_archive.py:400` (`NOT has_database_privilege('research_importer', datname, 'CONNECT')`) y la de `check_archive.ps1:197`. Así lo describen ADR-0023 §7 y el paquete §2.2 | **Resuelta en el código y en la documentación.** El paso 2 del procedimiento de CASA tiene un defecto (OC-01) |
| T-04 | Hay una sola función `k02_digest` (ASCII), igual a `storage/submissions.py:74`. Una K02 no ASCII da E-08 en N2 y se decide en L7 sin consultar la capacidad (`test_non_ascii_key_is_decided_as_structure`) | Resuelta |
| T-05 | `research-import` depende de `research-gate` con `service_completed_successfully`. `import_batch.py` usa `load_inventory_manifest` sobre `/research/anchors.json`, montado `:ro` | Resuelta |
| T-06 | En `check_batches.py` están los casos C4-55 a C4-66, en particular `test_t06_structural_variants_campaign_and_same_file`. C4-15 se precisó (versión retirada reconocida) | Resuelta (la ejecución queda pendiente de CASA) |
| T-07 | `increment_by` lanza una excepción con una cantidad nula o negativa y retorna sin escribir con cero. Lo comprueba el caso `test_t07_…` | Resuelta |
| T-08 | La proximidad física tras la restauración está declarada en S0 v0.4 §8 y en ADR-0023 §9.2 | Resuelta |
| T-09 | La atribución del entorno está en ADR-0023 (condición 4) y en el paquete §7 (ENV-T) | Resuelta |
| T-10 | DV-05 queda limitado a las repeticiones válidas | Resuelta |
| T-11 | ADR-0023 §11 y PRH-7 distinguen la recuperación demostrada de la inferida | Resuelta |

### 3.4 Correspondencia entre el diseño y la implementación

| Punto del diseño | Correspondencia |
|---|---|
| Matriz L0 a L10 | El orden de `admit_batch` coincide con el diseño: L1, L2, L3 con transición, L4, L5, L6 con transición, E-01/E-04, estructura, capacidad y contenido; L10 cierra por límite al llegar a 500 |
| IB-01 a IB-07 | Cada rechazo pasa por `batch_reject`: un contador, una unidad y un evento. `retry_required`, `not_open`, `paused` y `already_admitted` no tienen efectos. En L10 se escriben CNT-06 y CNT-07 por fila y el registro del lote en la misma transacción |
| Una decisión por transacción (§5.4) | Tabla temporal con `ON COMMIT DROP`. Su viabilidad en PostgreSQL 17.12 sigue pendiente de verificar en CASA (SYN-C4-44) |
| §4, PCB-05 y PCB-06 | Dominio de 18 códigos, sin CNT-18; casilla residual para CNT-07, 09, 11, 12, 13, 16, 17, 19 y 20; `admission.batches` sin marca temporal; las cuatro acciones de bitácora |
| §7 | Privilegios de `research_importer`: `USAGE`, `SELECT` sobre `approved_versions` y `EXECUTE` solo sobre las tres funciones. La revocación a `PUBLIC` incluye las funciones internas |
| §6 y DA-08 | Errores sin valores (`test_report_never_contains_values_or_column_names`) |
| §8 | Separación de paquetes (prueba de arquitectura aprobada) |
| IMP-01 a IMP-10 | Desviaciones menores declaradas en el registro; son coherentes con el diseño |

### 3.5 Observaciones

| ID | Observación | Tratamiento |
|---|---|---|
| **OC-01** | **Defecto en el procedimiento de CASA, paso 2.** La tercera orden (`Select-String … -Pattern "research_importer') AND has_database_privilege"`) usa el patrón como expresión regular, y el paréntesis de cierre la hace inválida. PowerShell falla con el error «Demasiados )». Con la regla de parada, CASA se detendría antes de `r0002` aunque T-03 esté resuelto | **Se aplica en CASA (§4.1).** El archivo del procedimiento no se edita, para conservar el manifiesto |
| **OC-02** | 024-D.7 actualiza el estado en `docs/BACKLOG.md` y `docs/TRACEABILITY-MATRIX.md`, que figuran en el manifiesto de implementación. Por eso, si el paso 0.1 de CASA verifica ese manifiesto sobre `HEAD`, fallará en esas dos entradas | **Se aplica en CASA (§4.2):** verificar sobre `d085c40` |
| OC-03 | Quedan referencias a revisiones anteriores en textos con huella: <ul><li>el paquete, línea 11, dice «rev. 3» y «DV-01 a DV-12»;</li><li>el registro de implementación, línea 5, dice «revisión 3»;</li><li>S0 v0.4 §12, P-C4-01, dice «revisión 2… antes de autorizar HER-05».</li></ul>No tienen consecuencias sustantivas | Los textos aceptados son los de la revisión 4 identificados en §1. Se corrige en documentos nuevos, no en los que tienen huella |
| OC-04 | ADR-0023 §5.5 prevé `transaction_timeout` en la configuración del rol y con `SET LOCAL` en `intake`. `storage/batches.py` solo fija con `SET LOCAL` los otros tres límites; `transaction_timeout` depende de la configuración del rol (`init-research.sh` y `add_importer_role.sql`). Es un control de recursos, no de seguridad | Antes del cierre: añadir `SET LOCAL` o recoger la precisión en el acta de cierre. En CASA, comprobar con `SHOW transaction_timeout`, como `research_importer`, que el valor es `2min` |
| OC-05 | `batch_capacity` devuelve `invalid` si la lista de huellas de K02 está mal formada, y `intake` lo trata como `decide(None, None, None)`, lo que da `retry_required` sin contar. Por `intake` no se puede alcanzar: hay tantas huellas como filas, entre 1 y 1 000, y todas de 32 bytes | Se declara; no requiere cambios |
| OC-06 | En `check_batches.py`, SYN-C4-55 solo cubre la variante E-01 (versión no reconocida con la columna `ruc`, CNT-20 residual). Que el archivo no pase de N0 lo acredita el espía unitario. La variante E-04 con columna identificativa no se combina | Recomendación: ampliar el arnés antes del cierre. No es bloqueante |

## 4. Correcciones obligatorias para CASA (prevalecen sobre el procedimiento)

### 4.1 Paso 2 (OC-01)

Las órdenes 2 y 3 se ejecutan con `-SimpleMatch`:

```powershell
Select-String -Path apps/api/research_migrations/versions/r0002_batch_intake/01_batches.sql -Pattern 'themis_research_restore'
Select-String -Path apps/api/src/themis/research/lifecycle/pg_archive.py -SimpleMatch -Pattern "research_importer', datname, 'CONNECT'"
Select-String -Path scripts/research/check_archive.ps1 -SimpleMatch -Pattern "research_importer') AND has_database_privilege"
```

Los resultados esperados no cambian: la primera orden no devuelve nada, y las otras dos devuelven `pg_archive.py:400` y `check_archive.ps1:197`. 024-D.7 los obtuvo así en TRABAJO.

### 4.2 Paso 0.1 (OC-02)

Los dos manifiestos se verifican sobre el contenido de **`d085c40`**, no sobre `HEAD`, con `git cat-file blob d085c40:<ruta>` y `Get-FileHash`. Resultados esperados: 3/3 y 49/49.

Después de 024-D.7, `HEAD` difiere de `d085c40` solo en los archivos de §6. Ninguno de ellos es código ni pertenece al paquete de revisión.

## 5. Aceptación documental (autorizada en 024-D.7)

Con el resultado favorable de §3 y por autorización expresa del responsable:
- **Se acepta el complemento S0 v0.4, revisión 4, exclusivamente para R0/S0.**
  - La aceptación incluye P-C4-01 a P-C4-03 de su §12: las propuestas marcadas **[propuesta]**, las divergencias DV-01 a DV-13 y la transformación T.
  - Queda formado el diccionario `SYN-DICT-v0.4` según su encabezado.
  - **PROP-CNT-03 queda resuelto en el diseño para R0/S0** (opción D: CNT-19, CNT-20 y casilla residual de CNT-13).
- **Se acepta ADR-0023, revisión 4, exclusivamente para R0/S0.**
  - Rigen las sustituciones parciales PCB-01 a PCB-13 de ADR-0021 y ADR-0022; sus textos aceptados no se modifican.
  - Se cumplen así las condiciones 1 y 2 del ADR, y la 5 con la actualización del [índice de ADR](adr/README.md).
- **Esta acta no acredita:**
  - ningún criterio técnico (AC23-01 a AC23-19, H5-01 a H5-19, N23-01 a N23-09);
  - PA-16, PA-18, RF-31, RF-33 ni CP-12.

  RF-42 sigue parcial.
- **Esta acta no autoriza:**
  - el cierre técnico de HER-05;
  - la integración en `main`;
  - migraciones en DEV o DEMO;
  - HER-06, MNE-09 ni MNE-11.
- Siguen pendientes antes de R1: PP-03 (LIM-01), CNT-18 y NC-03′, CP-17 y PP-10 por canal, D-24, la correlación transaccional y el preregistro.
- El instrumento no se congela para R1 y R1 no está autorizado.
- **Puertas B y B-R cerradas.**

## 6. Archivos modificados por 024-D.7

- Archivo nuevo: esta acta.
- Líneas de estado:
  - `AGENTS.md` (§2);
  - `docs/BACKLOG.md`;
  - `docs/TRACEABILITY-MATRIX.md`;
  - `docs/ROADMAP.md`;
  - `docs/adr/README.md`.

No se modifican el código, el complemento, ADR-0023, ADR-0021, ADR-0022, el paquete, el registro de implementación, el procedimiento de CASA ni los manifiestos.

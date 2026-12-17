# THEMIS — MNE-08: generación y validación sintética (R0/S0)

**PROMPT 024-B.6, 024-B.6.1 y 024-B.6.3 · CASA · 16-12-2026 · estado: EN CURSO**, pendiente **únicamente** de verificación independiente focalizada y de autorización expresa de cierre.

Lo autorizó expresamente el Ing. Jorge Andrés Urgilés, solo dentro de R0/S0, conforme a RF-42 y PA-16. Usa datos exclusivamente sintéticos. No implica cooperación institucional, selector ni datos reales. Las Puertas B y B-R siguen cerradas. **El instrumento S0 v0.2 no está congelado para R1.** RF-42 sigue parcial y PA-16 sigue sin acreditarse.

## 1. Decisiones del responsable

El [acta vigente §1](ATHENA-ERS-v0.8-APPROVAL.md#1-alcance-exacto-de-la-aprobación), nivel 3, exige D-17, D-18 y autorización expresa. El acta no se modifica.

| Prompt | Decisión | Efecto |
|---|---|---|
| 024-B.6 | **D-17:** canal A (formulario propio) como principal; canal C (archivo sintético) para la validación sintética. El canal de R1 se confirma antes de la Puerta B-R; B no se usa. | Canal C modelado en memoria; canal A no implementado. |
| 024-B.6 | **D-18:** base de datos separada mediante el ADR HER-04, no iniciado. | Nada se persiste. |
| 024-B.6 | Código aislado en `research/mnemosyne/`, solo con la biblioteca estándar. | No anticipa HER-04. |
| 024-B.6.1 | **HARM-01** y **HARM-02** (opción A). | [Complemento S0 v0.2](MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md); S0 v0.1 retirada. |
| 024-B.6.1 | **PP-14 sigue sin ratificar.** | V03-AGG solo con `experimental=True`. |
| 024-B.6.3 | Remediación de B-01 y O-01 a O-09 del dictamen independiente 024-B.6.2 (comunicado por el responsable; informe no versionado). Registro de los traslados de §7. | §3 y §7. |

## 2. Implementación

Ver el [README del paquete](../research/mnemosyne/README.md).

- **Instrumento ejecutable S0 v0.2** (`instrument.py`):
  - Ítems, códigos y matriz variable × estado.
  - Algoritmos de huella versionados: `SYN-FP-1` para v0.1 y `SYN-FP-2` para v0.2.
  - Registro de versiones con v0.1 y v0.0 retiradas.
  - `RETIRED_CODES` y `FROZEN_FOR_R1 = False`.
- **Recorrido** (`flow.py`): C1, F1 y F2; saltos; invalidaciones al volver atrás; envío explícito (PP-11); asignación SE/AB por condición de presentación.
- **Reglas** (`rules.py`):
  - RL-01, RL-03, RL-04 (a)–(h), con «código retirado» explícito, y RL-11.
  - HARM-01 en `delay_frequency`.
  - Derivaciones sin modificar la fila.
- **Análisis** (`analysis.py`):
  - Denominadores y n.c., marginales, SA-03 y HE-4.
  - Comparabilidad de V09: cualquier regla no registrada se rechaza y no hay ninguna aprobada.
  - Oráculo TS-10.
  - V03-AGG experimental.
- **Generador** (`generator.py`, versión `SYN-GEN-MNE08-v0.2.0`): personajes SINTÉTICOS, F2 y PP-01; nueve perfiles; manifiesto con SHA-256. Una sesión no admitida provoca un error explícito, sin `assert`.
- **Canal C:** CSV con validación por fila; un lote con cabecera no admitida se rechaza completo; RL-07.
- **Calidad** (`pyproject.toml`): configuración propia y aislada con los criterios de `apps/api` (Ruff `E F I UP B`, longitud 100, mypy `strict`), sin dependencias.

| Pedido de 024-B.6 §4 | Implementación |
|---|---|
| Afiliación e interrupciones | V05 y V06a–c; E1–E4; CD-4 con P1–P5 |
| Estados y saltos | NS, PNR, OM, AB, NA y SE donde se admiten |
| Modalidades, jornadas y remuneraciones | Todos los códigos de V04, V08 y V09 |
| Inconsistencias previstas | IL-1 marcada; CD-5 como señal |
| Respuestas parciales | Envío anticipado (OM/AB); envío sin sustantivos (RL-05) |
| Territorio sintético | Cuatro tipos de lugar, `multi_province`, `special_or_undetermined`, región de una provincia y cambio de provincia |

## 3. Remediación 024-B.6.3

| ID | Corrección | Evidencia |
|---|---|---|
| **B-01** | Configuración aislada (`research/mnemosyne/pyproject.toml`) con los criterios de la API. Se corrigieron los 37 errores de Ruff: 9 con las correcciones automáticas seguras de Ruff, las líneas largas con el formateador y E741 renombrando la constante `I` a `IND` (el valor lógico sigue siendo `"I"`). Se aplicó el formato a 10 archivos. Los 2 errores de mypy se corrigieron con `Sequence[Record]` en `validate_snapshot_kind`. Sin exclusiones ni reglas desactivadas. Se eliminaron las supresiones `noqa` (de reglas no seleccionadas) y `fmt: skip`, y cuatro `type: ignore` evitables. Quedan **tres `type: ignore` intencionados y comentados**: pruebas de un código no textual (TC-01), de una semilla no entera y de un ítem inmutable. | Ruff, formato y mypy estricto sin errores (§4) |
| **O-01** | `fingerprint_of` con algoritmos `SYN-FP-1` y `SYN-FP-2` documentados; `VersionEntry.fingerprint_algorithm`; `s0_v01_items()` reconstruye v0.1. Huellas históricas preservadas. | `test_historical_fingerprints_reproducible`, `test_fingerprint_algorithm_guards` |
| **O-02** | `validate_record` rechaza los códigos retirados con RL-04 (a) «código retirado»; `check_version_integrity` falla si el instrumento reutiliza un código retirado; README alineado. | `test_negative_retired_codes_rejected`, `test_reintroduced_retired_code_fails_integrity` |
| **O-03** | El retiro sintético depende de HER-04 y MNE-11; D-19 condiciona su habilitación real. | §5 y §7; texto de las pruebas |
| **O-04** | Pruebas explícitas para TS-07, TS-09 y DD-22 (parcial); recuentos por archivo y comprobación mecánica de los identificadores cubiertos. | §4.1 |
| **O-05** | Lista cerrada de importaciones permitidas, aplicada al paquete y a las pruebas; se prohíben `__import__` y las importaciones relativas fuera del paquete; el paquete no importa las pruebas. | `test_allowlisted_imports_only`, `test_package_does_not_import_tests` |
| **O-06** | `pool_pay_bands` rechaza cualquier regla no incluida en `COMPARABILITY_RULES`, que está vacío; no se introduce ninguna decisión metodológica. | `test_DD45_unknown_rule_rejected` |
| **O-07** | El `assert` del generador y el de la utilidad de pruebas se sustituyeron por comprobaciones explícitas. | Suite completa con `python -O`: 167 OK |
| **O-08** | Se conserva el historial de resultados. | §4 |
| **O-09** | Los tres documentos ajenos a MNE-08 quedan fuera del próximo commit; el BACKLOG ya no enlaza al registro de despliegue. | §8 |

## 4. Pruebas ejecutadas

### Historial

| Prompt | Pruebas | Resultado |
|---|---|---|
| 024-B.6 | 140 | OK (unittest y pytest, Python 3.12) |
| 024-B.6.1 | 159 | OK |
| **024-B.6.3** | **167** | **OK** |

### Resultados de 024-B.6.3

Dos entornos: el contenedor efímero `themis-api:test` (Python 3.13.18, `--network none`, montaje de solo lectura, sin cachés) y local (Python 3.12.0). No se instaló nada ni se migraron DEV o DEMO.

| Comprobación | Contenedor | Local |
|---|---|---|
| `ruff check` | All checks passed | — |
| `ruff format --check` | 16 archivos ya formateados | — |
| `mypy --strict` (15 archivos fuente) | Sin problemas | — |
| `pytest` | 167 passed | 167 passed |
| `unittest` | 167 OK | 167 OK |
| `unittest` con `python -O` | 167 OK | 167 OK |
| Lote de referencia (semilla 20261216, 500 sesiones) | 433 filas · `276e217c…aa49` · instrumento `c8c487dd…a6f8` | Idéntico |
| Mutaciones: SE/AB, AND, 40 h, HARM-01 (mitad y NA) y HARM-02 | — | Todas detectadas: 6, 1, 1, 3, 6 y 7 fallos |

### 4.1 Casos por origen y recuentos por archivo

| Archivo | Pruebas | Origen y cobertura |
|---|---:|---|
| `test_mne05_oracles.py` | 35 | MNE-05: 62 de 81 oráculos (A-01 a A-21, B-01 a B-14, C-01 a C-12, D-01 a D-15). E-01 a E-11 se trasladan a HER-04, HER-05 y HER-06; F-01 a F-08 son documentales |
| `test_mne06_dictionary.py` | 34 | MNE-06: 50 de 58 DD completos, más DD-22 parcial (el abandono no crea fila; sus contadores pasan a HER-05). DD-31 a DD-35 se trasladan; DD-38 y DD-39 son documentales |
| `test_mne06_territorial.py` | 16 | MNE-06: TS-01 a TS-19 (19 de 19), cada identificador en el nombre de una prueba, incluidos TS-07 y TS-09 |
| `test_mne07_navigation.py` | 38 | MNE-07: 40 de 43, más SYN-07-32 parcial. SYN-07-31 (retiro: HER-04/MNE-11; D-19) y SYN-07-42 (HER-06) no se convierten; la variante de atributos de 32 pasa a MNE-10 |
| `test_harmonization.py` | 19 | HARM-01, HARM-02 y PP-14: positivos, negativos y límites |
| `test_generator.py` | 25 | Reproducibilidad, coherencia, cobertura RF-42, canal C, RL-07, RL-11, PA-16, huellas (O-01, O-02) y aislamiento (O-05) |
| **Total** | **167** | |

La comprobación mecánica de los nombres de prueba confirma la presencia de TS 19/19, DD 51 (50 + DD-22) y SYN-07 41 (40 + 32 parcial). Solo faltan los identificadores trasladados o documentales.

### 4.2 Cobertura de HARM-01 y HARM-02

| Regla | Positivos | Negativos | Límites |
|---|---|---|---|
| HARM-01 | Pago único tardío o adeudado → `always`; a tiempo → `never`; todos adeudados → `always` | Desconocimiento → NS, nunca NA; ningún `due > 0` da NA; recuentos imposibles → error; códigos ajenos → RL-04 (a) | Sin vencimientos (sabido) → NA, fuera de `N_apl`; mitad exacta, por debajo y todos menos uno |
| HARM-02 | `included` y `not_included` válidos | Códigos retirados → RL-04 (a) «código retirado»; v0.1 → RL-03; la integridad falla si se reutilizan | NA solo para una entrega única; NS si no sabe; NA no se deduce de duración, modalidad ni afiliación |
| PP-14 | Modo experimental (N0, N1, N3) | La llamada por defecto se rechaza | — |

## 5. Trazabilidad

| Requisito | Criterio | Evidencia | Estado |
|---|---|---|---|
| RF-42 | Conjuntos `SYN`, sin coincidencia con personas | Prefijo `SYN`, nombres «SINTÉTICA», ningún insumo real | Atendido |
| RF-42 | No respuesta, contradicción, duplicado y celda pequeña | Perfiles y pruebas de cobertura | Atendido |
| RF-42 | Flujo completo | Cubierto: instrumento, importación (C), limpieza (RL-03, 04, 05, 06, 07 y 11), análisis y agregación como oráculo. Sin RL-09 (HER-06/MNE-09, condicionada a PP-10). Sin RL-10 ni retiro: su prueba sintética depende de HER-04 y MNE-11, y D-19 condiciona su habilitación real | **Parcial** |
| PA-16 | Instrumento y diccionario versionados | S0 v0.2, diccionario v0.2 (complemento) y algoritmos de huella versionados | Evidencia sintética |
| PA-16 | Versión aprobada inmutable | Mecanismo de huella y retiro probado; el instrumento **no está aprobado ni congelado** para R1 y no hay almacenamiento (HER-04) | **No acreditado** |
| PA-16 | NS, NA, PNR y omisión distintos de los valores | Códigos disjuntos; matriz aplicada a 433 filas | Evidencia sintética |
| PA-16 | Sin imputación sin regla preregistrada | Las derivaciones no modifican filas; NA nunca inferido | Evidencia sintética |

**PA-16 no se declara satisfecha.**

## 6. Observaciones trasladadas a MNE-08

| Observación | Estado |
|---|---|
| Armonización V12/Q13 y V14/Q15.01 | Atendida documentalmente para R0/S0 (complemento S0 v0.2) y probada con datos sintéticos. OV-07-11 (revisión laboral, jurídica y cognitiva) sigue pendiente |
| OV-06-05; OV-06-01, 02 y 06 a 10; H-03; H-04 | Ejecutadas con datos sintéticos |
| H-05 / TC-11 | Validación sintética de la proyección |
| OV-06-04 | Pendiente; trasladada (§7) |
| OV-07-05 | Ejecutada sobre el modelo; canal A trasladado a HER-06 |
| OV-07-06 | Ejecutada |

## 7. Traslados registrados (024-B.6.3; implementación no autorizada)

| Pendiente | Destino |
|---|---|
| Almacenamiento separado, contadores CNT y regla de parada A′ (grupo E; DD-22 en parte; DD-31 a DD-35) | HER-04, HER-05 y HER-06 |
| RL-09, revisión antiabuso | HER-06 y MNE-09, condicionada a PP-10 |
| RL-10 y retiro (SYN-07-31) | MNE-11; requiere HER-04. D-19 condiciona la habilitación real |
| Agregación, supresión y privacidad (variante de SYN-07-32; PA-20, PA-23) | MNE-09 y MNE-10 |
| Canal A y pruebas de comunicación (SYN-07-42; PA-17, PA-24) | HER-06 |
| OV-06-04, cotejo DPA 2026 ↔ `cge2026.xls` | Antes del congelamiento o de R1 |

RF-42 continúa parcial y PA-16 continúa sin acreditarse.

**Condiciones de cierre restantes:**

1. Verificación independiente focalizada de la remediación de 024-B.6.3, contrastada con [`MNEMOSYNE-MNE-08-SHA256.txt`](MNEMOSYNE-MNE-08-SHA256.txt).
2. Autorización expresa de cierre y de commit.

## 8. Alcance del próximo commit (O-09)

**Incluir:**

- `research/mnemosyne/`
- `docs/MNEMOSYNE-MNE-08-HARMONIZATION-PROPOSAL.md`
- `docs/MNEMOSYNE-MNE-08-SYNTHETIC-VALIDATION.md`
- `docs/MNEMOSYNE-MNE-08-SHA256.txt`
- `docs/MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md`
- `AGENTS.md`
- `docs/BACKLOG.md`, `docs/ROADMAP.md`, `docs/TEST-PLAN.md` y `docs/TRACEABILITY-MATRIX.md`

**Excluir** (documentos ajenos a MNE-08, que se conservan localmente sin cambios):

- `docs/AFFILIATION-EVIDENCE-SPEC-DRAFT.md`
- `docs/THEMIS-ERS-v0.7-AFFILIATION-ADDENDUM-DRAFT.md`
- `docs/DEPLOYMENT-ARCHITECTURE-CANDIDATE.md`, que es una propuesta no aprobada con su propio registro

Usar `git add` con rutas explícitas; nunca `git add -A`.

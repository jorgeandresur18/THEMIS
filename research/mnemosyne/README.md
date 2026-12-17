# MNEMOSYNE: generación y validación sintética (MNE-08)

Paquete aislado de investigación para la línea **R0, variante S0**. Solo maneja datos **SINTÉTICOS** con prefijo `SYN`. Lo autorizó el responsable en 024-B.6, con la armonización de 024-B.6.1 y la remediación de 024-B.6.3.

- **Solo biblioteca estándar de Python 3.12.** No usa dependencias nuevas, base de datos, red, servidor ni formulario.
- **No importa nada de `themis` ni del dominio A.** Una lista cerrada de importaciones permitidas, que cubre el paquete y las pruebas, lo verifica (`tests/test_generator.py`, clase `Isolation`).
- **Ubicación provisional.** El almacenamiento definitivo del dominio B depende del ADR HER-04 (D-18: base separada), todavía no iniciado.
- **Canal.** Según D-17, el canal principal es A (formulario propio, no implementado; HER-06) y C (archivo de importación sintético) se usa para la validación. `to_csv` e `import_batch` modelan el canal C.
- **Sin IA generativa.** Usa `random.Random(seed)` con una semilla entera explícita. Con la misma versión, semilla y número de sesiones se obtienen los mismos bytes en Python 3.12 y 3.13.

## Módulos

| Módulo | Contenido |
|---|---|
| `instrument.py` | Instrumento S0 v0.2 ([complemento HARM-01/HARM-02](../../docs/MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md)), **no congelado para R1** (`FROZEN_FOR_R1 = False`). Ver la sección de huellas. |
| `catalog.py` | `SYN-CAT-v1/v2`, TC-01 a TC-13, búsqueda de cantones, región V01, equivalencias y correspondencias |
| `flow.py` | Consentimiento, filtros, saltos, invalidaciones, envío explícito (PP-11) y asignación OM/AB/SE |
| `rules.py` | RL-01, RL-03, RL-04 (a)–(h) y RL-11; bandas de V07, V08, V09 y V12 (HARM-01); E1–E4, CD-1 a CD-5, P1–P5, IL-1, D13, G07, G12 |
| `analysis.py` | Denominadores, marginales, SA-03, HE-4, comparabilidad de V09 y oráculo TS-10. `pool_pay_bands` rechaza cualquier regla de comparabilidad no registrada; ninguna está aprobada. V03-AGG (PP-14, **sin ratificar**) solo se ejecuta con `experimental=True`. |
| `generator.py` | Personajes SINTÉTICOS, PP-01, perfiles RF-42, manifiesto con SHA-256, canal C y RL-07 |

## Huellas y versiones del instrumento

| Versión | Estado | Algoritmo | Huella |
|---|---|---|---|
| `SYN-INSTR-S0-v0.2` | Vigente, no congelada | `SYN-FP-2` | `c8c487dd…a6f8` |
| `SYN-INSTR-S0-v0.1` | Retirada | `SYN-FP-1` | `242b40ed…8377c` |

- `SYN-FP-1` es el SHA-256 del JSON canónico de `{version, catalog, items}`: claves ordenadas, separadores `,` y `:`, codificación UTF-8.
- `SYN-FP-2` es igual, pero añade la clave `dictionary`.
- Ambas huellas se reproducen en las pruebas: `s0_v01_items()` reconstruye v0.1.

### Códigos y versiones retirados

| Caso | Qué ocurre |
|---|---|
| Una fila trae `receives` o `not_receives` en V14_01 | Se rechaza con **RL-04 (a) «código retirado»** |
| Una fila declara M01a = S0 v0.1 o v0.0 | Se rechaza con **RL-03** (versión retirada) |
| El instrumento vigente vuelve a usar un código retirado | `check_version_integrity` falla |

## Uso y calidad

Desde `research/mnemosyne`:

```powershell
python -B -m unittest discover -s tests -t .
python -B -c "from mnemosyne_synth.catalog import syn_cat_v1; from mnemosyne_synth.generator import generate; print(generate(20261216, 500, syn_cat_v1()).manifest)"
```

`pyproject.toml` reproduce, de forma aislada, los criterios de calidad de `apps/api` (Ruff `E F I UP B`, longitud 100, mypy `strict`) y no declara dependencias. Ruff y mypy se ejecutan con la imagen existente `themis-api:test`, sin red y con el código montado en solo lectura:

```powershell
docker run --rm --network none -v "${PWD}:/work:ro" -w /work --entrypoint sh themis-api:test -c "ruff check --no-cache . && ruff format --no-cache --check . && mypy --strict --cache-dir /tmp/mypy"
```

## Límites

Este paquete no acredita PA-16 ni ningún otro criterio de aceptación, y RF-42 sigue parcial. Los catálogos oficiales y sus derivados no se usan aquí. Detalle: [registro de validación de MNE-08](../../docs/MNEMOSYNE-MNE-08-SYNTHETIC-VALIDATION.md).

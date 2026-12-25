# THEMIS — Cierre técnico de HER-10a para R0/S0

**024-F.15 · 2026-12-23 · CASA.** En 024-F.15, el Ing. Jorge Andrés Urgilés autorizó la revisión independiente de HER-10a sobre `3b8a3c4` y su cierre técnico si el dictamen era favorable. El dictamen fue **FAVORABLE CON OBSERVACIONES**, sin bloqueantes. Las observaciones de severidad media y baja se corrigieron en `c306c92` y una reverificación independiente las dio por corregidas. **HER-10a queda cerrado técnicamente, exclusivamente para R0/S0**, sobre `c306c92` más la precisión documental de R10-09.

Base normativa:

- [ERS v0.8](THEMIS-ERS-v0.8.md);
- [ADR-0028](adr/0028-directorio-unificado-empleadores.md): D28-07 y D28-10 se aceptaron en 024-F.14 solo en lo que afecta a la instantánea; D28-07 y D28-08 se aceptaron en 024-F.15 para R0/S0;
- [registro de HER-10a](HERMES-HER-10A-RECORD.md).

El registro conserva su redacción. **Esta acta prevalece sobre él.**

## 1. Declaraciones

1. **Solo R0/S0 y solo datos sintéticos.** Sin fuentes reales, sin red y sin consultas a servicios del Estado.
2. **PA-16 sigue sin acreditar**, el instrumento no está congelado para R1 y **R1 no está autorizado**. Puertas B y B-R cerradas.
3. **Sin migraciones, DEV ni DEMO.** `main` sigue sin integrar; integrar requiere una autorización aparte.

## 2. Alcance que se cierra

- **`UED-NORM-3`** (resuelve O-15). Huellas de referencia `fee84cc6…c95c` (HER-08) y `46855785…c1f3` (HER-09).
- **Formato `UED-SEL v1`** (DU-10), con:
  - `project`, `from_release`, `verify_snapshot` y `write_snapshot`;
  - los comandos `snapshot` y `verify-snapshot`;
  - la restricción a entregas P1.
- AC28-06 (HERMES y Node), AC28-10, AC28-13, AC28-26, AC28-36, AC28-40 (en HERMES) y AC28-42.

## 3. Revisión independiente (024-F.15)

Revisión hecha por un agente distinto del autor, con el repositorio en solo lectura y sin red. Sondas fuera del repositorio. Incluyó, entre otras pruebas:

- 4 017 casos de fuzzing de `verify_snapshot`;
- 19 versiones hostiles coherentes;
- la comparación de 1 436 964 cadenas entre Python (Unicode 15.1) y Node 24.18.1 (Unicode 17.0);
- 2 016 818 celdas generadas para comprobar que `UED-NORM-3` no cambia los datos sintéticos.

| ID | Severidad | Hallazgo | Resolución |
|---|---|---|---|
| R10-01 | Media | La huella del catálogo no ligaba el contenido proyectado: bastaba recalcular `SHA256SUMS` | **Corregida** (`c306c92`): el manifiesto debe coincidir con los archivos de datos y con el número de filas |
| R10-02 | Media | El comando escribía antes de comprobar; la provincia, V18 y V20 no se validaban al proyectar | **Corregida**: se comprueba antes de escribir y solo se proyectan entradas que el consumidor acepta |
| R10-03 | Media | Excepciones no traducidas ante entradas hostiles | **Corregida**: códigos cerrados en todas las rutas expuestas; tope de tamaño en `verify-snapshot` |
| R10-04 | Baja | Validación laxa de los recuentos, la provincia y la etiqueta de Unicode | **Corregida** |
| R10-05 | Baja | Se admitían versiones sin fuentes y catálogos vacíos | **Corregida** |
| R10-06 | Informativa | Sigma final: 4 discrepancias de 1 436 964 cadenas entre Unicode 15.1 y 17.0, por caracteres que cambiaron de propiedades | **Residual**, cubierto por la limitación 1 del [registro §8](HERMES-HER-10A-RECORD.md#8-limitaciones). Una futura `UED-NORM-4` podría unificar `ς` y `σ`; queda a decisión del responsable |
| R10-07 | Informativa | La nota posterior se añadió al acta de HER-08 ya aceptada | **Pendiente de confirmación del responsable** (§5) |
| R10-08 | Informativa | Nada impide reutilizar una semilla entre instantáneas | **Regla operativa**: en R0/S0 no se pasa `--seed`, salvo para reproducir una instantánea ya publicada, y el comando genera una semilla aleatoria |
| R10-09 | Informativa | `project()`, llamada directamente con filas mal tipadas, puede lanzar `KeyError` o `AttributeError` | **Documentada** en la función. Las rutas expuestas ya traducen esos errores |

**Reverificación de `c306c92`:** R10-01 a R10-05 corregidas, sin regresiones:

- Ruff y mypy sin errores;
- 94 pruebas aprobadas;
- el fuzzing no produce ninguna excepción distinta de `SnapshotError`;
- una falsificación coherente queda ligada a otra huella de catálogo.

## 4. Riesgos residuales

R-H10-1 sigue abierto ([registro de riesgos](RISK-REGISTER.md)), junto con:

- las limitaciones del [registro §8](HERMES-HER-10A-RECORD.md#8-limitaciones);
- R10-06 y R10-08;
- DU-02, que sigue sin decidir. D-41 se aprobó provisionalmente con la opción L en 024-F.15, sujeta a las mediciones.

## 5. Pendiente del responsable

- **R10-07:** confirmar que acepta la nota posterior añadida al §6 del [acta de HER-08](HERMES-HER-08-CLOSURE.md) o pedir que se traslade a este documento.
- Integrar en `main`: requiere una autorización aparte.

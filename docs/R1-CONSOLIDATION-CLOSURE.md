# THEMIS — Acta de consolidación de R0/S0 en `main` (024-F.34)

**024-F.34 · 2026-12-25 · CASA.** El Ing. Jorge Andrés Urgilés **aceptó formalmente** los dictámenes 024-F.29, 024-F.31 y 024-F.33, las correcciones realizadas en 024-F.30 y 024-F.32 y el aplazamiento documentado de los hallazgos restantes, **exclusivamente para R0/S0**. También **autorizó integrar en `main`** el commit `a19bee3714689802b5ad96e6ad5ef50a45edc3cd`.

Este documento cierra la reconciliación de E2 y HER-10b (024-F.28) y la auditoría integral 024-F.29. No autoriza R1, datos reales, DEV, DEMO ni la ejecución de HER-11.

## 1. Dictámenes aceptados

| Dictamen | Objeto | Resultado | Constancia |
|---|---|---|---|
| 024-F.29 | Auditoría independiente integral sobre `520c22b` | FAVORABLE CON CORRECCIONES OBLIGATORIAS, solo R0/S0 | Entregado en la conversación; no versionado. Citado en el [registro de remediación](R1-RECONCILIATION-F29-REMEDIATION.md) |
| 024-F.31 | Verificación de la remediación 024-F.30 (Astra) | Halló como único bloqueante la pérdida de la K02 tras una consulta `not_stored` (F29-A01), corregida en 024-F.32 | Comunicado por el responsable; informe no versionado |
| 024-F.33 | Verificación de la corrección 024-F.32 (Astra), limitada al escenario reproducido en S0 y S1 | Aceptado por el responsable para integrar en `main` | Comunicado por el responsable; informe no versionado |

Los dictámenes 024-F.31 y 024-F.33 no están en el repositorio. Su contenido consta aquí como **REPORTADO** por el responsable, no como verificado por este registro.

## 2. Integración

| Comprobación | Resultado |
|---|---|
| `origin/main` antes de integrar | `8849947` |
| `origin/work/r1-reconciliation` | `a19bee3`, igual a la rama local |
| `8849947` antecesor de `a19bee3` | Sí: 30 commits por delante y 0 por detrás. Avance rápido posible |
| Rama local `main` | Estaba en `5580b50`, antecesor de `8849947`: solo desactualizada, sin commits propios |
| Integración | `git merge --ff-only a19bee3`, sin commit de fusión, sin *rebase* ni *squash* |
| Publicación | `git push origin main`: `8849947..a19bee3`, sin forzar. `origin/main` = `origin/work/r1-reconciliation` = `a19bee3` |
| Árboles | `D:/THEMIS-RECONCILIATION`, `D:/THEMIS-E2` y `D:/THEMIS-HER-09`, limpios. `D:/THEMIS` (`work/mne-11-r0`) tenía seis cambios locales previos, ajenos a esta tarea: se conservan sin tocar. Pila de *stash* vacía |
| Ramas históricas | Se conservan todas, locales y remotas. Ninguna se borra ni se mueve, salvo `main` |

Esta acta y la actualización documental van en un commit solo documental **posterior** sobre `main`. El código integrado es exactamente `a19bee3`.

## 3. Qué queda integrado en `main`, solo para R0/S0

- **E2** (ADR-0027): `r0005_robust_submission`, código de retiro derivado de la K02, consulta de estado, clave pendiente en `sessionStorage`, telemetría agregada y disparadores contra TRUNCATE. [Acta](R1-PREPARATION-E2-CLOSURE.md).
- **HER-08 a HER-10b**: UED sintético (`0012_ued_directory`, solo en perfiles desechables), instantánea `SYN-UED-SEL` y variante S1 con `r0006_campaign_selector`. Actas de [HER-08](HERMES-HER-08-CLOSURE.md), [HER-09](HERMES-HER-09-CLOSURE.md), [HER-10a](HERMES-HER-10A-CLOSURE.md) y [HER-10b](HERMES-HER-10B-CLOSURE.md).
- **Reconciliación** 024-F.28: cadena científica lineal r0004 → r0005 → r0006, con 14 tablas protegidas. [Registro](R1-RECONCILIATION-RECORD.md).
- **Remediación** 024-F.30 y 024-F.32: F29-A01, A02, A03 y M03, con T-F29-01 a T-F29-06 y la regresión de pausa, consulta negativa, reanudación y admisión tardía. [Registro](R1-RECONCILIATION-F29-REMEDIATION.md).

**Migraciones.** `main` incluye ahora las revisiones `0012_ued_directory` (dominio A) y r0005 y r0006 (dominio B). **No se ejecutaron en DEV ni DEMO**, y esta acta no lo autoriza: siguen limitadas a perfiles desechables. Migrar un clúster existente a r0006 exige repetir `research-provision` (R-REC-1).

**Pruebas.** No se repitieron: las acreditan los registros citados y los dictámenes aceptados.

## 4. Hallazgos aplazados (deuda documentada, obligatoria antes de R1 salvo indicación)

| Origen | Hallazgos | Plazo |
|---|---|---|
| 024-F.29, prioridad 1 | **F29-M01** (fijación del selector y su instrumento; R10B-07), **M02** (política de S1 en el canal C), **M04** (verificación individual de los 14 disparadores), **M05** (paridad exacta de restauración del selector y aprovisionamiento por revisión de destino). Pruebas T-F29-07 a T-F29-10 | Antes de R1. M02, antes de usar S1 por el canal C |
| 024-F.29 | **M06** (procedencia al reutilizar entregas UED; equivale a V-04), **M07** (R-E2-1, R-E2-2, R-E2-4 y R-E2-6), **M08** (escalabilidad del selector) | M06, **antes de cualquier fuente real**. M07, antes de R1. M08, antes de ampliar el catálogo |
| 024-F.29, prioridades 2 y 3 | B01 a B05, O01 a O04, R10B-10 y la descomposición de `report.py` y `form.tsx` | Sin plazo vinculante. Mejoras de mantenibilidad que no cambian las huellas |
| 024-F.30 | R-F30-1 y R-F30-2 (almacenamiento bloqueado o lleno) | Antes de R1 |
| Anteriores, sin cambios | V-04 y V-06 a V-14, R-E2-1 a R-E2-6, R-H10-1, R-H10-2, UX-05, LIM-M10-5, RR-M11-1 a RR-M11-8, R-REC-1, D-24 a D-26, CP-12, PP-10 definitivo, PP-14, PA-16, congelamiento del instrumento | Según sus actas |

**Numeración.** El registro de 024-F.30 llamaba «024-F.31» al incremento de deuda de prioridad 1. Ese número corresponde ya al dictamen de Astra. El incremento queda como **«remediación de prioridad 1 de 024-F.29»**, sin número asignado y sin autorizar.

## 5. Estado tras la consolidación

- **R0/S0 consolidado en `main`.** PA-16 sin acreditar, instrumento no congelado y RF-42 parcial. Puertas B y B-R cerradas.
- **Sin autorizar:** R1, datos reales, migraciones en DEV o DEMO, la remediación de prioridad 1 y la ejecución de HER-11.
- **Siguiente incremento preparado:** HER-11, definido en la [preparación de HER-11](HERMES-HER-11-PREPARATION.md). Por ahora solo es un documento; para ejecutarlo hacen falta las autorizaciones de su §5.

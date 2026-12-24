# THEMIS — Cierre técnico de HER-08 para R0/S0

**024-F.14 · 2026-12-23 · CPU-A.** El Ing. Jorge Andrés Urgilés **aceptó formalmente el cierre técnico de HER-08, exclusivamente para R0/S0**, sobre `b57f4d5`, con las decisiones del §6. El acta se propuso en 024-F.13; su texto se conserva y solo cambian este encabezado y el §6.

Base normativa:

- [ERS v0.8](THEMIS-ERS-v0.8.md);
- [ADR-0028](adr/0028-directorio-unificado-empleadores.md), aceptado parcialmente y solo para R0/S0 (D28-01 a D28-06 y D28-11 a D28-14; D28-07 a D28-10 siguen *Propuestas*);
- el [diseño de HER-07](HERMES-HER-07-UED-DESIGN.md), §16.

El [registro de HER-08](HERMES-HER-08-RECORD.md) y su [verificación](HERMES-HER-08-VERIFICATION.md) conservan su redacción histórica. **Esta acta prevalece sobre ellos.**

## 1. Declaraciones

1. **Solo R0/S0 y solo datos sintéticos**, con identificadores `SYN` y nombres «SINTÉTICA». Sin fuentes reales, red externa ni consultas a servicios del Estado.
2. **PA-16 sigue sin acreditar**, el instrumento no está congelado para R1 y **R1 no está autorizado**. Puertas B y B-R cerradas.
3. **Sin migraciones ni cambios en DEV o DEMO.** Sin integración en `main`, que requiere una autorización aparte.
4. RB-23 y PA-28 siguen **parciales**. RF-44 y RNF-25 siguen inactivos por C-02.

## 2. Alcance que se cierra

El paquete `apps/api/src/themis/hermes/ued/` en su alcance de HER-08: `canonical`, `normalize`, `contract`, `provider`, `file_provider`, `sources` (`SYN-TAX` y `SYN-SOC`), `pipeline`, `release` y `__main__`. Comprende:

- el modelo `UED-CANON v1`;
- la interfaz común de proveedores y el proveedor P1;
- el proceso común con rechazo íntegro y exclusión de personas naturales en toda la versión;
- la salida reproducible `UED-RELEASE v2`.

**Huella de referencia de los datos de prueba:** `51447a48fdc52c12658b2f8a06852a4c23a60e6c040321b44242221f1db47354`. Procede de la corrección V-01 de HER-09 (`d79e83c`) y sigue vigente en 024-F.13. Las huellas anteriores, `f903fea5…ed7f` (`1f697f3`) y `ea150fad…a535` (`93d3705`), quedan como historia.

**El cierre se formaliza sobre el commit de 024-F.13**, no sobre `1f697f3`. V-01 y V-02 ya existían en HER-08 ([verificación de HER-09 §5](HERMES-HER-09-VERIFICATION.md#5-condiciones-para-formalizar-el-cierre-de-her-08)), y se corrigieron en `d79e83c`.

## 3. Evidencia

| Actividad | Resultado |
|---|---|
| Verificación focalizada sobre `93d3705` | FAVORABLE CON OBSERVACIONES |
| Bloque 0 (`1f697f3`) | O-1 a O-7, O-10 y O-12 corregidos y verificados ([acta §8](HERMES-HER-08-VERIFICATION.md#8-verificación-de-las-correcciones-bloque-0)) |
| V-01 y V-02 (`d79e83c`), que afectaban a HER-08 | Corregidos. `SYN0000000106`, que solo constaba en `SYN-SOC`, deja de publicarse. Nueva huella de referencia |
| Revisión independiente en CPU-A (024-F.12) | V-01 y V-02 conformes ([verificación de HER-09 §9](HERMES-HER-09-VERIFICATION.md#9-revisión-independiente-en-cpu-a-024-f12)) |
| 024-F.13 | `tests/test_hermes_ued.py` aprobada dentro de las 80 pruebas UED sin base de datos, con la huella fijada `51447a48…7354`. Ruff y mypy estricto sin errores. Suite completa de DIKE en el [acta de HER-09 §4](HERMES-HER-09-CLOSURE.md#4-evidencia) |

## 4. Textos desfasados del registro

Esta acta corrige el [registro de HER-08](HERMES-HER-08-RECORD.md) sin modificarlo:

| Texto del registro | Situación vigente |
|---|---|
| §1: «**Solo P1 está habilitado**; un descriptor P2 o P3 se rechaza (`mode_not_enabled`)» | Desde HER-09, P2 y P3 están habilitados **solo** contra los simuladores de `127.0.0.1` (`simulated.py`). Fuera de ese origen siguen rechazándose (`mode_not_enabled`). No hay P2 ni P3 reales |
| §4, limitación 11: «Hasta la persistencia de HER-09 no hay exclusiones entre versiones» | Es una **decisión de diseño**, no una carencia pendiente. Ningún identificador excluido se conserva entre versiones: ninguna lista, huella ni identificador (condición de L-H9-1). La protección no depende de recordar exclusiones. Con una fuente no minimizada, un identificador solo se admite con una clasificación positiva de confianza (V-01). Si deja de tenerla, no se publica ni se arrastra como cerrado (V-17, 024-F.13). Las afirmaciones ya almacenadas siguen sujetas a D-24 (registro de HER-09, limitación 3) |
| §5: «Alcance propuesto para HER-09 (pendiente de autorización)» | HER-09 se autorizó (bloques 1 a 6) y se implementó. Su cierre se propone en el [acta de HER-09](HERMES-HER-09-CLOSURE.md) |

## 5. Observaciones abiertas y tratamiento recomendado

| ID | Observación | Recomendación |
|---|---|---|
| **O-9** | La normalización del UED (D28-06) difiere de la de DIK-03 en puntuación y espacios, así que los `legal_name_norm` no son comparables | **Aceptarla como no bloqueante**, sin cambiar código. DIK-03 no consume el UED y nada lo importa (comprobado en 024-F.12). Condición vinculante: si DIKE llegara a consumir el UED o a comparar nombres normalizados con él, hará falta antes un ADR que sustituya en esa parte a ADR-0011 y unifique la normalización |
| **O-11** | El diseño §4 admite un nombre comercial por establecimiento; `UED-CANON v1` solo tiene uno por organización | **Aceptarla como precisión documental.** Rige `UED-CANON v1`: un único nombre comercial por organización y ninguno por establecimiento. Esta acta fija esa interpretación sin modificar el diseño. El §4 se ajustará en la próxima revisión autorizada del diseño. Un nombre por establecimiento exigiría `UED-CANON v2`, con un ADR y una nueva huella de referencia |
| **O-13** | Escritura de versiones en archivos: puede quedar `.ued-partial-*` si se mata el proceso, hay una carrera entre `exists()` y `rename` en POSIX, y el directorio padre no se sincroniza (los archivos sí, con `fsync`, desde el bloque 0) | **Aceptarla como residual de R0/S0** para un comando local de un solo operador. Ni la versión anterior ni `CURRENT` pueden quedar corrompidos (AC28-34). **Antes de cualquier publicación de catálogo real o de un uso automatizado:** limpiar los `.ued-partial-*` al arrancar, sincronizar el directorio padre tras renombrar y bloquear el directorio del catálogo para un solo escritor |
| O-15 | `unicodedata.combining()` no equivale a `\p{M}` en el dispositivo | No es de HER-08. **Condición de entrada de HER-10a** |

O-8 quedó resuelta en HER-09, y O-14 en el diseño.

## 6. Decisiones del responsable (024-F.14)

| Decisión | Alcance |
|---|---|
| Cierre técnico de HER-08 sobre `b57f4d5`, con la huella `51447a48…7354` | **Aceptada**, exclusivamente R0/S0 |
| O-9: aceptación como no bloqueante, con la condición de ADR | **Aceptada**, R0/S0 |
| O-11: precisión documental (rige `UED-CANON v1`) | **Aceptada**, R0/S0 |
| O-13: residual de R0/S0, con las medidas previas a cualquier catálogo real | **Aceptada**, R0/S0 |
| Integración en `main` | **Fuera de esta acta**: requiere una autorización aparte |

**Nota posterior (HER-10a, 024-F.14):** la resolución de O-15 sustituye `UED-NORM-2` por `UED-NORM-3` ([registro de HER-10a §1](HERMES-HER-10A-RECORD.md#1-decisiones-aplicadas)). Los datos de prueba no cambian, pero el manifiesto registra otra versión de normalización, así que la huella de referencia vigente pasa a ser `fee84cc6…c95c`. `51447a48…7354` sigue siendo la huella del alcance cerrado en esta acta, que con la etiqueta `UED-NORM-2` se reproduce igual.

## 7. Estado posterior

- **HER-08 cerrado técnicamente para R0/S0**, sin integrar en `main`.
- HER-09: cerrado técnicamente para R0/S0 ([acta](HERMES-HER-09-CLOSURE.md)). HER-10a autorizado en 024-F.14 (incremento aparte); HER-10b sigue sin autorización.
- Siguen pendientes, antes de cualquier fuente real: D-40, D-33, D-34, D-26, D-24, la cláusula de minimización previa y el procesamiento por flujo.

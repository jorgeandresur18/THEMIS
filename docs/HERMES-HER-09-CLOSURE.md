# THEMIS — Cierre técnico de HER-09 para R0/S0

**024-F.14 · 2026-12-23 · CPU-A.** El Ing. Jorge Andrés Urgilés **aceptó formalmente el cierre técnico de HER-09, exclusivamente para R0/S0**, sobre `b57f4d5`, con las decisiones del §7. También aceptó como residuales V-04 y V-06 a V-14, con las condiciones y plazos del §6, y autorizó HER-10a. El acta se propuso en 024-F.13; su texto se conserva y solo cambian este encabezado, el §7 y el §9.

Base normativa:

- [ERS v0.8](THEMIS-ERS-v0.8.md);
- [ADR-0028](adr/0028-directorio-unificado-empleadores.md), aceptado parcialmente y solo para R0/S0 (D28-07 a D28-10 siguen *Propuestas*);
- [diseño de HER-07](HERMES-HER-07-UED-DESIGN.md);
- autorización de los bloques 1 a 6 de HER-09.

El [registro](HERMES-HER-09-RECORD.md) y la [verificación](HERMES-HER-09-VERIFICATION.md) conservan su redacción histórica. **Esta acta prevalece sobre ellos.**

## 1. Declaraciones

1. **Solo R0/S0 y solo datos sintéticos.** Sin fuentes reales, sin red externa (P2 y P3 solo contra simuladores en `127.0.0.1`) y sin consultas a servicios del Estado.
2. **PA-16 sigue sin acreditar**, el instrumento no está congelado para R1 y **R1 no está autorizado**. Puertas B y B-R cerradas.
3. **La migración `0012_ued_directory` solo se ha aplicado en perfiles desechables.** Sin migraciones ni cambios en DEV o DEMO. `main` sigue en `0011_temporal_attribution`; integrar en `main` requiere una autorización aparte.
4. RB-23 y PA-28 siguen parciales. RF-44 y RNF-25 siguen inactivos por C-02.

## 2. Alcance que se cierra

Bloques 1 a 6 del [registro §1](HERMES-HER-09-RECORD.md#1-qué-se-implementó):

- persistencia `0012`, el almacén `ued_store` y el rol `themis_ued_importer`;
- el historial entre versiones;
- las fuentes minimizadas;
- el generador `SYN-UED-GEN-1` y la medición (DU-02, sin decisión);
- P2 y P3 simulados;
- el cambio de proveedor y la vuelta atrás.

También se cierran las correcciones de la verificación: L-H9-1 (solución A), V-01, V-02, V-03, V-05, V-15, D-01, V-03b, V-16, V-17 y V-18.

**No se cierra:** el selector, la instantánea ni nada de HER-10; tampoco P2 o P3 reales, fuentes reales, rutas HTTP, `web` ni el dominio B.

## 3. Actividades

| Actividad | Resultado |
|---|---|
| `65c1009` | Implementación de los bloques 1 a 6 |
| `7d12e4c` | Verificación focalizada: **NO CONFORME** por V-01 y V-02 |
| `d79e83c` y `74a8c7d` | Corrección y verificación de V-01, V-02, V-03 y V-05 (acta §8) |
| 024-F.12, CPU-A | **Revisión independiente**: correcciones conformes, más los hallazgos V-16 a V-18 y D-01 (acta §9) |
| 024-F.13, CPU-A | Corrección de D-01, V-03b, V-16, V-17 y V-18, y declaración de AC28-33 y AC28-34 como parciales (acta §10 y §11). Esta acta y la de [HER-08](HERMES-HER-08-CLOSURE.md) |

## 4. Evidencia

Ejecutada en CPU-A con las imágenes `themis-api:testher09` (`sha256:158454c5…69ff`) y `themis-web:testher09`. Se construyeron en 024-F.12 desde `f0ead14` con las dependencias fijadas (digests de las imágenes base, `uv sync --locked` y `npm ci`). Como 024-F.13 no cambia dependencias ni migraciones, no se reconstruyeron.

| Comprobación | Resultado |
|---|---|
| Ruff (`check` y `format --check`) y mypy estricto, `apps/api` | Sin errores |
| Pruebas UED sin base de datos (`test_hermes_ued.py`, `test_hermes_ued_her09.py` y `test_hermes_ued_store.py`) | **80 aprobadas**, 7 omitidas (las del almacén). Huellas fijadas sin cambios |
| `scripts/test-ued.ps1`: PostgreSQL 17 desechable en una red interna | **7 de 7 aprobadas.** Migraciones 0011 > 0012 > 0011 > 0012; con datos, la degradación se rechaza y las 10 942 afirmaciones quedan intactas |
| **`scripts/test-dike.ps1` oficial** (con D-01), cabeza `0012` | Backfill de 0011 verificado y ciclo 0011 > 0010 > 0009 > 0008 > `0012_ued_directory` sin pérdida. **309 aprobadas**, 7 omitidas (las del almacén UED, que solo corren con `test-ued.ps1`), 175 subpruebas. Rollback a 0010 rechazado con datos del dominio diario y base intacta. Cobertura de líneas de `themis/*`: 85,8 % |
| Separación de dominios (024-F.12) | Conforme (acta §9) |

El 85,8 % no reduce la cobertura de lo que ya se probaba. Las líneas nuevas de `ued_store.py` aumentan el denominador, y ese módulo solo se ejecuta con `test-ued.ps1`.

**Huellas de los registros de ejecución** (fuera del repositorio, en `%TEMP%\opencode\her09-casa\`):

| Registro | SHA-256 |
|---|---|
| `test-dike-f13.log` | `f8f851f73ed33002037d6711f2092087e6b36783a8277761d08fabf5e130e623` |
| `test-ued-f13.log` | `3cc380a4c2c2d5ff87bee8395ed88f85c54660b25090fcb1df37eec14457c328` |

No se repitieron las baterías matemáticas de MNEMOSYNE.

## 5. Estado de los criterios

| Estado | Criterios |
|---|---|
| **Verificados para R0/S0** | AC28-07, AC28-10 (parte HERMES), AC28-11, AC28-29, AC28-32, AC28-37 (parte HERMES), AC28-38, AC28-39 y AC28-41 |
| **Parciales** | **AC28-33:** falta que el proveedor compruebe la pertenencia al UED, detectar las filas pedidas que faltan (V-06) y probar en la base una entrega P3. **AC28-34:** verificado en P1; en P2 y P3 está pendiente de V-06 y V-07. Véase el [registro §6](HERMES-HER-09-RECORD.md#6-estado-de-ac28-en-her-09) |
| **De HER-10** | AC28-13 y AC28-40 |

## 6. Hallazgos pendientes, con su plazo

Se proponen como **residuales de R0/S0**, aceptados expresamente, con estos plazos:

| ID | Gravedad | Hallazgo | Plazo de resolución |
|---|---|---|---|
| V-04 | Media | Al reutilizar una entrega, se conservan la modalidad, el origen, la versión publicada y la fecha de obtención de la primera | Antes de R1 o de cualquier fuente real. Se registra con él el caso de reparto distinto de rechazos (acta §10) |
| V-06 | Media | P3 no detecta las filas pedidas que faltan | Antes de cerrar AC28-33 y AC28-34 y de cualquier P3 real. **Mientras siga abierta, una versión con entregas P3 no puede servir de base a una instantánea** |
| V-07 | Media | La huella P2 es opcional y un cuerpo truncado sin longitud se acepta | Antes de cerrar AC28-34 y de cualquier P2 real. Misma restricción para la instantánea |
| V-08 | Baja (Media antes de P2 o P3 real) | Sin plazo total | Antes de P2 o P3 real |
| V-09 | Baja | Miembros gzip adicionales | Antes de P2 real |
| V-10 | Baja | Carrera entre la revocación y una importación | Antes de R1 |
| V-11 | Baja (Media con datos reales) | `persist` deja propagar `DBAPIError` o `KeyError` | **Obligatorio antes de datos reales** (R-H9-5) |
| V-12 | Baja | `assemble()` llamado directamente | Antes de R1 o en la auditoría de calidad |
| V-13 | Baja | Pruebas débiles: la inmutabilidad acepta `database_error`; falta la sonda de privilegios en `test-ued.ps1` | Antes de R1 |
| V-14 | Residual de ATLAS | El propietario de las tablas puede desactivar los disparadores | Antes de R1: separar propietario y migrador, o aceptarlo expresamente |
| R-H9-4 | Riesgo | Proceso en memoria | **Procesamiento por flujo obligatorio antes de cualquier fuente real** |

## 7. Decisiones del responsable (024-F.14)

| Decisión | Alcance |
|---|---|
| Cierre técnico de HER-09 sobre `b57f4d5` | **Aceptada**, exclusivamente R0/S0 |
| Aceptación de V-04 y V-06 a V-14 como residuales, con los plazos del §6 | **Aceptada**, R0/S0 |
| Restricción: las instantáneas solo se construyen con entregas P1 mientras sigan abiertas V-06 y V-07 | **Aceptada**, vinculante para HER-10a |
| Autorización de HER-10a, con O-15 y DU-10, y aceptación para R0/S0 de las partes de D28-07 y D28-10 necesarias | **Autorizada** (incremento aparte) |
| Integración de `work/her-07-design` en `main` | **Fuera de esta acta**; autorización aparte |

## 8. Alcance mínimo recomendado de HER-10a y HER-10b

Concreta la propuesta de la [verificación §7](HERMES-HER-09-VERIFICATION.md#7-propuesta-de-alcance-definitivo-de-her-10-pendiente-de-aprobación).

**HER-10a: instantánea `SYN-UED-SEL`** (solo HERMES y dominio A; sin `web` ni dominio B).

- **Entrada:**
  - HER-08 y HER-09 cerrados;
  - O-15 resuelta en el vector compartido;
  - formato de la instantánea con versión propia (DU-10);
  - aceptación, solo para R0/S0, de la parte de D28-07 y D28-10 que define su contenido (diseño §6.2).
- **Alcance:**
  - proyección pura desde una versión verificada con `verify_stored` o con `load_previous`;
  - **rechazo de versiones con entregas P2 o P3** mientras sigan abiertas V-06 y V-07;
  - los campos del §6.2, con las organizaciones inactivas y los nombres anteriores rotulados (DU-05);
  - orden aleatorio con semilla registrada;
  - manifiesto con versión de formato, huella y versión de origen;
  - umbral de tamaño configurable, sin fijar DU-02;
  - comando local `snapshot`.
- **Pruebas:** AC28-13, AC28-10 (instantánea), AC28-26, AC28-36, AC28-40 (función pura) y AC28-42 (OpenAPI sin rutas nuevas).
- **Fuera de alcance:** selector, `web`, dominio B, campañas, D-41, red, fuentes reales, DEV y DEMO.

**HER-10b: selector local sintético (variante S1).** Requiere autorización independiente. No cambia respecto a la verificación §7.

- **Entrada:** HER-10a cerrado, D-35, D-36, D-41, D28-07, D28-08, D28-10, OV-06-12 a OV-06-14 y la autorización de una variante S1 sintética que no congela el instrumento de R1.

## 9. Estado posterior

- **HER-09 cerrado técnicamente para R0/S0**, sin integrar en `main`.
- HER-10a autorizado en 024-F.14. HER-10b sigue sin autorización.
- **Antes de cualquier fuente real:** D-40, D-33, D-34, D-26, D-24, la cláusula de minimización previa, el procesamiento por flujo, V-04, V-08, V-09 y V-11.

# THEMIS — Cierre técnico de MNE-09 para R0/S0

**024-E.6 · 2026-12-19 · CASA.** El Ing. Jorge Andrés Urgilés autorizó, condicionado a un dictamen independiente favorable sobre SDC-6:
- el **cierre técnico de MNE-09 exclusivamente para R0/S0**;
- la **aceptación de [ADR-0024](adr/0024-analisis-descriptivo-instantaneas-supresion.md) exclusivamente para R0/S0**.

El dictamen fue favorable con observaciones y sin bloqueantes (§3).

Base normativa:
- [ERS v0.8](THEMIS-ERS-v0.8.md);
- el protocolo MNE-05 (§13 y §15.2);
- [ADR-0021](adr/0021-almacenamiento-cientifico-independiente.md) con las sustituciones de [ADR-0022](adr/0022-armonizacion-contadores-admision.md);
- ADR-0024.

El detalle técnico y la evidencia de cada ronda están en el [registro de implementación](MNEMOSYNE-MNE-09-IMPLEMENTATION.md). Esta acta prevalece sobre los rótulos «sin cerrar» de ese registro.

## 1. Declaraciones

1. **PA-16 queda sin acreditar.**
2. **El instrumento no está congelado para R1.**
3. **R1 no está autorizado**, tampoco la recopilación de datos reales. Las Puertas B y B-R siguen cerradas.
4. **RB-17 no se declara plenamente satisfecha** (DV-M09-01, §4).

RF-42 sigue parcial. RF-37, RF-38 y RF-41 quedan acreditados parcialmente, y PA-20 y PA-21 solo en su mecanismo, para R0/S0. No se acreditan PA-23 ni D-19. Todo usa datos SINTÉTICOS (`SYN`) en perfiles desechables locales. No hay cambios en DEV ni DEMO ni dependencias nuevas, y no se inicia MNE-10.

## 2. Alcance cerrado

- **Paquete `themis.research.analysis`:** `snapshot`, `tables`, `disclosure`, `structural`, `universe` y `report`.
- **Migración `r0003_snapshots`:** `snapshot.freeze`, rol `research_analyst` y sal no concedida.
- **Comandos locales:** `research-freeze` y `research-analyse`.
- **Salidas:** JSON canónico y vista Markdown con SHA-256.
- **Supresión §15.2** (k = 10, menor celda compañera, todo o nada y auditoría lineal exacta en dos pasadas).
- **Verificador independiente** `check_disclosure.py`.

## 3. Verificación independiente

| Ronda | Base | Resultado |
|---|---|---|
| 024-E.4 | `2bc5f1a` | **NO CONFORME**: bloqueantes DB-1, SDC-1, SDC-2 y SDC-3 |
| 024-E.5 (focalizada) | `59fff86` | Base de datos FAVORABLE; divulgación FAVORABLE CON OBSERVACIONES. Nuevo hallazgo SDC-6 |
| 024-E.6, verificación de SDC-6 | `aaf7cb6` | **No cumple el criterio del responsable**: el universo sintético de 20 000 registros concedía exenciones. Corregido (§5) |
| 024-E.6, dictamen independiente | `aaf7cb6` con la corrección | **FAVORABLE CON OBSERVACIONES**, sin bloqueantes (§6) |

El dictamen lo emitió una sesión que no participó en la corrección, en solo lectura.
- **Comprobó los tres criterios:** ninguna igualdad observada prueba nada, solo eximen los ceros demostrados por las reglas, y ante la duda no se publica nada.
- **Contrastó el probador con el validador y `derive`:** dominios completos, bloques correctos, división en grupos equivalente a la enumeración conjunta (0 discrepancias en 2 120 definiciones) y caminos de error que no demuestran nada.
- **Comprobó la fidelidad de las definiciones** sobre 4 000 registros del universo: 0 infieles.
- **Repitió los arneses:** pytest 33/33, `check_disclosure` conforme y `check_analysis` conforme.
- **Atacó con contraejemplos propios:** un atacante que conoce todos los ceros demostrados y las identidades de suma por salto. Resultado: 0 fugas en las cuatro variantes; 235 ceros demostrados, igual a los 235 exentos y a los 235 del catálogo del verificador.

## 4. Decisiones del responsable (024-E.6)

| Decisión | Alcance |
|---|---|
| Solo eximen de la auditoría las identidades y ceros justificados por las reglas del instrumento; una igualdad observada en un universo sintético no prueba una identidad universal; ante la incertidumbre se mantiene la supresión (fallo cerrado) | Exclusivamente R0/S0 |
| **DV-M09-01:** la falta de la declaración de N_val queda registrada como desviación provisional de RB-17. Se declara en cada salida (`desviaciones_provisionales`) y se resuelve definitivamente en MNE-10 | Exclusivamente R0/S0 |
| Aceptación de ADR-0024 | Exclusivamente R0/S0 |
| Cierre técnico de MNE-09 e integración de `work/mne-09-r0` en `main` | Tras el dictamen favorable |
| Cambios locales no identificados en `apps/web/app/module-sigils.*` y borradores no versionados (`apps/web/AGENTS.md`, `docs/AFFILIATION-*`, `docs/DEPLOYMENT-*`, `docs/THEMIS-ERS-v0.7-AFFILIATION-*`) | Se conservan en el árbol de trabajo, fuera del cierre |

## 5. Corrección de SDC-6 (024-E.6)

- **Ceros por definición** (`analysis/structural.py`):
  - se demuestran por enumeración exhaustiva de los dominios de la versión, con `validate_record` y `derive`;
  - cada recuento registra la definición con que el código selecciona sus filas.
- **Auditoría** (`disclosure.py`): una celda fijada por las relaciones solas queda exenta solo si está demostrada. Si no, falla cerrada y no se publica nada.
- **Universo sintético:** solo añade relaciones.
- **Verificador:** catálogo de reglas propio, universo de 300 registros y la mutación de la regla anterior, que detecta.
- **Evidencia:**
  - pytest 166 aprobadas y 40 omitidas en Python 3.12;
  - mismas huellas en 3.12 y 3.13: JSON `43508dfb…af06`, Markdown `2a22f29a…2682`;
  - PostgreSQL 17.12 `check_snapshots` 9/9.

  Detalle en el [registro §5](MNEMOSYNE-MNE-09-IMPLEMENTATION.md#5-corrección-de-sdc-6-024-e6).

## 6. Observaciones del dictamen (no bloqueantes)

| Id | Observación | Destino |
|---|---|---|
| O-E6-1 | Los ceros demostrados que las relaciones no fijan no se tratan como conocidos por el atacante. Ejemplo: con `T = Y + Z`, Z imposible y sin otra relación, Y quedaría expuesta. Hoy no hay ninguno (0 en las cuatro variantes) | MNE-10: tratar como conocido todo cero demostrado, o exigir que quede fijado por las relaciones |
| O-E6-2 | Las identidades de suma por definición (p. ej., `SE(V06b) + yes(V06a) = n`) no se registran; añadirlas no produjo fugas | Riesgo residual ya declarado; MNE-10 |
| O-E6-3 | La comprobación de fidelidad de las definiciones solo se ejecuta sobre la instantánea de prueba | Añadirla sobre el universo sintético |
| O-E6-4 | `Builder.count` conserva la primera definición de una clave sin comparar las siguientes; un `AttributeError` en `_unsatisfiable` sale como excepción no controlada, aunque tampoco se publica nada | Mejora de robustez |
| O-E6-5 | Disponibilidad: un cero demostrado fijado solo por las relaciones explícitas, o una instantánea vacía con S0 v0.1 como primera versión, impiden publicar | Conservador; sin fugas |

## 7. Pendientes fuera del cierre

- **MNE-10 (no autorizado):**
  - F-01 (ceros estructurales y supresión excesiva);
  - la resolución definitiva de DV-M09-01;
  - O-E6-1 y O-E6-2;
  - la protección frente a la reconstrucción mediante totales, intervalos y tablas relacionadas;
  - PA-23.
- **MNE-11 (no autorizado):** D-19, la exclusión de retiros en `snapshot.freeze` y la comprobación de funciones en `withdrawal`.
- **Sin ejecutar en 024-E.6**, porque la corrección solo toca el paquete de análisis: `check_postgres.py`, `check_postgres_extended.py`, `check_gate.ps1`, `check_batches.py`, `check_history.ps1` y `check_archive.ps1`. Rigen los resultados de 024-E.5.
- **MENTE-COLMENA:** Google Drive no estaba montado durante 024-E.6. No se pudo leer el relevo 024-E.5; se usó el repositorio (commit `aaf7cb6` y este registro) como fuente. El evento de 024-E.6 queda redactado localmente, pendiente de publicar.

## 8. Integridad

El cierre integra en `main` la rama `work/mne-09-r0`. El código verificado por el dictamen es el del commit de cierre. Después del dictamen solo cambió la documentación de estado: esta acta, ADR-0024, su índice, `AGENTS.md`, BACKLOG, la matriz, el plan de pruebas, seguridad, el modelo de datos y el registro. Los cambios locales ajenos (§4) no forman parte de ningún commit.

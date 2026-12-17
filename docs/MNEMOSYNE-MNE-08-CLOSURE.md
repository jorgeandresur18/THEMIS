# THEMIS — Cierre técnico de MNE-08 para R0/S0

**024-B.6.5 · 2026-12-16.** El Ing. Jorge Andrés Urgilés aceptó el dictamen independiente 024-B.6.4 (comunicado por el responsable; informe no versionado) y autorizó el **cierre técnico de MNE-08 exclusivamente para R0/S0**. La ERS vigente es la v0.8.

El paquete de 024-B.6.3 conserva sus huellas y su estado histórico de entrega («en curso»). Este documento registra la decisión posterior y prevalece sobre ese rótulo.

## 1. Alcance cerrado

Validación sintética ejecutable, aislada en `research/mnemosyne/`, solo con la biblioteca estándar y sin persistencia:

- Instrumento ejecutable `SYN-INSTR-S0-v0.2` (huella `c8c487dd…a6f8`), con el [complemento S0 v0.2](MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md) (HARM-01 y HARM-02, opción A). S0 v0.1 y v0.0 retiradas.
- Algoritmos de huella versionados `SYN-FP-1` y `SYN-FP-2`.
- Recorrido, reglas RL-01, RL-03, RL-04 (a)–(h), RL-05, RL-06, RL-07 (canal C en memoria) y RL-11, y derivaciones sin imputación.
- Oráculos de análisis: denominadores, SA-03, HE-4 y TS-10.
- V03-AGG (PP-14, sin ratificar), solo en modo experimental.
- Generador determinista `SYN-GEN-MNE08-v0.2.0`.
- Conversión ejecutable de los casos de escritorio de MNE-05, MNE-06 y MNE-07 detallada en el [registro §4.1](MNEMOSYNE-MNE-08-SYNTHETIC-VALIDATION.md#41-casos-por-origen-y-recuentos-por-archivo).

**No se cierra:**

- RF-42 sigue **parcial**.
- PA-16 sigue **sin acreditar**.
- El instrumento **no está congelado para R1**.

No hay integración en la aplicación, almacenamiento, formulario, datos reales ni apertura de las Puertas B o B-R.

## 2. Evidencia

| Comprobación | Resultado |
|---|---|
| Integridad | [Manifiesto](MNEMOSYNE-MNE-08-SHA256.txt) de 20 archivos: 20/20 coinciden. SHA-256 del manifiesto: `adaa3e9c351b4cc4364d9e9e26a07dd9528c1f1612bd92577550ec85e98348d5`. |
| Documentos protegidos | MNE-05, MNE-06 y MNE-07 (manifiesto `87b3167b…8aebe`, 7/7), ERS, acta y ADR sin cambios respecto de la base `ba014af47d7436012a6ece38433601d7c069e382`. |
| Pruebas | **167 satisfactorias** con unittest, pytest y `python -O`, en Python 3.12.0 local y en el contenedor efímero `themis-api:test` (Python 3.13.18, sin red, montaje de solo lectura). |
| Análisis estático | Ruff (`All checks passed`), formato (16 archivos ya formateados) y mypy estricto (sin problemas en 15 archivos fuente), con la configuración propia de `research/mnemosyne/pyproject.toml`. |
| Reproducibilidad | Semilla `20261216` y 500 sesiones: 433 filas, `276e217c…aa49`, idéntico en 3.12 y 3.13. |
| Mutaciones | **Ocho mutaciones detectadas:** precedencia de AND, banda de 40 h, umbral de la mitad (HARM-01), NA con un pago único (HARM-01), reutilización de `receives` (HARM-02), SE/AB en V06b, PP-14 activo por defecto y desconocimiento convertido en NA. |

Las verificaciones se repitieron en 024-B.6.5, antes del commit, sobre copias desechables. No se instaló nada ni se migraron DEV o DEMO.

## 3. Observaciones finales del cierre

| ID | Registro |
|---|---|
| OF-01 | La descripción de la propuesta de despliegue, ajena a MNE-08, se retiró del BACKLOG. Esa propuesta no forma parte de este cierre y no está aprobada. |
| OF-02 | **El retiro sintético depende de HER-04.** RL-10, el retiro y SYN-07-31 se trasladan a MNE-11, que requiere el almacenamiento separado de HER-04. D-19 solo condiciona la habilitación real (ERS RF-36). |
| OF-03 | **Conservación de ítems históricos.** Toda versión nueva del instrumento debe conservar las definiciones de las versiones anteriores (ítems, códigos, estados y algoritmo de huella), de modo que sus huellas registradas sigan siendo reproducibles. Sus códigos retirados tampoco se reutilizan. No se edita ni se elimina una versión registrada; se añade una versión nueva. |
| OF-04 | **Ampliación de la prueba de aislamiento.** La lista cerrada de importaciones recorre los módulos del nivel superior del paquete y de las pruebas. Si se incorporan subpaquetes, la prueba debe ampliarse para recorrerlos de forma recursiva antes de aceptar el cambio. |

Este cierre no introduce cambios funcionales.

## 4. Traslados autorizados

Se autoriza el traslado. **No se autoriza la implementación** de los ítems de destino: cada uno requiere autorización expresa.

| Pendiente | Destino |
|---|---|
| Almacenamiento separado, contadores CNT y regla de parada A′ (grupo E; DD-22 en parte; DD-31 a DD-35) | HER-04, HER-05 y HER-06 |
| RL-09, revisión antiabuso | HER-06 y MNE-09, condicionada a PP-10 |
| RL-10 y retiro (SYN-07-31) | MNE-11, **que requiere HER-04**; D-19 condiciona la habilitación real |
| Agregación, supresión y privacidad (variante de SYN-07-32; PA-20, PA-23) | MNE-09 y MNE-10 |
| Canal A y pruebas de comunicación (SYN-07-42; PA-17, PA-24) | HER-06 |
| OV-06-04, cotejo DPA 2026 ↔ `cge2026.xls` | Antes del congelamiento o de R1 |

## 5. Estado posterior

- RF-42 sigue parcial: faltan RL-09, RL-10, el retiro y la agregación con supresión.
- PA-16 sigue sin acreditar: no hay una versión aprobada e inmutable ni almacenamiento.
- **HER-04 sigue pendiente de autorización expresa.** Su ADR se redactará en estado *Propuesto*, solo en local y con datos sintéticos, sin servicios externos ni dependencias nuevas no aprobadas.
- Siguen pendientes PP-14, CP-12, OV-07-11 y las revisiones jurídica, ética, experta y cognitiva.
- Puertas B y B-R cerradas. Sin datos reales.

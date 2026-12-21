# MNEMOSYNE MNE-10: registro de implementación (R0/S0)

- **Estado:** **cerrado técnicamente para R0/S0** e integrado en `main` (024-E.8, [acta](MNEMOSYNE-MNE-10-CLOSURE.md)). [ADR-0025](adr/0025-reconstruccion-intervalos-publicaciones-sucesivas.md) *Aceptado* solo para R0/S0, criterios CM-01 a CM-10. Las limitaciones pendientes están en el acta (§4).
- **Ámbito:** exclusivamente R0/S0 y datos sintéticos. Sin cambios de esquema, dependencias, DEV ni DEMO. MNE-11 no iniciado. Puertas B y B-R cerradas.
- **Base:** `main` = `da63098` (cierre de MNE-09).

## 1. Qué cambia

| Pieza | Cambio |
|---|---|
| `analysis/identities.py` (nuevo) | Base entera completa de las identidades entre recuentos sobre datos ∪ universo, verificada en cada firma (O-E6-2, CM-01) |
| `analysis/disclosure.py` | Constantes (ceros estructurales publicados), celdas ocultas por construcción, auditoría INT-1 con certificados enteros, celdas protegidas (N_val), presupuesto de trabajo determinista |
| `analysis/report.py` | Ceros estructurales como constantes (F-01, O-E6-1), N_val declarado o ninguna salida (DV-M09-01), ATR-1, publicaciones previas, versión `SYN-ANALYSIS-S0-v0.2` |
| `analysis/tables.py` | Resultado sensible y valores de cada fila de grupo (ATR-1) |
| `analysis/reidentification.py` (nuevo) | Evaluación interna PA-23 (QC-01 a QC-09), nunca publicada |
| `storage/snapshots.py` | Lectura de las demás instantáneas de la campaña en la misma transacción |
| `scripts/research/analyse_snapshot.py` | `--previous CODIGO=RUTA`, `--unpublished CODIGO` y comando `assess` |
| `scripts/research/check_disclosure.py` | Reescrito: identidades propias, certificados, publicaciones sucesivas, mutaciones |

## 2. Rendimiento

Medido en CASA con tiempo transcurrido (pared) y tiempo de CPU del proceso. Coinciden, así que la suspensión de Windows no influyó en estas cifras. La ejecución anterior de 024-E.7 (60 min en la instantánea pequeña) no era un efecto de la suspensión: era coste real.

| Caso | Antes de optimizar | Después | Resultado |
|---|---|---|---|
| Referencia (433) | 33 s | 24,5 s pared / 24,3 s CPU | publica; trabajo 2 370 |
| Auditoría conjunta 300 → 433 | ~760 s | ~410–540 s según carga | publica; trabajo 28 676 |
| Instantánea vacía | 170 s | 16,7 s pared / 16,6 s CPU | no publica (N_val) |
| Instantánea de 12 respuestas | 3 594 s (prueba) | ~550 s; 32 s en la prueba con presupuesto reducido | no publica (presupuesto) |

Optimizaciones, ninguna de las cuales afloja un control:
- **Parada anticipada:** en cuanto N_val queda suprimido, ya no puede publicarse (la supresión solo crece).
- **Un cuadro del símplex por llamada,** compartido por todos los programas lineales, con aritmética entera exacta mientras es posible.
- **Reutilización de certificados:** toda solución entera encontrada certifica también las demás celdas que mueve en al menos k.
- **Presupuesto de trabajo determinista** (`MAX_AUDIT_WORK` = 60 000 pivotes y rondas de búsqueda por auditoría). Si se agota, la auditoría falla cerrada. Cuenta pasos, no segundos, así que el resultado es reproducible. La referencia usa 2 370 y la conjunta 28 676.

El coste restante de la auditoría conjunta está en el símplex (pivotes de ~28 ms por relleno del cuadro) y en las formas escalonadas. Reducirlo exige reestructurar el símplex; no se hace en esta etapa.

## 3. Utilidad estadística antes y después

Mismas instantáneas sintéticas, MNE-09 (`da63098`) frente a MNE-10:

| Instantánea | Cifras publicadas | Posiciones suprimidas | Proporciones publicadas | Principales (de 67) | N_val | Registros en celdas ocultas |
|---|---|---|---|---|---|---|
| Referencia | 215 → **341** | 799 → 673 | 59 → 82 | 8 → 12 | suprimido → **433** | 72,4 % → 43,4 % |
| Retiros CNT-10 = 3 | 217 → 341 | 797 → 673 | 59 → 82 | 8 → 12 | suprimido → 433 | 72,4 % → 43,4 % |
| Categoría vacía V03 | 220 → 336 | 794 → 678 | 58 → 75 | 8 → 11 | suprimido → 422 | 72,3 % → 43,6 % |
| Dos canales | 213 → 339 | 803 → 677 | 59 → 82 | 8 → 12 | suprimido → 433 | 72,4 % → 43,4 % |
| Lote 404 | 206 → 246 | 808 → 768 | 54 → 60 | 7 → 9 | suprimido → 404 | 72,7 % → 47,9 % |

Las cifras publicadas incluyen 4 ceros estructurales. Supresión primaria en la referencia: 1 009 → 530 celdas, porque los 235 ceros estructurales y las celdas que el documento nunca muestra dejan de ser primarias. T-12, T-13, SA-01 y SA-02 siguen omitidas.

La ganancia procede de dejar de sobreproteger (celdas nunca mostradas tratadas como publicadas, ceros estructurales suprimidos). La protección es más fuerte: identidades completas, intervalos y publicaciones sucesivas.

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Ruff, formato y mypy estricto (`src/themis/research`, pruebas, scripts nuevos) | Sin hallazgos |
| `test_research_analysis.py` y `test_research_architecture.py` (Python 3.12) | 45 aprobadas, 221 s |
| `check_analysis.py` en Python 3.12 y 3.13.18 (`themis-api:testher06`, sin red) | 44 grupos conformes con los oráculos de MNE-08; huellas idénticas: JSON `c9217cafd46d357c7076906ea192317a51abdd9ce493d37c1f2f5ef01f58f612`, Markdown `f07d1ccec0de4ab99069df275cc251d6ced6283556bb19a21ceaf3f31cb9a1b2` (instantánea `b4825fda.7100e9`) |
| `check_disclosure.py`, referencia y tres variantes | Sin fugas; 370 a 375 certificados INT-1 verificados (enteros, no negativos, solo celdas ocultas, todas las relaciones propias) en cada una |
| `check_disclosure.py`, dos publicaciones sucesivas (300 → 433) | Sin fugas; 423 certificados en la previa y 2 012 en la conjunta, sobre 10 513 relaciones del atacante conjunto |
| `check_disclosure.py`, universo de 300 registros | El motor no publica nada (falla cerrada) |
| `check_disclosure.py`, mutaciones | Detectadas las tres: ceros de los datos como estructurales, sin identidades completas, certificados INT-1 falsos |
| PostgreSQL 17.12, proyectos desechables `themis-research-mne10-*` | `check_snapshots.py` 11/11 (605 s), incluidas la 10 (dos congelamientos de una campaña en pausa, auditoría conjunta reproducida byte a byte, documento alterado rechazado) y la 11 (PA-23). Retirados: 70 volúmenes antes y después |

Una primera ejecución en PostgreSQL dio 10/11: la prueba 10 esperaba tablas idénticas con las mismas respuestas, y la auditoría conjunta suprimió una celda más (OBS-M10-1). Se corrigió la expectativa de la prueba, no el motor.

## 5. Verificación independiente focalizada

Revisor independiente (subagente de IA, solo lectura): **FAVORABLE CON OBSERVACIONES**, sin hallazgos bloqueantes ni mayores. Además de revisar el código, hizo fuzzing sobre 1 500 libros aleatorios: 13 262 certificados INT-1 válidos, ninguna celda suprimida determinada y ningún punto infactible del símplex en 12 446 ejecuciones.

| Hallazgo | Severidad | Tratamiento |
|---|---|---|
| 1. El verificador no exigía certificados enteros | Menor | Corregido: `check_disclosure.py` rechaza todo punto no entero |
| 2. Las constantes de diferencia con las mismas respuestas no estaban alineadas en el verificador; no hay prueba rápida del camino de éxito conjunto | Menor | Verificador alineado; prueba rápida pendiente (el camino de éxito lo cubren `check_snapshots.py` 10 y el escenario 300 → 433) |
| 3. Faltan mutaciones de `_merge_previous`, del presupuesto y de la integralidad | Menor | Pendiente |
| 4. Independencia parcial: pertenencias y universo proceden del `Builder` del motor | Observación | Declarada; ya era así en MNE-09 |
| 5. El estado HE-4 se publica sin supresión y fuera de INT-1 | Observación | Declarado como riesgo residual en cada salida |
| 6. Con dos o más publicaciones previas, `prev_j − prev_i` no se recertifica | Observación | Pendiente de argumento o prueba; el comando solo se ha ejercitado con una previa |
| 7. INT-1 no impide probar presencia (≥ 1) ni modela las cotas de Fréchet | Observación | Declarado en cada salida, con ATR-1 subordinado a esa limitación |
| 8. La prueba de la instantánea pequeña acepta tanto fallar como publicar | Observación | Declarada |
| 9. `--unpublished` depende del operador; `assess` escribía junto a las publicaciones | Observación | `assess` escribe en `interno-no-publicar/`; un registro de publicaciones queda para antes de R1 |

## 6. Observaciones

- **OBS-M10-1:** con dos congelamientos de las mismas respuestas, la auditoría conjunta suprime alguna celda más que la publicación aislada (1 en PostgreSQL), porque la búsqueda de certificados es incompleta en el sistema duplicado. Es conservador, no una fuga.
- **OBS-M10-2:** una instantánea muy pequeña (12 respuestas) agota el presupuesto en unos 9 minutos y no publica nada.
- **OBS-M10-3:** los recuentos que el documento nunca muestra y son menores que k quedan indeterminados, pero no se someten a INT-1 (CM-03; riesgo residual declarado).
- **OBS-M10-4:** los documentos de `SYN-ANALYSIS-S0-v0.1` no se reproducen con v0.2, así que no pueden declararse como publicaciones previas (CM-09).

## 7. PA-23: evaluación interna en la referencia (sintética)

| Id | Combinación | Respuestas | Únicas | En clases < k | % |
|---|---|---|---|---|---|
| QC-01 | Cantón × sector × remuneración × antigüedad | 433 | 274 | 416 | 96,1 |
| QC-02 | Provincia × sector × remuneración × antigüedad | 433 | 278 | 422 | 97,5 |
| QC-03 | Región × sector × remuneración × antigüedad | 433 | 268 | 417 | 96,3 |
| QC-04 | Sector × remuneración × antigüedad | 433 | 172 | 403 | 93,1 |
| QC-05 | Cantón (lugar fijo) | 237 | 0 | 21 | 8,9 |
| QC-06 | Provincia | 433 | 0 | 0 | 0,0 |
| QC-07 | Provincia de los trabajadores remotos | 42 | 1 | 12 | 28,6 |
| QC-08 | Provincia × modalidad × jornada | 433 | 105 | 359 | 82,9 |
| QC-09 | Región × modalidad | 433 | 0 | 87 | 20,1 |

Lectura: las combinaciones de cuatro cuasi-identificadores aíslan a casi todas las respuestas, así que los microdatos nunca deben salir del dominio B. Ninguna tabla preregistrada cruza más de una variable de agrupación o territorial con un resultado. Los trabajadores remotos por provincia (QC-07) son el grupo más expuesto entre los de una variable.

Propuestas para la decisión del responsable antes de R1 (no se toman aquí):
- publicar V02 solo en T-12 (todo o nada) y V16 solo en T-13, como ahora;
- no cruzar V17 = remoto con V02 en ninguna salida;
- revisar en R1 el umbral de clases < k aceptable con datos reales.

# THEMIS - Cierre técnico de MNE-10 para R0/S0

**024-E.8 · 2026-12-20 · CASA.** El Ing. Jorge Andrés Urgilés:
- **acepta [ADR-0025](adr/0025-reconstruccion-intervalos-publicaciones-sucesivas.md) y sus criterios CM-01 a CM-10 exclusivamente para R0/S0**;
- autoriza el **cierre técnico de MNE-10 exclusivamente para R0/S0** sobre el commit verificado `ba832ec`, y su integración en `main` por avance rápido.

La verificación independiente focalizada fue FAVORABLE CON OBSERVACIONES, sin hallazgos bloqueantes ni mayores ([registro §5](MNEMOSYNE-MNE-10-IMPLEMENTATION.md#5-verificación-independiente-focalizada)). El detalle técnico, el rendimiento, la utilidad y la evidencia están en el [registro de implementación](MNEMOSYNE-MNE-10-IMPLEMENTATION.md). Esta acta prevalece sobre sus rótulos «pendiente de aceptación».

## 1. Declaraciones

1. **PA-16 queda sin acreditar.**
2. **El instrumento no está congelado para R1.**
3. **R1 no está autorizado**, tampoco los datos reales ni ninguna publicación de producción. Las Puertas B y B-R siguen cerradas.
4. **RB-17 queda satisfecha para R0/S0:** toda salida declara N_val o no se produce. DV-M09-01 queda resuelta.
5. **PA-23 queda acreditada solo como evaluación interna sintética** (`reidentification.py`). Las decisiones sobre las variables territoriales siguen pendientes antes de R1.

F-01, O-E6-1 y O-E6-2 del cierre de MNE-09 quedan resueltos. RF-42 sigue parcial. RF-38, RNF-17 y PA-20 se acreditan en su mecanismo para R0/S0. Todo usa datos SINTÉTICOS (`SYN`). Sin cambios de esquema, dependencias, DEV ni DEMO. MNE-11 no se inicia.

## 2. Alcance cerrado

- Identidades completas entre recuentos (`analysis/identities.py`).
- Ceros estructurales publicados como constantes.
- N_val protegido; si no puede declararse de forma segura, no se publica nada.
- Auditoría de intervalos INT-1 con certificados enteros verificables, y protección de grupos homogéneos (ATR-1).
- Auditoría conjunta de publicaciones sucesivas anidadas, con reproducción byte a byte de cada documento previo.
- Comando `analyse --previous/--unpublished` y evaluación interna `assess` (PA-23).
- **Fallo cerrado y presupuesto computacional** (`MAX_AUDIT_WORK` = 60 000 pasos por auditoría, CM-10): se conservan como parte del comportamiento aceptado. Agotar el presupuesto nunca produce una salida.
- Verificador independiente `check_disclosure.py` reescrito.

## 3. Evidencia (sobre `ba832ec`)

- `test_research_analysis.py` y `test_research_architecture.py`: 45 aprobadas.
- `check_analysis.py`: 44 grupos conformes, con huellas idénticas en Python 3.12 y 3.13.18: JSON `c9217cafd46d357c7076906ea192317a51abdd9ce493d37c1f2f5ef01f58f612`, Markdown `f07d1ccec0de4ab99069df275cc251d6ced6283556bb19a21ceaf3f31cb9a1b2`.
- `check_disclosure.py`: sin fugas en la referencia, las variantes y dos publicaciones sucesivas. Con un universo de 300 registros no publica nada, y detecta las tres mutaciones.
- PostgreSQL 17.12, `check_snapshots.py`: 11/11, en proyectos desechables retirados.

Después de `ba832ec` solo cambia la documentación de estado. Por eso no se repitieron las baterías.

## 4. Limitaciones registradas (pendientes)

| Id | Limitación | Cuándo debe resolverse |
|---|---|---|
| LIM-M10-1 | **Tres o más publicaciones sucesivas.** El motor las acepta (cada previa se reproduce con sus propias previas), pero solo se ha verificado con una publicación previa. Las diferencias entre dos publicaciones previas (`prev_j − prev_i`) no se recertifican con INT-1 frente a la nueva (hallazgo 6). | Antes de usar una tercera publicación de una misma campaña: argumento formal o prueba con tres instantáneas y, si hace falta, celdas auxiliares de diferencia entre previas |
| LIM-M10-2 | **Registro fiable de publicaciones.** Las publicaciones previas y `--unpublished` las declara el operador. Una publicación olvidada queda fuera de la auditoría conjunta (hallazgo 9). | **Antes de R1:** registro inmutable de publicaciones (instantánea, huella del documento, fecha), consultado por el comando, que impida declarar como no publicada una instantánea que se publicó |
| LIM-M10-3 | Coste de la auditoría conjunta (7 a 9 min) y de las instantáneas muy pequeñas (unos 9 min hasta fallar cerrada) | Antes de R1, si los volúmenes reales lo exigen; sin reducir controles |
| LIM-M10-4 | Falta una prueba rápida del camino de éxito conjunto y de `same_rows`, y faltan mutaciones de `_merge_previous`, del presupuesto y de la integralidad (hallazgos 2 y 3) | Próximo incremento que toque el análisis |
| LIM-M10-5 | Independencia parcial del verificador: pertenencias y universo proceden del `Builder` del motor (hallazgo 4) | Antes de R1 |
| LIM-M10-6 | Riesgo residual declarado en cada salida: presencia (≥ 1), cotas de Fréchet, HE-4 fuera de INT-1 y recuentos nunca mostrados menores que k sin INT-1 | Revisión con datos reales en R1 |
| LIM-M10-7 | Decisiones de PA-23 sobre V02, V16 y V17 = remoto, y umbrales aceptables | Antes de R1 |

## 5. Integridad

El cierre integra en `main`, por avance rápido, la rama `work/mne-10-r0`. El código verificado es el de `ba832ec`. Después solo cambian esta acta, ADR-0025 y su índice, `AGENTS.md`, BACKLOG, la matriz, el plan de pruebas, seguridad y el registro. Los cambios locales ajenos (`apps/web/app/module-sigils.*`, `apps/web/AGENTS.md` y tres borradores de `docs/`) no forman parte de ningún commit.

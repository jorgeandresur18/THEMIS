# ADR-0006: Evaluaciones inmutables y fecha de corte explícita

- **Estado:** Aceptado (cierre de ATHENA, PROMPT 005).
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RF-07, RF-10, RF-11, RF-14, RB-03, RNF-15

## Contexto
RF-10 exige que la misma entrada y la misma versión den el mismo resultado. Si el atraso se evalúa contra la fecha actual, el resultado cambia con el día. RF-14 exige que los cambios de reglas no alteren informes históricos.

## Decisión
- `as_of` (fecha de corte) es **obligatoria** en cada evaluación y se persiste.
- Ni las reglas ni APOLLO leen el reloj; el reloj de la aplicación es inyectable.
- Capturar la revisión visible del caso, entradas relevantes y manifiesto aplicable desde una lectura transaccional consistente. Comprobar que el caso sigue accesible al persistir; ante edición o eliminación concurrente que invalide la revisión, reintentar o devolver conflicto/404 según corresponda.
- Separar bytes del cálculo (JSON canónico con colecciones ordenadas, dinero como cadenas, código/versión del motor y reglas, `as_of`, resultados y limitaciones) de UUID, actor y timestamp operativos. Persistir instantánea, manifiesto, resultado y sus hashes. No reconstruir la historia desde el estado vigente del caso.
- Congelar el HTML privado al guardar la evaluación, escapado y sin recursos externos. Fechas operativas del informe son las de esa evaluación. Cambios de reglas, plantillas o resultados APOLLO posteriores no reescriben el artefacto.
- Instantánea, resultado, hallazgos y HTML son inmutables mientras el caso exista. La eliminación invalida acceso de inmediato y la purga privilegiada los borra junto con resultados experimentales asociados; respaldos según ADR-0020.

## Alternativas consideradas
- **Recalcular el informe a partir del estado actual:** viola RF-14. Rechazada.
- **Guardar solo el informe HTML:** pierde la trazabilidad estructurada. Rechazada.

## Consecuencias
- (+) Reproducibilidad verificable (golden, RNF-15); auditoría.
- (−) Las instantáneas e informes aumentan el almacenamiento y se purgan según ADR-0020.

## Validación pendiente
Pruebas de reproducibilidad y conservación durante DIKE.

# ADR-0011: Búsqueda con pg_trgm y columna normalizada

- **Estado:** Aceptado como candidato (PROMPT 004); sujeto a RNF-04.
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RF-03, RNF-04

## Contexto
La búsqueda parcial por razón social debe ignorar mayúsculas y tildes, con p95 ≤ 2 s sobre 100 000 filas. La función `unaccent` no es `IMMUTABLE`, por lo que no puede usarse directamente en un índice de expresión.

## Decisión
- Columna persistida `legal_name_norm`: recortar, descomposición Unicode NFD, eliminar marcas combinantes y `casefold`, con la misma rutina en escritura y consulta. `unaccent` no es prerrequisito de ATLAS.
- Candidato GIN `gin_trgm_ops` sobre `legal_name_norm`; predicado de subcadena literal parametrizado, con comodines escapados. Validar longitud tras normalizar. Introducir índice con el primer consumidor y medir consultas comunes y de baja selectividad.
- Búsqueda exacta por (`tax_id_kind`, `tax_id`) mediante índice único.
- Orden determinista por nombre normalizado e ID. No ampliar coincidencias por similitud.

## Alternativas consideradas
- **Búsqueda de texto completo de PostgreSQL:** orientada a palabras, peor para subcadenas. Complementaria; no se adopta en 0.1.
- **Motor externo (Elasticsearch u otros):** infraestructura innecesaria. Rechazada.

## Consecuencias
- (+) Sin componentes adicionales.
- (−) La normalización debe ser idéntica en importación y consulta; se cubre con pruebas.

## Validación pendiente
Prueba de carga HEP-03 en un entorno documentado.

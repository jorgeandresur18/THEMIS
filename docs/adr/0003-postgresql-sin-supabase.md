# ADR-0003: PostgreSQL local sin dependencia de Supabase

- **Estado:** Aceptado (D-03)
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RNF-08, RNF-12, RNF-13; ERS §8

## Contexto
La ERS 0.4 mencionaba Supabase como opción para autenticación y base de datos con RLS. 0.1 debe ser reproducible localmente y sin servicios externos.

## Decisión
- PostgreSQL ejecutado localmente con Docker Compose; versión estable a fijar en ATLAS (ADR-0018).
- Extensiones: `pg_trgm`, `unaccent`, `citext`.
- Supabase no se usa en 0.1. Una adopción futura requeriría un ADR nuevo.
- pgvector no se instala en 0.1.

## Alternativas consideradas
- **Supabase (BD y autenticación):** proveedor externo y riesgo de que la API, conectada con clave de servicio, omita el RLS. Diferida.
- **SQLite para pruebas:** diverge de PostgreSQL (trigram, RLS, tipos). Rechazada.

## Consecuencias
- (+) Instalación reproducible y sin coste; mismas capacidades en desarrollo, CI y demo.
- (−) Respaldos y operación quedan a cargo del proyecto (ver ADR-0016).

## Validación pendiente
Ninguna para 0.1.

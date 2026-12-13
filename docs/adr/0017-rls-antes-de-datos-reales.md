# ADR-0017: RLS de PostgreSQL antes de datos reales

- **Estado:** Aceptado (D-05: «Implementar RLS antes de incorporar datos reales»)
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RNF-01, RNF-13; Puerta B

## Contexto
El aislamiento entre cuentas se garantiza en 0.1 en la capa de aplicación (repositorios con ámbito). Ante un error de programación, RLS añade defensa en profundidad en la base de datos.

## Decisión
- **Desde 0.1 (ATLAS/DIKE):**
  - la API se conecta con un rol de BD distinto del propietario de las tablas y sin `BYPASSRLS`;
  - cada transacción ejecuta `set_config('app.user_id', <uuid>, true)`;
  - las políticas RLS se redactan en una migración y se prueban, pero se dejan **desactivadas** en 0.1.
- **Antes de la Puerta B:**
  - `ENABLE` y `FORCE ROW LEVEL SECURITY` en `casework.*` y `evaluation.*`, con políticas por `owner_id` (las tablas hijas a través de `cases`);
  - PA-15 aprobada;
  - procesos administrativos (purga) con un rol explícito y auditado.

## Alternativas consideradas
- **Activar RLS desde 0.1:** más complejidad inicial sin datos reales que proteger. Se decidió diferirla (D-05), aunque la preparación sí empieza en 0.1.
- **Confiar solo en la aplicación:** insuficiente para datos reales. Rechazada para la Puerta B.

## Consecuencias
- (+) Activación sin rediseño; defensa en profundidad para datos reales.
- (−) Las pruebas deben cubrir ambos modos (RLS desactivado y activado).

## Validación pendiente
Ninguna sobre la decisión; su ejecución es condición de la Puerta B.

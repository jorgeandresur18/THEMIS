# ADR-0001: Monolito modular

- **Estado:** Aceptado
- **Fecha:** 2026-12-13
- **Decisores:** responsable del proyecto (ERS §8; alcance aprobado en D-02)
- **Requisitos relacionados:** ERS §8, §13; RNF-12

## Contexto
THEMIS lo desarrolla una sola persona, con coste de infraestructura cero en 0.1. El dominio es pequeño y las operaciones cruzan módulos en una misma transacción (evaluar = leer caso + ejecutar reglas + persistir hallazgos). Los nombres DIKE, HERMES y APOLLO son responsabilidades, no servicios.

## Decisión
- Dos procesos desplegables: `apps/web` (Next.js) y `apps/api` (FastAPI), más una base de datos PostgreSQL.
- La API es un único proceso con paquetes `core`, `dike.*`, `hermes` y `apollo`, con límites de dependencia verificados por pruebas.
- No se usan microservicios, colas, Redis, GPU ni bases vectoriales en 0.1.

## Alternativas consideradas
- **Microservicios por componente:** coste operativo, latencia y consistencia distribuida sin beneficio a esta escala. Rechazada.
- **Monolito Next.js con lógica en TypeScript:** reduce un lenguaje, pero la ERS fija Python para reglas y APOLLO, y el ecosistema científico es Python. Rechazada.

## Consecuencias
- (+) Transacciones locales, despliegue simple, coste mínimo.
- (+) Extraíble a servicios en el futuro gracias a los límites de módulos.
- (−) Requiere disciplina de límites; se mitiga con pruebas de arquitectura (TEST-PLAN §3.9).

## Validación pendiente
Ninguna.

# ADR-0012: Contrato OpenAPI y tipos TypeScript generados

- **Estado:** Aceptado (PROMPT 004), implantación incremental.
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** ERS §6, §15 (contrato API OpenAPI como entregable)

## Contexto
Hay dos lenguajes (Python y TypeScript) y dos agentes trabajando sucesivamente; un contrato divergente produciría errores silenciosos.

## Decisión
- FastAPI genera el OpenAPI, que se exporta a `packages/contracts/openapi.json` mediante un script.
- Los tipos TypeScript se generan desde ese archivo con una herramienta de generación de tipos (candidata: `openapi-typescript`; se confirma en ATLAS).
- Verificación local reproducible (reutilizable en CI autorizada) falla ante deriva. En ATLAS basta el contrato mínimo de salud si hay un consumidor web; exportación y tipos crecen con los primeros contratos consumidos.
- `API-SPEC.md` es el contrato de diseño. Cualquier cambio actualiza ambos en el mismo commit.

## Alternativas consideradas
- **Tipos escritos a mano:** propensos a divergir. Rechazada.
- **Cliente generado completo:** más dependencias; puede reconsiderarse. Diferida.

## Consecuencias
- (+) Contrato único y verificable.
- (−) Paso adicional de generación en el flujo de trabajo.

## Validación pendiente
Confirmar herramienta al introducir el primer consumidor. Probar HTTP real: cadenas monetarias, errores y salidas discriminadas de APOLLO cuando existan.

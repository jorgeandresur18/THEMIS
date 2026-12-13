# ADR-0009: Modo demo aislado y local

- **Estado:** Aceptado (D-06: «La demostración será local inicialmente. No contratar infraestructura.»)
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RF-23, RF-28, RNF-12; Puerta A

## Contexto
La demo debe mostrar las funciones sin datos reales, aislada de cualquier entorno con datos de personas y sin coste.

## Decisión
- Perfil `demo` de Docker Compose con **una base de datos separada** de la de desarrollo, sembrada solo con datos sintéticos.
- La variable `THEMIS_MODE=demo` desactiva el registro de fuentes no sintéticas y la importación real, y habilita las rutas `/v1/demo/*`.
- Las cuentas de demostración se crean por invitación mediante el script de siembra, con dominios reservados para pruebas.
- Distintivo visible «Datos sintéticos · Proyecto independiente» en todas las páginas.
- No se contrata infraestructura ni se publica en internet en 0.1.

## Alternativas consideradas
- **VPS o PaaS gratuitos:** coste, operación y exposición pública. Diferidos por D-06.
- **Demo en la misma BD que el desarrollo:** riesgo de mezcla. Rechazada.

## Consecuencias
- (+) Coste cero; aislamiento; reproducible por cualquier evaluador con Docker.
- (−) La demostración requiere el equipo del presentador o una instalación local.

## Validación pendiente
Ninguna para 0.1. Un despliegue público requiere un ADR nuevo y presupuesto.

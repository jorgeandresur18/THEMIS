# ADR-0007: Aritmética decimal para dinero

- **Estado:** Aceptado (ERS §8: «Usar Decimal para dinero»; RB-02)
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RF-06, RF-07, RB-02, RNF-15

## Contexto
La conciliación debe ser exacta a dos decimales (500 − 150 − 160 = 190,00). Los números de coma flotante introducen errores de representación, también al serializar a JSON.

## Decisión
- Python usa `decimal.Decimal` y BD usa `numeric(12,2)` con `CHECK (amount >= 0)` y moneda USD.
- En la API los importes viajan como **cadenas** (`"190.00"`). Los esquemas Pydantic rechazan los números JSON en campos monetarios.
- Redondeo explícito `ROUND_HALF_EVEN` solo donde una regla lo especifique. La conciliación no redondea (solo suma y resta valores de dos decimales).
- En TypeScript los importes no se convierten a `number` para operar; la interfaz solo formatea.

## Alternativas consideradas
- **Enteros en centavos:** válido, pero menos legible en instantáneas e informes. Rechazada.
- **float:** inexacto. Rechazada.

## Consecuencias
- (+) Exactitud y determinismo.
- (−) La web no hace cálculos monetarios (correcto por diseño: el cálculo vive en DIKE).

## Validación pendiente
Ninguna.

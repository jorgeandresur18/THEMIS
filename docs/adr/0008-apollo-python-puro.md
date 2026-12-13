# ADR-0008: APOLLO como paquete Python puro

- **Estado:** Aceptado (PROMPT 002 §3: «Mantén APOLLO como un paquete Python independiente de la infraestructura y de los modelos generativos»; ERS §8)
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RF-17, RF-18, RB-15, RNF-10, RNF-15

## Contexto
APOLLO debe ser reproducible, verificable matemáticamente, ejecutable sin modelos generativos y reutilizable en experimentos de MNEMOSYNE fuera de la API.

## Decisión
- `themis.apollo` solo depende de la **biblioteca estándar** (`decimal`, `dataclasses`, `hashlib`, `json`, `typing`).
- No importa FastAPI, SQLAlchemy, Pydantic, `themis.core`, `themis.dike` ni `themis.hermes`.
- Entradas y salidas son estructuras inmutables. Nada de E/S, reloj ni aleatoriedad.
- La integración con la API vive en `dike.evaluation.apollo_adapter`, que traduce y persiste.
- APOLLO nunca escribe ni modifica hallazgos (RB-15).
- NumPy, SciPy, Pandas y scikit-learn quedan permitidos solo en `research/` a partir de 0.3, no dentro de `apollo`.

## Alternativas consideradas
- **APOLLO con NumPy:** innecesario para operaciones escalares y complica la exactitud decimal. Rechazada para 0.1.
- **APOLLO dentro del motor de reglas:** mezcla lo normativo con lo experimental. Rechazada.

## Consecuencias
- (+) Pruebas de propiedades rápidas; reproducibilidad exacta; reutilizable en la investigación.
- (−) Rendimiento escalar; suficiente para el volumen previsto.

## Validación pendiente
Ninguna sobre el empaquetado. La formulación matemática es provisional (ADR-0015).

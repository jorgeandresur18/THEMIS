# ADR-0013: Sin IA generativa ni LLM en 0.1

- **Estado:** Aceptado (ERS §8; RNF-10: «sin dependencias de LLM para cálculos financieros»; PROMPT 001 §9)
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RNF-10, RNF-12, RF-17

## Contexto
El stack propuesto mencionaba Whisper, OCR, NLP y RAG. La ERS los asigna a 0.2 y 0.3 y prohíbe LLM en los cálculos. La IA generativa podría introducir afirmaciones no respaldadas por evidencias.

## Decisión
- 0.1 no usa modelos generativos, LLM, OCR, transcripción, embeddings ni RAG.
- Las explicaciones son plantillas deterministas (DIONYSUS diferido).
- No se envían datos a servicios de IA externos.
- La incorporación en 0.2 o posterior requiere un ADR nuevo con evaluación de privacidad y verificabilidad.

## Consecuencias
- (+) Determinismo, coste cero, ausencia de alucinaciones, privacidad.
- (−) Explicaciones menos flexibles; suficiente para 0.1.

## Validación pendiente
Ninguna.

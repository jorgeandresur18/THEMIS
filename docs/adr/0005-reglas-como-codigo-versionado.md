# ADR-0005: Reglas como código versionado con metadatos en BD

- **Estado:** Aceptado (cierre de ATHENA, PROMPT 005).
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RF-10, RF-14, RB-06; ERS §5 (`legal_rules.lógica`)

## Contexto
Las reglas deben ser versionadas, deterministas, revisables y con ciclo de vida. Los informes históricos no deben cambiar si cambia una regla. La ERS no fija cómo se representa la «lógica».

## Decisión
- Cada versión de regla es una **función Python pura** en `dike/rules/catalog/<code>/v<semver>.py`, que implementa `RuleSpec` (SAD §5.1).
- La BD guarda los metadatos (`legal_rule_versions`): ciclo de vida, madurez, vigencia, fuente, `logic_ref` y `logic_sha256`.
- Un comando registra versiones como `draft`. El manifiesto incluye código, versión, lógica y dependencias transitivas que afectan resultados (reutilizar funciones versionadas o incluir su hash), jurisdicción, referencia oficial verificable, vigencia y versión del motor. Una revisión cubre el hash completo; cambiar contenido exige nueva versión y revisión. Verificación local rechaza deriva; el motor comprueba el manifiesto al seleccionar reglas.
- Estados separados de madurez: `draft → active` experimental permitido; `draft → reviewed → active` normativo futuro con última decisión aprobatoria vigente y revisor distinto del activador; `active → retired` terminal. En 0.1 solo se activa `experimental`. Cambiar madurez publicada exige nueva versión.
- Intervalo de aplicación `[valid_from, valid_to)`; extremos abiertos solo donde la rúbrica experimental lo permita, fuente oficial, jurisdicción y vigencia verificadas para normativa. Por código/jurisdicción/alcance solo una versión activa cubre `as_of`. Rechazar solapamientos en una transacción serializada por regla; si no hay versión aplicable, registrar falta de cobertura sin sustituirla silenciosamente. Retirar modifica futuras selecciones, nunca resultados ya registrados.

## Alternativas consideradas
- **DSL o JSON-logic almacenado en BD:** flexible, pero añade un intérprete, complica las pruebas y es sobreingeniería para unas 6 reglas. Rechazada para 0.1.
- **Motor de reglas de terceros:** dependencia innecesaria. Rechazada.

## Consecuencias
- (+) Pruebas unitarias directas; cobertura del 100 % de ramas; revisión por diff.
- (−) Publicar una regla nueva requiere un despliegue. Aceptable en 0.1.

## Validación pendiente
Pruebas de versionamiento y vigencia durante DIKE.

# ADR-0033: Observatorio laboral experimental con datos oficiales abiertos (HERMES)

- **Estado:** Propuesto. En el PROMPT 039, el responsable autorizó su implementación local en la rama `work/hermes-open-data`. Su aceptación formal queda pendiente.
- **Fecha:** 2026-12-26.
- **Sustituye:** nada.
- **Se mantienen:** ADR-0001 y ADR-0021 (dominios A y B), ADR-0007 (dinero), ADR-0013 (sin IA generativa), ADR-0031 y ADR-0032 (catálogo y mapa DPA, servidos desde la custodia con huella anclada).

## Contexto

El PROMPT 039 pide convertir el explorador 038, que usa datos ficticios, en un observatorio laboral local construido con datos oficiales abiertos: SCVS, INEC (ENEMDU y REESS), IESS, MDT y SRI. AGENTS.md §4.4 limita el repositorio a datos sintéticos hasta la Puerta B, y §4.6 prohíbe las consultas automatizadas a portales. El responsable autorizó una excepción limitada, registrada en [HERMES-OPEN-DATA-OBSERVATORY.md](../HERMES-OPEN-DATA-OBSERVATORY.md) §1.

## Decisión

1. **Dominio separado (C, datos abiertos).**
   - Los originales y los derivados viven en `D:\H11-CUSTODIA\fuentes-abiertas\`, fuera del repositorio. Nada de esa carpeta se versiona.
   - No hay enlaces con el dominio A (DIKE) ni con el dominio B (investigación de RC1): ni con la API ni con la base científica, ni con las respuestas piloto o sintéticas.
2. **Procesamiento reproducible** en `research/observatory/hermes_obs`, solo con la biblioteca estándar:
   - manifiesto por fuente y SHA-256;
   - importación incremental y última versión válida;
   - construcciones inmutables con el puntero atómico `current.json`.
3. **Exposición controlada por la licencia.**
   - Solo las fuentes con `exposure=local` generan archivos legibles por la web (`web/`).
   - Las de licencia pendiente (hoy, el MDT) van a `custody-only/` y nunca se sirven.
   - La web solo entrega los archivos que `build-manifest.json` declara, con su huella comprobada.
4. **Servidor local** `/observatory`, en la web existente (interno en el perfil público).
   - El índice de organizaciones se consulta en el servidor y se pagina; el navegador nunca descarga el catálogo completo.
   - Puerto propio (13252) y variables propias: nada del piloto RC1.
5. **Modelo empresarial.**
   - Solo sociedades. Las filas de personas naturales del RUC se descartan al leerlas.
   - SCVS–SRI se enlazan por RUC exacto y único.
   - Sin campos personales, sin inferencias ni valores completados.
6. **Sin puntuación global ni inferencia de incumplimientos.** Los componentes de evidencia se registran por separado, como preparación neutrosófica, sin función T/I/F.

## Alternativas consideradas

- **Cargar las fuentes en la base del dominio B (RC1).** Se descarta: mezclaría datos oficiales con el estudio y tocaría la base científica, que está fuera del alcance.
- **Servir los catálogos completos al navegador.** Se descarta: el índice tiene 580.170 filas (unos 72 MB) y el PROMPT 039 lo prohíbe.
- **Calcular el ingreso laboral o la cobertura de la ENEMDU con una definición propia.** Se descarta: no hay tabulado ni definición en la sintaxis oficial. Queda pendiente.

## Consecuencias

- El observatorio es un prototipo local. Publicarlo o integrarlo en `main` requiere:
  - aceptar este ADR;
  - verificar las licencias (SCVS formal; MDT declarada);
  - una revisión jurídica y de privacidad;
  - autorización expresa.
- Las clasificaciones de organizaciones siguen restringidas por AGENTS.md §4.8, RB-08, RB-13 y RB-19, y D-RK-01 a D-RK-06 siguen abiertas.
- Actualizar exige una acción manual (`scripts/observatory/update-data.ps1`); no hay tareas programadas.

## Validación pendiente

- Aceptación formal de este ADR por el responsable.
- Ejecutar Ruff y mypy estricto sobre `research/observatory` (no disponibles en el equipo durante 039).
- Verificar las licencias: SCVS (formal) y MDT (declarada).

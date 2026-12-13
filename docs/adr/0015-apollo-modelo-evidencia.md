# ADR-0015: Modelo de evidencia de APOLLO (canales independientes)

- **Estado:** Aceptado provisionalmente (D-08). **Requiere revisión científica independiente** (APO-07); ninguna formulación se considera validada.
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RF-17, RF-18, RB-15, RNF-15; ERS §9, §9.1

## Contexto
La revisión de ATHENA (RESEARCH-METHODOLOGY §4.2, Proposición 1) mostró que el método literal de la ERS 0.4 §9.1 (`apollo.wm`), con la rúbrica inicial:
- confina (T,I,F) a T+I+F ≤ 1, con I = 1−T−F cuando no hay criterios neutros, lo que restringe la independencia de los componentes;
- no puede representar contradicción dentro de un criterio;
- confunde la ausencia de evidencia con su baja calidad;
- no define cómo combinar evidencias múltiples ni procedencias compartidas.

El responsable pidió además diferenciar intensidad y equilibrio de la contradicción, y no eliminar contradicciones al deduplicar.

## Decisión
1. **Conservar `apollo.wm` v0.1** sin cambios como método de referencia de la ERS, con sus limitaciones documentadas.
2. **Adoptar como candidato `apollo.nc` v0.2.0-exp** (RESEARCH-METHODOLOGY §4.3):
   - T y F se calculan por separado a partir de evidencias favorables y contrarias: fuerza = s·q.
   - I = max(ausencia, ambigüedad, déficit de calidad) por criterio.
   - **Deduplicación por procedencia solo entre evidencias de igual polaridad**; las polaridades opuestas dentro de un mismo grupo se conservan y se marcan como `internal_inconsistency`.
   - La procedencia desconocida se agrupa en un único grupo `unknown`.
   - La combinación entre grupos es parametrizable: `max` por defecto, `prob_sum` experimental.
   - Agregación entre criterios por media ponderada (ERS §9.1).
3. **Indicadores de contradicción separados:**
   - intensidad absoluta K_abs = min(T,F);
   - intensidad localizada K_peak = max_k min(t_k,f_k);
   - equilibrio B = min/max, indefinido cuando T = F = 0.
4. **Etiqueta epistémica** con prioridad al conflicto y abstención por indeterminación o debilidad; umbrales **ilustrativos no calibrados**.
5. **Líneas base** `baseline.kleene3` (determinista con abstención) y `baseline.fuzzy` (grado único) evaluadas sobre las mismas entradas.
6. **Propiedades P1–P16** verificadas con pruebas de propiedades; casos límite especificados.
7. Nada de esto modifica hallazgos de DIKE (RB-15) ni se usa con datos reales en 0.1.

## Alternativas consideradas
- **Solo `apollo.wm`:** no satisface la independencia de T, I y F ni la representación de la contradicción. Se mantiene como referencia.
- **Teoría de la evidencia (Dempster–Shafer) como método principal:** impone una masa total unitaria y su regla de combinación normalizada es problemática ante conflicto alto. Candidata a línea base en 0.3.
- **Lógica de cuatro valores sin grados:** pierde la gradación. Descartada como método principal.

## Consecuencias
- (+) Los tres componentes son independientes por construcción (Proposición 2); la contradicción es visible y no se diluye (K_peak); la procedencia se trata de forma explícita.
- (−) Más parámetros subjetivos (s, q, a, pesos, umbrales) que requieren elicitación con expertos; sin calibración.
- La interpretación pública debe insistir en que los valores no son probabilidades.

## Validación pendiente
- Revisión científica independiente (cuestiones de RESEARCH-METHODOLOGY §4.11).
- Elicitación de tablas de calidad con especialistas (MNE-04).
- Experimento preregistrado en 0.3 (RF-18).
- Verificación bibliográfica (MNE-03).

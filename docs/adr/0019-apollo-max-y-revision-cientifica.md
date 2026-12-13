# ADR-0019: APOLLO con máximo y revisión previa

- **Estado:** Experimental; sustituye la especificación matemática de ADR-0015, que se conserva como antecedente.
- **Requisitos:** RF-17/18, RB-15, RNF-15.

## Decisión

Mantener el paquete Python puro de ADR-0008. WM es una referencia con reducción explícita; NC usa solo máximos por polaridad y procedencia, sin descartar oposición de alcance equivalente. Coexistencia, equilibrio, insuficiencia y ambigüedad se reportan por separado. El criterio de peso cero no altera la decisión experimental. La aritmética es racional exacta hasta serializar y las líneas base determinista y difusa tienen salidas propias.

`RESEARCH-METHODOLOGY.md` §§4–6 fija dominios, fórmulas, vectores y diseño experimental. `prob_sum` queda aplazado hasta justificar el supuesto de independencia y revisar cotas y sensibilidad. No agregar métodos ni persistir evaluaciones anónimas de demo en 0.1.

## Validación

APO-07 precede a cualquier implementación de APOLLO: revisar la rúbrica, propiedades, vectores y comparación, y registrar decisión del responsable. No bloquea ATLAS y no equivale a validación científica. PA-09 verifica el comportamiento del software en escenarios ficticios; RF-18 sigue en 0.3.

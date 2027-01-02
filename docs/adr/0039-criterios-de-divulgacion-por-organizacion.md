# ADR-0039: Criterios de privacidad y divulgación por organización (PIL-13)

- **Estado:** **Propuesto** (060). Son criterios provisionales.
  - Su aceptación (D-060-4) habilita solo el **nivel interno**, junto con ADR-0038 y la revisión de la ERS (D-060-1).
  - El **nivel de publicación** exige además:
    - la revisión metodológica V-05 de los parámetros;
    - la pregunta 6 de la consulta jurídica V-02;
    - una revisión ética independiente;
    - un acta de publicación por cada entrega.
- **Fecha:** 2027-01-02.
- **Parte de:** R1-DOSSIER-048 §5 (propuesta de nueve reglas), R-13 (`k = 10`), ADR-0031 D31-06, ERS v0.8 RB-08 y la hoja P-v1.0 (C-3 y C-6).
- **Análisis:** [ORG-LINKAGE-060](../ORG-LINKAGE-060.md).

## Contexto

La hoja P-v1.0 promete que no se publicarán resultados por organización «sin controles de privacidad aprobados», ni «con grupos tan pequeños que permitan reconocer a alguien». El riesgo principal es que alguien de la organización reconozca a una persona participante. Ningún criterio de esta lista garantiza el anonimato; cada uno reduce un riesgo concreto.

## Decisión

### Nivel interno (análisis del responsable, ADR-0038)

| Id | Criterio |
|---|---|
| I-1 | **Umbral interno `k_int = 5`** respuestas válidas por organización. Por debajo, `org_aggregates` no sirve nada de esa organización; solo cuenta en `group_sizes` |
| I-2 | **Solo sobre la instantánea congelada** tras el cierre y el plazo de retiro, y **como máximo dos exportaciones por campaña**, para que no se deduzca una respuesta por diferencia entre exportaciones |
| I-3 | **Solo recuentos marginales**, una variable cada vez: ninguna organización cruzada con el cantón, la ocupación ni otra variable |
| I-4 | **Nada sale del cuaderno del responsable** sin cumplir el nivel de publicación, tampoco en presentaciones, informes a terceros ni conversaciones con la organización |
| I-5 | **Panel en línea:** solo los tamaños de grupo en cuatro tramos (1, 2 a 4, 5 a 9, 10 o más). Si un tramo tiene menos de 3 organizaciones, se muestra «menos de 3». Nunca un nombre, un RUC ni una referencia |

### Nivel de publicación (observatorio o cualquier salida pública)

| Id | Criterio |
|---|---|
| P-1 | **Unidad:** organización × indicador × período completo de una campaña. Nunca por persona, por día ni por semana |
| P-2 | **Tamaño:** mínimo `k_pub = 10` respuestas con N aplicable al indicador (R-13). Es un mínimo, no una garantía. Por debajo, «datos insuficientes» |
| P-3 | **Homogeneidad:** los porcentajes se publican en tramos de 10 puntos. Si la proporción es del 80 % o más, o del 20 % o menos, se publica solo «80 % o más» o «20 % o menos». Un resultado casi unánime revela la respuesta de cada participante a quien sabe que participó |
| P-4 | **Sin cruces:** solo indicadores marginales por organización |
| P-5 | **Incertidumbre y sesgo:** cada indicador con su N, el período, el intervalo de Wilson al 95 % y el aviso de muestra voluntaria y autoseleccionada. Son **declaraciones de personas participantes**; nunca una tasa de la organización ni una infracción comprobada (RB-12, RB-16) |
| P-6 | **Publicaciones sucesivas:** se auditan juntas con el motor de MNE-10, con dos publicaciones como máximo por campaña. Una organización que pasa de 9 a 10 respuestas no se publica si la diferencia revela una respuesta |
| P-7 | **Supresión complementaria:** ningún total de un grupo de organizaciones (sector, provincia o «otras») permite obtener por resta una organización suprimida. Un grupo publicado reúne al menos 3 organizaciones |
| P-8 | **Quién puede aparecer:** solo sociedades y entidades públicas del catálogo, con RUC de tercer dígito 9 o 6. Nunca personas naturales (ya rechazadas por D31-03) ni organizaciones fuera del catálogo |
| P-9 | **Sin rankings ni clasificaciones** mientras no existan la política de moderación, rectificación y umbrales de RB-08 y las decisiones D-RK-01 a D-RK-06 (AGENTS.md §4.8) |
| P-10 | **Retiros:** antes de cada publicación se recalcula sobre la instantánea vigente. Lo ya publicado no se corrige hacia atrás; la publicación siguiente refleja los retiros |
| P-11 | **Validación previa:** la revisión metodológica V-05, la pregunta 6 de V-02, una revisión ética independiente y un acta por entrega, con los parámetros usados y la auditoría de P-6 |
| P-12 | **Ocupación:** sigue en dos dígitos (ADR-0032 D32-03). Más detalle exige una revisión nueva de estos criterios |

## Consecuencias

- Los parámetros `k_int = 5`, `k_pub = 10`, los tramos de P-3 y el mínimo de 3 organizaciones de P-7 son **provisionales** hasta V-05.
- Con el volumen actual de R1 (6 respuestas guardadas), ninguna organización alcanza `k_int`: no hay análisis por organización posible.
- Estos criterios se implementarían en `linkage.org_aggregates` (I-1 a I-3) y en el panel (I-5). El nivel de publicación se implementará con el observatorio, en un incremento propio.

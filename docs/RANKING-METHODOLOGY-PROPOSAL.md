# THEMIS: propuesta metodológica de indicadores y clasificación de organizaciones (037)

**Estado:** propuesta, sin aprobar. Rama `work/ranking-prototype`, **separada de RC1 y sin integrar en `main`**. No condiciona el lanzamiento del piloto ni modifica S1 v0.4, los textos P-v0.8, la API ni la base científica.

**Origen:** decisión del responsable (033; AGENTS.md §4.8). Los indicadores y la clasificación de organizaciones basados en evidencia son un objetivo estratégico de THEMIS. El consentimiento P-v0.6 y sus sucesores ya informan de ese uso futuro.

**Qué no autoriza este documento:** implementar en la aplicación, analizar respuestas reales ni publicar nada. Para eso faltan:
- una revisión nueva de la ERS, porque hoy lo impiden RB-08, RB-13, RB-19 y RF-24 de la v0.8;
- un ADR que sustituya, en lo pertinente, a ADR-0028;
- la autorización expresa de la fase;
- las validaciones del §8.

Lo jurídico que se menciona aquí está **pendiente de verificación**.

## 1. Pregunta que responde

¿En qué organizaciones contratantes declaran las personas que participan, con más frecuencia que en el conjunto, ciertas condiciones de trabajo desfavorables?

Es una **descripción de lo declarado**, no una determinación:
- no dice que una organización incumpla la ley;
- no evalúa casos individuales;
- nunca rotula a una organización como «infractora» (AGENTS.md §4.8, RB-08).

## 2. Unidad y fuente

- **Unidad:** la organización contratante identificada por el código interno (HMAC del RUC, ADR-0031) en las respuestas de S1 v0.4 con la ruta «elegida en la lista y confirmada».
- **Exclusiones:** las demás rutas (persona particular, no la encuentra, no sabe, prefiere no decir) no entran.
- **Paso previo:** S1 es hoy solo de admisión (`require_derivable` la rechaza). Habilitar su análisis es una decisión previa a cualquier cálculo con respuestas reales.
- **Del código al nombre:** para publicar el nombre de una organización, quien custodia la clave (PIL-14) tiene que recalcular el HMAC sobre los RUC del catálogo publicado y emparejarlos. Debe ser un procedimiento controlado, registrado y separado del análisis. Las cuentas de análisis nunca ven el RUC ni el nombre.

## 3. Indicadores

Cada indicador es una proporción declarada y se presenta **por separado**. **No hay índice compuesto ni puntuación global:** se mantiene el criterio de RB-13 de no compensar ni agregar dimensiones. Agregarlas sería, en su caso, una decisión aparte y justificada.

En todos los indicadores, el denominador excluye NS, PNR, OM, AB, NA y SE.

| Código | Qué cuenta (numerador / denominador) | Variable |
|---|---|---|
| IND-AFI | Declaran **no** estar afiliadas al IESS por ese trabajo / declaran sí o no | V05 |
| IND-PAG | Pagos fuera de plazo **la mitad de las veces o más** / declaran alguna frecuencia | V12 |
| IND-D13 | **No** recibieron el décimo tercer sueldo / lo recibieron o no (sin «Todavía no me correspondía») | V14_02 |
| IND-D14 | **No** recibieron el décimo cuarto sueldo / lo recibieron o no (sin «Todavía no me correspondía») | V14_03 |
| IND-VAC | Trabajo **sin** vacaciones pagadas / con o sin | V14_01 |
| IND-DES | Vieron descuentos **no explicados** / declararon algún descuento o «ninguno» | V13 |

**Se excluyen a propósito:**
- **Utilidades (V14_04):** no todas las organizaciones las reparten, así que «No las recibí» no indica una irregularidad (D32-07).
- **Horas (V08):** su lectura depende del tipo de jornada; no es un indicador hasta que se revise.
- **Combinaciones de Q5 a Q7:** no se deduce ninguna modalidad ni obligación (D32-14).

**Contexto obligatorio:** IND-AFI, IND-D13, IND-D14 e IND-VAC dependen de la modalidad de contratación. Una organización que contrata servicios prestados puede tener valores altos sin ninguna irregularidad. Junto a esos indicadores se mostraría la composición por modalidad declarada (V04). Cómo presentarla es una decisión abierta (D-RK-04).

## 4. Umbrales y control de divulgación

- **Mínimo por organización e indicador:** `n_min = 10` respuestas válidas, como parámetro provisional pendiente de PIL-13. Por debajo, la organización figura como «datos insuficientes» y no se clasifica.
- **Sin proporciones exactas en lo publicado:** solo el grupo del §5. Así se reduce la divulgación de atributos. Por ejemplo, si todas las personas de una organización declaran lo mismo, un valor exacto revelaría la respuesta de cada una a quien sepa que participó.
- **Publicaciones sucesivas:** se auditan juntas, con el mismo criterio que MNE-10 (diferencias entre publicaciones, LIM-M10-1). Hasta definir otra cosa, habría una publicación por período cerrado.
- **Manipulación:**
  - un grupo podría enviar muchas respuestas sobre una organización;
  - los controles existentes (ventanas agregadas, una K02 por envío) no la impiden del todo.
  - Se propone vigilar ráfagas por organización y período, y excluir de la publicación los períodos anómalos, con un registro de la decisión (D-RK-05).

## 5. Estimación y clasificación

1. **Intervalo:** intervalo de Wilson al 95 % de la proporción de cada organización.
2. **Referencia:** la proporción del conjunto de respuestas válidas. Opcionalmente, la del mismo grupo de actividad registrada (V20), para no comparar sectores distintos.
3. **Grupos**, en lugar de posiciones:
   - **«Más reportes que la referencia»:** el límite inferior supera la referencia.
   - **«Menos reportes que la referencia»:** el límite superior queda por debajo.
   - **«Sin diferencia distinguible»:** en los demás casos.
4. **Orden interno:** una estimación contraída hacia la referencia (beta-binomial empírica, con fuerza `m = 10`). Evita que una organización con pocas respuestas quede en un extremo por azar. Solo se usa en el informe interno; en lo publicado, las organizaciones de cada grupo van por orden alfabético, porque un puesto numérico aparentaría una precisión que los datos no tienen.
5. **Comparaciones múltiples:** con muchas organizaciones, cerca del 2,5 % caería por azar en «Más reportes». Antes de publicar hay que elegir entre una corrección (por ejemplo, Benjamini-Hochberg) o un nivel más exigente (D-RK-03). El prototipo mide esa tasa con datos ficticios homogéneos (§7).

## 6. Presentación y garantías

- **Redacción:** siempre «personas que declaran…». Nunca «incumple», «infractora» ni equivalentes.
- **Cada indicador muestra:**
  - el período;
  - la definición;
  - el tamaño mínimo;
  - la advertencia de que la muestra no es representativa (participación voluntaria).
- **Réplica y rectificación** para las organizaciones, antes y después de publicar (RB-08). El procedimiento queda pendiente de la revisión jurídica.
- **Versionado:** cada publicación lleva la versión del instrumento, del método y de la instantánea, y es reproducible.

## 7. Prototipo con datos ficticios

`research/ranking/`, en esta rama:
- solo biblioteca estándar, sin dependencias nuevas;
- no importa nada de `themis`, de la API ni de la base científica;
- organizaciones ficticias `SYN-ORG-…` llamadas «ORGANIZACIÓN SINTÉTICA …» (RB-14);
- implementa los §3 a §5 y un informe interno en Markdown.

Sus pruebas comprueban:
- el intervalo de Wilson con valores conocidos;
- las exclusiones del denominador;
- la supresión bajo `n_min`;
- la recuperación de organizaciones con tasas latentes extremas;
- la tasa de clasificaciones falsas con organizaciones homogéneas;
- que no existe una puntuación compuesta;
- que el informe nunca usa la palabra «infractora»;
- el aislamiento de las importaciones.

## 8. Antes de publicar (no bloquea el piloto)

| # | Condición |
|---|---|
| 1 | Revisión nueva de la ERS y un ADR que sustituya, en lo pertinente, a ADR-0028; autorización de la fase |
| 2 | Habilitar el análisis de S1 y el procedimiento de emparejamiento con custodia de la clave (§2) |
| 3 | Validación metodológica: indicadores, umbrales, referencia, comparaciones múltiples y composición por modalidad |
| 4 | Revisión ética (D-25) y jurídica (D-26), incluidos la réplica, la rectificación y la responsabilidad por publicar |
| 5 | Privacidad: PIL-13 (umbral y supresión) y la auditoría de publicaciones sucesivas |
| 6 | Datos suficientes: recopilación de R1 ya autorizada. El desarrollo puede avanzar en paralelo sin retrasar el piloto |

## 9. Decisiones abiertas

- **D-RK-01:** `n_min` definitivo.
- **D-RK-02:** referencia global o por grupo de actividad.
- **D-RK-03:** corrección por comparaciones múltiples.
- **D-RK-04:** cómo mostrar la composición por modalidad.
- **D-RK-05:** criterio de ráfagas anómalas.
- **D-RK-06:** si alguna vez se combina más de un indicador, y cómo, frente a RB-13.

# THEMIS — Registro de aprobación y activación de la ERS v0.7

**Decisión:** el responsable de THEMIS aprueba expresamente la ERS v0.7 R2 en **PROMPT 019**, con dictamen **APROBADO CON OBSERVACIONES** de PROMPT 018 según consta en la autorización. El registro documenta esa decisión; no reproduce ni añade conclusiones al dictamen de revisión.

**Alcance:** línea base documental para trabajo sintético, experimental y local. La [edición vigente v0.7](THEMIS-ERS-v0.7.md) sustituye a la [v0.6](THEMIS-ERS-v0.6.md), que permanece íntegra como antecedente. No se autorizan implementación, nuevos endpoints, migraciones, cambios de OpenAPI, datos reales, acceso institucional ni publicación. No se habilitan ARTEMIS, APOLLO ni Puerta B. **APO-07** sigue siendo la revisión científica previa e independiente.

## 1. Identificación y huellas

La activación se vincula al commit de revisión `0ef55bf8390114393287720a7c7a2cae667305cd`. Los cinco archivos en disco se cotejaron byte a byte con los del commit antes de activar la línea base.

| Archivo revisado, conservado sin cambios | SHA-256 |
|---|---|
| [Candidata ERS v0.7 R2](THEMIS-ERS-v0.7-CANDIDATE-R2.md) | `9D2B9CB5E5FFE9083B033005866D3C1D33194AE49601F1603AD3C128A343DB00` |
| [Contrato probatorio y AFF-001](AFFILIATION-EVIDENCE-SPEC-v0.7-CANDIDATE-R2.md) | `697410EE37A4D543EE024ACFC1ABE66CC0416D6F06F8850C71C568A472D34043` |
| [Controles de captura, tiempo y entrega](AFFILIATION-EVIDENCE-CONTROLS-v0.7-R2.md) | `FA34C8E3C446B82D68B8B18C24BB2998518A6033C2AB9E842CA6072FFB3AB25B` |
| [Escenarios y oráculos](AFFILIATION-EVIDENCE-ACCEPTANCE-v0.7-R2.md) | `49DC123334583BEA6E7A1ECACA73E75B060863BC17503C19565DDCBEB702B853` |
| [Remediación y ruta D2 R2](ATHENA-AFFILIATION-REMEDIATION-R2.md) | `5C31FEC07F24E5BD216B582D79DD212F88B0D175B541B4CD8C486A3E395D84A5` |

**Edición activada:** `docs/THEMIS-ERS-v0.7.md`, SHA-256 `8EF2BFDACC92598C76F8A8E5E74407F15927F29EB4F2247FA6688166068E2299`. Es una edición separada derivada de la candidata: solo cambia la identificación y el estado, la referencia de control de configuración y el registro de aprobaciones pendientes en §12. La huella autorizada por el responsable corresponde a la **candidata R2**, no a esta edición que registra su activación.

| ERS histórica preservada | SHA-256 |
|---|---|
| [v0.4](THEMIS-ERS-v0.4.md) | `CAE5A9A73214FF340D01521343D5D98E924920A9FA88B8DB73706C16AF325D87` |
| [v0.5](THEMIS-ERS-v0.5.md) | `E32435FCBFE0B3C4473A7895F2A0738D848D437A22099781E2E69B58A8DF7E44` |
| [v0.6](THEMIS-ERS-v0.6.md) | `81193FE1746B68C081E4BAB99273792D73DC7427622267C915950D5FB45F88A3` |

Las filas originales de v0.6 coinciden textualmente en R2 y en la edición vigente: **28 RF, incluidos 18 obligatorios con sus prioridades; 15 RNF, 15 RB y 15 PA**. No se modifican los identificadores de requisitos ni se acredita aceptación funcional por este acto.

## 2. Observaciones obligatorias para el contrato ejecutable

Estas precisiones complementan las reglas revisadas de conflicto y entrega sin cambiar el contenido de R2 ni los estados de RB-01. No exigen una modificación sustancial de la candidata antes de activarla; sí deben incorporarse en los contratos y pruebas que se autoricen para implementar. Los criterios siguientes se registran en este documento para conservar intactos los oráculos R2.

| ID | Condición de diseño obligatoria | Criterio de aceptación pendiente de ejecución |
|---|---|---|
| **OBS-01 · Comprobaciones** | Tras aplicar la sucesión explícita y la vigencia, si dos revisiones distintas del **mismo** identificador siguen como cabezas efectivas incompatibles en la misma zona de la misma clave probatoria, registrar `check_conflict` y bloquear respaldo solo en el solape. No escoger por número, fecha u orden de lectura; preservar ambas referencias y motivos. Se mantienen la deduplicación de una misma emisión idéntica y el rechazo de la misma revisión con contenido diferente. Complementa [contrato R2 §4](AFFILIATION-EVIDENCE-SPEC-v0.7-CANDIDATE-R2.md#4-política-determinista-de-comprobaciones). | **OBS-01/CA-01**, extensión de `SYN-AFF-11`: misma clave y mismo identificador sintético, dos revisiones efectivas sin sustitución explícita entre ellas, `fit` en días 01–20 y `not_fit` en 11–30. El solape 11–20 devuelve `check_conflict`, sin `fit` efectivo; 01–10 conserva `fit` y 21–30 `not_fit` si no hay otras causas. Invertir el orden de lectura no cambia selección, tramos ni motivos. Control: con sustitución explícita en 11–20 se aplica esa sustitución sin fabricar conflicto. |
| **OBS-02 · Entrega protegida** | Antes de habilitar evidencias privadas, SSR, reproducción de instantáneas o descargas, definir y aprobar: límite operativo de espera de las entregas; cancelación confirmada de transportes; descarte de todos los cuerpos pendientes en API, proxy y SSR; recuperación tras fallo del árbitro y cierre conservador si no se puede verificar la cancelación. **No confirmar la eliminación mientras aún puedan entregarse datos protegidos con la autorización anterior.** La última salida controlada es el límite de la garantía; no se promete retirar bytes ya fuera de THEMIS. Complementa [controles R2 §4](AFFILIATION-EVIDENCE-CONTROLS-v0.7-R2.md#4-entrega-protegida-y-bajas). | **OBS-02/CA-01**, extensión de `SYN-AFF-19`: detener SSR tras adquirir el cuerpo y antes de enviar, y probar otra entrega ya en curso. Al solicitar baja, bloquear admisiones nuevas, cancelar antes de la primera salida o verificar el fin/cancelación del flujo y descartar búferes dentro del límite aprobado. Simular pérdida del árbitro y confirmación de cancelación ausente: no confirmar ni reabrir hasta reconciliar y verificar que no queda entrega posible bajo la autorización anterior. Verificar el orden entre última salida controlada, intención duradera, commit y confirmación, y repetir en la entrega de reproducción y descargas. **La prueba funcional aprobada es condición de habilitación.** |

## 3. Decisiones aceptadas y límites

- D2, afiliación a la seguridad social, es la prioridad del incremento. D1 pagos, D2 afiliación, D3 mora patronal y D4 indicios contractuales se mantienen separados.
- Se aceptan el modelo de fuente, afirmación y comprobación; la derivación determinista de AFF-001 e indicadores independientes; la retrospectiva versionada; el operador sintético de capacidades limitadas; la atribución fija de empleador por revisión y la indeterminación del legado sin vínculo demostrable.
- Se aceptan la captura consistente y reproducción de instantáneas autorizadas. Se difieren la baja protegida individual y la reconstrucción histórica general. Se mantienen las garantías de baja de expediente/cuenta y no reaparición al restaurar.
- Requieren decisión técnica y autorización explícita antes de ejecutar el trabajo: diseño de tablas y reversión de migraciones, contratos privados y errores/serialización, esquema de autorizaciones de siembra, política y manifiesto ejecutables, y diseño operativo del árbitro y condiciones de entrega. Los cuatro documentos acompañantes fijan referencias y oráculos de diseño; no constituyen una API ejecutable ni conceden permiso de escritura.

## 4. Alcance recomendado para PROMPT 020

**Propuesta para autorizar por separado:** diseñar y, solo si se aprueba su implementación, preparar la persistencia privada de evidencias sintéticas compatible con DIK-06, sin habilitar lecturas probatorias, SSR, reproducción ni descargas. La primera entrega debe poder probar señales de datos y aislamiento en un entorno local desechable, sin ejecutar AFF-001 ni iniciar DIK-08/09/10.

| Área | Mínimo propuesto |
|---|---|
| Entidades | Fuente y referencia al manifiesto; afirmación y comprobación revisionadas; vínculo de una revisión exacta de período trabajado con sujeto, sociedad y relación sintéticos. Raíz de procedencia solo cuando esté acreditada. Incluir máscaras y predecesoras de comprobación; no duplicar documentos ni inferir un vínculo desde el empleador actual. |
| Dependencias e IDs | **DIK-06** (períodos, RF-08) y **DIK-04** (caso) ya proporcionan la base. La extensión usa **DIK-02** (matriz de autorización), **DIK-13** (permisos/contexto y RLS) y **DIK-12** (baja y restauración). Son IDs oficiales existentes; el incremento probatorio no tiene un ID propio aprobado. No iniciar **DIK-08/09/10** por esta propuesta. |
| Migraciones previstas | Proponer la primera revisión Alembic posterior a `0008_case_periods` para tablas hijas, referencias compuestas por caso y revisión, restricciones, índices, permisos mínimos, políticas RLS y cascada/purga por baja de cuenta/caso. Determinar si el registro de autorización de siembra exige una revisión adicional o cabe en la misma, y actualizar la compatibilidad de restauración manteniendo versiones anteriores y fallo cerrado. Ensayar instalación, reversión y restauración en copia sintética; no rellenar atribución legada ni añadir marcas de eliminación individual. No se reserva un número ni se crean migraciones en PROMPT 019. |
| Contratos privados por aprobar | Servidor: repositorio/servicio acotados al propietario y a caso visible, alta de declaración, rectificación y retiro sin borrado, validación de vínculo y revisión, resolución de comprobaciones según OBS-01. Siembra interna: manifiesto aprobado por destino, operador limitado, comprobación y reintento idempotentes, sin capacidad de lectura general. Una colección HTTP privada, su esquema de errores y cualquier proyección a la ficha requieren diseño autorizado; no son parte mínima del primer corte interno. |
| Seguridad y pruebas | Probar SYN y catálogo cerrado; identidad/propiedad, denegación de referencia cruzada y de elevación, RLS desactivado y habilitado/forzado con contexto ausente/reutilizado; identidad fija y legado indeterminado (`SYN-AFF-13`); comprobación y OBS-01 (`SYN-AFF-11`); manifiesto ajeno/revocado y repetición tras baja (`SYN-AFF-18`); purga y reaplicación de bajas (`SYN-AFF-19`) antes/después de restaurar. La extensión de entrega de OBS-02 y `SYN-AFF-19` debe aprobarse y probarse **antes de exponer** datos. |
| Riesgos y límites | Alcance de revisiones y máscaras mal resuelto, reasignación del legado, exceso de privilegio del operador, réplicas o derivados que reaparezcan por restauración y entrega pendiente después de baja. Mitigar con identificación fija, fallo cerrado, idempotencia verificable, ensayos desechables y exposición diferida. Sin datos reales, carga documental, baja individual protegida, reconstrucción general ni cambios matemáticos. Las pruebas del incremento no cierran PA-04, PA-15, RNF-09 ni el MVP. |

La [ruta crítica vigente](ROADMAP.md#2-ruta-crítica-d2-y-secuencia-histórica) añade en orden controles, DIK-08, DIK-09, DIK-10 y validación de la demostración. Esta preparación no inicia ninguna etapa.

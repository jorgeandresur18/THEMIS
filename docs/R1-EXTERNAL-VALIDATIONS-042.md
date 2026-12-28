# THEMIS 042: paquete de validaciones externas de R1

**048:** como paquete de envío lo sustituye el [expediente único R1-DOSSIER-048](R1-DOSSIER-048.md). Este documento se conserva como fundamento (clasificación de §2 y preguntas completas).

**Estado:** borrador para el responsable (26-12-2026). **Nada se ha enviado, solicitado ni obtenido.** Ninguna obligación legal se da por establecida: las referencias normativas están **pendientes de verificación**, y por eso se pregunta a quien puede responder. Los datos entre ‹› los completa el responsable.

Lo usa el responsable para pedir cinco validaciones (V-01 a V-05). Cada una lleva su pregunta concreta y, cuando hay un tercero, el borrador de la solicitud.

## 1. Resumen del estudio (para adjuntar a cualquier solicitud)

> **Estudio sobre condiciones de trabajo en Ecuador (THEMIS).** Iniciativa independiente de investigación del Ing. Jorge Andrés Urgilés, sin financiación ni afiliación institucional.
>
> **Objetivo.** Describir lo que declaran personas que trabajaron en Ecuador para otra parte en los últimos 12 meses sobre un solo trabajo: forma de contratación, horario, tiempo, afiliación al IESS, pagos, vacaciones, décimos y utilidades. Es descriptivo y exploratorio, con muestra voluntaria: no estima prevalencias poblacionales.
>
> **Participación.** Cuestionario web sin datos identificativos directos, de unos ‹5 a 7› minutos, para personas de 18 años o más:
> - sin nombre, cédula, correo ni teléfono;
> - respuestas en categorías, sin montos exactos;
> - provincia y cantón opcionales.
>
> Se puede saltar cualquier pregunta y salir sin guardar nada. Sin incentivos.
>
> **Organización empleadora (opcional).** La persona puede buscarla en una lista pública de sociedades del SRI, que se descarga en su dispositivo. Si confirma una, se envía su RUC. El servidor lo convierte de inmediato en un código seudónimo con una clave secreta y no guarda el RUC.
>
> **Retiro.** Al enviar, la persona recibe un código aleatorio para pedir el borrado hasta ‹plazo›.
>
> **Meta.** 400 respuestas válidas, con un máximo estricto de 500. Ningún resultado por debajo de la provincia, y supresión de toda celda con menos de 10 respuestas.
>
> **Alojamiento.** Un servidor en Microsoft Azure, región ‹región›, fuera de Ecuador. Base de datos científica separada, sin enlaces con ningún otro sistema; respaldos cifrados.
>
> **Riesgos.** Una persona que conozca la situación de quien responde podría reconocerla al combinar datos, y eso podría causar temor a represalias. La hoja de información lo advierte y no garantiza el anonimato.

Adjuntos posibles: hoja de información P-v0.8 (texto vigente, con marcadores), cuestionario S1 v0.4, [protocolo](MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md) y [complemento del prerregistro](MNEMOSYNE-PREREGISTRATION-S1-R1-ADDENDUM-DRAFT.md), [guía CP-10](CP-10-GUIDE-042.md) y [acta H11](H11-PUBLICATION-ACT-042.md).

## 2. Clasificación de las condiciones

Responde a la pregunta de 042: qué condiciones son legales, cuáles son éticas y cuáles son reglas internas del proyecto. «Legal» quiere decir **que podría exigirlo una norma**, y es la revisión jurídica la que lo confirma.

| Condición | Naturaleza | Fuente de la exigencia | Estado |
|---|---|---|---|
| Base de licitud del tratamiento (consentimiento u otra) | **Legal** | Ley Orgánica de Protección de Datos Personales del Ecuador (LOPDP) y su reglamento (artículos pendientes de verificación) | Pendiente (V-02) |
| Información al titular: responsable, finalidad, conservación, derechos y contacto | **Legal** | Ídem | La hoja tiene marcadores; pendiente (V-02, R-12) |
| Si los datos son personales, cuáles: RUC en tránsito, referencia seudónima, combinación de respuestas | **Legal** | Ídem | Pendiente (V-02) |
| Transferencia internacional (servidor de Azure fuera de Ecuador) y contrato con el proveedor como encargado | **Legal** | Ídem | Pendiente (V-02); condiciona la región |
| Posibles registros, notificaciones o evaluaciones de impacto ante la autoridad de protección de datos | **Legal** | Ídem | Se desconoce si aplica; pendiente (V-02) |
| Plazos de retiro, conservación y respaldos, y forma de borrado | **Legal** (marco) y **del proyecto** (valor concreto) | LOPDP; D-24 | Provisional (R-07, R-15) |
| Atribución CC BY 4.0 del catálogo del SRI | **Legal** (condición de la licencia) | Licencia CC BY 4.0 §3(a) | Texto preparado; F-2 a F-7 pendientes |
| Reutilización de la DPA, la CIUO 08, la CIIU 4.1 y la cartografía del INEC | **Legal** (derechos y condiciones de uso) | Condiciones del INEC, desconocidas | Pendiente (V-03) |
| Revisión por un comité de ética | **Ética**. Es **legal** solo si una norma la exige para este tipo de estudio, lo que está por determinar | Buenas prácticas de investigación con seres humanos; reglamentación de los CEISH del Ministerio de Salud Pública (alcance pendiente de verificación); requisitos de revistas | Pendiente (V-01) |
| Consentimiento informado, voluntariedad, minimización del riesgo, protección frente a represalias | **Ética** (y **legal** en lo que coincida con la LOPDP) | Ídem | Diseñado; pendiente de revisión |
| Fase cognitiva CP-10 antes de congelar | **Interna** | Protocolo §10.4; CP-10 | Guía preparada |
| Evaluación metodológica, umbral `k = 10`, meta 400/500, nada por debajo de la provincia | **Interna** | Protocolo, prerregistro y R-09 y R-13 | Pendiente (V-04) |
| Prerregistro depositado antes de abrir | **Interna** | CP-04 | Borrador del complemento |
| Separación de funciones y aprobador independiente | **Interna** | ADR-0021 §7.2; CP-12; R-08 | Procedimiento preparado |
| Puerta B, ADR, acta R1, perfil real impuesto por la base | **Interna** | AGENTS.md; ADR-0033 | Técnica cumplida; acta pendiente |
| Sin clasificaciones de organizaciones ni análisis neutrosófico publicados | **Interna** | AGENTS.md §4.8; R-17 | Vigente |

## 3. Validaciones

### V-01. Aplicabilidad de la revisión ética y, si procede, la revisión

**Pregunta.** ¿Necesita esta investigación social y laboral, **no clínica** y sin intervención, la aprobación de un comité de ética de investigación en seres humanos en Ecuador? Si la necesita, ¿qué comité es competente para un investigador independiente sin institución? Si no la necesita, ¿puede un comité emitir una constancia de exención o una revisión voluntaria?

**Por qué importa.** Aunque no fuera obligatoria, una revisión independiente reduce el riesgo para las personas participantes, y puede ser requisito para publicar. Si un comité pide cambios en la hoja, se versiona como v1.0 antes de congelar.

**Orden.** Antes de la fase cognitiva con personas (CP-10) y antes de R1.

**Borrador de solicitud (sin enviar).** Destinatario: ‹comité de ética, por ejemplo el de una universidad que acepte protocolos externos›.

> Asunto: Consulta sobre revisión ética de un estudio social por cuestionario web (investigador independiente)
>
> Estimados miembros del Comité:
>
> Soy el Ing. Jorge Andrés Urgilés, investigador independiente, sin afiliación institucional. Preparo un estudio descriptivo sobre condiciones de trabajo en Ecuador, mediante un cuestionario web voluntario para personas adultas. Adjunto un resumen, la hoja de información y el protocolo.
>
> El estudio no es clínico, no tiene intervención y no recoge datos de salud ni identificativos directos. Sí trata sobre la relación laboral de las personas participantes, que podrían temer represalias, por lo que el diseño minimiza los datos y no publica resultados por debajo de la provincia.
>
> Les agradecería que me indicaran:
> 1. si el estudio requiere la aprobación de un comité de ética conforme a la normativa ecuatoriana aplicable y, en ese caso, si su comité puede revisarlo siendo yo un investigador externo;
> 2. si no la requiere, si pueden emitir una constancia de exención o hacer una revisión voluntaria;
> 3. qué documentos, plazos y costos aplican.
>
> Antes del estudio quiero hacer una prueba de comprensión del cuestionario con 8 a 12 personas, usando casos ficticios y sin guardar experiencias reales. También les consulto si esa prueba requiere aprobación propia.
>
> Atentamente,
> Jorge Andrés Urgilés
> ‹correo del estudio›

### V-02. Protección de datos personales y alojamiento internacional

**Preguntas para el profesional del derecho:**
1. Calificación jurídica:
   - ¿son datos personales las respuestas en categorías, el RUC de una sociedad que se recibe y se descarta, y la referencia seudónima `ORG-`?
   - ¿y una razón social que contenga el nombre de una persona?
2. ¿Cuál es la base de licitud adecuada? ¿Es suficiente la hoja de información para el consentimiento? ¿Qué debe decir en lugar de cada marcador?
3. ¿Qué exige la transferencia internacional a un servidor de Azure fuera de Ecuador? ¿Qué región es preferible: ‹lista de regiones permitidas por la suscripción›? ¿Basta el contrato estándar de Microsoft como encargado?
4. ¿Hay que registrar el tratamiento, notificarlo o hacer una evaluación de impacto ante la autoridad de protección de datos?
5. Plazos:
   - ¿cuál es el plazo razonable de retiro, tomando como propuesta el cierre de la campaña más ‹N› días?
   - ¿cuánto se conservan las respuestas, los respaldos y las referencias, tomando como propuesta los datos más 30 días para los respaldos?
   - ¿qué debe decirse sobre los respaldos posteriores a un retiro?
6. ¿Es lícito y suficiente publicar el catálogo H11 bajo CC BY 4.0 (acta H11 §2 y §3), y entregar el catálogo completo a cada navegador?
7. ¿Qué límites jurídicos tiene el uso futuro en indicadores y clasificaciones de organizaciones que anuncia la hoja? No se implementa ahora (R-17).
8. ¿Es correcto que el responsable del tratamiento sea una persona natural, a título personal, y que el canal de derechos sea un correo del estudio?

**Borrador de solicitud (sin enviar).** Destinatario: ‹profesional del derecho con experiencia en protección de datos en Ecuador›.

> Asunto: Solicitud de revisión jurídica de protección de datos para un estudio por cuestionario web
>
> Estimado/a ‹nombre›:
>
> Le escribo para solicitar una revisión jurídica, con presupuesto previo, de un estudio de investigación independiente sobre condiciones de trabajo en Ecuador. Adjunto un resumen, la hoja de información (con los apartados pendientes marcados), la descripción del flujo de datos y la lista de preguntas.
>
> Necesito un dictamen escrito que responda a esas ocho preguntas y que proponga el texto de los apartados de la hoja que dependen de ellas. El estudio no empezará hasta tenerlo.
>
> Le agradecería que me indicara sus honorarios y plazos.
>
> Atentamente,
> Jorge Andrés Urgilés
> ‹correo del estudio›

### V-03. Condiciones de reutilización del INEC

**Qué se usa** (archivos descargados a mano por el responsable, fuera del repositorio):

| Recurso | Uso en THEMIS | Huella anclada |
|---|---|---|
| División Político-Administrativa (DPA) 2026 | Catálogo de provincias y cantones del formulario (`SYN-CAT-DPA2026`) | `64f4b6af…8a9c` |
| CIUO 08 (`ciuo.xlsx`) | Búsqueda de ocupación; solo se envía el subgrupo de dos dígitos | `240b3709…1eb1` (catálogo derivado) |
| Cartografía DPA | Mapa de píxeles de provincias y cantones | `c8aa50b6…53c0` |
| CIIU 4.1 V2 | Comprobación local de los términos de búsqueda (R-11); no se distribuye | Registrada en MNE-06 |

**Preguntas:**
1. ¿Bajo qué licencia o condiciones se pueden reutilizar y redistribuir estos recursos, y la versión transformada que se entrega al navegador?
2. ¿Qué texto de atribución pide el INEC?
3. ¿Hay alguna restricción para un uso de investigación sin fines de lucro?

**Borrador de solicitud (sin enviar).** Destinatario: ‹canal oficial de atención o de datos abiertos del INEC›.

> Asunto: Consulta sobre condiciones de reutilización de la DPA 2026, la CIUO 08, la CIIU 4.1 y la cartografía
>
> Estimados señores:
>
> Desarrollo un estudio de investigación independiente, sin fines de lucro, sobre condiciones de trabajo en Ecuador. Para que las personas participantes indiquen su provincia, su cantón y su ocupación, el cuestionario web usa versiones derivadas de la División Político-Administrativa 2026, de la CIUO 08 y de la cartografía de provincias y cantones, publicadas por el INEC. Esas versiones se descargan en el navegador de cada participante. También uso la CIIU 4.1 para revisar, de forma local, términos de búsqueda.
>
> Les solicito que me indiquen:
> 1. la licencia o las condiciones de reutilización y redistribución de esos recursos, incluidas las versiones transformadas;
> 2. la forma de atribución que debo usar;
> 3. si existe alguna restricción para este uso.
>
> Atentamente,
> Jorge Andrés Urgilés
> ‹correo del estudio›

### V-04. Evaluación metodológica

**Qué se pide evaluar:**
1. Los sinónimos CIUO y los términos de búsqueda CIIU (PIL-16, PIL-07), con el resultado de `ciiu_check.py` (R-11).
2. El umbral `k = 10` y la supresión complementaria (PIL-13), con la publicación solo por provincia.
3. La meta de 400 y el máximo de 500, y las limitaciones de una muestra voluntaria (R-09).
4. El complemento del prerregistro y los cambios que proponga CP-10.
5. PA-16-F, PA-23 y PP-14 sobre la versión que se vaya a congelar (C-05).

**Borrador de solicitud (sin enviar).** Destinatario: ‹revisor/a metodológico/a con experiencia en encuestas›.

> Asunto: Solicitud de revisión metodológica de un cuestionario y un plan de análisis descriptivo
>
> Estimado/a ‹nombre›:
>
> Le escribo para pedirle una revisión metodológica independiente de un estudio descriptivo, con muestra voluntaria, sobre condiciones de trabajo en Ecuador. Adjunto el protocolo, el complemento del prerregistro, el cuestionario y la lista de cinco puntos que necesito evaluar.
>
> Su dictamen escrito se citará como revisión metodológica, sin atribuirle responsabilidad sobre el estudio. Le agradecería que me indicara si puede hacerla, en qué plazo y en qué condiciones.
>
> Atentamente,
> Jorge Andrés Urgilés
> ‹correo del estudio›

### V-05. Fase cognitiva CP-10

Es interna, pero se hace con personas, así que va **después de V-01**. La guía y la invitación están en [CP-10-GUIDE-042](CP-10-GUIDE-042.md).

## 4. Qué no hace este paquete

- No envía nada ni contacta a nadie.
- No elige comités, abogados, revisores ni registros: los propone el responsable.
- No cita artículos de ninguna norma como verificados.
- No da por obtenida ninguna autorización, licencia ni revisión.

# THEMIS — Propuesta preliminar del cuestionario laboral (borrador 0.1)

**Estado: BORRADOR PARA REVISIÓN.** Derivado de la [propuesta MNEMOSYNE v0.8](MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md) y de la [ERS v0.8 candidata](THEMIS-ERS-v0.8-CANDIDATE.md), ambas pendientes de aprobación. No es un formulario: **no se publica, no se aplica a personas y no recopila datos**. La redacción definitiva requiere revisión experta laboral y jurídica, y la terminología jurídica está pendiente de verificación.

## 1. Alcance mínimo

**Objetivo general.** Describir, dentro de una muestra voluntaria y anónima, las condiciones de afiliación a la seguridad social, contratación, jornada y pago que declaran personas que trabajan o trabajaron en Ecuador en los últimos 12 meses, con su incertidumbre explícita.

**Preguntas de investigación.** PI-1 a PI-4 de la propuesta MNEMOSYNE §3: prevalencia declarada de no afiliación, inicio posterior e interrupciones; distribución según modalidad, región, sector, jornada y remuneración; coexistencia de indicios de dependencia con facturación; peso de NS/PNR.

**Población objetivo.** Personas mayores de edad que trabajaron en Ecuador en los últimos 12 meses mediante relación laboral o prestación de servicios. Se describe la población alcanzada, no la objetivo (RB-17).

**Variables mínimas.** V01, V03 a V14 y M01–M02. V02 (provincia), V15 (tamaño), edad y género quedan fuera hasta que se resuelvan D-20, D-21 y D-22.

**Dimensiones.** Afiliación (V05, V06, V13) · Contratación (V04, V10, V11) · Jornada y antigüedad (V07, V08) · Remuneración y pagos (V09, V12, V13) · Beneficios (V14) · Contexto (V01, V03).

## 2. Estructura preliminar

Cada pregunta es cerrada; NS = «No sé», NA = «No aplica», PNR = «Prefiero no responder». Ninguna pregunta es obligatoria salvo el consentimiento y el filtro.

| Bloque | Ítem | Variable | Pregunta (borrador) | Opciones |
|---|---|---|---|---|
| 0. Información y consentimiento | C1 | — | Hoja de información (finalidad, responsable, anonimato, conservación, retiro, voluntariedad) y «Acepto participar» | Acepto / No acepto (termina) |
| 1. Filtro | F1 | — | ¿Tiene 18 años o más? | Sí / No (termina) |
| | F2 | — | En los últimos 12 meses, ¿trabajó en Ecuador para alguien o prestó servicios? | Sí / No (termina) |
| 2. Contexto | Q1 | V01 | ¿En qué región del país trabaja o trabajó? | Costa, Sierra, Amazonía, Insular, PNR |
| | Q2 | V03 | ¿A qué actividad se dedica principalmente el lugar donde trabaja? | 8–10 grupos amplios, NS, PNR |
| 3. Contratación | Q3 | V04 | ¿Cómo describiría su forma de contratación? | Contrato con relación de dependencia, Servicios con factura, Acuerdo verbal, Otra, NS, PNR |
| | Q4 | V10 | ¿Emite facturas por su trabajo a quien le contrata? | Sí, No, NS, PNR |
| | Q5 | V11 | ¿Quien le contrata le fija un horario? | Sí, En parte, No, NS, PNR |
| 4. Jornada y antigüedad | Q6 | V07 | ¿Cuánto tiempo lleva (o llevó) en ese trabajo? | <6 meses, 6–12 meses, 1–3 años, 3–5 años, >5 años, PNR |
| | Q7 | V08 | ¿Cuántas horas trabaja normalmente por semana? | <20, 20–39, 40, 41–48, >48, Variable, NS, PNR |
| 5. Afiliación | Q8 | V05 | ¿Está afiliado o afiliada actualmente a la seguridad social (IESS) por ese trabajo? | Sí, No, NS, PNR |
| | Q9 | V06 | ¿Desde cuándo? | Desde el inicio, Después de empezar, Con interrupciones, Nunca, NS, NA, PNR |
| 6. Pagos | Q10 | V09 | ¿En qué rango está su remuneración mensual habitual? | Rangos en múltiplos del salario básico, PNR |
| | Q11 | V12 | ¿Con qué frecuencia recibe sus pagos con retraso? | Nunca, Ocasional, Frecuente, Siempre, NA, PNR |
| | Q12 | V13 | ¿Qué descuentos aparecen en sus pagos? (varias opciones) | Aporte a seguridad social, Otros explicados, Otros sin explicación, Ninguno, NS, PNR |
| 7. Beneficios | Q13 | V14 | Por cada beneficio de la lista aprobada: ¿lo recibe? | Recibe, No recibe, NS, NA, PNR |
| 8. Cierre | — | M01/M02 | Agradecimiento; código de retiro solo si se aprueba D-19 | — |

**Tiempo estimado:** 6–8 minutos (13 preguntas sustantivas, de 4 a 7 opciones cada una; la estimación debe confirmarse en la fase cognitiva de R1). Sin texto libre, adjuntos ni campos de contacto.

## 3. Controles de privacidad

- Ningún campo de nombre, cédula, empleador, RUC, dirección, correo, teléfono ni ubicación precisa (RNF-16, RB-19).
- Filtro y consentimiento sin almacenamiento como variables; sin consentimiento no se guarda nada (RF-31).
- Región en lugar de provincia; rangos en lugar de importes; semana ISO en lugar de fecha y hora.
- Sin rastreadores ni recursos de terceros; sin IP ni huella de dispositivo en el corpus (RNF-22).
- Salidas solo agregadas, con umbral y supresión complementaria (RNF-17); evaluación de combinaciones antes del piloto (PA-23).

## 4. Validación sintética (R0)

Generador `SYN` (RF-42, MNE-08) con lotes que cubran: todas las categorías y opciones NS/NA/PNR; respuestas totalmente PNR; incoherencias lógicas definidas (por ejemplo, «nunca afiliado» con descuento de aporte; «contrato de dependencia» con facturación); duplicados exactos; celdas pequeñas por región y sector; cambios de versión del instrumento; columnas identificativas o fuera del diccionario en importaciones (deben rechazarse); retiro antes y después del congelamiento. Criterios: PA-16 a PA-22.

## 5. Criterios para detectar preguntas ambiguas

Una pregunta se revisa si, en la revisión experta o en la fase cognitiva de R1:

1. Usa un término jurídico que los participantes interpretan de forma distinta (por ejemplo, «relación de dependencia», «afiliación», «beneficios»).
2. Supera un umbral preregistrado de NS o PNR frente a la media del instrumento.
3. Produce incoherencias lógicas recurrentes con preguntas relacionadas.
4. Su periodo de referencia no es explícito (actual, último trabajo, últimos 12 meses).
5. Admite más de una opción razonable cuando es de respuesta única, o le falta una opción frecuente.
6. Las personas no pueden responderla sin revisar documentos.

Toda modificación genera una versión nueva del instrumento y del diccionario (RF-29, RF-30).

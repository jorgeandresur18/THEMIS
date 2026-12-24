# THEMIS — Propuesta de redacción simplificada del cuestionario, P-v0.1

**Estado:** PROPUESTA versionada (`P-v0.1`, 024-F.19), pendiente de revisión cognitiva (CP-10), metodológica y, donde se indica, jurídica o laboral. No está aprobada ni se muestra en el formulario.

**Alcance.**

- Cubre la entrada (F1, F2 y la guía para elegir el trabajo) y las 16 preguntas: Q1 a Q16, con Q11 en sus tres partes (a, b y c) y Q15 en Q15.01.
- **No modifica** el [cuestionario S0](MNEMOSYNE-QUESTIONNAIRE-S0-v0.1.md), el [complemento v0.2](MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md), `SYN-INSTR-S1-v0.1`, el diccionario ni ninguna categoría. Los códigos, estados, saltos y períodos de referencia son los vigentes, y las huellas no cambian.
- Desarrolla la [auditoría de usabilidad](MNEMOSYNE-S1-USABILITY-AUDIT.md) §5 y §6 y las [propuestas de S0](MNEMOSYNE-S0-WORDING-SIMPLIFICATION-PROPOSALS.md) del 18-12-2026. Si una redacción de aquí difiere de esas, prevalece esta versión como propuesta, y las anteriores quedan como antecedente.
- La hoja de información está en su propia [propuesta para S1](MNEMOSYNE-CONSENT-S1-v0.1-PROPOSAL.md).

## 1. Principios y convenciones

**Principios (024-F.19):**

- lenguaje cotidiano, claro y neutral;
- preguntas breves y sin ambigüedad;
- sin instrucciones repetidas;
- ayudas desplegables cuando corresponda;
- ejemplos familiares en Ecuador;
- pensado primero para el teléfono;
- objetivo provisional de 5 a 7 minutos, que se evaluará en CP-10.

**Convenciones de este documento:**

- `>`: texto **visible** sin desplegar.
- `>>`: texto **dentro de «Más ayuda»**, desplegable bajo la pregunta.
- La **etiqueta de período** («En ese trabajo», «Desde que empezó», «En los últimos 12 meses») se muestra encima de cada pregunta, como ahora. Recuerda el período de referencia y no se suprime.
- Las opciones «No sé» y «Prefiero no responder» aparecen donde la matriz de estados de cada variable las admite, sin cambios.

**Ayudas que siguen visibles.** Las ayudas que definen límites metodológicos no se pliegan: Q13 (HARM-01), Q15.01 (HARM-02) y la distinción entre lugar y oficio en Q4. Plegar las demás ayudas exige comprobar en CP-10 que no cambian las respuestas.

**Mensajes que se eliminan:**

- La ayuda persistente de 40 palabras que hoy se repite en las 17 pantallas se sustituye por la introducción de §3, que se muestra una vez.
- «Si desea indicarlo» se elimina de las preguntas, porque la introducción ya dice que todas son opcionales. Q2, Q3 y Q16 conservan «(Opcional)» por privacidad.

**Diseño para teléfono (presentación, nivel P):**

- una pregunta por pantalla;
- opciones como botones de toda la anchura, de al menos 44 px de alto;
- «Continuar» siempre visible bajo las opciones (la lista del buscador ya no lo tapa: UX-01);
- «Más ayuda» como `<details>` accesible con el teclado;
- barra de progreso con el número de pregunta.

## 2. Entrada

### F1 — Edad

> ¿Tiene 18 años o más?
> - Sí · No · Prefiero no responder

Sin cambios.

### F2 — Trabajo que cuenta

> En los últimos 12 meses, ¿trabajó en Ecuador para otra persona, empresa, institución u organización a cambio de un pago acordado?
> - Sí · No · No sé · Prefiero no responder
>> **Cuenta:** un trabajo que ya terminó; un trabajo en el sector público; trabajo pagado en un hogar; una práctica o pasantía pagada; un trabajo por su cuenta si hay una parte principal que le contrató (no hace falta decir quién). También cuenta aunque todavía le deban un pago acordado.
>> **No cuenta:** trabajo hecho solo fuera de Ecuador, voluntariado, ayuda familiar sin pago ni prácticas sin pago.
>> Si hizo parte del trabajo fuera de Ecuador, cuente solo la parte hecha en Ecuador en los últimos 12 meses.

**Se conserva:** la enumeración de partes («organización» incluida) y todos los casos que cuentan o no cuentan. **Condición:** la ayuda define la elegibilidad. Si CP-10 muestra errores con la ayuda plegada, se deja visible.

### Guía — Elegir un trabajo

> **Elija un solo trabajo**
> 1. Piense en los trabajos que cuentan, hechos en Ecuador en los últimos 12 meses.
> 2. Elija el que sumó más horas en esos 12 meses. Puede ser uno que ya terminó.
> 3. Si empatan o no sabe cuál sumó más: el que trabajó más recientemente. Si siguen empatados: el que empezó primero. Si aún no puede decidir: el primero que recordó.
> 4. Responda todo pensando en ese trabajo. No escriba nombres ni datos de sus otros trabajos.
>> **Cómo estimar las horas:** horas de una semana normal por semanas trabajadas. Si hubo épocas distintas, calcúlelas por separado y súmelas. No cuente horas fuera de Ecuador ni de antes de esos 12 meses.
>> **Quién es quién.** *Quien le emplea:* la parte con la que usted tiene el vínculo de empleo. *Quien le contrata:* la parte con la que acordó hacer el trabajo; puede ser quien le emplea, un cliente o una empresa intermediaria. *El lugar de trabajo:* donde usted hizo el trabajo, aunque sea de otra organización.
>> **Si una empresa le envió a trabajar a otro lugar:** para el lugar y la actividad, piense en ese lugar. Para el contrato, el horario, el pago y la afiliación, piense en el acuerdo con quien le contrató. En el horario importa si lo fijó esa parte, aunque se lo comunicara otra. Por ejemplo, si una empresa de limpieza le contrató para trabajar en un hospital, la actividad es salud; las facturas, el horario, el pago y la afiliación son los del acuerdo con la empresa de limpieza.

**Se conserva:** el orden de desempate de PP-01 (horas, el más reciente, el que empezó primero, el primero recordado) y las definiciones de la guía vigente. **Condición:** PP-01 está ratificada para R0 y no puede cambiar.

## 3. Introducción a las preguntas (una sola vez)

> Ahora, unas preguntas sobre el trabajo que eligió. Todas son opcionales: puede saltar cualquiera. Si no sabe, marque «No sé»; si prefiere no decirlo, «Prefiero no responder». No necesita documentos.

**Sustituye a** la ayuda persistente de las 17 pantallas, que recuperaría su texto completo en «Más ayuda» de cada pregunta si CP-10 lo pide.

## 4. Preguntas

### Q1 — V17, lugar de trabajo · En ese trabajo

> ¿Dónde trabajó la mayor parte del tiempo?
> - En persona, en un mismo lugar
> - A distancia o en teletrabajo
> - En persona, moviéndome entre lugares como parte del trabajo
> - En persona, sin un lugar habitual (moverme no era parte del trabajo)
>> Si combinó varias formas, elija la de más tiempo. Si empatan, la más reciente. Si no puede decidir, deje la pregunta en blanco.

**Riesgo:** Q1 decide el salto a Q3. Probar la última opción frente a la tercera con los casos de MNE-07.

### Q2 — V02, provincia · En ese trabajo

> ¿En qué provincia hizo ese trabajo la mayor parte del tiempo? (Opcional)
> - [provincias] · Varias provincias · Zona especial o sin provincia definida

Si en Q1 eligió «A distancia», se muestra además:

> Piense en dónde estaba al trabajar. Si le incomoda, puede dejarla en blanco.

### Q3 — V16, cantón · En ese trabajo

> ¿En qué cantón estaba ese lugar fijo de trabajo? (Opcional)
>> Puede buscarlo por el nombre de la ciudad principal del cantón.

**Se conserva** «fijo»: Q3 solo aparece para quien trabajó en un mismo lugar.

### Q4 — V03, actividad del lugar · En ese trabajo

> ¿A qué se dedicaba principalmente el lugar donde hacía ese trabajo?
> Piense en el lugar, no en su oficio.
> - [12 grupos con etiqueta corta y ejemplos: auditoría §4.2]
>> Por ejemplo, si trabajó como contador en un hospital, elija «Salud».
>> Si una empresa le envió a trabajar a otro lugar, elija la actividad de ese lugar.
>> Si trabajó en varios lugares: el de Ecuador donde pasó más horas en los últimos 12 meses; si empatan, el último en que trabajó.
>> Si el lugar hacía varias cosas, elija la principal, aunque usted hiciera otra tarea. Si no puede saberlo, marque «No sé».

**Condición:** las etiquetas cortas y los ejemplos dependen de la verificación contra la CIIU 4.1 V2 del INEC, que está pendiente (§6).

### Q5 — V04, tipo de acuerdo · En ese trabajo

> ¿Qué acuerdo tenía en ese trabajo la mayor parte del tiempo? Elija la primera opción que lo describa.
> - Práctica o pasantía pagada
> - Me contrataron como empleado o empleada
> - Acordé prestar servicios con factura
> - Solo un acuerdo de palabra
> - Otro tipo de acuerdo

**Se conserva** la precedencia: pasa de la opción `verbal_agreement` a la pregunta. **Condición:** revisión jurídica.

### Q6 — V10, facturas · En ese trabajo

> ¿Le entregaba facturas por su trabajo a quien le contrató?
> - Sí · No

### Q7 — V11, horario · En ese trabajo

> ¿Quien le contrató decidía su horario? Cuente también si se lo comunicaba otra persona en su nombre.
> - Sí
> - En parte: fijaba algunos horarios y yo decidía los demás
> - No

**Riesgo:** no debe sugerir que cuenta un horario fijado solo por el lugar de trabajo.

### Q8 — V07, duración · Desde que empezó

> En total, ¿cuánto ha durado ese trabajo? Si ya terminó, cuente hasta que terminó.
> - Menos de 6 meses
> - De 6 meses a 1 año (incluido 1 año)
> - Más de 1 año y hasta 3 años
> - Más de 3 años y hasta 5 años
> - Más de 5 años

**Se conservan** los límites: 12 meses pertenecen a la segunda opción. **Riesgo:** comprobar que no se trunque a los últimos 12 meses.

### Q9 — V08, horas · En ese trabajo

> ¿Cuántas horas trabajaba en una semana normal?
> - Menos de 20 · De 20 a menos de 40 · Exactamente 40 · Más de 40 y hasta 48 · Más de 48
> - Variaba tanto que no había una semana normal

### Q10 — V05, afiliación actual o al terminar · Desde que empezó

> ¿Está afiliado o afiliada al IESS por ese trabajo? Si ya terminó, responda cómo estaba justo al terminar.
> - Sí · No
>> No cuente una afiliación por otro trabajo, por cuenta propia o como familiar.

**Condición:** es el resultado principal E1 y exige revisión metodológica estricta.

### Q11a — V06a, afiliación alguna vez · Desde que empezó

> ¿Estuvo afiliado o afiliada al IESS por ese trabajo en algún momento?
> - Sí · No

«Desde que empezó» lo da la etiqueta de período.

### Q11b — V06b, inicio de la afiliación · Desde que empezó

> ¿Su primera afiliación al IESS por ese trabajo empezó desde el inicio o después?
> - Desde que empecé ese trabajo
> - Después de empezar ese trabajo

Se descarta «¿Lo afiliaron…?» porque atribuye la acción a quien contrata (auditoría §6).

### Q11c — V06c, interrupción · Desde que empezó

> Después de su primera afiliación por ese trabajo, ¿hubo algún tiempo en que siguió trabajando allí sin estar afiliado o afiliada?
> - Sí · No
>> Marque «Sí» aunque después no volviera a estar afiliado o afiliada por ese trabajo. No cuente cambios después de que el trabajo terminó.

**Condición:** E4 y CD-4.

### Q12 — V09, pago mensual · En ese trabajo

> En un mes normal, ¿cuánto ganaba en ese trabajo antes de descuentos?
> - Menos de USD 482 · De USD 482 a menos de 723 · De USD 723 a menos de 964 · De USD 964 a menos de 1 446 · USD 1 446 o más
>> **Incluya** lo que normalmente ganaba por ese trabajo antes de aportes, impuestos u otros descuentos, aunque cambiara un poco de un mes a otro.
>> **No incluya** lo de otros trabajos, devoluciones de gastos ni pagos extraordinarios, como liquidación, décimos o utilidades.
>> **Si le pagaban por semana, quincena o tarea:** calcule un mes normal (dos quincenas, unas cuatro semanas y un tercio, o las tareas de un mes).
>> **Si no puede calcularlo** o solo recuerda lo que recibía después de descuentos, puede marcar «No sé».

**Se conservan** las cifras y los límites de los rangos. **Condición:** sigue pendiente la revisión experta sobre facturas y pagos variables.

### Q13 — V12, pagos a tiempo · En los últimos 12 meses

> De los pagos de ese trabajo que ya tenían que hacerle en los últimos 12 meses, ¿con qué frecuencia no le pagaron a tiempo?
> - Nunca
> - Algunas veces (menos de la mitad)
> - La mitad de las veces o más, pero no todas
> - Todas las veces
> - No aplica: en esos 12 meses no venció ningún pago de ese trabajo
> Un pago no llegó a tiempo si llegó tarde o todavía se lo deben. Marque «Todas las veces» si el único pago que venció llegó tarde o se lo deben, o si todos los pagos vencidos siguen pendientes, aunque no haya recibido nada.
>> Cuente cada pago cuyo plazo acordado pasó dentro de esos 12 meses, aunque sea uno solo.

**Condición:** HARM-01. La ayuda que fija «Todas las veces» y «No aplica» sigue visible.

### Q14 — V13, descuentos · En ese trabajo

> ¿Qué descuentos vio en sus pagos de ese trabajo? Puede marcar varios.
> - Aporte al IESS o a la seguridad social
> - Otros descuentos que me explicaron
> - Otros descuentos que no me explicaron
> - Ningún descuento
>> Marque «Ningún descuento» solo si sabe, por sus pagos, que no le descontaron nada. Si no recibió pagos o no pudo saberlo, marque «No sé» o déjela en blanco.

**Se conserva** «vio»: mide lo que la persona observó.

### Q15.01 — V14_01, vacaciones pagadas · En ese trabajo

> Según lo que le dijeron o acordaron, ¿ese trabajo incluía vacaciones pagadas, es decir, días de descanso en los que seguía recibiendo su pago?
> - Sí, incluía vacaciones pagadas
> - No incluía vacaciones pagadas
> - No aplica a mi situación
> Marque «Sí» aunque no las haya tomado. «No aplica» es solo para un encargo puntual por un precio único, sin períodos de trabajo y descanso.
>> Cobrar por tarea, llevar poco tiempo o haber terminado no significa que no aplique. No cuente feriados, descansos semanales ni el dinero recibido al terminar como vacaciones pagadas. Si no sabe si estaban incluidas, marque «No sé».

**Condición:** HARM-02, con revisión laboral y jurídica.

### Q16 — V18 y V20, organización (solo S1) · En ese trabajo

> ¿Para qué empresa o institución trabaja o trabajó? (Opcional)
> Búsquela por su nombre o su identificador. La búsqueda se hace en su dispositivo: solo se envían el tipo de organización y su actividad registrada.
> O bien: Trabajo o trabajé para una persona particular · No la encuentro en la lista · No sé quién es mi empleador · Prefiero no decir cuál es · Prefiero no responder

Confirmación:

> Se enviará: [tipo] · [actividad]. El nombre no se envía. Es lo que dice la lista; no lo comprobamos.
> Sí, confirmar · No, volver a buscar

Si no la encuentra o prefiere no decir cuál es:

> ¿Qué tipo de organización es? (Opcional)

**Nivel T-b:** es el borrador del diseño HER-07 §6.1. **Condiciones:** que no haya afirmaciones absolutas de privacidad (OV-07-17) y la hoja de información de S1. Las rutas mantienen sus códigos; «Prefiero no decir cuál es» sustituye a «Prefiero no identificar a mi empleador» (ruta `not_identified`).

## 5. Estimación de tiempo

Palabras contadas con un script sobre este documento y sobre la hoja de información de S1. Para comparar lo mismo, el vigente incluye ahora las opciones de respuesta, que la auditoría §5 no contaba. En los dos se excluyen las listas de provincias y de actividades (Q2 y Q4) y las opciones «No sé» y «Prefiero no responder».

| Bloque | Vigente, todo visible | P-v0.1 visible | P-v0.1 en desplegables |
|---|---|---|---|
| Hoja de información | 562 | 195 | 622 (incluye lo nuevo de S1) |
| Entrada: F1, F2 y guía, con opciones | 456 | 120 | 262 |
| Introducción y preguntas, con opciones y la ayuda persistente repetida | unas 1 740 | 710 | 308 |
| **Total** | **unas 2 760** | **unas 1 025** | **unas 1 190** |

**Estimación (sin medir, solo orientativa).** El texto visible baja en torno a un 63 %. Si se añaden los ejemplos de actividad de Q4 (unas 150 palabras, pendientes de la verificación CIIU), quedan unas 1 175 palabras visibles. Con lo que sigue, el recorrido completo leyendo todo lo visible tomaría **unos 7,5 a 9,5 minutos**:

- leerlas a entre 150 y 200 palabras por minuto lleva de 6 a 8 minutos;
- responder 20 pantallas, a unos 5 segundos cada una, añade casi 2 minutos.

El objetivo provisional de **5 a 7 minutos** solo se alcanza si se lee más rápido o se recorren las opciones sin leerlas enteras, cosa habitual pero no garantizada. Abrir las secciones desplegables de la hoja de información añade de 3 a 4 minutos. **Esta estimación no sustituye la medición de CP-10.** Si CP-10 confirma tiempos mayores, quedan dos caminos: reducir más (por ejemplo, plegar la guía en pasos de una línea) o anunciar el tiempo medido en la hoja de información.
## 6. Pendiente antes de adoptarla

1. **CP-10** con casos de MNE-07 y casos nuevos (contador en hospital, guardia en escuela, farmacia, trabajo a distancia), con medición del tiempo real.
2. **Revisión metodológica**, y revisión jurídica o laboral en F2, Q5, Q10, Q11, Q12, Q13 y Q15.01.
3. **Verificación CIIU de Q4**, aplazada por decisión del responsable en 024-F.19 hasta que aporte la ruta del archivo CIIU 4.1 V2 que entregó en MNE-06. Hasta entonces no se añaden términos de búsqueda ni ejemplos.
4. **Versionado del texto visible.** La huella SYN-FP-2 no cubre el texto, así que hay que decidir cómo se versiona antes de adoptar esta redacción.
5. **Adopción como versión nueva del texto**, en documentos nuevos, sin editar los aceptados.

# THEMIS — Cuestionario científico S0, borrador v0.1

**Estado:** borrador R0/S0 de 024-B.3, corregido en 024-B.3.2 tras la revisión independiente 024-B.3.1. PP-01 y PP-11 ratificadas para R0; pendiente de verificación independiente focalizada y autorización expresa de cierre. Iniciativa personal de investigación del Ing. Jorge Andrés Urgilés. Texto de trabajo: no aplicar ni publicar.

**Base:** [ERS v0.8](THEMIS-ERS-v0.8.md), [protocolo MNE-05 §§7–8, 12–13 y 15](MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md), [diccionario MNE-06 §§2–6 y 11](MNEMOSYNE-DATA-DICTIONARY-v0.1.md), [catálogo territorial](MNEMOSYNE-TERRITORIAL-CATALOG-SPEC-v0.1.md), [observaciones vinculantes](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md) y [gobernanza §7](DATA-GOVERNANCE.md#7-datos-de-investigación-mnemosyne). El [borrador anterior](MNEMOSYNE-QUESTIONNAIRE-DRAFT-v0.1.md) se conserva como antecedente.

## 1. Entrada y elegibilidad

Los textos entre comillas son visibles. Los códigos son especificación documental; las etiquetas, las decisiones de filtro y los cálculos mentales de referencia no integran el corpus.

| ID | Redacción visible y opciones | Variable; período | Presentación y validación | Justificación |
|---|---|---|---|---|
| C1 | Usar íntegramente la redacción única de C1 de la [hoja de información versionada §1](MNEMOSYNE-CONSENT-S0-v0.1.md#1-hoja-de-información-texto-común-visible). También se puede salir sin elegir. | Sin variable; decisión al responder. M01b identifica la versión de la hoja y su C1 en un envío admitido. | Primero, sin opción preseleccionada. Solo la aceptación explícita del texto vigente habilita F1. Rechazo explícito o salida sin elegir no habilitan F1. Comprobar nuevamente la vigencia al admitir un envío. | Voluntariedad y RF-31. |
| F1 | «¿Tiene 18 años o más?» Sí / No / Prefiero no responder. | Sin variable; al responder. | Solo tras C1 afirmativo; solo Sí abre F2. No, negativa explícita o salir cierran sin respuesta científica. Mientras permanezca, una opción sin marcar no permite avanzar. | Mayoría de edad sin pedir edad exacta, rango ni nacimiento. |
| F2 | «En los últimos 12 meses, ¿hizo en Ecuador algún trabajo para otra persona, empresa, institución u organización a cambio de un pago acordado?» Sí / No / No sé / Prefiero no responder. | Sin variable; últimos 12 meses hasta hoy. | Solo tras F1 = Sí; solo Sí abre la guía de referencia. No, NS y PNR terminan sin respuesta científica. No contestar impide avanzar; salir no equivale a declarar No. | Delimita la población y evita guardar razones individuales de exclusión. |

**Ayuda F2:** «Cuenta si el trabajo ya terminó, si fue en el sector público, si fue trabajo pagado en un hogar o una práctica o pasantía pagada. Si trabajó por su cuenta, cuente solo un trabajo para el que pueda reconocer a una parte principal que le contrató, sin decir quién es. Si hizo parte del mismo trabajo en Ecuador y parte fuera, cuéntelo solo por la parte hecha en Ecuador en los últimos 12 meses. No cuente trabajo hecho solo fuera de Ecuador, voluntariado, ayuda familiar sin pago ni prácticas sin pago. Un pago acordado que todavía le deben no convierte el trabajo en voluntariado».

**Salida por filtros:** «Para continuar necesitamos confirmar esos requisitos. Gracias por su interés». Se usan los contadores agregados de MNE-06 §8 por versión, sin distinguir motivos dentro de cada terminación ni enlazar eventos. Salir sin una decisión de filtro no se cuenta como declaración de inelegibilidad.

## 2. Un solo trabajo de referencia (PP-01; IR-A1 y HR-A2)

**Guía visible, sin preguntas ni campos adicionales:**

> Compare solo los trabajos que cuentan según la pregunta anterior y su ayuda, aunque todavía le deban un pago acordado. Elija **un solo trabajo**: el que sumó más horas trabajadas **en Ecuador durante los últimos 12 meses**. Puede estimar las horas de una semana habitual y multiplicarlas por las semanas trabajadas; si hubo épocas distintas, piense en ellas por separado. Deje fuera las horas trabajadas fuera de Ecuador o antes de esos 12 meses. Un trabajo que ya terminó puede ser el elegido, aunque ahora tenga otro o no tenga empleo.
>
> Si dos trabajos le dan el mismo total estimado (o no logra distinguir cuál sumó más), elija el que trabajó más recientemente. Si también coinciden, elija el que empezó primero. Si aún no puede distinguirlos, elija el primero que recordó al hacer la lista mental. Quédese con ese mismo trabajo hasta terminar. No anote ni diga nombres ni datos de sus otros trabajos.
>
> Quien le emplea es la parte con la que usted reconoce tener el vínculo de empleo. Quien le contrata es la parte con la que acordó hacer ese trabajo; puede ser quien le emplea, un cliente o una empresa intermediaria. El lugar efectivo de trabajo es donde usted hizo el trabajo, aunque sea de otra organización. Si una empresa le contrató y le envió a trabajar a otro lugar, piense en ese lugar para las preguntas de ubicación y actividad; para contratación, horario, pago y afiliación piense en el mismo trabajo y en el acuerdo con quien le contrató. Para el horario, interesa si lo fijó esa parte, incluso si se lo comunicó a través de otra.

**Regla de referencia ratificada para R0 (PP-01):** aplicar F2 a cada trabajo antes de comparar sus horas en Ecuador dentro de la ventana. El desempate es secuencial y se aplica solo entre las alternativas aún empatadas: última jornada efectivamente trabajada, inicio más temprano de la relación, orden de recuerdo de la lista inicial. Si una comparación no puede distinguirlas, se pasa al siguiente criterio. Se estima mentalmente; no se registran fechas, horas acumuladas, orden de recuerdo, estado laboral actual ni pluriempleo. Ejemplo visible: «Si una empresa de limpieza le contrató para trabajar en un hospital, para actividad piense en salud; para facturas, horario, pago y afiliación piense en el acuerdo por ese trabajo, no en otro empleo ni en una afiliación ajena a él». Si el lugar es remoto, la actividad es la de la unidad donde presta el trabajo a distancia, no la del hogar por el solo hecho de trabajar desde allí. Si no puede reconocer la actividad, Q4 permite NS.

## 3. Preguntas sustantivas

**Ayuda visible persistente:** «Responda solo por el trabajo que eligió. Puede pasar de largo cualquier pregunta. Use “No sé” si no conoce o no recuerda la respuesta, y “Prefiero no responder” si prefiere guardársela, cuando esas opciones aparezcan. No hace falta consultar documentos».

Períodos usados en fichas: **H**, situación habitual en la parte de los últimos 12 meses en que hizo ese trabajo; **L**, lugar efectivo durante la mayor parte del tiempo de ese trabajo en dicha ventana; **U**, hoy si continúa, al terminar si terminó; **T**, toda la relación, desde el inicio hasta U. En cada bloque se muestra el recordatorio correspondiente («En ese trabajo…», «en esos 12 meses…» o «desde que empezó…»). **G** = visible siempre tras elegibilidad si se alcanza su posición. Una opción por ítem, salvo Q14; NS y PNR se muestran tal como aparecen en la ayuda; NA se muestra como «No aplica» solo donde se especifica. **En blanco** no es una opción codificada: produce OM si el ítem aplicable se presentó y se envía.

| ID → variable | Pregunta visible | Opciones visibles → códigos | Período; presentación; validación | Justificación |
|---|---|---|---|---|
| Q1 → V17 | «En ese trabajo, ¿en qué tipo de lugar trabajó la mayor parte del tiempo?» | «De forma presencial, en un mismo lugar de trabajo» `fixed_site`; «A distancia o en teletrabajo» `remote`; «De forma presencial, desplazándome entre lugares como parte del trabajo» `itinerant`; «De forma presencial, sin un lugar habitual y sin recorrer lugares como parte del trabajo» `no_fixed_site`; PNR. | L; G. Si combina formas, elegir la de mayor tiempo; si empatan y se distinguen, la más reciente entre ellas; si no puede decidir, dejar en blanco. No admite NS ni NA. | Controla profundidad geográfica sin preguntar dirección. |
| Q2 → V02 | «Si desea indicarlo, ¿en qué provincia hizo ese trabajo la mayor parte del tiempo?» | Provincias regulares de la versión del catálogo; «Varias provincias» `multi_province` si Q1 fue varios lugares o sin lugar habitual y no hay una principal; «Zona especial o sin provincia definida» `special_or_undetermined`; NS; PNR. | L; salvo Q1 = PNR. Código regular seleccionable, como texto; opción especial no es un código territorial. Si remoto: «Piense en dónde estaba físicamente al trabajar. Si eso le incomoda, puede dejar la pregunta en blanco». No se pregunta domicilio. | PI-5 y derivación regional; provincia remota puede aproximar la del domicilio. |
| Q3 → V16 | «Si desea indicarlo, ¿en qué cantón estaba ese lugar fijo de trabajo?» | Cantones regulares de la provincia elegida; NS; PNR. Ayuda: «Si conoce el nombre de una ciudad que es cabecera cantonal, puede usarlo para encontrar su cantón». | L; solo Q1 `fixed_site` y Q2 provincia regular. Verificar pertenencia por código padre y versión. La búsqueda auxiliar solo conduce al cantón; no integra consultas ni alias al corpus. | PI-5 territorial excepcional; no añade ciudad ni otra ubicación precisa. |
| Q4 → V03 | «¿A qué se dedicaba principalmente el lugar donde hacía ese trabajo?» | Una categoría de §4; NS; PNR. Usar la ayuda de §4 para varios lugares o actividades. | H; G. Solo `act_g01`–`act_g12`; no clasificar por nombre, dueño, régimen ni registro. | Contexto económico declarado para PI-2. |
| Q5 → V04 | «¿Cómo describiría el acuerdo con el que hacía ese trabajo la mayor parte del tiempo?» | «Práctica o pasantía pagada» `paid_internship`; «Me contrataron como empleado o empleada» `dependent_contract`; «Acordé prestar servicios con factura» `invoiced_services`; «Solo un acuerdo de palabra, si ninguna de las anteriores describe mi acuerdo» `verbal_agreement`; «Otro tipo de acuerdo» `other`; NS; PNR. | H; G. Elegir la primera opción que describa cómo se pactó el trabajo en ese período; si no sabe cuál corresponde, NS. La facturación efectiva se pregunta aparte; no inferir modalidad por escritura, horario o nómina. Categorización candidata a revisión. | PI-2/PI-3, HE-1/HE-4; distingue pasantías pagadas para SA-02. |
| Q6 → V10 | «En ese trabajo, ¿usted le entregaba facturas por su trabajo a quien le contrató?» | Sí `yes`; No `no`; NS; PNR. | H; G. Se refiere a facturas propias por ese trabajo, no a un comprobante recibido; no se exige consistencia con Q5. | Componente de CD-1 y CD-2. |
| Q7 → V11 | «En ese trabajo, ¿quien le contrató decidía su horario, directamente o mediante alguien que se lo comunicaba por su cuenta?» | «Sí, decidía el horario» `yes`; «En parte: esa parte fijaba algunos horarios y yo decidía los demás» `partial`; «No, esa parte no fijaba el horario» `no`; NS; PNR. | H; G. No atribuir automáticamente a quien contrata un horario que el lugar de trabajo fijaba por su propia cuenta. | Indicador declarado (PP-06), sin calificar subordinación. |
| Q8 → V07 | «Desde que empezó ese trabajo hasta hoy, si sigue, o hasta que terminó, ¿cuánto duró en total?» | «Menos de 6 meses» `b1`; «De 6 a 12 meses, incluidos» `b2`; «Más de 12 meses y hasta 3 años» `b3`; «Más de 3 y hasta 5 años» `b4`; «Más de 5 años» `b5`; NS; PNR. | T; G. No truncar a 12 meses ni guardar duración exacta. | Exposición en HE-2; ítem fáctico en HE-4. |
| Q9 → V08 | «En ese trabajo, ¿cuántas horas trabajaba normalmente en una semana?» | «Menos de 20» `h_lt20`; «Desde 20 y menos de 40» `h20_39`; «Exactamente 40» `h40`; «Más de 40 y hasta 48» `h41_48`; «Más de 48» `h_gt48`; «Variaba tanto que no había una semana habitual» `variable`; NS; PNR. | H; G. Las etiquetas de bandas enteras se expresan mediante límites para admitir medias horas sin mover 40 ni 48. `variable` requiere variación conocida; NS si no recuerda o no sabe. Sin NA. | Contexto de PI-2 y componente de CD-2 (40 h o más); ítem fáctico HE-4. |
| Q10 → V05 | «Por ese trabajo, ¿está afiliado o afiliada al IESS si todavía sigue allí, o lo estaba justo al terminar si ese trabajo ya terminó?» | Sí `yes`; No `no`; NS; PNR. | U; G. «No cuente una afiliación por otro trabajo, por cuenta propia o como familiar si no era por este trabajo». Sin NA; no deducir de descuentos ni de Q11a. | Último estado declarado E1, resultado principal. |
| Q11a → V06a | «Desde que empezó ese trabajo, ¿estuvo afiliado o afiliada al IESS por ese trabajo en algún momento?» | Sí `yes`; No `no`; NS; PNR. | T hasta U; G para cualquier respuesta o blanco en Q10. No deducir de Q10. | E2 y filtro propio de trayectoria; preserva afiliaciones previas con E1 verdadero. |
| Q11b → V06b | «¿La primera afiliación al IESS por ese trabajo empezó desde que comenzó a trabajar o después?» | «Desde que empecé ese trabajo» `from_start`; «Después de empezar ese trabajo» `after_start`; NS; PNR. | T; solo Q11a Sí. Se refiere al primer inicio, no a una reactivación ni a un primer descuento. | E3; separación de inicio e interrupción. |
| Q11c → V06c | «Después de empezar a estar afiliado o afiliada por ese trabajo, ¿hubo algún tiempo en que siguió trabajando allí pero dejó de estar afiliado o afiliada?» | Sí `yes`; No `no`; NS; PNR. «Marque Sí si dejó de estar afiliado mientras seguía en ese trabajo, aunque no volviera a estar afiliado por ese trabajo. No cuente un cambio que ocurrió solo después de terminarlo». | T; solo Q11a Sí, independientemente de Q11b. No contar el tiempo anterior a la primera afiliación ni el posterior al fin del trabajo. | E4; permite coexistencia con E3 para CD-4. |
| Q12 → V09 | «En un mes habitual de ese trabajo, ¿en qué rango estaba su pago antes de descuentos?» | Bandas USD de §5; NS; PNR. | H; G. Solo un código de banda, nunca importe, periodicidad de cobro ni fórmula individual. | Contexto de nivel de pago para PI-2 (D-28). |
| Q13 → V12 | «Piense en los pagos acordados de ese trabajo cuyo plazo venció en los últimos 12 meses. De esos pagos, ¿con qué frecuencia no le pagaron a tiempo?» | «Nunca» `never`; «Algunas veces, menos de la mitad» `occasional`; «La mitad de las veces o más, pero no todas» `frequent`; «Todas las veces» `always`; «No aplica: ningún pago de ese trabajo venció en esos 12 meses» NA; NS; PNR. | Ventana de vencimientos; G. Usar la ayuda de pagos a continuación. Si no sabe si venció algún pago o no puede estimar la frecuencia, NS. | Agrupación descriptiva G12 para HE-3, sin pedir fechas. |
| Q14 → V13 | «¿Qué descuentos vio en los pagos de ese trabajo? Puede elegir más de uno si corresponde». | «Aporte al IESS o a la seguridad social» `ss_contribution`; «Otros descuentos que me explicaron» `other_explained`; «Otros descuentos que no me explicaron» `other_unexplained`; «Ningún descuento» `none`; NS; PNR. | H; G. Usar la ayuda de descuentos a continuación. Solo 1–3 códigos diferentes del primer grupo o una opción excluyente (`none`, NS, PNR); una mezcla excluyente es inválida. Sin NA. | CD-5 para calidad; un descuento no verifica afiliación. |
| Q15.01 → V14_01 | «En ese trabajo, ¿las condiciones que le comunicaron o acordaron con usted incluían días de vacaciones en los que seguiría recibiendo su pago?» | «Sí, incluían vacaciones pagadas» `receives`; «No, no incluían vacaciones pagadas» `not_receives`; «No aplica a mi situación» NA; NS; PNR. | H; G. Usar la ayuda de vacaciones a continuación. Mide si se conocía que el beneficio estaba contemplado, aunque no se usara. Sujeto a revisión laboral, jurídica y cognitiva. | OG: vacaciones pagadas declaradas como condición del trabajo. HE-4/T-11: comprensión y distinción entre desconocimiento y no aplicabilidad. |

**Ayuda Q13:** «Cuente cada pago de ese trabajo cuyo plazo acordado ya pasó dentro de esos 12 meses, incluso si era un solo pago. Un pago no llegó a tiempo si llegó tarde o todavía se lo deben. Si el único pago que venció llegó tarde o se lo deben, marque “Todas las veces”. Si no venció ningún pago, marque “No aplica”. Aunque no haya recibido nada, si sabe que vencieron pagos y todos siguen pendientes, marque “Todas las veces”».

**Ayuda Q14:** «Marque “Ningún descuento” solo si sabe, por los pagos que recibió, que no le descontaron. Si no recibió pagos o no pudo saber si hubo descuentos, puede marcar “No sé” o dejar la pregunta en blanco».

**Ayuda Q15.01:** «Use “No aplica” solo si sabe que su acuerdo era para entregar una tarea puntual por un precio único y no había períodos de trabajo y descanso a los que referir esta pregunta. El solo hecho de cobrar por tarea, llevar poco tiempo o haber terminado no significa que no aplique. En las demás situaciones, si sabía que el trabajo incluía vacaciones pagadas, marque “Sí” aunque no las haya tomado. Si sabía que no las incluía, marque “No”. Si no sabe si estaban incluidas, marque “No sé”. No cuente feriados, descansos semanales ni dinero recibido al terminar el trabajo como vacaciones pagadas». NA es una opción declarada; no se infiere de Q5, de la duración ni de no haber tomado vacaciones.

**Lista V14 de diseño:** solo V14_01, con marginal nacional por ítem (T-01) y estados para PI-4/HE-4/T-11. No incluye décimos, utilidades, fondos de reserva, licencias ni pagos de salida: incorporar cada uno exigiría una necesidad diferenciada, revisión de equivalencias por régimen y trazabilidad propia. Q15.01 describe si el beneficio estaba contemplado según las condiciones comunicadas o acordadas; no mide uso, derecho, exigibilidad ni cumplimiento. Si la revisión laboral, jurídica y cognitiva no logra una interpretación comparable en los regímenes incluidos, el ítem se revisa o se retira antes del congelamiento, con nueva versión.

## 4. Opciones visibles de actividad (Q4)

Los 12 grupos son la agrupación propia de THEMIS sobre la CIIU 4.1 V2 (diccionario §11.2); se conservan los códigos, no el texto visible. No se muestra un listado de empleadores, establecimientos ni actividades registradas.

**Ayuda Q4:** «Si hizo ese trabajo en varios lugares, piense en el lugar de Ecuador donde pasó más horas de ese trabajo en los últimos 12 meses. Si hay un empate, elija el último lugar donde trabajó entre los empatados. Si ese lugar tenía varias actividades, elija a qué se dedicaba principalmente el lugar, aunque usted hiciera otra tarea. Si no puede distinguir el lugar o su actividad principal, puede marcar “No sé”». Se usa la actividad declarada de ese lugar, sin consultar ni inferir la actividad registrada de ninguna entidad.

| Código | Etiqueta visible |
|---|---|
| `act_g01` | Agricultura, cría de animales, actividades forestales o pesca |
| `act_g02` | Minas y canteras; fábricas; electricidad, gas, agua, saneamiento o manejo de residuos |
| `act_g03` | Construcción |
| `act_g04` | Comercio o reparación de vehículos |
| `act_g05` | Transporte, almacenamiento, información o comunicaciones |
| `act_g06` | Alojamiento o servicio de comidas |
| `act_g07` | Finanzas, seguros, bienes raíces, servicios profesionales o técnicos, investigación o servicios de oficina y apoyo |
| `act_g08` | Administración pública, defensa o administración de la seguridad social |
| `act_g09` | Enseñanza |
| `act_g10` | Salud o asistencia social |
| `act_g11` | Un hogar que contrata a alguien para trabajar allí o un hogar que produce para su propio uso sin una actividad principal diferenciada |
| `act_g12` | Arte, entretenimiento, recreación, otros servicios u organismos internacionales |

`act_g11` es una actividad declarada, útil para evaluar riesgo de divulgación. No identifica una categoría jurídica, régimen o modalidad. Un lugar público de enseñanza o salud se clasifica por su actividad, no automáticamente en administración pública.

## 5. Remuneración: monto, período y definición (Q12)

**Ayuda visible propuesta:** «Cuente lo que normalmente ganaba en ese trabajo antes de que le resten aportes, impuestos u otros descuentos. Incluya la parte regular del pago por su trabajo, aunque cambie algo de un mes a otro. No sume lo de otros trabajos, devoluciones de gastos ni pagos extraordinarios como liquidaciones, décimos o utilidades. Si le pagaban por semana, por quincena o por tarea, piense en el total equivalente a un mes habitual: dos quincenas, unas cuatro semanas y un tercio, o las tareas que normalmente hacía en un mes. Si no puede estimar ese mes o solo recuerda lo que le quedaba después de descuentos, marque “No sé” si lo desea. Marque solo el rango».

| Código | Múltiplo exacto D-28 | Etiqueta visible R0 (USD) |
|---|---|---|
| `p1` | Menos de 1 | Menos de USD 482 |
| `p2` | Desde 1 y menos de 1,5 | Desde USD 482 y menos de USD 723 |
| `p3` | Desde 1,5 y menos de 2 | Desde USD 723 y menos de USD 964 |
| `p4` | Desde 2 y menos de 3 | Desde USD 964 y menos de USD 1 446 |
| `p5` | 3 o más | USD 1 446 o más |

También NS y PNR. Se propone **pago bruto ordinario declarado**, incluido el componente variable regular si puede estimarse; no pago líquido ni costo total para quien contrata. El período es **un mes habitual** dentro de H; la frecuencia de cobro solo sirve para la estimación mental y no se captura. La revisión experta debe decidir el tratamiento comparable de facturas (impuestos trasladados, insumos, gastos), comisiones, pagos en especie, prorrateos y pagos no periódicos. No se imputa importe cero ni una banda cuando no hay equivalencia defendible.

Fuente verificada en MNE-06 §11.3: Acuerdo Ministerial MDT-2025-195, USD 482 desde el 1 de enero de 2026; copia local con huella cotejada. Publicación en Registro Oficial pendiente de verificación. **Solo referencia de diseño**. Antes de congelar R1: verificar y ratificar año/valor oficiales, recalcular límites exactos, versionar y definir comparabilidad entre versiones. Una banda inferior al SBU no identifica infracción ni ajusta por jornada.

## 6. Saltos, revisión y envío (PP-11)

| Origen | Condición y siguiente paso |
|---|---|
| C1 → F1 → F2 | Solo aceptación, Sí y Sí, respectivamente. Las demás salidas no habilitan el bloque sustantivo. |
| Guía → Q1 | Guía disponible para consulta; sin respuesta adicional. |
| Q1 | PNR → Q4 (Q2 y Q3 son SE); cualquier otro caso, incluido blanco → Q2. |
| Q2 | Q1 `fixed_site` y provincia regular → Q3; en los demás casos → Q4 (Q3 es SE). Q3 → Q4. |
| Q4 a Q10 | Orden numérico (Q4a está ausente); Q10 → Q11a para Sí, No, NS, PNR o blanco. El salto que el borrador anterior vinculaba a Q10 queda sustituido por el filtro de trayectoria Q11a. |
| Q11a | Sí → Q11b → Q11c → Q12; No, NS, PNR o blanco → Q12 (Q11b/c SE). |
| Q12 a Q15.01 | Orden numérico; después, revisión y cierre. |
| Desde la guía o cualquier ítem habilitado | Continuar, volver a revisar, «Terminar y enviar lo respondido» o «Salir sin enviar». El cierre normal también pasa por una confirmación explícita «Enviar respuestas». |

Si se cambia Q2, invalidar cualquier elección previa de Q3; si cambia Q1, invalidar toda respuesta dependiente que deje de estar habilitada o válida (por ejemplo `multi_province`), y borrar Q3 si deja de ser aplicable. Si Q11a deja de ser Sí, eliminar selecciones anteriores de Q11b/c; si se habilitan de nuevo, quedan sin selección. Al confirmar, clasificar con los filtros vigentes: SE prevalece al quedar excluido; en rama aplicable, presentado y en blanco = OM, no alcanzado = AB. Se aplica al recorrido de la rama vigente: un ítem que vuelve a habilitarse y no se presenta otra vez queda AB; si se presenta otra vez en blanco, OM. Un resumen de revisión no simula la presentación de ítems no alcanzados. RL-04 rechaza valores incompatibles que lleguen en un envío.

**Envío explícito ratificado para R0 (PP-11):** confirmar es el único acto que solicita guardar. La confirmación informa que un envío admitido puede guardarse con todas, algunas o ninguna respuesta sustantiva. Antes de confirmar, volver permite seguir; salir o cerrar no crea fila científica ni estados por ítem. Tras confirmar, solo un resultado comprobado permite afirmar si se guardó o se rechazó; un resultado incierto no demuestra ninguna de las dos cosas. Si procede reintentar el mismo envío confirmado, se usa su misma K02 (RL-07), no un envío lógico nuevo. Si todos los ítems aplicables quedaron NS, PNR, OM o AB y el envío se admite, se conserva según RL-05. El diccionario distingue:

| Estado | Asignación |
|---|---|
| NS | Eligió «No sé», donde existe (no en Q1). |
| PNR | Eligió «Prefiero no responder»; distinto de no avanzar o de rechazar C1. |
| OM | Ítem aplicable presentado y dejado en blanco en un envío explícito. |
| AB | Ítem aplicable no alcanzado en un envío explícito anticipado. No se crea en un abandono sin envío. |
| NA | Eligió «No aplica» en Q13 o Q15.01. |
| SE | El filtro de la rama vigente excluye el ítem, incluso cuando un filtro no alcanzado no cumple la condición positiva (diccionario §4.1). |

El cierre y los mensajes de resultado están en el [consentimiento](MNEMOSYNE-CONSENT-S0-v0.1.md). El diseño excluye identificadores directos, texto libre de respuestas, adjuntos, cuentas, edad fuera del filtro, género, tamaño del lugar, M02 y otras marcas temporales por respuesta. S0 no tiene Q4a, selector ni variables de organización.

## 7. Presentación y duración

Objetivo RNF-21: lenguaje claro, navegación móvil y por teclado, lectura por tecnologías de asistencia, etiquetas y errores perceptibles sin depender de color, estado de foco al cambiar bloque y opciones NS/PNR tan visibles como las demás. No imponer cronómetro ni exigir mantener activas ramas opcionales.

Máximo: C1, dos filtros y **17 ítems sustantivos** incluido Q15.01, más la guía y el cierre. Estimación de escritorio: leer información (1½–2 min), filtros y elección mental (1–1½), territorio y actividad (1–1½), contratación/jornada/afiliación (2–3), pagos/beneficio y cierre (1½–2): **aprox. 7–10 min** en ruta completa; omitir cantón o trayectoria reduce el tiempo. No es medición. Confirmar comprensión, carga de nómina, búsqueda territorial y duración en CP-10/CP-15.

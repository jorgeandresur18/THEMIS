# THEMIS — Auditoría de usabilidad del cuestionario (S0 v0.2 y S1)

**Estado:** PROPUESTA, sin aprobar. Ninguna mejora de redacción se ha aplicado. Surge del recorrido del responsable en Edge sobre el formulario S1 con PostgreSQL (024-F.18, 23-12-2026). Solo R0/S0 y datos sintéticos.

**Alcance.**

- No modifica el [cuestionario S0](MNEMOSYNE-QUESTIONNAIRE-S0-v0.1.md), el [complemento v0.2](MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md), el [consentimiento](MNEMOSYNE-CONSENT-S0-v0.1.md), `SYN-INSTR-S1-v0.1` ni sus categorías estadísticas. Las huellas no cambian.
- Amplía, sin sustituirlas, las [propuestas de simplificación de S0](MNEMOSYNE-S0-WORDING-SIMPLIFICATION-PROPOSALS.md) del 18-12-2026. Sus condiciones (§1 de ese documento) siguen vigentes.
- Único cambio aplicado: la corrección de presentación de UX-01 (§2).

## 1. Niveles de cambio

Cada propuesta se clasifica según lo que exige para adoptarse:

| Nivel | Qué cambia | Qué exige |
|---|---|---|
| **P: presentación** | Diseño, disposición, mostrar u ocultar un texto aprobado sin cambiar sus palabras, términos de búsqueda que no se muestran como opción ni se envían, y textos de interfaz que no son del instrumento | Prueba en navegador y de accesibilidad. Se puede hacer dentro de HER-10b o de un incremento de interfaz. Si reduce la exposición de una ayuda que fija límites, también CP-10 |
| **T: texto visible** | Palabras que la persona lee en una pregunta, una opción o una ayuda aprobadas. Códigos, estados, saltos y períodos no cambian | Nueva versión del texto, en un documento nuevo, sin editar los documentos con huella. Revisión cognitiva (CP-10) y metodológica, y revisión jurídica o laboral si toca afiliación, acuerdos, pagos o vacaciones. Antes hay que decidir cómo se versiona el texto visible, porque la huella SYN-FP-2 no lo cubre |
| **T-b: texto borrador de S1** | Textos de Q16, que todavía son el borrador del diseño HER-07 §6.1, sin validación cognitiva | Actualizar el diseño §6.1 y pasar CP-10. No exige una versión nueva del instrumento |
| **C: consentimiento** | La hoja de información o la pregunta de consentimiento | Nueva versión del consentimiento, con revisión jurídica y ética |
| **I: instrumento** | Códigos, categorías, estados, saltos o períodos; preguntas nuevas o retiradas | Nueva versión del instrumento y del diccionario, con huella nueva, oráculos regenerados y revisión del análisis y del control de divulgación |

## 2. Observaciones funcionales del recorrido

| ID | Observación | Verificación | Nivel | Estado |
|---|---|---|---|---|
| UX-01 | El desplegable de actividades tapa los botones de navegación | Sonda de Edge 159 sin interfaz (CDP) en Q4: a 1280×900, la lista abierta llegaba a 1 032 px y tapaba «Continuar», «Volver» y «Dejar en blanco». A 320 px no tapaba nada | P | **Corregido** en `prototype.module.css`: la lista ocupa su lugar en el flujo de la página y empuja los botones hacia abajo. Afecta también al combobox de S0 (Q2, Q3 y Q4), sin cambiar textos ni códigos. Resultado en §7 |
| UX-02 | ¿El selector encuentra las organizaciones del catálogo? | Sí, en §3 | P | Funciona. Hay mejoras de presentación en §3.2 |
| UX-03 | La lista de actividades es corta y poco intuitiva | §4 | P, T, I | Propuesta |
| UX-04 | Demasiado texto y preguntas complejas | §5 y §6 | P, T, C | Propuesta |
| UX-05 | **El consentimiento no describe Q16** (hallazgo nuevo de la auditoría) | S1 reutiliza `SYN-CONSENT-S0-v0.1`. Su §1 dice: «El cuestionario no pide nombres de personas, empresas o lugares de trabajo, cédula, RUC…». Q16 pide buscar la organización por su nombre o su identificador, y envía su tipo y su actividad registrada. La lista de temas del primer párrafo tampoco menciona a la organización empleadora | C | **Abierto.** Es aceptable en R0/S0 porque los datos son sintéticos. Antes de usar S1 con personas, incluido CP-10, hace falta una hoja de información propia de S1 (§5.1) |

## 3. Selector de organizaciones (UX-02)

### 3.1 Comprobación

Sonda en Edge 159 sin interfaz, con un perfil desechable, solo contra `127.0.0.1:13250` (instantánea `SYN-UED-SEL-1.0.0`, 191 entradas sintéticas, 179 activas):

| Comprobación | Resultado |
|---|---|
| Descarga | Una petición `GET` por carga de página, sin `Cookie` ni `Referer` |
| Huella | Se verifica antes de interpretar el contenido. Con la huella correcta, el buscador aparece. Con un carácter alterado en la respuesta, el selector queda sin listado y ofrece las demás rutas (fallo cerrado, §7) |
| Búsqueda local | Ninguna petición de red mientras se escribe |
| Casos sintéticos | «gobierno autónomo»: 5 resultados. `SYN1000000171`: 1, con su nombre comercial. «páramo costa»: 1, por nombre anterior. «andina volcán»: 2, marcadas «ya no está activa». «bahía litoral cía»: 1 |
| Intro (R10B-03) | Sin resultados, no hace nada. Con resultados, elige el primero (que se marca al escribir) y pide confirmación; nunca envía la pregunta |
| Confirmación (R10B-04) | Solo muestra el tipo y la actividad que se enviarán, nunca el nombre. «No, volver a buscar» devuelve el foco al buscador |
| Envío | `answers` lleva V18 = `SYN-V18-PUB`, P18 = `derived`, V20 = `act_g10` y PAR = `derived`. Sin nombre ni identificador |
| Almacenamiento | `localStorage`, `sessionStorage`, IndexedDB y cookies vacíos; ningún *service worker* |
| 320 px | Sin desplazamiento horizontal; la lista mide 262 px |

### 3.2 Por qué puede parecer que no encuentra

El listado es **sintético**: 191 nombres inventados. Todos llevan «SINTÉTICA» y casi todos combinan una forma («CONSTRUCTORA», «CONSULTORA», «INDUSTRIAL»…) con nombres de lugar («BAHÍA», «CEIBO», «CÓNDOR»…). Por eso:

- las búsquedas de nombres reales o genéricos («banco», «ministerio», «municipio», «hospital», «escuela», «GAD») no devuelven nada. Es lo esperado, pero se parece a un fallo;
- con menos de 3 caracteres no hay resultados (mínimo de diseño);
- el identificador solo se encuentra completo y sin separadores (`SYN1000000171`). Con guion, o sin el prefijo `SYN`, no se encuentra (R10B-08);
- las palabras frecuentes («constructora», «s.a.», «sintetica») llegan al tope de 20 resultados, y **la interfaz no avisa** de que hay más.

| ID | Propuesta | Nivel |
|---|---|---|
| UX-02-a | Cuando se llega al tope, avisar: «Se muestran los 20 primeros resultados. Escriba más palabras para encontrar la suya» | P. **Aplicado en 024-F.19** |
| UX-02-b | Tolerar separadores y espacios en el identificador (R10B-08, ya registrado para la auditoría integral) | P. **Aplicado en 024-F.19.** Un identificador sin el prefijo `SYN` sigue sin encontrarse |
| UX-02-c | Solo en el modo sintético: una línea de prueba con dos o tres palabras que sí existen en el listado. No debe llegar a R1 | P. **Aplicado en 024-F.19** con «andina volcán», «gobierno autónomo» y `SYN-1000000171`. «constructora andina» no sirve: la búsqueda compara la frase completa, no palabra por palabra |

## 4. Actividad económica (UX-03)

### 4.1 Diagnóstico

1. **Q4 pregunta la actividad del lugar, no la ocupación.** La distinción ya está en la ayuda («aunque usted hiciera otra tarea»), pero en la última de cinco oraciones. Un contador de un hospital puede marcar «Finanzas» en lugar de «Salud».
2. **Las etiquetas agrupan las secciones CIIU 4.1 sin ejemplos.** `act_g02` y `act_g07` reúnen cuatro secciones cada una, en etiquetas de 13 y 16 palabras. Hay casos frecuentes y poco intuitivos que el listado no anticipa (clasificación pendiente de verificación contra la CIIU 4.1 del INEC):
   - farmacia, ferretería o gasolinera → comercio (`act_g04`), no salud ni industria;
   - veterinaria, agencia de viajes o alquiler de vehículos → `act_g07`;
   - reparación de celulares o computadoras, iglesias, sindicatos y funerarias → `act_g12`;
   - una escuela o un hospital públicos → enseñanza o salud, no administración pública. La actividad no depende del dueño (cuestionario §4: «no clasificar por nombre, dueño, régimen ni registro»).
3. **Los términos de búsqueda son pocos** (de 4 a 12 por grupo). No se muestran.
4. **Riesgo de los ejemplos:** en Q4 cuenta el lugar donde se trabajó. Si una empresa de limpieza o de seguridad le envió a un hospital, la respuesta es «Salud» (guía, último párrafo). Por eso **no** se proponen «limpieza», «guardianía» ni «tercerizadora» como ejemplos visibles ni como términos de búsqueda.

### 4.2 Propuesta por grupo

Los códigos y la correspondencia con las secciones CIIU (A a U) no cambian. «Etiqueta corta» y «Ejemplos» se mostrarían en la opción (nivel T). Los «términos de búsqueda añadidos» solo ayudan a encontrarla y no se envían (nivel P).

| Código | Secciones | Etiqueta vigente | Etiqueta corta propuesta | Ejemplos visibles | Términos de búsqueda añadidos |
|---|---|---|---|---|---|
| `act_g01` | A | Agricultura, cría de animales, actividades forestales o pesca | Campo, animales, bosque o pesca | finca, hacienda, bananera, florícola, camaronera, pesca | cacaotera, palmicultora, avícola, granja, criadero, tala, vivero, pescador |
| `act_g02` | B, C, D, E | Minas y canteras; fábricas; electricidad, gas, agua, saneamiento o manejo de residuos | Minas, petróleo, fábricas, energía, agua o basura | mina, pozo petrolero, fábrica, hidroeléctrica, recolección de basura | embotelladora, imprenta, aserradero, refinería, ensambladora, alcantarillado |
| `act_g03` | F | Construcción | Construcción | obra, edificio, carretera, albañilería | instalación eléctrica en obra, plomería de obra, pintura de edificios |
| `act_g04` | G | Comercio o reparación de vehículos | Venta de productos o arreglo de vehículos | tienda, supermercado, mercado, farmacia, ferretería, gasolinera, taller mecánico | bazar, almacén, abarrotes, minimarket, papelería, concesionaria, vulcanizadora, venta ambulante, despensa |
| `act_g05` | H, J | Transporte, almacenamiento, información o comunicaciones | Transporte, bodegas, comunicaciones o informática | bus, taxi, camión, puerto, correo, radio, televisión, empresa de software | cooperativa de transporte, carga pesada, transporte escolar, aerolínea, editorial, telefonía, proveedor de internet, cine |
| `act_g06` | I | Alojamiento o servicio de comidas | Hoteles, restaurantes y comida | hotel, hostal, restaurante, cafetería, comedor | picantería, asadero, bar, cevichería, chifa, pizzería |
| `act_g07` | K, L, M, N | Finanzas, seguros, bienes raíces, servicios profesionales o técnicos, investigación o servicios de oficina y apoyo | Bancos, seguros, bienes raíces, oficinas profesionales o servicios para empresas | banco, cooperativa de ahorro y crédito, aseguradora, inmobiliaria, estudio jurídico, contadora, consultora, veterinaria, agencia de viajes | notaría (pendiente de verificación), arquitectura, auditoría, investigación de mercado, alquiler de vehículos |
| `act_g08` | O | Administración pública, defensa o administración de la seguridad social | Gobierno, Policía o Fuerzas Armadas | ministerio, municipio, prefectura, junta parroquial, Policía, Fuerzas Armadas | GAD, alcaldía, gobernación, registro civil, asamblea, juzgado (pendiente de verificación), cuartel |
| `act_g09` | P | Enseñanza | Enseñanza | escuela, colegio, universidad, instituto, academia | unidad educativa, centro de idiomas, escuela de conducción, centro de capacitación, preuniversitario |
| `act_g10` | Q | Salud o asistencia social | Salud o cuidado de personas | hospital, clínica, centro de salud, consultorio, laboratorio clínico, guardería, asilo | dentista, odontología, rehabilitación, centro gerontológico, CIBV, dispensario |
| `act_g11` | T | Un hogar que contrata a alguien para trabajar allí o un hogar que produce para su propio uso sin una actividad principal diferenciada | Una casa particular, contratado por la familia | trabajo doméstico, niñera, cuidado de una persona en su casa, chofer o jardinero de una familia | empleada doméstica, empleada del hogar, cuidadora a domicilio contratada por la familia |
| `act_g12` | R, S, U | Arte, entretenimiento, recreación, otros servicios u organismos internacionales | Arte, deporte, diversión, belleza y otros servicios | gimnasio, club deportivo, peluquería, lavandería, reparación de celulares, iglesia, sindicato, embajada | barbería, spa, funeraria, casino, museo, asociación gremial, organismo internacional |

**Términos descartados en 024-F.19 por ambigüedad entre grupos** (criterio propio, pendiente de confirmar con la verificación CIIU). No deben añadirse:

| Término | Por qué |
|---|---|
| empacadora | El empaque de fruta en la finca es agrícola; el procesamiento y empaque de camarón o pescado es manufactura |
| procesadora | También «procesadora de datos», que es información |
| maquila | Término informal, sin una actividad definida |
| bodega | En el habla común también es un almacén o una tienda (comercio) |
| aplicación | Puede ser software, transporte o reparto |
| agencia de empleo | Quien fue enviado por una agencia debe elegir la actividad del lugar donde trabajó, como en la guía |
| IESS | Además de la seguridad social, administra hospitales: una enfermera de un hospital del IESS debe elegir «Salud» |
| urbanización | Puede ser construcción, bienes raíces o una vivienda |
| heladería, panadería | Pueden ser fabricación, comercio o servicio de comidas |
| óptica | Puede ser comercio o servicio de salud |
| sastrería | Confección (manufactura) o arreglo de ropa (otros servicios) |

**Cine:** la proyección de películas es información y comunicaciones (sección J), así que pasa de `act_g12` a `act_g05`. Pendiente de confirmar con la verificación CIIU.

**Condiciones:**

1. Verificar cada ejemplo y cada término contra la CIIU 4.1 del INEC, con los criterios del diccionario §11.2. Los marcados «pendiente de verificación» no se aplican sin esa comprobación.
2. Mantener la regla vigente de `search.ts`: ninguna palabra ambigua entre grupos. Por ejemplo, «panadería» sin más puede ser fabricación, comercio o servicio de comidas, así que solo entra con un calificativo.
3. Términos de búsqueda (P): se pueden aplicar en el prototipo, con su prueba de no ambigüedad, una vez verificados.
4. Etiquetas y ejemplos visibles (T): cambian lo que la persona lee y pueden mover respuestas entre grupos. Exigen CP-10, con casos de MNE-07 y casos nuevos (contador en hospital, guardia en escuela, farmacia).

### 4.3 Ocupación y actividad

| Propuesta | Nivel |
|---|---|
| Poner primero en la ayuda de Q4: «Piense en a qué se dedica el lugar, no en su oficio. Por ejemplo, si trabajó como contador en un hospital, elija "Salud o cuidado de personas"» | T |
| Repetir en Q4 la regla de la guía: «Si una empresa le envió a trabajar a otro lugar, elija la actividad de ese lugar» | T |
| Una pregunta de ocupación (oficio o tarea, CIUO) | I. **No se recomienda en R0.** Añade carga y aumenta el riesgo de reidentificación al combinarse con la provincia, la actividad y el tipo de organización. Requeriría además su propio control de divulgación |
| Más grupos de actividad, o dividir `act_g02` y `act_g07` | I. Cambia el diccionario §11.2, el análisis y los oráculos. Solo se justificaría si CP-10 muestra errores sistemáticos que los ejemplos no resuelven |

## 5. Carga de lectura (UX-04)

Recuento de palabras del texto que lee la persona en S0 v0.2:

| Bloque | Palabras |
|---|---|
| Hoja de información, párrafo de retiro y pregunta de consentimiento | 562 |
| Guía para elegir el trabajo | 312 |
| F2 con su ayuda | 127 |
| Q1 a Q15.01: preguntas y ayudas | unas 790 |
| Ayuda persistente («Responda solo por el trabajo que eligió…», 40 palabras) repetida en las 17 pantallas de preguntas | 680 |
| **Total** | **unas 2 470** |

Leer 2 470 palabras a entre 150 y 200 palabras por minuto lleva **de 12 a 16 minutos, solo de lectura**. Es una estimación general, no una medición de THEMIS. La hoja de información promete «aproximadamente de 7 a 10 minutos». Hay que medir el tiempo real en CP-10 y, según el resultado, reducir texto o corregir el tiempo anunciado (C).

Las cuatro pantallas más densas son las de Q12 (130 palabras), Q15.01 (125), Q13 (105) y Q4 (82). Sus ayudas definen límites metodológicos (HARM-01 y HARM-02), así que la simplificación no puede quitarles contenido.

### 5.1 Propuestas transversales

| ID | Propuesta | Nivel |
|---|---|---|
| UX-04-a | Ayuda persistente: mostrarla completa en la primera pregunta y, en las demás, dentro de un desplegable «¿Cómo responder?» con el mismo texto. Ahorra unas 640 palabras | P, con CP-10 |
| UX-04-b | Mostrar las ayudas largas como listas, cortando por oraciones sin cambiar palabras (F2, Q4, Q12, Q13, Q14, Q15.01) | P |
| UX-04-c | Las ayudas de Q13 y Q15.01 siguen visibles siempre: fijan cuándo se usa «No aplica» y «Todas las veces». Las de Q1, Q3, Q4, Q10, Q11c, Q12 y Q14 podrían ir en un desplegable «Más ayuda» | P, con CP-10 |
| UX-04-d | Ayuda persistente en una línea: «Puede saltar cualquier pregunta. Si no sabe, marque "No sé"; si prefiere no decirlo, "Prefiero no responder".» | T |
| UX-04-e | Hoja de información en dos capas: primero un resumen en seis puntos y, debajo, las secciones completas desplegables. El resumen no puede omitir los riesgos ni que no se garantiza el anonimato. Propuesta de resumen: (1) «Es un estudio de investigación personal sobre condiciones de trabajo. No es un trámite, una inspección ni una denuncia, y no revisa su caso.» (2) «Toma unos [tiempo medido] minutos.» (3) «Le preguntamos por un solo trabajo de los últimos 12 meses, con respuestas en categorías, como un rango de pago.» (4) «Puede saltar preguntas o salir. Solo se guarda si usted confirma el envío.» (5) «Alguien que conozca su situación podría reconocerla al combinar sus respuestas. No podemos garantizar el anonimato.» (6) «Al enviar, recibe un código para pedir que se borre su respuesta hasta [fecha].» | C |
| UX-04-f | **Hoja de información de S1** (resuelve UX-05). Añadir a los temas «el tipo y la actividad registrada de la organización para la que trabaja». Sustituir la frase sobre nombres por: «No le pedimos que escriba su nombre, cédula, dirección, teléfono ni correo. Si lo desea, puede buscar en una lista la organización para la que trabaja: la búsqueda se hace en su dispositivo y solo se envían el tipo de organización y su actividad registrada, no su nombre ni su identificador.» Revisar también el riesgo: el tipo y la actividad, combinados con la provincia, pueden hacer más reconocible la respuesta | C |
| UX-04-g | Guía para elegir el trabajo en pasos numerados (propuesta del 18-12-2026), con el orden de desempate de PP-01 intacto | T |
| UX-04-h | F2: ayuda en dos listas, «Cuenta» y «No cuenta» (propuesta del 18-12-2026) | P si solo se separa en listas; T si se reescribe |

## 6. Comparación por pregunta

Las versiones simplificadas conservan los códigos, los estados, los saltos y los períodos de referencia. Son propuestas para CP-10, no textos aprobados.

| ID | Texto vigente | Versión simplificada propuesta | Nivel | Condición o riesgo |
|---|---|---|---|---|
| C1 | «Leí o escuché la información. ¿Acepta participar en este estudio?» | Sin cambio | — | Clara |
| F1 | «¿Tiene 18 años o más?» | Sin cambio | — | Clara |
| F2 | «En los últimos 12 meses, ¿hizo en Ecuador algún trabajo para otra persona, empresa, institución u organización a cambio de un pago acordado?» | «En los últimos 12 meses, ¿trabajó en Ecuador para otra persona, empresa o institución a cambio de un pago acordado?» | T | Quitar «organización» puede excluir asociaciones u ONG: verificar en CP-10 o mantener la enumeración completa |
| Q1 | «En ese trabajo, ¿en qué tipo de lugar trabajó la mayor parte del tiempo?» Opciones: «De forma presencial, en un mismo lugar de trabajo»; «A distancia o en teletrabajo»; «De forma presencial, desplazándome entre lugares como parte del trabajo»; «De forma presencial, sin un lugar habitual y sin recorrer lugares como parte del trabajo» | «En ese trabajo, ¿dónde trabajó la mayor parte del tiempo?» Opciones: «En persona, siempre en el mismo lugar»; «A distancia o en teletrabajo»; «En persona, moviéndome entre lugares como parte del trabajo»; «En persona, pero sin un lugar habitual de trabajo». Ayuda: «Si combinó formas, elija la de más tiempo. Si empatan, la más reciente. Si no puede decidir, deje la pregunta en blanco.» | T | Q1 decide el salto a Q3. La última opción puede confundirse con la tercera: probar con los casos de MNE-07 |
| Q2 | «Si desea indicarlo, ¿en qué provincia hizo ese trabajo la mayor parte del tiempo?» | «¿En qué provincia hizo ese trabajo la mayor parte del tiempo? (Opcional)» | T | El carácter opcional, por privacidad, tiene que seguir visible |
| Q3 | «Si desea indicarlo, ¿en qué cantón estaba ese lugar fijo de trabajo?» | «¿En qué cantón estaba ese lugar de trabajo? (Opcional)». Ayuda: «Puede escribir el nombre de la ciudad principal del cantón.» | T | Conservar «fijo» si CP-10 muestra que sin él se responde por la vivienda |
| Q4 | «¿A qué se dedicaba principalmente el lugar donde hacía ese trabajo?» y una ayuda de 71 palabras | Pregunta sin cambio. Ayuda en lista: «Piense en el lugar, no en su oficio (por ejemplo, contador en un hospital: "Salud").» «Si una empresa le envió a otro lugar, elija la actividad de ese lugar.» «Si trabajó en varios lugares: el de Ecuador donde pasó más horas en los últimos 12 meses; si empatan, el último.» «Si el lugar hacía varias cosas, elija la principal.» «Si no puede saberlo, marque "No sé".» Opciones: §4.2 | T | §4 |
| Q5 | «¿Cómo describiría el acuerdo con el que hacía ese trabajo la mayor parte del tiempo?» Opción `verbal_agreement`: «Solo un acuerdo de palabra, si ninguna de las anteriores describe mi acuerdo» | «¿Qué tipo de acuerdo tenía en ese trabajo la mayor parte del tiempo? Elija la primera opción que lo describa.» Opción: «Solo un acuerdo de palabra» | T | La regla de precedencia pasa a la pregunta. Revisión jurídica |
| Q6 | «En ese trabajo, ¿usted le entregaba facturas por su trabajo a quien le contrató?» | Sin cambio | — | Clara |
| Q7 | «En ese trabajo, ¿quien le contrató decidía su horario, directamente o mediante alguien que se lo comunicaba por su cuenta?» Opción `partial`: «En parte: esa parte fijaba algunos horarios y yo decidía los demás» | «En ese trabajo, ¿quien le contrató decidía su horario? Cuente también si se lo comunicaba otra persona en su nombre.» Opción: «En parte: fijaba algunos horarios y yo decidía los demás» | T | No sugerir que cuenta el horario fijado por el lugar de trabajo |
| Q8 | «Desde que empezó ese trabajo hasta hoy, si sigue, o hasta que terminó, ¿cuánto duró en total?» | «En total, ¿cuánto tiempo ha durado ese trabajo? Si ya terminó, cuente hasta el final.» Opciones: «Menos de 6 meses»; «De 6 meses a 1 año, incluido 1 año»; «Más de 1 año, hasta 3 años»; «Más de 3 años, hasta 5 años»; «Más de 5 años» | T | Los límites (12 meses incluidos) no se mueven. Comprobar que no se trunque a 12 meses |
| Q9 | «En ese trabajo, ¿cuántas horas trabajaba normalmente en una semana?» | «¿Cuántas horas trabajaba en una semana normal?» Bandas: «De 20 a menos de 40»; «Exactamente 40»; «Más de 40, hasta 48» | T | 40 y 48 no se mueven |
| Q10 | «Por ese trabajo, ¿está afiliado o afiliada al IESS si todavía sigue allí, o lo estaba justo al terminar si ese trabajo ya terminó?» | «¿Está afiliado o afiliada al IESS por ese trabajo? Si ya terminó, responda cómo estaba justo al terminar.» | T | Resultado principal E1: revisión metodológica estricta |
| Q11a | «Desde que empezó ese trabajo, ¿estuvo afiliado o afiliada al IESS por ese trabajo en algún momento?» | Sin cambio | — | Clara |
| Q11b | «¿La primera afiliación al IESS por ese trabajo empezó desde que comenzó a trabajar o después?» | «¿Lo afiliaron al IESS por ese trabajo desde el primer día o después?» | T | «Lo afiliaron» atribuye la acción a quien contrata. Si se quiere neutralidad, mantener la vigente |
| Q11c | «Después de empezar a estar afiliado o afiliada por ese trabajo, ¿hubo algún tiempo en que siguió trabajando allí pero dejó de estar afiliado o afiliada?» | «Después de su primera afiliación por ese trabajo, ¿hubo algún tiempo en que siguió trabajando allí sin estar afiliado o afiliada?» | T | E4 y CD-4. Conservar la ayuda sobre los cambios después de terminar |
| Q12 | «En un mes habitual de ese trabajo, ¿en qué rango estaba su pago antes de descuentos?» y una ayuda de 114 palabras | «En un mes normal, ¿cuánto ganaba en ese trabajo antes de descuentos?» Ayuda en tres bloques. «Incluya: lo que normalmente ganaba por ese trabajo, aunque cambiara un poco de un mes a otro.» «No incluya: otros trabajos, devoluciones de gastos, liquidaciones, décimos ni utilidades.» «Si le pagaban por semana, quincena o tarea: calcule un mes normal (dos quincenas, unas cuatro semanas y un tercio, o las tareas de un mes).» «Si solo recuerda lo que recibía después de descuentos, puede marcar "No sé".» | T | Las cifras de los rangos no cambian. Revisión experta pendiente sobre facturas y pagos variables |
| Q13 | «Piense en los pagos acordados de ese trabajo cuyo plazo venció en los últimos 12 meses. De esos pagos, ¿con qué frecuencia no le pagaron a tiempo?» | «En los últimos 12 meses, de los pagos de ese trabajo que ya tenían que hacerle, ¿con qué frecuencia no le pagaron a tiempo?» Ayuda íntegra, en lista | T | HARM-01. La ayuda no se reduce |
| Q14 | «¿Qué descuentos vio en los pagos de ese trabajo? Puede elegir más de uno si corresponde.» | «¿Qué descuentos vio en sus pagos de ese trabajo? Puede marcar varios.» | T | Mantener «vio»: mide lo que la persona observó, no lo que supone |
| Q15.01 | «En ese trabajo, ¿las condiciones que le comunicaron o acordaron con usted incluían días de vacaciones en los que seguiría recibiendo su pago?» | «Según lo que le dijeron o acordaron, ¿ese trabajo incluía vacaciones pagadas?» Ayuda: empieza por «Vacaciones pagadas son días de descanso en los que sigue recibiendo su pago», seguida del texto vigente en lista | T | HARM-02. Revisión laboral y jurídica |
| Q16 | «¿En qué empresa, institución u organización trabaja o trabajó?» y una ayuda de 61 palabras | Pregunta: «¿Para qué empresa o institución trabaja o trabajó? (Opcional)». Ayuda: «Búsquela por su nombre o su identificador. La búsqueda se hace en su dispositivo. Solo se envían el tipo de organización y su actividad registrada.» Confirmación: «Se enviará: [tipo] · [actividad]. El nombre no se envía. Es lo que dice el listado; no lo comprobamos.» | T-b | Sin afirmaciones absolutas de privacidad (OV-07-17). Depende de UX-04-f |
| Q16, tipo declarado | «Si desea indicarlo, ¿qué tipo de organización es?» | «¿Qué tipo de organización es? (Opcional)» | T-b | Categorías de V18 sin revisión jurídica (R-H10-2) |

## 7. Evidencia de la corrección UX-01

Entorno S1 reconstruido con la corrección (`check_form.ps1 -Phase Up -Variant S1`, `failures=0`). Antes se ejecutó `Finish` sobre el entorno del recorrido del responsable, también con `failures=0`. Sonda repetida en Edge 159:

| Comprobación | Antes | Después |
|---|---|---|
| Q4 a 1280×900, lista abierta (12 opciones) | Tapaba «Continuar», «Volver» y «Dejar en blanco» | No tapa ningún botón: la lista ocupa su lugar y los botones bajan |
| Q4 a 320×640 | No tapaba nada | No tapa nada |
| Huella alterada (un carácter cambiado en la respuesta interceptada) | — | Sin buscador; siguen disponibles las 5 rutas |
| Envío completo hasta «Recibimos sus respuestas» | Admitido | Admitido, sin nombre ni identificador |

## 8. Decisiones que se piden al responsable

1. **UX-05:** autorizar la redacción de una hoja de información propia de S1 (UX-04-f), como documento nuevo, o dejar anotado que S1 no puede usarse con personas, CP-10 incluido, hasta tenerla.
2. **Presentación (P):** autorizar, dentro de HER-10b, UX-02-a y UX-02-c, y decidir si UX-02-b (R10B-08) se adelanta. UX-04-a a UX-04-c afectan también a S0 y se recomienda probarlos antes en CP-10.
3. **Actividad:** autorizar la verificación de los términos de búsqueda de §4.2 contra la CIIU 4.1 del INEC y su aplicación como términos de búsqueda (P). Las etiquetas y los ejemplos visibles (T) se reservan para una versión nueva del texto.
4. **Texto visible (T):** decidir el mecanismo de versionado del texto visible antes de adoptar ninguna redacción de §6.

## 9. Resolución del responsable (024-F.19)

El responsable aceptó las recomendaciones de la auditoría y autorizó lo siguiente:

| Punto | Resultado |
|---|---|
| Corrección CSS del desplegable (UX-01) | Consolidada |
| Aviso del límite de 20 resultados (UX-02-a) | Aplicado. `searchPage` pide 21 resultados y muestra 20: el aviso solo aparece si de verdad quedan más, no al llegar justo a 20. El lector de pantalla lo anuncia junto con el número de opciones |
| Ejemplos de búsqueda sintéticos (UX-02-c) | Aplicados. `syntheticSearchHint` solo devuelve texto con una instantánea `SYN-`, y una prueba comprueba que cada ejemplo existe en el listado |
| Identificadores con separadores (UX-02-b, R10B-08) | Aplicado. Se compara la consulta normalizada sin espacios, y UED-NORM-3 no cambia. Un identificador parcial sigue sin coincidir |
| Verificación de los términos de actividad contra la CIIU | **Aplazada por el responsable**: falta la ruta del archivo CIIU 4.1 V2 que aportó en MNE-06, y no se consultan portales. No se añade ningún término. La tabla de §4.2 se depuró de los términos ambiguos |
| Hoja de información de S1 (UX-05) | Redactada como [propuesta](MNEMOSYNE-CONSENT-S1-v0.1-PROPOSAL.md). UX-05 sigue abierto hasta que se apruebe |
| Propuesta versionada de redacción | [P-v0.1](MNEMOSYNE-S1-WORDING-PROPOSAL-v0.1.md), con la estimación de tiempo |

**Verificación en Edge 159** (entorno S1 reconstruido; `Finish`, `Down` y `Up` con `failures=0`):

- Los ejemplos sintéticos se muestran, y los tres encuentran resultados (2, 5 y 1).
- Con «sintética», el aviso del límite aparece y el lector de pantalla lo anuncia («20 opciones disponibles. Se muestran los 20 primeros resultados…»). Con «páramo costa» no aparece.
- `SYN-1000000171`, `syn 1000000171` y `SYN.1000000171` encuentran 1 resultado; `SYN-10000`, ninguno.
- Las comprobaciones de §3.1 se repitieron sin cambios: el desplegable no tapa botones; con la huella alterada no hay buscador; ninguna petición mientras se escribe; el envío no lleva el nombre ni el identificador; el almacenamiento queda vacío.

Pruebas: 54 de 54 en Node (`research-selector`, `research-prototype` y `research-service`), con ESLint y `tsc` sin errores.

Las redacciones nuevas siguen siendo propuestas pendientes de CP-10 y de aprobación. No se modificó ningún instrumento, texto ni documento aceptado.
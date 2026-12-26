# THEMIS 042: guía de la fase cognitiva CP-10 (S1 v0.4, texto P-v0.8)

**Estado:** preparada para la revisión del responsable (26-12-2026). **No se ejecuta** hasta conocer qué autorización ética aplica (V-01) y obtenerla, si es necesaria.

La guía amplía para S1 el [protocolo cognitivo MNE-07](MNEMOSYNE-MNE-07-COGNITIVE-PROTOCOL.md). De él conserva:
- el registro agregado;
- la regla de revisión ante un fallo crítico;
- la prohibición de recoger experiencias reales.

Solo cambia el número de personas, que pasa de 8 a una horquilla de **8 a 12** por decisión del responsable en 042.

## 1. Objetivo y límites

**Qué comprueba.** Si las personas entienden y pueden usar el cuestionario y la hoja de información: comprensión de las preguntas, modalidades de contratación, identificación del empleador, afiliación al IESS, beneficios, navegación, mapas, rendimiento en teléfonos de gama baja, duración y comprensión del consentimiento.

**Qué no hace:**
- No recoge experiencias laborales reales. Cada persona responde por un **personaje ficticio** con una tarjeta de escenario.
- No guarda respuestas reales en ninguna base.
- No graba audio ni vídeo, salvo que la revisión ética lo autorice expresamente.
- No cambia el cuestionario salvo ante un **problema sustantivo** (§6).

## 2. Participantes

- **De 8 a 12 personas adultas**, en dos rondas: de 6 a 8 en la primera y de 2 a 4 en la segunda, que comprueba los cambios, si los hay.
- **Diversidad buscada**, sin cuotas estadísticas:
  - edad (al menos una persona de 18 a 24 años y otra de más de 50);
  - escolaridad (al menos dos personas sin estudios superiores);
  - región (Costa, Sierra y, si es posible, Amazonía);
  - experiencia en sectores distintos (trabajo doméstico, comercio, servicios profesionales con factura, sector público, trabajo por intermediaria);
  - **dispositivo**: al menos tres teléfonos Android de gama baja (2 o 3 GB de memoria o menos) y una persona que use lector de pantalla (R-H6-4).
- **Exclusiones:** personas con un caso laboral del dominio A; familiares o subordinados del responsable; menores de edad.
- **Sin incentivos económicos**, salvo que la revisión ética apruebe uno.
- No se pregunta ni se registra su situación laboral real. La diversidad se busca en la invitación, no se verifica.

## 3. Entorno de prueba (separado)

1. **Perfil sintético**, nunca el real ni el `real_check`:
   - campaña `SYN-CAMP-cp10-…`;
   - clúster `themis_research_test` en un proyecto propio;
   - instrumento `SYN-INSTR-S1-v0.4` con P-v0.8.
   
   Puede ser el piloto sintético en Azure, que ya tiene HTTPS y permite probar teléfonos reales, u otro despliegue sintético desechable.
2. **Las respuestas de prueba son ficticias.** Al terminar la fase se destruye el clúster, con `down --volumes`, y se deja constancia agregada en un registro.
3. **Organización empleadora:**
   - las tareas de comprensión usan las rutas «trabaja para una persona particular», «no la encuentro» y «prefiero no decir»;
   - para la búsqueda en el listado, la persona moderadora indica una entidad pública grande y conocida, **solo en escenarios sin ninguna irregularidad**. Así ningún escenario asocia una organización real con un incumplimiento ficticio;
   - la prueba de rendimiento con el listado nacional se detiene **antes de enviar**.
4. El teléfono es de la persona o uno prestado. Al terminar se cierra la pestaña: el formulario no deja cookies ni almacenamiento persistente; solo `sessionStorage`, que se borra al cerrarla.

## 4. Materiales

- Consentimiento para la entrevista, adaptado de MNE-07 §2:

  > «Queremos saber si estas preguntas se entienden y se usan con facilidad. Dura unos 30 a 40 minutos. Le daremos historias inventadas; por favor, no nos cuente su experiencia ni diga nombres. No grabaremos. Solo guardaremos un resumen conjunto de las dificultades, sin nombres. Puede parar cuando quiera. ‹Responsable, contacto, uso y conservación del resumen, según V-01 y V-02›. ¿Acepta hacer esta prueba?»

  Se acepta de palabra, sin firma enlazable, salvo que la revisión ética pida otra forma.
- **Tarjetas de escenario** (§5), impresas o en papel, con identificador `SYN-CP10-nn`.
- Hoja de registro agregado (§7).
- Cronómetro y una lista de comprobación del dispositivo.

## 5. Escenarios ficticios (tarjetas)

Cada persona hace 2 o 3 escenarios. Entre todas, se cubren todos al menos dos veces.

| Tarjeta | Personaje (ficticio) | Qué prueba |
|---|---|---|
| SYN-CP10-01 | Contrato escrito indefinido, afiliado desde el primer día, recibe décimos, utilidades y vacaciones | Recorrido base, beneficios «Sí» y búsqueda en el listado (entidad pública) |
| SYN-CP10-02 | Trabajo doméstico en un hogar, acuerdo verbal, afiliado meses después de empezar | Modalidad verbal, «persona particular», afiliación tardía |
| SYN-CP10-03 | Servicios profesionales con factura, horario fijado por quien contrata | Q5 con factura, Q7 horario, IESS en servicios con factura |
| SYN-CP10-04 | Servicios prestados **sin factura acordada** (`uninvoiced_services`) | PIL-20 |
| SYN-CP10-05 | Contratado por una empresa intermediaria para trabajar en otra (limpieza en un hospital) | Quién es quién, lugar frente a contrato, actividad |
| SYN-CP10-06 | Pasantía pagada, ya terminada, sin afiliación | Elegibilidad (F2), trabajo terminado, PIL-19 «¿Sigue en ese trabajo?» |
| SYN-CP10-07 | Dos trabajos en los últimos 12 meses, con horas parecidas | Guía para elegir un solo trabajo y desempates |
| SYN-CP10-08 | Encargo puntual por un precio único | «No aplica» en vacaciones, décimos y utilidades (PIL-20, HARM-02) |
| SYN-CP10-09 | Afiliación interrumpida durante el trabajo, pagos con atraso | Q8 a Q14, interrupciones, pagos atrasados |
| SYN-CP10-10 | Trabajo itinerante en varias provincias | Mapa: «varias provincias», cantón opcional |
| SYN-CP10-11 | No sabe si estaba afiliado | NS, «Prefiero no responder» |
| SYN-CP10-12 | No encuentra a su empleador en la lista | Rutas alternativas de organización; tipo declarado |

Las tarjetas dicen qué le pasó al personaje, no qué hay que marcar.

## 6. Guion de la sesión (30 a 40 minutos)

| Tiempo | Tarea | Qué observar y preguntar (preguntas neutrales) |
|---|---|---|
| 3 min | Consentimiento de la entrevista | — |
| 6 min | **Hoja de información** sin ayuda, en el dispositivo | Al terminar, comprobación por paráfrasis: «¿Para qué es el estudio? ¿Es obligatorio? ¿Qué pasa si sale antes de enviar? ¿Para qué sirve el código del final? ¿Puede alguien reconocerle? ¿Qué se envía si elige una organización de la lista?». Puntos clave: voluntariedad, retiro con código, sin garantía de anonimato, envío del RUC y código interno, uso futuro |
| 15 a 20 min | **Escenarios**, pensando en voz alta. Se cronometra cada recorrido completo sin interrupciones | Observar sin corregir: dudas, regresos, errores de código, tiempo de búsqueda del empleador, uso del mapa y de las ayudas plegadas |
| 5 min | **Preguntas tras cada escenario** | «¿Qué entendió por…? ¿Por qué eligió esa opción? ¿Qué otra dudó?». Foco: modalidades (Q5), afiliación (Q8 a Q10), beneficios (Q15), «No aplica» |
| 3 min | **Rendimiento** (solo teléfonos de gama baja) | Tiempo hasta que el listado está listo, respuesta de la búsqueda al escribir, desplazamiento del mapa, avisos de memoria o cierres de la pestaña. Se anota el modelo de teléfono por categoría (gama baja, media o alta), nunca su identificador |
| 3 min | Cierre | «¿Qué cambiaría? ¿Qué fue lo más difícil? ¿Cuánto le pareció que duraba?». Reiterar que nada de lo suyo se guardó |

**Con lector de pantalla:** recorrer al menos un escenario completo y anotar los controles inaccesibles, el orden de lectura y el mapa (que debe poder evitarse con la lista).

## 7. Registro y criterios

**Solo registro agregado** (MNE-07 §4), por ítem o ruta y por ronda:

> ítem o ruta · tipo de dificultad (comprensión, recuerdo, opción, salto, privacidad, accesibilidad, rendimiento) · oportunidades · dificultades · gravedad · cambio sugerido · tarjeta para repetirla

No se registran filas por persona, citas, nombres ni elecciones individuales.

**Duración.** Se anotan bandas agregadas de los recorridos completos sin interrupción: «hasta 5», «más de 5 a 7», «más de 7 a 10» y «más de 10 minutos». Es la mejor aproximación disponible para el marcador «[tiempo medido en CP-10]» de la hoja. Se declara como **estimación con escenarios**, no como tiempo de R1.

**Qué es un problema sustantivo,** el único que justifica cambiar el cuestionario o la hoja:
1. **Crítico, basta uno:**
   - aceptación presumida;
   - creer que se guarda sin confirmar;
   - no entender que se puede salir;
   - retiro mal entendido;
   - creer que el nombre de la organización se envía, o que nada se envía al elegirla;
   - elegibilidad equivocada;
   - barrera de accesibilidad que impide terminar;
   - el formulario no se puede usar en un teléfono de gama baja.
2. **Interpretación que cambia el código de la respuesta,** observada en al menos **dos personas independientes**. Por ejemplo, confundir la modalidad de Q5 o «No aplica» con «No».
3. **Fallo de tarea:** identificar el empleador, elegir provincia o cantón en el mapa o la lista, o recuperar un envío.

**Qué no lo es:**
- preferencias de estilo;
- dudas que la ayuda plegada resuelve;
- un caso aislado no crítico, que se documenta.

**Si hay cambio:**
- versión nueva del texto (P-v0.9) o del instrumento (S1 v0.5), con su huella;
- registro de las implicaciones para el diccionario y el prerregistro;
- repetición en la segunda ronda.

Las versiones cerradas no se editan. Lo que se congele como `THM-*-S1-v1.0` reproducirá la versión que salga de CP-10.

## 8. Ratificaciones que deben salir de CP-10

| ID | Qué se ratifica o se cambia |
|---|---|
| PIL-19 | La pregunta local «¿Sigue en ese trabajo?», que no se envía |
| PIL-20 | `uninvoiced_services` y el «No aplica» de los décimos y las utilidades |
| PIL-06 y R-H6-4 | Teléfono de gama baja y lector de pantalla |
| PIL-05 | Comprensión del aviso de consumo de datos (unos 29 MB) |
| Hoja | Tiempo declarado; comprensión del envío del RUC y del código interno |

## 9. Salida

Un informe agregado, con los criterios de §7, para el responsable y para V-04. Incluye:
- qué se cambia y qué no, con su fundamento;
- lo que quedó «no comprobado» por falta de casos.

Las notas de las sesiones se destruyen al aprobarse el informe, salvo que V-01 diga otra cosa.

## 10. Invitación (borrador, sin enviar)

> «Estoy probando un cuestionario sobre condiciones de trabajo en Ecuador y necesito saber si se entiende y si es fácil de usar en el teléfono. Es una conversación de unos 30 a 40 minutos, ‹en persona o por videollamada›. **No le preguntaré por su trabajo**: responderá por personajes inventados. No grabaré ni guardaré su nombre. Es voluntario y puede dejarlo cuando quiera. Si le interesa, escríbame a ‹correo del estudio›.»

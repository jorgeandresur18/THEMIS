# THEMIS — Registro de cumplimiento de OV-07

**Estado:** diseño documental R0/S0 iniciado en 024-B.3. La revisión independiente 024-B.3.1 dictaminó **APROBADO CON CORRECCIONES**. En 024-B.3.2 se atendieron H-01 a H-05 y el responsable ratificó PP-01 y PP-11 para R0. MNE-07 permanece en curso, pendiente de verificación independiente focalizada y autorización expresa de cierre. No hay formulario.

**Entregables:** [cuestionario](MNEMOSYNE-QUESTIONNAIRE-S0-v0.1.md) · [consentimiento](MNEMOSYNE-CONSENT-S0-v0.1.md) · [trazabilidad](MNEMOSYNE-MNE-07-TRACEABILITY.md) · [protocolo cognitivo](MNEMOSYNE-MNE-07-COGNITIVE-PROTOCOL.md) · [casos sintéticos](MNEMOSYNE-MNE-07-SYNTHETIC-CASES.md) · [decisiones pendientes](MNEMOSYNE-MNE-07-PENDING-DECISIONS.md) · [SHA-256](MNEMOSYNE-MNE-07-SHA256.txt).

## 1. Matriz de cumplimiento

| Observación | Evidencia de diseño | Estado y verificación pendiente |
|---|---|---|
| OV-07-01 | Instrumento §§1–3: elegibilidad F2 por trabajo, horas en Ecuador dentro de la ventana y recordatorios; SYN-07-33/34. | Atendida documentalmente con PP-01 ratificada; CP-10 pendiente. |
| OV-07-02 | Instrumento §2: desempate en tres pasos sin datos de otros empleos; SYN-07-05/06/33/34. | Atendida documentalmente; comprensión pendiente de CP-10. |
| OV-07-03 | Q8–Q11 distinguen trabajo vigente y terminado; Q10 siempre aplicable. | Atendida documentalmente; CP-10 pendiente. |
| OV-07-04 | Q8/Q11 cubren toda la relación y Q10 mide su último estado; SYN-07-05/14/41. | Atendida documentalmente contra MNE-05 §8.6 y MNE-06 §2.1; CP-10 pendiente. |
| OV-07-05 | Instrumento §6; Q10 no excluye Q11a; Q11a habilita Q11b/c. Casos 08–16, 24–28 y 36. | Parcial: reglas y oráculos de escritorio; prueba funcional posterior en los incrementos autorizados. |
| OV-07-06 | Q11b/c separan inicio e interrupciones; `none`, NS y PNR son excluyentes en Q14; SYN-07-14/16/20/41. | Atendida documentalmente; prueba posterior. |
| OV-07-07 | Consentimiento §3: C1 único con M01b, vigencia en entrada y admisión, texto separado y contadores sin registro individual; SYN-07-01/35. | Condicionada a revisión jurídica y PA-17; resolver la armonización con RF-31 y ERS §5. |
| OV-07-08 | Hoja §1: riesgo residual y posibilidad de localizar la respuesta si se habilita código. | Condicionada a revisión jurídica antes de R1. |
| OV-07-09 | Consentimiento §§1–2: retiro A/B, cierres propios y marcadores D-24/D-26. | Atendida documentalmente; D-19 y las demás decisiones pendientes. |
| OV-07-10 | Protocolo cognitivo: máximo de ocho, guion actualizado, consentimiento separado y solo hallazgos agregados. | Atendida documentalmente; revisión jurídica y ética y CP-10 antes de ejecutar. |
| OV-07-11 | Q5 y Q15.01 con OG/HE-4/T-11; beneficio contemplado, distinto de uso y pago de salida; SYN-07-39. | Condicionada a revisión experta laboral, jurídica y cognitiva; no hay dictamen experto documentado. |
| OV-07-12 | §2: especificación documental para HER-06. | Trasladada a HER-06; plazo, criterio, pruebas y CP-17 pendientes. |
| OV-07-13 | Matriz: «cantón × una sola variable de resultado», solo V05 en T-13; casos 32 y 43. | Atendida en el borrador S0; aprobación de versión y PA-23 pendientes. |
| OV-07-14 | Sin selector ni identificación empresarial en S0 (PP-09). | Trasladada: solo aplica si se aprueba D-35. |
| OV-07-15 | Sin selector; riesgo residual y temor hipotético en hoja y guion S0. | Trasladada en cuanto al selector, condicionada a D-35. |
| OV-07-16 | Instrumento §§2–4 y SYN-07-07/33/34/40/41: una referencia, distinción de empleador/contratante/lugar y regla cuando hay varios establecimientos. Q4a ausente de S0. | Solución documental con PP-01 ratificada; criterio completo condicionado a validación cognitiva (CP-10). |
| OV-07-17 | No hay búsqueda empresarial en S0; la hoja no promete anonimato ni seguridad absoluta. | Trasladada en cuanto al selector, condicionada a D-35; la hoja S0 sigue pendiente de revisión jurídica. |
| OV-07-18 | Q4a es un antecedente histórico pendiente de validación, sin ítem ni flujo en S0. | Trasladada: D-35/D-36 y fase cognitiva antes de aprobar un ítem para el selector. |

**Traspasos:** F2 materializa OV-05-01; anclas, referencia, saltos y revisión cruzada atienden la parte MNE-07 de OV-05-02; C1/F1/F2 conservan OV-05-08. Se aplican los traspasos de MNE-06 sobre V03 declarada, D-28, zonas especiales, alias y SE/AB (SYN-07-08 a 16 y 24 a 28). El protocolo y el preregistro cerrados mencionan M02 y el dictamen de MNE-06 ya registra su exclusión; en este instrumento rige el diccionario cerrado. La regla histórica de salto desde Q10 y las opciones de Q11 del borrador previo se sustituyen conforme a los componentes V06a–c cerrados. No se modifican las fuentes protegidas.

## 2. Especificación documental antiabuso para HER-06 (OV-07-12)

- **Prevención:** validar vigencia de versiones, consentimiento previo, esquema y saltos en admisión; acotar tamaño y concurrencia de envíos y aplicar límites globales de capacidad/ritmo sin identificador de participante. Usar clave aleatoria K02 por intento lógico de envío, repetible solo al reintentar el mismo envío (RL-07); no deduplicar por contenido. Sin CAPTCHA, scripts externos, cookies de seguimiento, huella de dispositivo o mediciones de velocidad por persona. Ningún IP, agente de usuario, contenido ni dato de dispositivo en corpus o instantánea; el canal futuro debe evitar persistir esos datos también en aplicación, proxy y alojamiento para estos controles.
- **Registros técnicos separados:** proponer solo contadores o eventos técnicos con código de error agregado, sin valores ni claves que permitan enlazar una fila. Propuesta: búfer operativo agregado por ventana corta para control de capacidad y diagnóstico, **máximo inicial de 7 días, o menos si basta**, con purga verificable y acceso restringido. Plazo, granularidad, copias y eventual excepción de incidentes requieren decisión D-24 y CP-17; no se incorporan al corpus ni sustituyen el protocolo de incidentes. Ninguna fecha/hora/semana se agrega a una respuesta.
- **Respuesta operativa:** documentar aumento anómalo de duplicados técnicos o señales agregadas conforme a PA′-11/CP-06; pausa y revisión independiente con umbral preaprobado en CP-17. Si hay incidente de privacidad o coacción, activar PA′-10. RL-09 y SA-04 se mantienen: una marca Q02 necesita criterio preregistrado y no excluye una fila por sí sola. PNR, NS, OM, AB, respuestas coincidentes o pausas de lectura no sirven como sustituto de evidencia de abuso.
- **Aceptación futura:** verificar doble envío, presión de capacidad, ausencia de datos identificativos en registros, no correlación con respuestas y purga al vencer el plazo, tanto en el entorno sintético autorizado (PA-24) como en el canal de R1 (CP-17). No se afirma verificación funcional.

## 3. Inspección de integridad y autoría de 024-B.3

- **Inicio:** `HEAD` = `2cdf040e71cf91d30ba48d80f35c913836b67871`, árbol limpio. Los dos commits pendientes aparecen en `origin/main..HEAD` según la referencia local; no se consultó el remoto.
- **Huellas:** cotejo de las filas de documentos con SHA-256 del acta de activación y del registro OV-06 (§11), incluidas ERS vigente/candidata, textos con huella de ATHENA/R2, MNE-05, diccionario y especificación MNE-06, borrador histórico, gobernanza y plan de pruebas. El registro OV-06 de cierre (cuya huella se informa externamente) coincide con el archivo rastreado en el HEAD esperado: `07F1546B2FFCA7D63D2C0C4BEEF15D5E689F433BA72F79685C89B4DD5E59604A`. Diez fuentes y diez archivos derivados locales coinciden con el manifiesto y la especificación territorial §9.1. Incluye `ACUERDO-MINISTERIAL-MDT-2025-195.pdf` (`A81B86D162697847E6FE00B55606490EC4AAF0165172D21B85393DDF1E5B0A5F`). El valor 2026 se toma de la verificación documentada por MNE-06; el cotejo comprueba identidad del original, no nueva verificación jurídica.
- **Autoría Git:** en `635519355c76a9609bef7780f90212ee9c590fa6` (cierre MNE-05), autor y confirmador tienen etiqueta genérica del proyecto y correo de prueba. En `2cdf040e71cf91d30ba48d80f35c913836b67871` (cierre MNE-06), autor y confirmador tienen una identidad ajena al proyecto, coincidente con la identidad efectiva devuelta por Git en este entorno. Ninguno identifica personalmente al Ing. Jorge Andrés Urgilés en esos metadatos. Se omite reproducir la marca y las direcciones en los entregables. Se informa la discrepancia sin inferir quién redactó los documentos, reescribir historial ni cambiar configuración.
- **Verificación de esta entrega:** cotejo de escritorio de rutas/estados contra MNE-05 y MNE-06, revisión estructural de Markdown e integridad final; no equivale a pruebas de software, revisión independiente ni validación cognitiva. Puertas B y B-R cerradas. MNE-08 no iniciado.

## 4. Remediación 024-B.3.2 y evidencia para la verificación focalizada

| Hallazgo | Cambio documental | Casos de escritorio |
|---|---|---|
| H-01 | F2 y PP-01 usan el mismo conjunto elegible; solo cuentan las horas en Ecuador dentro de la ventana. Desempate y trabajos terminados conservados. | 04, 05, 06, 33, 34 |
| H-02 | Q13 cuenta pagos con plazo vencido en la ventana, incluyendo el pago único; NA solo ante ausencia conocida de vencimientos. Q14 separa no observar descuentos por falta de información de saber que no hubo descuentos. Se mantienen T-10, HE-3 y los estados de V13. | 20, 23, 37, 38 |
| H-03 | Q15.01 pregunta por el beneficio contemplado según las condiciones comunicadas o acordadas. Distingue uso, NS, NA y pago al terminar. | 23, 39 |
| H-04 | C1 único en la hoja versionada; PP-11 permite guardar un envío parcial o vacío solo tras confirmación y admisión. El resultado incierto no se confunde con rechazo. | 01, 24–26, 30, 35, 42 |
| H-05 | Q4 fija el establecimiento según horas y actividad principal declarada. Q11c cuenta la pérdida durante el trabajo aunque no haya reactivación, no la desafiliación posterior al término. Ambas situaciones pasan al guion cognitivo. | 07, 14–18, 40, 41 |

**Integridad de entrada:** 7/7 huellas iniciales y 28/28 documentos protegidos cotejados en el repositorio. `HEAD`: `2cdf040e71cf91d30ba48d80f35c913836b67871`. Los insumos territoriales externos no se recotejaron en este incremento. Las siete huellas finales se registran en el [manifiesto](MNEMOSYNE-MNE-07-SHA256.txt).

**Balance:** 43 casos documentales (11 nuevos, 7 corregidos, 25 originales sin cambios), con TS-16 para homonimia y TS-10 para supresión por equivalencia dinámica; el caso 43 añade equivalencia estructural. No son pruebas funcionales. El [registro de decisiones §3](MNEMOSYNE-MNE-07-PENDING-DECISIONS.md#3-traspaso-y-cierre) detalla el traspaso y las condiciones pendientes. Se espera la verificación independiente focalizada y la autorización expresa de cierre; MNE-08 no se inicia y las Puertas B y B-R permanecen cerradas.

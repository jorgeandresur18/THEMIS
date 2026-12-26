# THEMIS 042: resolución consolidada de las decisiones de R1

**Estado:** preparado en 042 (26-12-2026) en la rama `work/her-11-sri`, sin integrar en `main`.
- **La recopilación real sigue cerrada.** No hay versiones reales congeladas (B-6) y ninguna campaña real se abre sin el acta R1.
- Este documento registra las decisiones que el responsable tomó en la solicitud 042 sobre la lista de [R1-PUERTA-B-041 §1](R1-PUERTA-B-041.md).
- Es la **lista final única**: sustituye como lista de trabajo a R1-PUERTA-B-041 §1, §3 y §6, que se conservan como registro.
- Las referencias jurídicas siguen **pendientes de verificación**.

Índice de la entrega:
1. [Decisiones registradas](#1-decisiones-registradas)
2. [Documentos para revisión y firma](#2-documentos-para-revisión-y-firma)
3. [Validaciones externas realmente pendientes](#3-validaciones-externas-realmente-pendientes)
4. [Guía CP-10](#4-guía-cp-10)
5. [Despliegue en Azure](#5-despliegue-en-azure)
6. [Condiciones restantes para autorizar R1](#6-condiciones-restantes-para-autorizar-r1)

## 1. Decisiones registradas

### 1.1 Registro

«Decidido» significa decidido por el responsable en 042. «Condicionado» significa que la decisión vale, pero su forma final depende de lo que se indica.

| # | Decisión del responsable (042) | Estado | Consecuencia registrada |
|---|---|---|---|
| R-01 | Acepta ADR-0033 y la arquitectura de la Puerta B | **Decidido** | [ADR-0033](adr/0033-perfil-de-datos-reales-puerta-b.md) pasa a *Aceptado*. No abre R1 |
| R-02 | Ratifica ADR-0030, ADR-0031 y ADR-0032 | **Decidido** | Los tres pasan a *Aceptado*. Las cuestiones sustantivas que siguen abiertas están en §1.2 y no quedan aprobadas |
| R-03 | Azure for Students, desembolso USD 0, con el límite de gasto activo y una región adecuada | **Condicionado** a la región: la elige el responsable entre las que permita su suscripción, y para R1 la confirma V-02 | Procedimiento en [AZURE-DEPLOYMENT-042](AZURE-DEPLOYMENT-042.md) |
| R-04 | Atribución completa del SRI en un aviso de fuentes, fuera del texto versionado | **Decidido**; el acta está **preparada y sin firmar** | [Acta para la firma](H11-PUBLICATION-ACT-042.md), con el flujo de información corregido. F-2, F-3, F-4, F-6 y F-7 siguen pendientes de comprobar |
| R-05 | Preparar `THM-INSTR-S1-v1.0`, `THM-DICT-S1-v1.0`, `THM-CONSENT-S1-v1.0` y `THM-CAT-DPA2026` | **Decidido**; el congelamiento sigue **pendiente** (tras CP-10 y V-05) | Los identificadores quedan reservados. No se registran en el inventario hasta el paso 1 de §6.2: hacerlo antes abriría el perfil real con un texto no final |
| R-06 | No renombrar `SYN-V18-*` ni `SYN-V20-*` salvo necesidad demostrable | **Decidido: se conservan** | Fundamento en §1.3 |
| R-07 | Retiro por código; plazo sujeto a revisión | **Decidido**; el **plazo, pendiente** de V-02 | Mecanismo ya implementado (`THM-RET-`). La hoja v1.0 llevará el plazo que fije la revisión |
| R-08 | Separación entre operador y aprobador | **Decidido** | Cuentas nominales y designación de la segunda persona en §1.4 |
| R-09 | Meta de 400 respuestas válidas y máximo de 500; cantón opcional; nada publicado por debajo de la provincia | **Decidido** | La meta no garantiza representatividad. Cambia la meta de 300 del prerregistro v0.1 y su PI-5 (cantón): [complemento del prerregistro](MNEMOSYNE-PREREGISTRATION-S1-R1-ADDENDUM-DRAFT.md) |
| R-10 | Granularidad diaria de las ventanas (R-E2-6) | **Decidido** | Sin cambios técnicos: ya es la implementada |
| R-11 | Ratificar las categorías CIIU con `ciiu_check.py` | **Decidido**; la **ejecución, pendiente** | El responsable descarga a mano el archivo CIIU 4.1 V2 del INEC y lo guarda fuera del repositorio. Después ejecuta `python -I -B scripts/research/ciiu_check.py <archivo.xlsx> --out <carpeta fuera del repositorio>`. El script se detiene si la huella no coincide con la registrada en MNE-06. Las condiciones de reutilización del archivo entran en V-03 |
| R-12 | Responsable del tratamiento: el Ing. Jorge Andrés Urgilés, a título personal; correo exclusivo del estudio | **Decidido**; el **correo, pendiente** de crear y de V-02 | Se sustituirá el marcador `[responsable del tratamiento, medio de contacto…]` de la hoja v1.0. El buzón lo crea el responsable, no el agente. Requisitos en §1.6 |
| R-13 | Umbral provisional de 10 por celda con supresión complementaria | **Decidido (provisional)** | Coincide con `k = 10` del prerregistro v0.1 §11. No autoriza publicaciones ni clasificaciones de organizaciones |
| R-14 | Custodia privada y sin conexión de los secretos | **Decidido** | Reglas coherentes en §1.5. **Corrige la recomendación de 041** de destruir `RESEARCH_FORM_ORG_KEY` al cierre de cada campaña |
| R-15 | Conservación provisional de respaldos, condicionada a los plazos definitivos | **Condicionado** a V-02 | Regla en §1.5 |
| R-16 | Preparar el prerregistro; el acta R1 solo cuando se cumplan las condiciones | **Decidido** | [Complemento S1-R1 del prerregistro](MNEMOSYNE-PREREGISTRATION-S1-R1-ADDENDUM-DRAFT.md), borrador sin depositar. El acta R1 no se prepara todavía |
| R-17 | La clasificación empresarial y el análisis neutrosófico no bloquean R1 | **Decidido** | Ninguno se implementa ni se publica (AGENTS.md §4.8) |

### 1.2 Cuestiones sustantivas que siguen abiertas en ADR-0030 a ADR-0032

Son las únicas que la ratificación R-02 no resuelve. Ninguna es una decisión de diseño nueva: o dependen de terceros, o de la fase cognitiva.

| ADR | Cuestión abierta | Quién la resuelve | Dónde |
|---|---|---|---|
| 0030 | Publicación del catálogo H11: firma del acta y comprobaciones F-2 a F-7 | Responsable | [Acta](H11-PUBLICATION-ACT-042.md) |
| 0030 | Selector con datos reales: V-10 y V-11 (obligatorios con datos reales), V-04, V-12 a V-14, F29-M01, M04 y M05 | Agente, con autorización, y responsable | §6.1, C-10 |
| 0031 | Base de licitud del tratamiento del RUC en tránsito y de la referencia seudónima, y su uso futuro en indicadores | Revisión jurídica | V-02 |
| 0031 | Reutilización de la DPA 2026 del INEC | INEC | V-03 |
| 0032 | Reutilización de la CIUO 08 y de la cartografía del INEC | INEC | V-03 |
| 0032 | Sinónimos CIUO y términos CIIU (PIL-16, PIL-07) | Revisión metodológica, después de R-11 | V-04 |
| 0032 | PIL-19 (pregunta local «¿Sigue en ese trabajo?») y PIL-20 (`uninvoiced_services` y «No aplica» de los décimos y las utilidades) | Fase cognitiva | CP-10 |

### 1.3 R-06: conservación de los códigos `SYN-V18-*` y `SYN-V20-*`

**Decisión:** se conservan. Se renombrarían solo ante una necesidad técnica o metodológica demostrable, y hoy no la hay.

**Qué son.** Son códigos de categoría de los ítems V18 (tipo de organización) y V20 (grupo de actividad) en la instantánea H11, por ejemplo `SYN-V18-PRIV`. V18 llega a la respuesta con ese código. V20 se traduce a `act_gNN` antes de enviarse. No identifican personas, organizaciones ni registros, y no indican que el dato sea sintético.

**Comprobaciones hechas en 042:**
1. **Compatibilidad con el perfil real.** Las restricciones de `r0010` actúan sobre los identificadores (versiones, campañas, `response_id`, selector y `dataset_kind`), no sobre los valores de las respuestas. La batería `check_form_http.py s1` de 041 envió respuestas con `SYN-V18-*` al perfil `real_check` y la base las aceptó.
2. **Ningún filtro confunde estos códigos con datos sintéticos.** Las reglas que tratan un prefijo `SYN` como sintético solo miran K01 y K02 (`domain/rules.py`, RL-04 (a) y RL-11). El marcador de la clase de datos es `dataset_kind`, impuesto por la base.
3. **Coste de renombrarlos.** Habría que cambiar los ítems y la huella de S1, rehacer la instantánea H11 (`H11-UED-SEL-1.1.0`) con su acta, y repetir la fase cognitiva sobre un instrumento distinto. Nada de eso aporta claridad científica.

**Condiciones de la conservación:**
- El diccionario `THM-DICT-S1-v1.0` dirá que `SYN-V18-*` y `SYN-V20-*` son códigos de categoría heredados y no marcan datos sintéticos.
- Ningún análisis, exportación o limpieza podrá clasificar un registro como sintético por el prefijo de un valor de respuesta. Solo valen `dataset_kind` y el perfil de la base.
- Si una revisión (V-04 o V-05) o un consumidor futuro demuestran ambigüedad, se renombran con una instantánea y un instrumento nuevos, nunca sobre los congelados.

### 1.4 R-08: cuentas nominales y designación de la segunda persona

**Situación actual.** `up.sh` genera todas las contraseñas de los roles científicos en `deploy/pilot-s1/.secrets-r1/research.env`. Quien administra el servidor puede leer también la del aprobador. La base ya impide que el operador autorice o apruebe (ADR-0033 D33-07), pero esa separación no sirve si una sola persona conoce las dos contraseñas.

**Funciones:**

| Función | Persona | Puede | No puede |
|---|---|---|---|
| Operador (`research_operator`) | El responsable | Configurar la campaña, pedir y aplicar la apertura, aplicar retiros, cerrar | Registrar el acta R1, aprobar la apertura |
| Aprobador (`research_approver`) | **Segunda persona designada** | Registrar el acta R1 y aprobar la apertura | Operar, ver microdatos, leer la referencia de organización |

**Designación de la segunda persona** (es también el aprobador independiente CP-12):
1. **Requisitos:**
   - mayor de edad;
   - sin relación laboral ni de subordinación con el responsable;
   - sin interés en ningún caso laboral del dominio A;
   - acepta por escrito no recibir microdatos ni claves.
   
   Que tenga conocimientos técnicos básicos ayuda, pero no es requisito: el procedimiento la guía orden por orden.
2. **Escrito de designación**, firmado por ambas personas y conservado fuera del repositorio:
   - nombre;
   - función;
   - alcance (solo las órdenes de aprobación `authorize` y `approve-opening` de `real_campaign.py`);
   - compromiso de confidencialidad;
   - duración (hasta el cierre de la campaña);
   - forma de renuncia.

   En el repositorio y en la memoria se registra solo la función y la fecha, nunca el nombre.
3. **Cuentas en la máquina virtual.** Una cuenta Linux por persona, con su propia clave SSH:
   - `themis-op` para el operador, del grupo `docker`;
   - `themis-apr` para el aprobador, que **no** es del grupo `docker` y ejecuta solo las órdenes de aprobación mediante una regla de `sudo` limitada a ellas.
   
   Nunca se comparte una cuenta ni una clave.
4. **Contraseña del aprobador.** Después de `up.sh up`, el aprobador sustituye su contraseña de base de datos por una que solo él conoce (`ALTER ROLE` sobre su propio rol, desde su sesión), y el operador borra esa línea de `research.env`. **Este paso no está probado:** antes de usarlo en el servidor hay que ensayarlo en el perfil `real_check` y confirmar que ningún proceso la necesita después del aprovisionamiento.

La regla de `sudo`, el ensayo del paso 4 y el posible ajuste de `up.sh` son un incremento pequeño (C-07), que requiere autorización expresa. Hasta tenerlo, el mínimo es que el aprobador escriba su contraseña en cada orden y que el operador no la guarde.

### 1.5 R-14 y R-15: custodia, rotación y destrucción de secretos y respaldos

**Principios:**
- ninguna regla puede impedir un retiro dentro de plazo;
- ninguna regla puede romper la estabilidad de la referencia de organización que prometen ADR-0031 D31-04 y la hoja de información;
- todo secreto se custodia sin conexión, por el responsable;
- nada de esto entra en Git, en el Drive de la memoria ni en un servicio en la nube.

| Secreto o dato | Para qué sirve | Custodia | Rotación | Destrucción |
|---|---|---|---|---|
| `RESEARCH_FORM_CODE_SECRET` | Volver a mostrar el mismo código de retiro cuando se reintenta un envío (D27-03) | Copia sin conexión, por el responsable | Una por campaña, nunca durante ella | Al cerrar la campaña. **No impide el retiro:** la base solo guarda `sha256` del código, y el código lo conserva la persona |
| `RESEARCH_FORM_ORG_KEY` | Calcular la referencia `ORG-` a partir del RUC | Copia sin conexión, por el responsable; nunca en la web, en la base ni en los respaldos | **No se rota entre campañas**, porque D31-04 y la hoja prometen la misma referencia para una organización. Solo se rota si se compromete, y entonces se registra que la continuidad se rompe | Cuando se eliminen las referencias de organización del conjunto (fin del plazo de conservación que fije V-02), o antes si V-02 lo exige. Destruirla vuelve imposible saber a qué organización corresponde cada referencia |
| `backup.pass` | Descifrar los respaldos | Copia sin conexión, separada de los respaldos | Una por despliegue | Cuando se destruya el último respaldo cifrado con ella |
| Contraseñas de los roles | Acceso a la base | En el servidor, excepto la del aprobador (§1.4) | Al cambiar de persona o ante sospecha | Con el clúster |
| Respaldos cifrados (`.gpg`) | Recuperación | En el servidor y una copia fuera de él | Diaria | **Regla provisional (R-15):** se conservan mientras se conserven los datos, más 30 días, y nunca más allá del plazo final que fije V-02 |

**Coherencia entre retiro y respaldos.** Restaurar un respaldo anterior a un retiro haría reaparecer la respuesta retirada. ADR-0026 prevé reaplicar el diario de retiro al restaurar. **En 042 no se ha comprobado** que el respaldo y la recuperación completa del piloto (`backup.sh`, `up.sh restore`) conserven y reapliquen ese diario, que está en el volumen `research-lifecycle-data` y no en el volcado de la base. Se registra como condición técnica C-08: si no lo hacen, hay que corregirlo antes de R1, porque afecta a la recuperación y al retiro.

### 1.6 R-12: correo exclusivo del estudio

El buzón lo crea el responsable. El agente no crea cuentas.

Requisitos propuestos:
- buzón nuevo, usado solo para el estudio, con verificación en dos pasos;
- sin reenvío automático a buzones personales;
- solo para pedir el retiro, ejercer derechos y hacer consultas;
- respuesta tipo que **no** pida ningún dato personal adicional: para retirarse basta el código;
- plazo de respuesta y conservación de los mensajes, según V-02.

La dirección **no** se escribe en el repositorio hasta que esté creada y revisada. Se incorpora en la hoja `THM-CONSENT-S1-v1.0`, en el paso 1 de §6.2.

## 2. Documentos para revisión y firma

Ninguno está firmado ni aprobado por el agente.

| Documento | Para | Qué falta |
|---|---|---|
| [Acta de publicación del catálogo H11 y aviso de fuentes](H11-PUBLICATION-ACT-042.md) | Firma del responsable | Comprobaciones F-2, F-3, F-4, F-6 y F-7; código del acta; aprobación del texto del aviso |
| [Paquete de validaciones externas](R1-EXTERNAL-VALIDATIONS-042.md), con cuatro borradores de solicitud (ética, jurídica, INEC y metodológica) | Revisión y envío por el responsable | Elegir destinatarios y completar los datos marcados con ‹› |
| [Guía de la fase cognitiva CP-10](CP-10-GUIDE-042.md) | Revisión del responsable; después, de quien haga la revisión ética | Determinar la autorización ética aplicable (V-01) |
| [Complemento S1-R1 del prerregistro](MNEMOSYNE-PREREGISTRATION-S1-R1-ADDENDUM-DRAFT.md) | Revisión del responsable y de quien haga la revisión metodológica | Resultados de CP-10 y V-04; elegir el registro; congelamiento |
| [Procedimiento de Azure](AZURE-DEPLOYMENT-042.md) | Ejecución por el responsable | Comprobar las regiones permitidas y el límite de gasto en su suscripción |
| Escrito de designación del aprobador (§1.4) | Firma del responsable y de la segunda persona | Elegir a la persona. Se redacta fuera del repositorio con el contenido de §1.4 |

## 3. Validaciones externas realmente pendientes

Detalle, clasificación y borradores en el [paquete de validaciones](R1-EXTERNAL-VALIDATIONS-042.md). Ninguna se ha obtenido.

| # | Validación | Naturaleza | Bloquea |
|---|---|---|---|
| V-01 | Aplicabilidad de la revisión ética y, si procede, la revisión | Ética (y legal, si una norma la exige: pendiente de verificación) | CP-10 con personas y R1 |
| V-02 | Protección de datos y alojamiento internacional | Legal | Región para R1, hoja v1.0 y R1 |
| V-03 | Condiciones de reutilización del INEC (DPA 2026, CIUO 08, CIIU 4.1 y cartografía) | Legal (licencia) | Aviso de fuentes y R1 |
| V-04 | Evaluación metodológica | Interna del proyecto, con un revisor externo | Congelamiento (B-6) |
| V-05 | Fase cognitiva CP-10 | Interna del proyecto; requiere V-01 antes | Congelamiento (B-6) |

Se retiran de la lista anterior de 041:
- V-06 (PA-16-F, PA-23 y PP-14), V-07 (comprobaciones en el servidor) y V-08 (selector con datos reales) no son validaciones externas, sino condiciones técnicas o internas, y pasan a §6.1;
- V-04 de 041 (CP-10) es ahora V-05.

## 4. Guía CP-10

[CP-10-GUIDE-042.md](CP-10-GUIDE-042.md): de 8 a 12 personas, con escenarios ficticios, en un entorno de prueba separado (perfil sintético `SYN-`) y sin guardar experiencias reales. Cubre los diez aspectos pedidos y fija cuándo un hallazgo justifica cambiar el cuestionario. Parte del [protocolo cognitivo MNE-07](MNEMOSYNE-MNE-07-COGNITIVE-PROTOCOL.md) y lo amplía para S1 v0.4. **No se ejecuta hasta resolver V-01.**

## 5. Despliegue en Azure

[AZURE-DEPLOYMENT-042.md](AZURE-DEPLOYMENT-042.md): comprobación del límite de gasto y de las regiones permitidas, presupuesto y alertas, creación de la máquina virtual con `cloud-init.yaml`, red, custodia, despliegue del piloto **sintético**, comprobaciones y desasignación.

Se verificó la documentación de Microsoft el 26-12-2026. Dos consecuencias para la planificación:
- el crédito de USD 100 cubre solo unos pocos meses de una máquina de 4 GB encendida sin parar (cifra por verificar en la calculadora);
- al agotarse el crédito, Azure detiene la máquina y el servicio se interrumpe.

Conviene, por tanto, encender la máquina solo para las comprobaciones y reservar el crédito para el período de recopilación de R1.

## 6. Condiciones restantes para autorizar R1

### 6.1 Lista de condiciones

**Externas** (§3): V-01, V-02, V-03, V-04 y V-05.

**Del responsable:**

| # | Condición |
|---|---|
| D-1 | Firmar el acta de publicación H11 (tras F-2 a F-7) |
| D-2 | Designar a la segunda persona (aprobador y CP-12) y firmar el escrito (§1.4) |
| D-3 | Crear el correo del estudio (§1.6) |
| D-4 | Ejecutar `ciiu_check.py` (R-11) y entregar el resumen a V-04 |
| D-5 | Elegir la región de Azure dentro de las permitidas y confirmarla con V-02 (R-03) |
| D-6 | Depositar el prerregistro congelado (CP-04), después de B-6 |
| D-7 | Emitir el acta R1 (CP-09), con su código, al final |

**Técnicas o internas** (cada una con autorización expresa):

| # | Condición | Origen |
|---|---|---|
| C-01 | Congelar las versiones reales `THM-*-S1-v1.0` y `THM-CAT-DPA2026`, con la hoja final y sus anclajes (§6.2, paso 1) | B-6, R-05 |
| C-02 | Hoja v1.0 sin marcadores: responsable y correo (R-12), plazo de retiro (R-07), base de licitud, región y conservación (V-02) y tiempo medido en CP-10 | V-02, CP-10 |
| C-03 | Aviso de fuentes estático en la web (acta H11 §5) | R-04 |
| C-04 | Comprobaciones en el servidor de Azure: HTTPS, `up.sh check`, respaldo, `restore-check`, recuperación completa y teléfono físico (PIL-12, PIL-17) | Antiguo V-07 |
| C-05 | PA-16-F, PA-23 y PP-14 sobre la versión congelada | Antiguo V-06 |
| C-06 | `check_real_profile.ps1`, la regresión sintética y las pruebas, repetidas sobre el gemelo de la versión congelada | §6.2, paso 1 |
| C-07 | Cuentas nominales: regla de `sudo` y ensayo de la contraseña propia del aprobador (§1.4) | R-08 |
| C-08 | Comprobar, y corregir si hace falta, que el respaldo y la recuperación del piloto conservan y reaplican el diario de retiro (§1.5) | R-14, R-15 |
| C-09 | Rotación de las líneas agregadas a los 30 días en el servidor (PIL-09) | P10-10 |
| C-10 | Selector con datos reales: V-10 y V-11; en el canal real, CP-05, CP-17, PA-24, R-E2-3, R-E2-5 y LIM-M10-5 | Antiguo V-08 |

### 6.2 Secuencia hasta la primera respuesta real

1. V-01 → CP-10 (V-05) → ajustes solo si hay un problema sustantivo → V-04.
2. V-02 y V-03, en paralelo con el paso anterior. De ellos salen la región, la hoja v1.0 y el aviso de fuentes.
3. **Paso 1 de activación ([R1-PUERTA-B-041 §4](R1-PUERTA-B-041.md)):** C-01, C-02, C-03 y C-06, en un solo incremento revisado.
4. C-07 y C-08, y D-1 a D-5.
5. Despliegue en Azure del piloto sintético y C-04. Después, C-05, C-09 y C-10.
6. D-6: depósito del prerregistro con la huella de la versión congelada.
7. D-7: acta R1 → pasos 3 a 5 de [R1-PUERTA-B-041 §4](R1-PUERTA-B-041.md) (perfil real en Azure y apertura por dos personas).

Nada de esto lo da por cumplido el agente. Cada paso deja constancia en un registro con huellas.

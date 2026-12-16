# THEMIS: Gobernanza de datos

**Revisión:** 0.1 | **Fecha:** 13 de diciembre de 2026 | **Fase:** ATHENA | **Estado:** borrador para revisión  
**Base:** [ERS v0.8](THEMIS-ERS-v0.8.md) §§1, 5, 6, 7, 10 y 14, RB-05, RB-07, RB-10, RB-12, RB-14; [acta de activación](ATHENA-ERS-v0.8-APPROVAL.md); ADR-0010, ADR-0020.

**PROMPT 020:** la [siembra probatoria interna](DIKE-AFFILIATION-EVIDENCE.md) usa un catálogo cerrado v1.0.0, autorizaciones con huellas y dos identidades de base distintas. La huella acredita integridad respecto del manifiesto, sin certificar autenticidad ni veracidad. No se admiten archivos, adjuntos, baja individual protegida ni reconstrucción histórica general.

---

## 1. Principios
1. **Legitimidad de la fuente:** solo entran datos con permiso de reutilización verificado, aportados voluntariamente por su titular o sintéticos.
2. **Minimización:** se recoge lo estrictamente necesario para la finalidad declarada.
3. **Procedencia explícita:** todo dato lleva su fuente, versión, fecha y nivel de verificación.
4. **Lo desconocido permanece desconocido:** nunca se convierte en cero, «no» ni «cumple» (RB-10).
5. **Sin inferencias prohibidas:** no se infiere afiliación, salario, deuda ni dependencia desde el RUC o la ausencia de datos (RB-05).
6. **Separación:** identidades, expedientes, directorio, investigación y agregados se mantienen separados (RB-12).
7. **Sin datos reales hasta la Puerta B.**

## 2. Clasificación

| Clase | Descripción | Ejemplos | Tratamiento |
|---|---|---|---|
| C0 | Público local | Directorio y escenarios de demo | Etiqueta sintética visible. Que un expediente sea sintético no lo convierte en público. |
| C1 | Interno | Catálogo de reglas, importaciones, auditoría | Acceso por rol |
| C2 | Personal | Correo de la cuenta, sesiones | Acceso del titular y del sistema; nunca en logs |
| C3 | Sensible laboral | Expedientes, pagos, períodos, evaluaciones | Solo el propietario; RLS antes de datos reales; purga |
| Prohibido | No se recoge | Etnia, religión, salud, afiliación política o sindical, cédula, contactos privados, grabaciones encubiertas | Rechazo por diseño |

## 3. Registro de fuentes

| Código | Fuente | Estado de licencia | Uso en 0.1 | Observaciones |
|---|---|---|---|---|
| SYN-DIRECTORY | Generador sintético de THEMIS | `synthetic` | Sí | Identificadores `SYN` |
| SYN-PATRONAL | Generador de certificados sintéticos | `synthetic` | Sí | `is_synthetic = true` |
| SRI (información empresarial) | sri.gob.ec | `unverified` | **No** | Verificar términos y campos reutilizables; sin API presunta |
| Supercias (información societaria) | supercias.gob.ec | `unverified` | **No** | Ídem |
| IESS (certificado de obligaciones patronales) | iess.gob.ec | No aplica | **No** | Solo enlace informativo; sin extracción; certificados reales en 0.2 si los aporta su titular legítimo (RF-27) |
| INEC | ecuadorencifras.gob.ec | `unverified` | **No** | Contexto agregado futuro |
| Ofertas laborales públicas | Por determinar | `unverified` | **No** | 0.3; verificar condiciones de cada portal; sin scraping de portales restringidos |

Un cambio a `permitted` exige `terms_reference`, la verificación documentada, el actor y la fecha, y un evento de auditoría (`source.license_change`).

## 4. Datos sintéticos (ADR-0010, APROBADA por D-07 y D-11)

**Catálogo autorizado para HER-01/HER-02:** `SYN-DIRECTORY`, versiones `1.0.0` (referencia `2026-12-13`) y `1.0.1` (referencia ficticia `2026-12-14`). La migración `0003_synthetic_directory` fija las posiciones 1–36; `0004_hermes_imports` fija las huellas de las dos revisiones del CSV canónico (UTF-8, LF, encabezado y filas por ID). Los nombres siguen `EMPRESA SINTÉTICA <10 dígitos> S.A.` y los demás atributos se derivan de valores cerrados simulados. `SYN-PATRONAL` no es una fuente admitida por esta importación empresarial.

- **Invariante de 0.1:** API, CLI, siembra y restauración solo admiten catálogos identificados por código, versión y procedencia de generador local. Ningún modo amplía esta lista. Un valor `synthetic` declarado por el cliente no autoriza nada.
- **Directorio:** el manifiesto local de fuentes y versiones fija semilla, versión del generador y fecha sintética de referencia. HERMES deriva el registro permitido por `SYN` y verifica la fila completa normalizada contra ese registro, incluido el nombre generado (p. ej. `EMPRESA SINTÉTICA 0000000042 S.A.`), clasificación, ubicación y fecha. CSV, nombres de columnas erróneos y campos no reconocidos nunca se vuelcan a logs ni se conservan como archivo. El hash del CSV registra lo importado; el manifiesto verifica la procedencia.
- **Expediente y cuestionario:** el trabajador registra o modifica casos incompletos a partir de opciones sintéticas generadas para la demo (fechas, importes y períodos parametrizados por escenario, empleador `SYN` opcional y catálogos cerrados). El servidor valida pertenencia de los valores al conjunto sintético, además de sus invariantes de negocio. No hay alias libre, texto de evidencia ni carga de documentos. Una combinación puede coincidir casualmente con valores del mundo real; no existe vínculo con una fuente ni entidad real.
- **Catálogo básico de expedientes `SYN-CASEWORK` 1.0.0:** los inicios trimestrales de 2024 y 2025 son las únicas fechas seleccionables. La modalidad se limita a DATA-MODEL §3 y la sociedad al catálogo operativo `SYN-DIRECTORY`. La procedencia es declarada y el estado expresa completitud de datos básicos.
- **Catálogo de períodos `SYN-CASEWORK-PERIODS` 1.0.0:** reutiliza las ocho fechas trimestrales y admite extremos desconocidos. En afiliación, `SYN-SELF-REPORT` identifica la declaración sintética; `null` conserva el origen desconocido. El servidor fija `declared`; no admite texto libre, certificación ni un marcador de ausencia acreditada por parte del trabajador.
- **Catálogo financiero `SYN-CASEWORK-FINANCE` 1.0.0:** `GET .../obligations` expone las opciones cerradas. Contiene importes USD de demostración (incluidos centavo, cero para obligaciones y máximo de `numeric(12,2)`) y las fechas trimestrales más el 10 y 20 de abril y julio de 2024. La aplicación y la BD fijan la verificación `declared`. Los campos de texto libre y valores fuera del catálogo se rechazan.
- **Identidades:** invitaciones vinculadas a identificadores generados como `worker-001@example.test`. El alta usa esa identidad y credencial de prueba emitida localmente; no acepta correos o contraseñas elegidos por el participante. En login los valores recibidos no se persisten ni registran. Revisiones experimentales y metadatos públicos tienen opciones/códigos o textos fijos de catálogo, no observaciones libres en la demo.
- **Certificados y escenarios:** se registran por siembra local con manifiesto del generador; un certificado solo referencia una empresa sintética. Escenarios y verificación simulada no se crean con entradas libres.
- **Defensa de BD:** en 0.1, restricción `synthetic` en fuentes, empresas, expedientes y certificados, e integridad de referencias entre esos registros. Validar manifiesto, entradas y enlaces al importar o restaurar; rechazar inconsistencias. Mostrar el distintivo en fichas, informes y demo.

## 5. Calidad de datos
| Dimensión | Control |
|---|---|
| Validez | Validación de esquema y de filas en HERMES; Pydantic en la API; CHECK en BD |
| Unicidad | UNIQUE (`tax_id_kind`, `tax_id`); idempotencia por hash de archivo |
| Completitud | Faltantes explícitos en `missing_data` |
| Actualidad | `source_updated_at` visible; aviso de fuente desactualizada (RNF-11) |
| Coherencia | CHECK de fechas; invariantes de asignaciones |
| Verificación | `verification_level` sin elevación automática (RB-07) |

## 6. Retención y eliminación (ADR-0020, provisional: requiere validación jurídica)

| Dato | Retención propuesta |
|---|---|
| Expediente eliminado y dependientes (incluidas instantáneas) | Purga a 30 días |
| Cuenta eliminada | Purga a 30 días junto con sus expedientes |
| Respaldos | Hasta 30 días desde su creación; límite derivado de 60 días desde la eliminación para la última copia que aún contenga el objeto. Restauración aislada con registro independiente y revocación de todas las sesiones e invitaciones restauradas (ADR-0020). |

La implementación local de DIK-12 y las condiciones de reapertura se describen en [DATA-LIFECYCLE.md](DATA-LIFECYCLE.md). La purga y la expiración de copias son operaciones distintas; no se expiran las marcas sin inventario de copias verificado.
| Sesiones / intentos de login | 7 días / 24 h |
| Auditoría | Por definir con asesoría jurídica; sin contenido sensible |
| Directorio sintético | Indefinida |
| Audios de investigación (0.3) | Eliminación tras transcripción revisada, máximo 30 días (ERS §14.1), sujeta a aprobación de la política completa |

## 7. Datos de investigación (MNEMOSYNE)
- R0 solo autoriza trabajo documental con ejemplos sintéticos y autorización individual por incremento. Las encuestas voluntarias con personas corresponden a R1, que requiere la Puerta B-R; las entrevistas siguen en 0.3. Las Puertas B y B-R están cerradas.
- El corpus requiere almacenamiento, roles, respaldos y bitácora propios, separados del dominio A y sin enlaces con expedientes. La forma física queda pendiente del ADR HER-04 (D-18).
- El diseño prevé respuestas **sin identificación directa** y consentimiento separado del corpus. El conjunto analítico usa códigos aleatorios y categorías amplias. Se mantiene el riesgo residual de reidentificación y la posible seudonimización si se autoriza un código de retiro (ERS v0.8 §1).
- Conservación, incidentes y retiro del dominio B se definen antes de R1 (RNF-19, RNF-23, RF-36).
- **Directorio y selector, condicionados por C-02:** RNF-25 rige el catálogo institucional, RNF-16 el corpus científico y RNF-24 la privacidad de la consulta. El [diseño](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md) prevé que la Modalidad 1 derive categorías en el dispositivo sin guardar la identidad con la respuesta. La búsqueda directa en el servidor queda excluida; los mecanismos alternativos requieren verificación de privacidad. La Modalidad 2 sigue deshabilitada y la 3 siempre disponible en el diseño (RB-22). No se autoriza implementación ni importación de catálogos reales; rige §4.

### 7.1 Control de divulgación

**Interpretación vinculante de OV-06-09 (024-A.12, PA-23 y RNF-17).** `k = 10` es el umbral inicial de divulgación: una celda con `n < k` se suprime y `n ≥ k` es condición necesaria, pero no suficiente, para publicar. Se aplica supresión complementaria y se documentan el riesgo residual de reidentificación, la reconstrucción por diferencias entre geografías anidadas, totales o publicaciones sucesivas, y el riesgo de represalias. Una categoría puede requerir supresión incluso si supera el umbral. Alcanzarlo no garantiza anonimización ni autoriza la publicación. Solo se consideran tablas preregistradas y se decide la granularidad de publicación por separado de la de recopilación.

Esta precisión rige al aplicar OV-06-09. El [registro de observaciones original](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md) conserva su texto y huella; la comprobación se planifica en [PA-20 y PA-23](TEST-PLAN.md#41-aceptación-planificada-del-dominio-b).

## 8. Prohibiciones operativas
- Datos reales en Git, fixtures, logs, issues, capturas de pantalla o mensajes de commit.
- Scraping, consultas masivas o automatizadas a portales institucionales.
- Uso de credenciales de terceros.
- Envío de datos a servicios de IA externos.
- Listas negras, rankings o perfiles de personas.

## 9. Responsabilidades
| Rol | Responsabilidad |
|---|---|
| Responsable del proyecto | Aprueba fuentes, políticas y puertas; custodio de los datos |
| Administrador de datos | Registra fuentes y ejecuta importaciones; no accede a expedientes |
| Revisor jurídico (por designar) | Valida licencias, plazos de retención y bases de tratamiento |
| Agentes de programación | Cumplen `AGENTS.md`; nunca incorporan datos reales |

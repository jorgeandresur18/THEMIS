# THEMIS: Registro de riesgos

**Revisión:** 0.1 | **Fecha:** 13 de diciembre de 2026 | **Fase:** ATHENA | **Estado:** borrador para revisión

**Escala:** probabilidad (P) e impacto (I) en B (bajo), M (medio) y A (alto). **Estados:** abierto · mitigado parcialmente · aceptado · cerrado. Responsable por defecto: el responsable del proyecto, salvo indicación.

---

| ID | Categoría | Riesgo | P | I | Mitigación | Estado | Seguimiento |
|---|---|---|---|---|---|---|---|
| R-J1 | Jurídico | Difamación por asociar empresas reales con discrepancias o con datos ficticios | M | A | Directorio sintético `SYN` (ADR-0010); sin rankings ni listas; avisos; sin fuentes reales en 0.1 | Mitigado parcialmente | Revisar antes de cualquier fuente real |
| R-J2 | Jurídico | Tratamiento de datos personales sin base válida (LOPDP), incluidas personas naturales con RUC | M | A | Solo sintéticos; registro cerrado; exclusión de personas naturales; Puerta B con revisión jurídica | Mitigado parcialmente | Puerta B |
| R-J3 | Jurídico | Reglas laborales mal interpretadas y percibidas como normativas | A | A | Madurez `experimental` visible; validación solo con revisor distinto; RB-06 | Abierto | Falta revisor (R-O2) |
| R-J4 | Jurídico | Licencias de reutilización de SRI y Supercias no confirmadas | A | M | `license_status`; fuentes bloqueadas; directorio sintético | Aceptado para 0.1 | Antes de 0.2 |
| R-J5 | Jurídico y ético | Conflicto de interés si el responsable usa THEMIS en un reclamo propio | B | A | Separación declarada (ERS §15); RB-12; datos propios fuera del corpus | Mitigado parcialmente | Declaración en publicaciones |
| R-J6 | Reputacional | Percepción de vínculo con el IESS u otra institución u organización | M | M | Avisos en la landing, el informe, el README y AGENTS.md | Mitigado parcialmente | ZEU-01 |
| R-J7 | Jurídico | Plazos operativos y de copias incompatibles con obligaciones de retención | M | M | ADR-0020 provisional; validar alcance y plazos antes de B | Abierto | Q-02 |
| R-C1 | Científico | Circularidad entre la rúbrica y las etiquetas sintéticas | A | A | Etiquetado independiente; generador distinto; preregistro | Abierto | MNE-02 |
| R-C2 | Científico | Interpretar T, I y F como probabilidades o veredictos | M | A | Avisos en API, UI e informe; RB-15; sin umbrales jurídicos | Mitigado parcialmente | Revisión de textos en ZEUS |
| R-C3 | Científico | Sesgo de diseño a favor de la neutrosofía (ajuste de pesos o hipótesis tautológicas) | M | M | Partición fija; hipótesis no tautológicas (RESEARCH-METHODOLOGY §6); resultados negativos | Abierto | 0.3 |
| R-C4 | Científico | El método `apollo.nc` resulta inadecuado tras la revisión científica | M | M | Aprobación provisional; `apollo.wm` conservado; nuevo ADR si cambia | Abierto | APO-07 |
| R-C5 | Científico | Referencias bibliográficas no verificadas citadas por error | M | M | Lista «pendiente de verificación»; prohibición en AGENTS.md | Mitigado parcialmente | MNE-03 |
| R-T1 | Técnico | Fuga de autorización entre cuentas (IDOR) | M | A | Repositorios con ámbito; 404; matriz automatizada; RLS antes de la Puerta B | Mitigado parcialmente | DIK-02, DIK-13 |
| R-T2 | Técnico | Resultados no reproducibles (reloj, flotantes, reglas editadas) | M | A | `as_of`; `Decimal`; hash de la lógica; instantáneas; pruebas golden | Mitigado parcialmente | DIK-09 |
| R-T3 | Técnico | Rendimiento de la búsqueda parcial con 100 000 filas | B | M | Columna normalizada e índice trigram; prueba de carga | Abierto | HEP-03 |
| R-T4 | Técnico | Desincronización del contrato entre Python y TypeScript | M | M | OpenAPI generado y verificado en CI | Mitigado parcialmente | ATL-12 |
| R-T5 | Técnico | Incompatibilidades o vulnerabilidades de versiones | M | M | Versiones estables fijadas (ADR-0018 en ATLAS); auditoría de dependencias | Abierto | ATL-03 |
| R-T6 | Técnico | Proliferación de dependencias o sobreingeniería | M | M | AGENTS.md §10; infraestructura y contrato incorporados con su consumidor | Mitigado parcialmente | Revisión local |
| R-T7 | Técnico | Divergencia entre agentes (Codex / Claude Code) | M | M | AGENTS.md fuente única; CLAUDE.md por importación; trabajo sucesivo | Mitigado parcialmente | Revisión periódica |
| R-O1 | Operativo | Calendario de 8 semanas con una sola persona | A | M | Hitos locales y revisión de estimación por fase | Abierto | Responsable |
| R-O2 | Operativo | Sin revisor jurídico disponible | A | A | MVP 100 % experimental; búsqueda de revisor antes de la Puerta B | Abierto | Responsable |
| R-O3 | Operativo | Sin infraestructura para demostrar fuera del equipo local | M | B | Demo local reproducible según D-06 | Tratamiento decidido | ZEU-02 |
| R-O4 | Operativo | Pérdida del trabajo local | M | M | ATL-01 y política local de copias; remoto opcional con permiso | Abierto | ATLAS |
| R-T8 | Técnico | Restauración reintroduce casos, credenciales o sesiones | M | A | Registro independiente, restauración cerrada y revocación (PA-13) | Abierto | DIKE / Puerta B |
| R-T9 | Técnico | Sobreasignación por escrituras concurrentes | M | A | Integridad de caso, bloqueo por abono y pruebas de carrera (PA-03) | Abierto | DIKE |
| R-T10 | Técnico | Exposición por perfil local o caché del proxy/SSR | M | A | Loopback, redes internas y no-store (PA-02/11) | Abierto | ATLAS / DIKE |
| R-T11 | Operativo | Envío accidental de código o logs a CI o registros externos | M | A | Ejecución local; permiso separado, revisión de permisos y artefactos para remoto (PA-07/14) | Abierto | Responsable / ATLAS |
| R-E1 | Ético | Uso de THEMIS para señalar empresas o personas | M | A | Sin exportación masiva, rankings ni publicación; avisos; registro cerrado | Mitigado parcialmente | Continuo |
| R-H6-1 | Científico | **V-03.** La K02 se pierde si la página se recarga durante un resultado incierto. Si la base ya admitió el envío, un nuevo intento crea otra fila para la misma persona e infla C_g (RL-07 no deduplica por contenido) | B | M | Aceptado como residual solo para R0/S0 (024-E.3). Aviso de «no recargar» y reintento con la misma K02 | Aceptado R0/S0; **resolución obligatoria antes de R1** | HERMES / MNEMOSYNE |
| R-H6-2 | Técnico | **V-04.** El limitador global (4 concurrentes y 10/s con ráfaga de 30) es muy restrictivo ante ráfagas, y el cliente no reintenta la apertura ni los eventos: se muestra «no disponible» y CNT-02 a CNT-05 se cuentan de menos | M | M | Aceptado como residual solo para R0/S0 (024-E.3). Antes de R1: reintento con `Retry-After` (es seguro, porque el 429 se emite antes de tocar la base) y parámetros definitivos (CP-17, PP-10) | Aceptado R0/S0; **resolución obligatoria antes de R1** | HERMES |
| R-H6-3 | Privacidad | **V-05.** El registro de petición de la API guarda la hora exacta de cada envío, un rastro temporal correlacionable con el orden físico que ADR-0021 §6.1 no declara | M | A | Aceptado como residual solo para R0/S0, en perfiles desechables y con datos sintéticos (024-E.3). Antes de R1: suprimir o degradar la marca de tiempo en las rutas científicas, o declararla y acotarla | Aceptado R0/S0; **resolución obligatoria antes de R1** | HERMES / Responsable |
| R-H6-4 | Ético y jurídico | Comprobaciones pendientes del canal A: **accesibilidad** (CP-15 con un lector de pantalla real y una región viva persistente para el resultado), **privacidad** (CSP en `/research`, búfer antiabuso y su purga con D-24 y CP-17) y **consentimiento** (aprobación jurídica y ética del texto con marcadores pendientes, y D-19 para la variante de retiro B) | M | A | Sin participantes reales: R1 y Puertas B y B-R cerradas | Abierto; **antes de R1** | Responsable / HERMES |
| R-H7-1 | Privacidad | **Revelación por la búsqueda del selector.** El texto tecleado identifica al empleador; una búsqueda en el servidor o en un servicio externo lo entregaría a terceros | M | A | Propuesto en HER-07 ([ADR-0028](adr/0028-directorio-unificado-empleadores.md); D28-07 y D28-08 siguen *Propuestas*): descarga local completa de una instantánea estática, derivación en el dispositivo; búsqueda en el servidor y API externa en tiempo real excluidas; P3 nunca recibe texto de búsqueda | Abierto; diseño sin aceptar; CP-21 sin acreditar | HERMES / MNEMOSYNE |
| R-H7-2 | Jurídico | **Fuentes con datos personales o licencia incierta.** El catastro tributario mezcla personas naturales y sociedades; otras fuentes publican representantes y directivos o no declaran licencia ([evaluación](HERMES-HER-07-SOURCES-ASSESSMENT.md)) | A | A | Contratos con columnas descartadas sin leer, rechazo previo de personas naturales, sin archivo original almacenado; D-40 y revisión jurídica (D-26) antes de cualquier fuente real; [solicitud al SRI](HERMES-HER-07-SRI-REQUEST-DRAFT.md) preparada, sin enviar | Abierto | Responsable |
| R-H7-3 | Técnico | **Cambios, revocación o compromiso de un proveedor:** estructura nueva, condiciones revocadas, archivos alterados (P2), dependencia de una sola fuente | M | M | Proveedores intercambiables con modelo canónico y proceso común; contrato cerrado; HTTPS, dirección fija, límites y huella; transición en sombra y vuelta atrás ([diseño §13 y §14](HERMES-HER-07-UED-DESIGN.md)) | Abierto; diseño sin aceptar | HERMES |
| R-H7-4 | Privacidad | **Revelación por consulta a un servicio oficial (P3).** Consultar por un empleador concreto revelaría qué organización interesa a un usuario o participante | B | A | P3 solo como comandos locales del operador, por lotes del catálogo completo, nunca en la ruta de una petición (DU-12) | Abierto; sin P3 real | HERMES / Responsable |
| R-H7-5 | Científico | **Comparabilidad y sesgo de cobertura.** Un cambio de proveedor o de correspondencia altera la distribución de V18 y V20; la procedencia «derivada» se concentra en organizaciones formales | M | M | Una instantánea por campaña con la versión de la correspondencia; T-16 y SA-06; limitación declarada | Abierto | MNEMOSYNE |

## Riesgos que bloquean puertas
| Puerta | Riesgos que deben estar cerrados o aceptados formalmente |
|---|---|
| A (demo local) | R-T1, R-T2, R-C2, R-J6 mitigados |
| B (piloto con personas) | R-J2, R-J3, R-J7, R-O2, R-T1 (RLS) cerrados |
| C (institucional) | Todos los jurídicos cerrados; auditoría externa |

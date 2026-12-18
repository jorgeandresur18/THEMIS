# THEMIS: Documento de Arquitectura de Software (SAD)

**Identificador:** THM-SAD-001 | **Revisión:** 0.1 | **Fecha:** 13 de diciembre de 2026  
**Fase de diseño:** 00 ATHENA | **Estado:** línea base documental aprobada al cierre
**Base documental vigente:** [ERS v0.8](THEMIS-ERS-v0.8.md) y [acta de activación](ATHENA-ERS-v0.8-APPROVAL.md), decisiones de ATHENA e índice en `docs/adr/`. El diseño de detalle existente procede de v0.6; las decisiones de afiliación R2 quedan como referencia documental para una implementación posterior, con OBS-01 y OBS-02 y la [adenda temporal](R2-TEMPORAL-ADDENDUM-CANDIDATE.md) como complemento normativo en su dominio temporal. No se adopta aquí un nuevo mecanismo de entrega ni se modifica un ADR.

**Convención de estado de las decisiones:**

| Etiqueta | Significado |
|---|---|
| **APROBADA** | Decidida por el responsable (D-xx) o fijada por la ERS. |
| **PROPUESTA** | Recomendación técnica de ATHENA pendiente de aprobación. |
| **PROVISIONAL: requiere validación** | Aprobada con condición de validación científica, jurídica o técnica. |

---

## 1. Propósito y alcance

Este documento distingue el diseño de producto 0.1 y sus puntos de extensión de los cimientos locales de ATLAS. El estado de verificación se sigue en BACKLOG.

## 2. Impulsores arquitectónicos

### 2.1 Restricciones
- Un solo desarrollador; coste de infraestructura cero en 0.1 (D-06, RNF-12).
- Solo datos sintéticos hasta la Puerta B (§1 ERS).
- Sin IA generativa ni LLM en cálculos (RNF-10, ADR-0013).
- Sin acceso automatizado a portales institucionales.
- Repositorio privado (D-09), sustituido en cuanto a visibilidad por la [decisión del propietario de 2026-12-14](ATLAS-PUBLIC-REPOSITORY-DECISION.md): repositorio público en GitHub con propiedad intelectual reservada y sin licencia abierta.

### 2.2 Atributos de calidad priorizados
| Prioridad | Atributo | Escenario medible | Requisito |
|---|---|---|---|
| 1 | Confidencialidad y aislamiento | Un usuario autenticado nunca obtiene datos de otro expediente, por ninguna ruta | RNF-01, RNF-13 |
| 2 | Reproducibilidad | Misma entrada + versión + fecha de corte ⇒ salida idéntica byte a byte | RF-10, RNF-15 |
| 3 | Explicabilidad y trazabilidad | Cada hallazgo indica regla, versión, entradas, fundamento, faltantes y limitaciones | RF-10, RNF-10 |
| 4 | Corrección aritmética | Conciliación exacta a dos decimales | RB-02 |
| 5 | Mantenibilidad | Un nuevo agente comprende límites de módulos por AGENTS.md y pruebas de arquitectura | — |
| 6 | Rendimiento | Búsqueda p95 ≤ 2 s (100 000 filas); evaluación p95 ≤ 2 s | RNF-04, RNF-05 |
| 7 | Accesibilidad | WCAG 2.2 AA como objetivo | RNF-06 |

## 3. Vista de contexto

```
            ┌─────────────┐   ┌─────────────┐   ┌───────────────┐
            │  Visitante  │   │ Trabajador  │   │ Admin datos / │
            │             │   │ (invitado)  │   │ reglas, revisor│
            └──────┬──────┘   └──────┬──────┘   │ auditor        │
                   │ HTTPS (local: HTTP)        └───────┬───────┘
                   ▼                 ▼                  ▼
             ┌──────────────────────────────────────────────┐
             │                   THEMIS                      │
             └──────────────────────────────────────────────┘
                   ▲ archivos CSV autorizados o sintéticos (manual)
                   │
         Fuentes con licencia verificada (ninguna en 0.1)
```

**Sin interfaces automáticas externas en 0.1.** SRI, Supercias, IESS e INEC solo aparecen como enlaces informativos o como origen de archivos con licencia verificada, cargados manualmente por un administrador de datos (bloqueado en 0.1, ADR-0010).

## 4. Vista lógica

### 4.1 Módulos

| Módulo | Paquete | Componente | Responsabilidad |
|---|---|---|---|
| Configuración y transversal | `themis.core` | ATLAS | Configuración, conexión BD, sesión transaccional, seguridad HTTP, errores, logging, gancho de auditoría, reloj inyectable |
| Identidad | `themis.dike.identity` | DIKE | Usuarios, invitaciones, sesiones, roles, autorización |
| Directorio | `themis.dike.directory` | DIKE | Consulta de empresas y fichas |
| Expedientes | `themis.dike.casework` | DIKE | Casos, períodos, obligaciones, abonos, asignaciones, cuestionario, conciliación |
| Reglas | `themis.dike.rules` | DIKE | Catálogo, versiones, revisiones, activación, motor |
| Evaluación | `themis.dike.evaluation` | DIKE | Instantáneas, ejecución, hallazgos |
| Informes | `themis.dike.reports` | DIKE | Renderizado HTML determinista |
| Mora patronal | `themis.dike.patronal` | DIKE | Certificados sintéticos y análisis D3 |
| Auditoría | `themis.dike.audit` | DIKE | Bitácora de solo inserción y consulta |
| Corpus jurídico | `themis.dike.legal_corpus` | DIKE | **0.2** (RF-16); sin implementación en 0.1 |
| Ingeniería de datos | `themis.hermes` | HERMES | Fuentes, importación, validación, normalización, procedencia |
| Computación neutrosófica | `themis.apollo` | APOLLO | Métodos de evaluación de evidencia y líneas base; Python puro |
| Adaptador APOLLO | `themis.dike.evaluation.apollo_adapter` | DIKE | Traduce hallazgos y escenarios a entradas de APOLLO y persiste resultados |
| Investigación (dominio B) | `themis.research` | HERMES / MNEMOSYNE | **Diseño aceptado solo para R0/S0 en ADR-0021 y [ADR-0022](HERMES-ADR-0022-ACCEPTANCE.md).** Implementado, verificado en local y **cerrado técnicamente solo para R0/S0** (024-C.12 a 024-C.17, [acta](HERMES-HER-04-CLOSURE.md)): migración `r0001`, inventario anclado, compuerta de arranque (incluidas las extensiones), admisión y contadores, y adaptador que valida contra la versión aprobada y anclada (`storage/versions.py`), sin recurrir a S0 v0.2. Las versiones con reglas que el validador no representa se rechazan [024-C.16.1]. El proceso `api` todavía no lo consume (HER-06) |

### 4.2 Reglas de dependencia (APROBADA por ADR-0001 y ADR-0008)

```
api routers ─► application services ─► domain
                      │                   ▲
                      ▼                   │
               infrastructure (repos SQLAlchemy) ─┘

dike.* ─► core           hermes ─► core, dike.directory (servicio de escritura)
dike.evaluation.apollo_adapter ─► apollo
apollo ─► (solo biblioteca estándar)
```

- `domain` no importa `sqlalchemy`, `fastapi` ni `core.db`.
- Ningún módulo consulta tablas ajenas; HERMES escribe en el directorio mediante el servicio `DirectoryWriter` de `dike.directory`.
- Verificación automatizada con pruebas de arquitectura (TEST-PLAN §3.9).
- **[024-C.10] Dominio B:** `research.domain` y `research.lifecycle` solo importan su propio paquete y la biblioteca estándar; ningún paquete del dominio A importa `themis.research`. `test_research_architecture.py` verifica los imports estáticos. Las [huellas externas](HERMES-RESEARCH-ANCHORS.json) cubren las dos versiones reproducibles del instrumento. La compuerta de arranque (`storage/version_gate.py`) exige coincidencia exacta con ellas y solo `plpgsql` como extensión. Un instrumento sintético de prueba (`SYN-INSTR-x-*`) solo se admite con su definición y sus anclajes propios en `scripts/research/fixtures` [024-C.15].

### 4.3 Clean Architecture selectiva (PROPUESTA)
Separar cálculo puro y persistencia donde existan consumidores (`casework`, `rules`, `evaluation`). APOLLO no tiene capa de infraestructura. En `directory`, `audit`, `identity` y `patronal` basta servicio y repositorio; no crear módulos vacíos ni esquemas de dominio en ATLAS.

## 5. Vista de componentes

### 5.1 DIKE: motor de reglas (ADR-0005, PROPUESTA)

```python
# Interfaz conceptual (no implementada)
class RuleSpec(Protocol):
    code: str            # p. ej. "PAY-002"
    version: str         # semver; inmutable una vez publicada
    dimension: Dimension # D1_PAYMENTS | D2_AFFILIATION | D3_PATRONAL | D4_CONTRACT
    def evaluate(self, snapshot: CaseSnapshot, as_of: date) -> RuleResult: ...

@dataclass(frozen=True)
class RuleResult:
    status: FindingStatus          # RB-01
    explanation_key: str           # plantilla determinista
    explanation_params: Mapping[str, str]
    inputs_used: Mapping[str, Any]
    missing_data: tuple[str, ...]
    limitations: tuple[str, ...]
```

- La lógica de cada versión reside en `dike/rules/catalog/<code>/v<major>_<minor>_<patch>.py`.
- Un comando de sincronización registra cada versión en `legal_rule_versions` con `logic_sha256` (hash del código fuente normalizado). Si el hash de una versión publicada cambia, CI falla. **Implementado en PROMPT 023-B** ([detalle](DIKE-REMEDIATION-023B.md#3-a-02--catálogo-verificable-de-reglas-adr-0005)): carpeta con el slug Python del código (`aff_001`), metadatos leídos sin ejecutar, huellas calculadas por el servidor y `LOCK.json` verificado por pruebas mientras la CI no esté autorizada.
- **Ejecución:** solo versiones con `lifecycle = active` y vigencia que incluya `as_of`. La madurez (`experimental` | `validated`) determina la etiqueta normativa.
- **Activación:** solo experimental en 0.1. Vigencia, transiciones, dependencias de lógica y revisión del manifiesto para activación normativa futura: ADR-0005.

**Catálogo inicial de reglas 0.1** (todas con madurez `experimental`, sin revisor disponible):

| Código | Dimensión | Propósito | Estados posibles |
|---|---|---|---|
| PAY-001 | D1 | Saldo por obligación (cálculo aritmético) | no_discrepancy_detected, possible_discrepancy, indeterminate |
| PAY-002 | D1 | Atraso respecto de vencimiento y fecha de corte | no_discrepancy_detected, possible_discrepancy, indeterminate, not_applicable |
| PAY-003 | D1 | Abonos no asignados y excedentes | no_discrepancy_detected, possible_discrepancy |
| AFF-001 | D2 | Cobertura de afiliación frente a períodos trabajados | todos |
| CON-001 | D4 | Registro de indicios de dependencia (nunca concluye relación laboral) | not_applicable, indeterminate, possible_discrepancy |
| PAT-001 | D3 | Estado del certificado patronal sintético respecto de fecha de corte | todos; detalle en estado del certificado |

### 5.2 DIKE: evaluación e inmutabilidad (ADR-0006, PROPUESTA)

1. `POST /v1/cases/{id}/evaluate` con `as_of` obligatorio.
2. Capturar la revisión del caso, el manifiesto aplicable y el corte bajo una vista consistente; construir instantánea y calcular `input_sha256`.
3. Ejecutar reglas puras con las invariantes de conciliación de DATA-MODEL §4.3. Serializar el resultado canónico sin UUID ni timestamp operativo.
4. Confirmar control de acceso y revisión, y persistir resultado, hallazgos e informe congelado en una transacción. Una rectificación genera otra evaluación; purga conforme a ADR-0020.

### 5.3 DIKE: informes
Plantillas de servidor con escapado automático. El HTML privado se congela al confirmar la evaluación, es imprimible y no carga recursos externos ni ejecuta JavaScript. Incluye fecha de corte, alcance, procedencia, manifiesto de reglas, hallazgos, faltantes y limitaciones. APOLLO posterior se muestra en separado sin mutar el informe. PAT-001 lee certificados sembrados de demo y D3 queda no evaluada en el expediente.

### 5.4 HERMES: flujo de importación (ADR-0010, APROBADA en lo relativo a sintéticos)

```
1 resolver fuente/versión contra manifiesto sintético local (todo 0.1)
2 validar estructura y tamaño; computar hash y verificar filas completas contra el catálogo
3 separar filas inválidas/duplicadas; normalizar filas válidas con la misma rutina de búsqueda
4 previsualizar sin modificar empresas o confirmar con bloqueo por fuente y revalidación
5 confirmar filas válidas, procedencia y auditoría en una transacción; repetir confirmación idéntica es no-op
```
Ante una fuente indisponible se conserva la última importación con su fecha y aviso (RNF-11).

### 5.5 APOLLO (ADR-0008 y ADR-0019 experimental)

Paquete puro con:
- `model.py`: tipos inmutables (`EvidenceItem`, `Criterion`, `Rubric`, `Assessment`).
- `rubric/`: rúbricas versionadas (datos declarativos, hash).
- Método WM de referencia, instancia de la media de ERS v0.4 con reducción explícita.
- Método NC experimental con `max`; revisión científica previa al desarrollo, no a ATLAS.
- `baselines/kleene3.py` y `baselines/fuzzy.py`: líneas base determinista y difusa.
- `explain.py`: tabla de criterios y pesos.
- `canonical.py`: serialización canónica y hash.

La especificación matemática está en `RESEARCH-METHODOLOGY.md` §4. APOLLO nunca modifica el estado de un hallazgo (RB-15) y se ejecuta solo sobre expedientes o escenarios sintéticos en 0.1.

### 5.6 Explicaciones (DIONYSUS diferido)
En 0.1 las explicaciones son plantillas deterministas parametrizadas (`explanation_key` + parámetros) con catálogo en español. Sin generación de lenguaje.

## 6. Vista de procesos (secuencias principales)

**Inicio de sesión**
```
web → POST /api/v1/auth/login → api: rate-limit(BD) → verificar argon2id → crear sesión (token aleatorio; se guarda su hash)
    ← Set-Cookie sesión (HttpOnly, SameSite=Lax) + cookie legible con token CSRF ligado a la sesión → auditoría sin correo
```

**Evaluación**
```
web → POST /api/v1/cases/{id}/evaluate {as_of}
api → authn → set_config('app.user_id') → CaseRepository.get(owner_id, id) (404 si ajeno)
    → SnapshotBuilder → RuleEngine(manifest activo, as_of) → persistir → 201 {evaluation}
```

**Eliminación y restauración (ADR-0020)**
```
solicitud → marca duradera en registro independiente → bloqueo y baja lógica → purga dentro del plazo
restauración aislada → verificar registro → reconciliar eliminaciones e invalidar sesiones/invitaciones → audit → reapertura
```

## 7. Vista física y de despliegue

| Entorno | Composición | Estado |
|---|---|---|
| Desarrollo | Docker Compose: `db`, `api`, `web`. Web publica solo loopback y reescribe `/api/*` al origen interno API. BD/API sin puertos de host. | Aprobada (D-03, ADR-0002) |
| Verificación | Ejecutable desde limpio en local. Remoto privado y GitHub Actions opcionales, con cuenta autorizada y permiso independiente. | Local requerido; remoto no autorizado por esta fase |
| Demo (Puerta A) | Perfil local `demo` de Compose con BD separada, `THEMIS_MODE=demo`, semilla sintética, importación real desactivada | APROBADA (D-06) |
| Producción / piloto | No definida; requiere Puerta B, presupuesto y HTTPS | Fuera de 0.1 |
| Dominio B (ADR-0021 y ADR-0022) | `research-db` en perfil desechable con clúster PostgreSQL 17, volumen (`research-db-data`) y red interna propios. Diario en el volumen externo `themis-research-lifecycle-data` (`research-lifecycle-data`) y volcados con manifiesto en `themis-research-backup` (`research-backup`), accesibles solo mediante servicios auxiliares de una sola ejecución (`compose.archive.yaml`). Restauración en `research-restore-db` sin red | Arranque, migración, respaldo y restauración aislada verificados en local para R0/S0 (024-C.15; A-2 acreditado en 024-C.16; cierre en 024-C.17). Los nombres de los volúmenes de evidencia están fijados: hay que parametrizarlos antes de HER-06 o MNE-11 (O-1). Ningún volumen de evidencia se monta en `research-db`, en el destino ni en el dominio A, y ambos sobreviven a `down -v` del perfil. DEV/DEMO requieren autorización expresa |

Versiones de entorno: se fijan en ATLAS tras verificar las ramas estables vigentes (candidatas: Python 3.12/3.13, Node.js LTS activa, PostgreSQL 17). Bloqueo mediante `uv.lock` y `pnpm-lock.yaml` (PROPUESTA; gestor de paquetes a confirmar en ATLAS).

## 8. Aspectos transversales

| Aspecto | Decisión |
|---|---|
| Configuración | Variables de entorno validadas con `pydantic-settings`; `.env.example` sin valores secretos |
| Tiempo | Reloj inyectable (`Clock`); reglas y APOLLO reciben `as_of` y no acceden al reloj |
| Dinero | `Decimal`, `numeric(12,2)`, cadenas en JSON (ADR-0007) |
| Identificadores | UUID generados por la aplicación (versión a fijar en ATLAS; preferencia por UUIDv7 si la biblioteca estándar o la BD lo soporta de forma estable, si no UUIDv4) |
| Errores | RFC 9457 `problem+json`; 404 ante recursos ajenos (ADR-0014) |
| Logging | JSON estructurado; lista blanca de campos; `request_id` correlacionado |
| Internacionalización | Interfaz en español; sin framework i18n en 0.1 |
| Accesibilidad | Componentes shadcn/ui (primitivas accesibles), pruebas axe y revisión manual con teclado |
| Seguridad | Ver `SECURITY.md` |

## 9. Estado consolidado de decisiones

| ADR | Título | Estado |
|---|---|---|
| 0001 | Monolito modular | APROBADA; sustituida parcialmente por 0021 en el número de bases de datos (024-C.5) |
| 0002 | Separación web/API con proxy en el mismo origen | APROBADA con verificación técnica |
| 0003 | PostgreSQL local sin dependencia de Supabase | APROBADA (D-03) |
| 0004 | Autenticación propia, sesiones opacas y registro cerrado | APROBADA (D-04); bibliotecas a verificar en ATLAS |
| 0005 | Reglas como código versionado con metadatos en BD | ACEPTADA, pruebas futuras en DIKE |
| 0006 | Evaluaciones inmutables y fecha de corte explícita | ACEPTADA, pruebas futuras en DIKE |
| 0007 | Aritmética decimal para dinero | APROBADA (ERS §8, RB-02) |
| 0008 | APOLLO como paquete Python puro | APROBADA |
| 0009 | Modo demo aislado y local | APROBADA (D-06) |
| 0010 | Datos sintéticos, identificadores `SYN` y exclusión de personas naturales | APROBADA (D-07, D-11) |
| 0011 | Búsqueda con pg_trgm y columna normalizada | CANDIDATA APROBADA, requiere prueba de rendimiento |
| 0012 | Contrato OpenAPI y tipos TypeScript generados | APROBADA, incremental |
| 0013 | Sin IA generativa ni LLM en 0.1 | APROBADA (ERS §8, RNF-10) |
| 0014 | Errores RFC 9457 y 404 ante recursos ajenos | APROBADA |
| 0017 | RLS de PostgreSQL antes de datos reales | APROBADA (D-05) |
| 0019 | APOLLO con máximo y revisión previa (sustituye 0015) | EXPERIMENTAL; APO-07 antes de implementar |
| 0020 | Restauración y registro independiente (sustituye 0016) | PROVISIONAL; requiere validación jurídica |
| 0021 | Almacenamiento científico independiente del dominio B (HER-04) | ACEPTADA exclusivamente para R0/S0 (024-C.5); no autoriza la implementación |

## 10. Cuestiones abiertas
| ID | Cuestión | Responsable | Bloquea |
|---|---|---|---|
| Q-01 | Punto de revisión científica ADR-0019 | Responsable / revisor científico | Implementación APOLLO, no ATLAS |
| Q-02 | Validación jurídica del plazo de purga y retenciones aplicables | Revisor jurídico | Puerta B |
| Q-03 | Algoritmo oficial del dígito verificador del RUC | Responsable (fuente oficial) | Fuentes reales (no bloquea 0.1) |
| Q-04 | Remoto privado y CI alojada con autorización independiente | Responsable | Solo adopción remota |
| Q-05 | Versiones estables a fijar | ATLAS | ATLAS |
| Q-06 | Aprobación de ERS v0.6, paquete corregido y ADR-0005/0006 | Resuelta en PROMPT 005 | - |
| Q-08 | **Decisión pendiente:** directorio unificado de organizaciones (modelo, tipos de contribuyente no naturales sin modificar ADR-0010, precedencia por atributo, instantánea para el dominio B y mecanismo de búsqueda) | Responsable (ADR de HER-07/D-41; D-32, D-37 y D-41) | Implementación del UED y del selector |
| Q-07 | **Resuelta para R0/S0** por [ADR-0021](adr/0021-almacenamiento-cientifico-independiente.md): clúster propio y `themis.research`. PROP-CNT-01 y PROP-CNT-02 resueltos por la [aceptación 024-C.10](HERMES-ADR-0022-ACCEPTANCE.md). Siguen abiertos DH4-08, PROP-CNT-03 y las decisiones previas a R1 (DH4-02, DH4-03) | Responsable (D-18) | HER-04 cerrado técnicamente para R0/S0 en 024-C.17 ([acta](HERMES-HER-04-CLOSURE.md)); P-AC10-01 a P-AC10-03 aceptadas solo para R0/S0 |

## 11. Dominio de investigación de la ERS v0.8

La [ERS v0.8](THEMIS-ERS-v0.8.md) exige un **dominio B de investigación** independiente del dominio A de expedientes: sin tablas, roles ni respaldos compartidos y sin enlaces por identificador (RF-35, RNF-18). El [ADR-0021](adr/0021-almacenamiento-cientifico-independiente.md) establece un clúster PostgreSQL propio dentro del monolito modular y sustituye parcialmente ADR-0001 en el número de bases. El [acta 024-C.10](HERMES-ADR-0022-ACCEPTANCE.md) acepta la armonización de contadores y admisión y autoriza HER-04 solo para R0/S0. El almacenamiento científico desechable está implementado y verificado en local (R0/S0), pero no está cerrado ni integrado en el proceso `api` (HER-06). El proceso compartido conserva la reserva DH4-02, y el formulario para participantes reales sigue condicionado por D-29 y RNF-12 (CF-03).

El [diseño condicionado del directorio unificado de organizaciones empleadoras](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md) amplía el directorio de HERMES y la consulta de DIK-03 (§5.4) dentro del monolito. Prevé una copia mínima y versionada del catálogo para el selector sin acceso a tablas del dominio A, separada de la instantánea científica. La Modalidad 1 deriva categorías en el dispositivo y excluye la búsqueda directa en servidor; los controles de RNF-24 aún requieren validación. La Modalidad 2 permanece deshabilitada y la 3 siempre disponible en el diseño. C-02, las decisiones pendientes y los ADR aplicables condicionan la implementación y el uso.

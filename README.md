# THEMIS

**Labor Intelligence System para Ecuador.**

Sistema de inteligencia y transparencia laboral orientado al análisis de posibles discrepancias en pagos, afiliación a la seguridad social, mora patronal y condiciones contractuales, mediante reglas deterministas explicables y computación neutrosófica experimental.

THEMIS es una iniciativa independiente de investigación y desarrollo del Ing. Jorge Andrés Urgilés.

> **Aviso.** THEMIS **no** es un sistema oficial del IESS ni de ninguna institución, no sustituye a autoridades, no emite dictámenes jurídicos y no clasifica empresas como infractoras. Sus resultados son indicios y discrepancias para revisión humana.

## Estado

| Aspecto | Estado |
|---|---|
| Fase | **02 DIKE**, PROMPT 021: [fundamento de reglas versionadas](docs/DIKE-VERSIONED-RULES.md), DIK-08. |
| Línea base documental | [ERS v0.7](docs/THEMIS-ERS-v0.7.md), activada por [PROMPT 019](docs/ATHENA-ERS-v0.7-APPROVAL.md). La base sintética y el registro de reglas son internos. |
| Implementación | Identidad, auditoría, directorio e importación CSV sintéticos; expediente privado de datos básicos. Evidencia en `docs/BACKLOG.md`. |
| Datos | Solo se usarán datos **sintéticos** hasta la Puerta B (ver `docs/ROADMAP.md`). |
| Instalación | Docker Engine, plugin Compose, Git y Python para el chequeo de humo; no necesita una cuenta remota. |

## Alcance del MVP (0.1)

- Directorio experimental de sociedades **sintéticas** (búsqueda por identificador y razón social).
- Expedientes privados: obligaciones declaradas, abonos y asignaciones, períodos trabajados y de afiliación, cuestionario de indicios contractuales.
- Motor de reglas versionadas con fecha de corte explícita y hallazgos explicables en cuatro dimensiones independientes (pagos, afiliación, mora patronal, indicios contractuales).
- Informe privado HTML imprimible.
- Demostración de mora patronal con certificados sintéticos.
- APOLLO: evaluación neutrosófica experimental (T, I, F) comparada con métodos determinista y difuso.
- Demostración local; sin infraestructura contratada ni servicios externos.

Fuera del MVP: registro abierto, datos reales, OCR, RAG, IA generativa, rankings, listas negras, scraping e integraciones institucionales. Ver [ERS v0.7](docs/THEMIS-ERS-v0.7.md) §1.2.

## Stack previsto

Next.js + TypeScript + Tailwind CSS + shadcn/ui · Python + FastAPI + Pydantic + SQLAlchemy + Alembic · PostgreSQL · Docker Compose · Pytest, Hypothesis, Playwright, Ruff, ESLint. `pg_trgm` se evaluará con el directorio. El repositorio público <https://github.com/jorgeandresur18/THEMIS> es el remoto oficial ([decisión del propietario](docs/ATLAS-PUBLIC-REPOSITORY-DECISION.md)); GitHub Actions y despliegues requieren autorización separada.

## Reconstruir el entorno en otra computadora

Requisitos: Git, Docker Desktop (o Docker Engine con el plugin Compose), Python 3 para los chequeos locales y PowerShell (Windows PowerShell 5.1 o PowerShell 7). El primer build necesita acceso a PyPI, npm y Docker Hub; después, la aplicación funciona sin red externa.

```powershell
git clone https://github.com/jorgeandresur18/THEMIS.git
cd THEMIS
& .\scripts\init-local.ps1        # genera .env.dev y .env.demo: secretos locales, imagen `local` y la cabeza Alembic del código
docker compose --env-file .env.dev up --build --wait --wait-timeout 180
docker compose --env-file .env.demo up --wait --wait-timeout 180
python -B scripts/check-local.py
```

Los secretos, respaldos (`.recovery/`) y volúmenes de datos no se publican: cada instalación genera los suyos y arranca con datos exclusivamente sintéticos. En una instalación nueva, el primer arranque instala la base vacía hasta la revisión declarada. Las actualizaciones posteriores siguen el [procedimiento autorizado](docs/ATLAS-ENVIRONMENTS.md#4-migración-autorizada-de-un-entorno-persistente) y no se hacen con `--build` sobre un entorno con datos. Para crear una cuenta de prueba, ver «Acceso sintético local».

## Ejecutar ATLAS

Desde la raíz y con Docker Desktop en ejecución, en PowerShell:

```powershell
& .\scripts\init-local.ps1
docker compose --env-file .env.dev up --build --wait --wait-timeout 180
docker compose --env-file .env.demo up --wait --wait-timeout 180
python -B scripts/check-local.py
```

- Desarrollo: <http://127.0.0.1:3000>. Demo: <http://127.0.0.1:3010>. Estado: `/api/v1/health` en cada puerto. Si uno está ocupado, cambia `THEMIS_WEB_PORT` en el archivo del perfil.
- El script genera secretos locales distintos por rol y perfil, en archivos ignorados por Git. Cada perfil usa su propia BD, red y volumen. API y PostgreSQL no publican puertos.
- El primer build descarga dependencias e imágenes oficiales fijadas en [ADR-0018](docs/adr/0018-versiones-atlas.md). La ejecución de la aplicación no necesita acceso externo. Si cambia un secreto después de inicializar el volumen, editar el archivo no cambia la contraseña de PostgreSQL.
- **Revisiones:** la cabeza Alembic del código es `0011_temporal_attribution` en `main`; la rama `work/her-07-design` añade `0012_ued_directory` (HER-09, solo en perfiles desechables). DEV y DEMO habituales de esta instalación siguen en `0008_case_periods` con la imagen `prompt013`. Ningún arranque migra una base existente: cada `.env.<perfil>` declara `THEMIS_SCHEMA_REVISION` y `THEMIS_IMAGE_TAG`, `schema-gate` detiene el inicio si no coinciden con la base, y las migraciones siguen el [procedimiento autorizado de ATLAS](docs/ATLAS-ENVIRONMENTS.md). Consulta el estado sin arrancar nada con `python -B scripts/check-local.py status`.
- En `/workspace/cases`, un `worker` puede gestionar sus expedientes y registrar períodos trabajados y de afiliación, obligaciones, abonos y asignaciones. La ficha compara la cobertura declarada al corte elegido. La baja de cuenta se confirma en `/workspace`. Los respaldos y la reconciliación se operan en local según [el procedimiento DIK-12](docs/DATA-LIFECYCLE.md).
- `/directory` conserva acceso sin sesión al catálogo de 36 sociedades ficticias. Un `data_admin` puede registrar `SYN-DIRECTORY` en `/workspace/imports`, elegir una revisión, previsualizar su CSV y confirmar las filas válidas. La confirmación actualiza la procedencia; los atributos societarios siguen generados y de solo lectura.

Ejemplo de CSV de una fila para la revisión sintética `1.0.1` (guardar en UTF-8):

```csv
tax_id_kind,tax_id,legal_name,taxpayer_type,tax_status,sector_code,province,source_updated_at
synthetic,SYN0000000001,EMPRESA SINTÉTICA 0000000001 S.A.,company,active,manufacturing,Azuay,2026-12-14
```
- Detener sin borrar datos: `docker compose --env-file .env.dev down` y `docker compose --env-file .env.demo down`.

### Verificación local

```powershell
docker compose --env-file .env.dev exec -T api ruff check .
docker compose --env-file .env.dev exec -T api ruff format --check .
docker compose --env-file .env.dev exec -T api mypy src tests
docker compose --env-file .env.dev exec -T api pytest -q
docker compose --env-file .env.dev exec -T web npm run lint
docker compose --env-file .env.dev exec -T web npm run typecheck
docker compose --env-file .env.dev run --rm --no-deps migrate alembic current
python -B scripts/check-local.py
```

## Acceso sintético local

```powershell
docker compose --env-file .env.dev run --rm --no-deps migrate python -m themis.dike.identity.cli invite --role worker --number 1
```

Abre `/access` en el perfil elegido, selecciona «Tengo una invitación», pega el token y luego inicia sesión con la credencial emitida. El comando muestra esos valores una sola vez: no compartirlos ni guardarlos en Git. Para un auditor, usar `--role auditor`; `reissue <correo>` revoca las sesiones y emite una contraseña nueva. `grant-role` y `revoke-role` solo están disponibles al operador local.

`& .\scripts\test-dike.ps1` ejecuta la suite PostgreSQL y el ciclo reversible en un proyecto desechable con imágenes `themis-*:test` y credenciales propias (`-Build` las construye), incluidos los dos modos de RLS. Añadir `-Http` para probar el proxy, SSR y el aislamiento de sesiones, expedientes y publicaciones HERMES en los puertos 13240/13241 con ambas imágenes construidas. `& .\scripts\identity-contract.ps1 -Check` verifica OpenAPI y los tipos TypeScript con las dependencias locales instaladas.

## Estructura prevista del repositorio

```
apps/api        API FastAPI (core, dike, hermes, apollo)
apps/web        Interfaz Next.js
packages/contracts  Contrato OpenAPI y tipos generados
infra           Docker Compose y configuración de ejemplo
research        MNEMOSYNE: datos sintéticos, protocolos y experimentos
tests/perf      Pruebas de rendimiento
docs            ERS, SAD, especificaciones y ADR
```

## Documentación

| Documento | Contenido |
|---|---|
| `docs/THEMIS-ERS-v0.4.md` | Especificación de requisitos, revisión 0.4 (conservada intacta) |
| `docs/THEMIS-ERS-v0.5.md` | Borrador histórico, conservado intacto |
| `docs/THEMIS-ERS-v0.6.md` | Línea base anterior, conservada intacta |
| `docs/THEMIS-ERS-v0.7.md` | Línea base documental vigente, aprobada con observaciones |
| `docs/ATHENA-ERS-v0.7-APPROVAL.md` | Aprobación, huellas del paquete revisado y condiciones de habilitación |
| `docs/ATLAS-ENVIRONMENTS.md` | Entornos DEV/DEMO/TEST, protección y migración autorizada |
| `docs/ATLAS-PUBLIC-REPOSITORY-DECISION.md` | Decisión del propietario: repositorio público, auditoría previa y límites |
| `docs/ATHENA-REVIEW-RESOLUTION.md` | Resolución de la auditoría, criterios y fases de verificación |
| `docs/THEMIS-SAD-v0.1.md` | Documento de arquitectura de software |
| `docs/DATA-MODEL.md` | Modelo de datos y diccionario |
| `docs/API-SPEC.md` | Contrato de la API REST v1 |
| `docs/SECURITY.md` | Seguridad, autenticación, autorización y privacidad |
| `docs/DATA-GOVERNANCE.md` | Gobernanza de datos, fuentes y retención |
| `docs/TEST-PLAN.md` | Estrategia de pruebas (HEPHAESTUS) |
| `docs/TRACEABILITY-MATRIX.md` | Trazabilidad requisitos ↔ componentes ↔ pruebas |
| `docs/RESEARCH-METHODOLOGY.md` | Metodología científica (MNEMOSYNE) y especificación de APOLLO |
| `docs/RISK-REGISTER.md` | Registro de riesgos |
| `docs/ROADMAP.md` | Fases, versiones y puertas |
| `docs/BACKLOG.md` | Backlog priorizado |
| `docs/adr/` | Registros de decisiones de arquitectura |

## Colaboración con agentes

Las instrucciones para agentes de programación están en `AGENTS.md` (fuente única). `CLAUDE.md` lo importa para Claude Code.

## Propiedad intelectual

© Ing. Jorge Andrés Urgilés. Todos los derechos reservados. El repositorio es público por [decisión del propietario](docs/ATLAS-PUBLIC-REPOSITORY-DECISION.md), pero no se concede licencia de uso, copia, modificación ni distribución.

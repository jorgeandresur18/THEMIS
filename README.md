# THEMIS

**Labor Intelligence System para Ecuador.** Sistema de inteligencia y transparencia laboral orientado a apoyar el análisis de posibles discrepancias en pagos, afiliación a la seguridad social, mora patronal y condiciones contractuales, con reglas deterministas explicables y computación neutrosófica experimental.

> **Aviso.** THEMIS es una iniciativa independiente de investigación y desarrollo del Ing. Jorge Andrés Urgilés. **No** pertenece a G7 Studio, **no** es un sistema oficial del IESS ni de ninguna institución, no sustituye a autoridades, no emite dictámenes jurídicos y no clasifica empresas como infractoras. Sus resultados son indicios y discrepancias para revisión humana.

## Estado

| Aspecto | Estado |
|---|---|
| Fase | **00 ATHENA**: arquitectura y planificación (documentos en revisión) |
| Implementación | **No iniciada.** Este repositorio contiene solo documentación. |
| Datos | Solo se usarán datos **sintéticos** hasta la Puerta B (ver `docs/ROADMAP.md`). |
| Instalación | Se documentará en la fase 01 ATLAS. |

## Alcance del MVP (0.1)

- Directorio experimental de sociedades **sintéticas** (búsqueda por identificador y razón social).
- Expedientes privados: obligaciones declaradas, abonos y asignaciones, períodos trabajados y de afiliación, cuestionario de indicios contractuales.
- Motor de reglas versionadas con fecha de corte explícita y hallazgos explicables en cuatro dimensiones independientes (pagos, afiliación, mora patronal, indicios contractuales).
- Informe privado HTML imprimible.
- Demostración de mora patronal con certificados sintéticos.
- APOLLO: evaluación neutrosófica experimental (T, I, F) comparada con métodos determinista y difuso.
- Demostración local; sin infraestructura contratada ni servicios externos.

Fuera del MVP: registro abierto, datos reales, OCR, RAG, IA generativa, rankings, listas negras, scraping e integraciones institucionales. Ver `docs/THEMIS-ERS-v0.6.md` §1.2.

## Stack previsto

Next.js + TypeScript + Tailwind CSS + shadcn/ui · Python + FastAPI + Pydantic + SQLAlchemy + Alembic · PostgreSQL · Docker Compose · Pytest, Hypothesis, Playwright, Ruff, ESLint. `pg_trgm` se evaluará con el directorio. ATLAS se verifica localmente; remoto privado y GitHub Actions requieren autorización separada.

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
| `docs/THEMIS-ERS-v0.6.md` | Especificación corregida, pendiente de aprobación |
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

© Ing. Jorge Andrés Urgilés. Todos los derechos reservados. Repositorio privado; no se concede licencia de uso, copia ni distribución.

# ADR-0018: Versiones reproducibles de ATLAS

- **Estado:** Adoptado para ATLAS local según PROMPT 005.
- **Requisitos:** RNF-08/12; ATL-03/04.

| Elemento | Versión elegida |
|---|---|
| Python | 3.13.18 en contenedor; `>=3.12,<3.14` en manifiesto, con 3.12.0 disponible en Windows |
| Node.js / npm | 24.18.1 LTS / gestor de referencia 11.16.0 |
| PostgreSQL | 17.12, distribución Alpine |
| Web | Next.js 16.5.1, React 19.3.1, TypeScript 5.9.3, ESLint 10.17.0 |
| API | FastAPI 0.168.0, Uvicorn 0.56.0, SQLAlchemy 2.1.10, Psycopg 3.3.10, Alembic 1.20.1 |
| Herramientas | uv 0.13.15, Ruff 0.17.7, Pytest 9.2.0, HTTPX 0.29.0, mypy 2.4.1 en el lock |
| Comprobadas en el equipo | Git 2.47.1.windows.1, Docker Engine 29.10.1, Docker Compose 5.8.1 |

## Decisión

Usar npm por disponibilidad y reproducir con `npm ci`. ESLint combina el plugin de Next de la misma versión y `typescript-eslint` 8.75.0; el preset completo de Next arrastra plugins que todavía no declaran compatibilidad con ESLint 10. `uv sync --locked` usa `uv.lock` con hashes de artefactos y versiones transitivas. Los Dockerfiles y Compose fijan digests de las imágenes base, y `uv` se instala dentro del contenedor o en `.tools/` si se necesitan comprobaciones nativas. No se instala ningún gestor global.

La red de instalación solo se usa para artefactos oficiales; la aplicación en ejecución usa exclusivamente sus servicios locales. Se difieren bibliotecas UI, herramientas científicas y extensiones de BD sin consumidor. Para actualizar, regenerar locks y volver a ejecutar compilación, pruebas y humo local de ambos perfiles.

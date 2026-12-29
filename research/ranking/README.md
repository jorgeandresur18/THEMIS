# Prototipo de indicadores y clasificación de organizaciones (037)

Implementa con **datos ficticios** la [propuesta metodológica](../../docs/RANKING-METHODOLOGY-PROPOSAL.md), §3 a §5. Está en la rama `work/ranking-prototype`, separada de RC1, y no se integra en la aplicación.

- **Solo biblioteca estándar de Python 3.12.** Sin dependencias, base de datos, red ni servidor.
- **Aislado:** no importa nada de `themis`, de la API ni de la base científica; una prueba revisa las importaciones.
- **Datos ficticios:** organizaciones `SYN-ORG-…` llamadas «ORGANIZACIÓN SINTÉTICA …» (RB-14), con tasas latentes al azar y respuestas con los códigos de S1 v0.4.
- **Sin puntuación compuesta:** cada indicador se clasifica por separado, en grupos y no en posiciones.
- **El informe es interno:** muestra intervalos y estimaciones para revisar el método; no es un formato de publicación.

| Módulo | Contenido |
|---|---|
| `synth.py` | Organizaciones y respuestas ficticias |
| `indicators.py` | Seis indicadores, denominadores, intervalo de Wilson, contracción beta-binomial, supresión bajo `n_min` y grupos frente a la referencia global o por actividad |
| `report.py` | Informe interno en Markdown |

## Uso

Desde `research/ranking`:

```
python -m ranking_proto.report --orgs 30 [--seed N] [--by-activity]
python -m pytest -q
```

Para Ruff y mypy estricto se usa `pyproject.toml`, igual que en `research/mnemosyne`.

## Ranking Explorer (038)

Explorador visual experimental en `apps/web/app/ranking-prototype/`, con **datos simulados** y solo en local. No usa la API científica de RC1, la base del piloto ni respuestas reales, y el perfil público lo trata como módulo interno (404).

- `export.py` genera `out/SYN-RANK-0.1.json` (no se versiona) con el motor de `indicators.py`: grupos frente a la referencia global y por sector, territorios (mínimo 30 respuestas y 3 organizaciones) y, por separado, respuestas desfavorables, favorables y fuera del denominador, para un análisis neutrosófico futuro que no se implementa.
- Con `--dpa`, usa los códigos del catálogo DPA 2026 de la carpeta de custodia, comprobado por su huella; el archivo solo contiene códigos. El mapa y los nombres se leen de la custodia en el servidor (`THEMIS_RANKING_TERRITORY_DIR`) y nunca se copian en el repositorio.

Desde la raíz del repositorio (Python 3.12 y Node 24, con `apps/web/node_modules` instalado):

```
& .\scripts\ranking\start-ranking-prototype.ps1    # http://127.0.0.1:13251/ranking-prototype
& .\scripts\ranking\stop-ranking-prototype.ps1
```

Opciones de inicio: `-Port`, `-TerritoryDir` (por omisión `D:\H11-CUSTODIA\servir`; sin ella no hay mapa) y `-Rebuild` tras cambiar la web.

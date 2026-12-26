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

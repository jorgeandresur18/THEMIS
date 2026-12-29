"""Informe INTERNO en Markdown con datos FICTICIOS (037). Nunca se publica.

Uso: python -m ranking_proto.report [--seed N] [--orgs N] [--by-activity]
"""

from __future__ import annotations

import argparse

from .indicators import INDICATORS, Evaluation, Tier, evaluate
from .synth import organisations, responses

HEADER = (
    "# Prototipo de clasificación: informe interno con datos FICTICIOS\n\n"
    "Todas las organizaciones son sintéticas. Describe lo declarado: no determina "
    "incumplimientos ni evalúa casos individuales. Cada indicador se presenta por separado, "
    "sin puntuación global.\n"
)


def render(evaluations: list[Evaluation], names: dict[str, str]) -> str:
    out = [HEADER]
    for ev in evaluations:
        ref = ev.results[0].reference if ev.results else 0.0
        out.append(f"\n## {ev.indicator.code}: {ev.indicator.label}\n")
        out.append(
            f"Organizaciones clasificadas: {len(ev.results)}; con datos insuficientes: "
            f"{ev.suppressed}. Referencia global aproximada: {ref:.0%}.\n"
        )
        for tier in Tier:
            members = [r for r in ev.results if r.tier is tier]
            # Orden interno por la estimación contraída; lo publicable iría por orden alfabético.
            members.sort(key=lambda r: r.shrunk, reverse=True)
            out.append(f"\n### {tier.value} ({len(members)})\n")
            for r in members:
                out.append(
                    f"- {names[r.org]}: n = {r.n}, intervalo {r.low:.0%}–{r.high:.0%}, "
                    f"estimación contraída {r.shrunk:.0%}"
                )
    return "\n".join(out) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=20261226)
    parser.add_argument("--orgs", type=int, default=30)
    parser.add_argument("--by-activity", action="store_true")
    args = parser.parse_args()
    orgs = organisations(args.orgs, args.seed)
    rows = responses(orgs, args.seed + 1)
    evaluations = [evaluate(rows, i, by_activity=args.by_activity) for i in INDICATORS]
    print(render(evaluations, {o.ref: o.name for o in orgs}), end="")


if __name__ == "__main__":
    main()

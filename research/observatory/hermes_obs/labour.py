"""Labour indicators of an organisation from R1, for the public directory sheets (056).

Only the contract and its disclosure gate. No R1 response reaches this package: a future,
separately authorised step will hand it the aggregates of a frozen snapshot (MNE-09/10), already
grouped by organisation with the custody key, never the responses. Until then every sheet says
«Sin información suficiente para generar indicadores laborales» and the build carries no block.

The gate publishes an organisation's indicators only when all of this holds, and otherwise the
whole block is «insufficient» (never a partial block, never how many responses exist):
- an explicit publication act (the count of responses never publishes anything by itself);
- at least ``MIN_CELL`` responses in the base of every published indicator and at least
  ``MIN_CELL`` responses of the organisation in total;
- every cell of a table under ``MIN_CELL`` suppressed, with a complementary suppression when a
  single hidden cell would be recoverable from the total;
- no testimony, free text or score: proportions with their base only (RB-13, RB-19).
The figures are statements of participants, not legally established infringements.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

FORMAT = "THEMIS-LABOUR-ORG v1"
MIN_CELL = 10
INSUFFICIENT = "Sin información suficiente para generar indicadores laborales"
SOURCE = "Cuestionario voluntario de THEMIS (R1)"


@dataclass(frozen=True)
class IndicatorInput:
    key: str
    label: str
    # Counts of one table of the organisation: category -> responses; ``positive`` is published.
    cells: Mapping[str, int]
    positive: str


def suppressed_cells(cells: Mapping[str, int]) -> frozenset[str]:
    """Cells under MIN_CELL, plus the smallest visible one when only one would be hidden."""
    hidden = {k for k, n in cells.items() if 0 < n < MIN_CELL}
    if len(hidden) == 1:
        visible = [k for k, n in cells.items() if k not in hidden and n > 0]
        if visible:
            hidden.add(min(visible, key=lambda k: (cells[k], k)))
    return frozenset(hidden)


def insufficient() -> dict[str, Any]:
    return {"format": FORMAT, "status": "insufficient", "message": INSUFFICIENT, "source": SOURCE}


def organisation_block(
    indicators: Sequence[IndicatorInput],
    *,
    total: int,
    publication_act: str | None,
    updated_on: str,
    coverage: str,
    uncertainty: str,
) -> dict[str, Any]:
    """The block of one sheet: published only when the gate holds, «insufficient» otherwise."""
    if not publication_act or total < MIN_CELL or not indicators:
        return insufficient()
    out: list[dict[str, Any]] = []
    for ind in indicators:
        base = sum(ind.cells.values())
        if base < MIN_CELL or ind.positive not in ind.cells:
            return insufficient()
        hidden = suppressed_cells(ind.cells)
        if ind.positive in hidden:
            out.append({"key": ind.key, "label": ind.label, "share": None, "base": None})
        else:
            out.append(
                {
                    "key": ind.key,
                    "label": ind.label,
                    "share": round(ind.cells[ind.positive] / base, 4),
                    "base": base,
                }
            )
    return {
        "format": FORMAT,
        "status": "published",
        "publication_act": publication_act,
        "updated_on": updated_on,
        "coverage": coverage,
        "uncertainty": uncertainty,
        "source": SOURCE,
        "indicators": out,
    }

"""056: disclosure gate of the labour indicators of an organisation (fabricated counts)."""

from __future__ import annotations

from hermes_obs.labour import (
    INSUFFICIENT,
    MIN_CELL,
    IndicatorInput,
    organisation_block,
    suppressed_cells,
)

E1 = IndicatorInput("E1", "Sin afiliación declarada", {"V": 12, "F": 30, "I": 3}, "V")


def block(**overrides: object) -> dict[str, object]:
    values: dict[str, object] = {
        "total": 45,
        "publication_act": "SYN-ACTA-PUB",
        "updated_on": "2027-04-01",
        "coverage": "cobertura 93 %",
        "uncertainty": "límites SA-03",
    }
    values.update(overrides)
    return organisation_block([E1], **values)  # type: ignore[arg-type]


def test_without_an_act_or_enough_responses_nothing_is_published() -> None:
    for result in (block(publication_act=None), block(total=MIN_CELL - 1)):
        assert result["status"] == "insufficient" and result["message"] == INSUFFICIENT
        assert "indicators" not in result and "total" not in result


def test_a_small_base_voids_the_whole_block() -> None:
    small = IndicatorInput("E3", "x", {"V": 2, "F": 5}, "V")
    result = organisation_block(
        [E1, small],
        total=45,
        publication_act="A",
        updated_on="d",
        coverage="c",
        uncertainty="u",
    )
    assert result["status"] == "insufficient"


def test_small_cells_are_suppressed_with_their_complement() -> None:
    assert suppressed_cells({"V": 12, "F": 30, "I": 3}) == {"I", "V"}
    assert suppressed_cells({"V": 12, "F": 30}) == frozenset()
    result = block()
    assert result["status"] == "published"
    indicators = result["indicators"]
    assert isinstance(indicators, list)
    assert indicators == [{"key": "E1", "label": "Sin afiliación declarada", "share": None, "base": None}]
    ok = IndicatorInput("E1", "x", {"V": 12, "F": 30, "I": 10}, "V")
    published = organisation_block(
        [ok], total=52, publication_act="A", updated_on="d", coverage="c", uncertainty="u"
    )
    assert published["indicators"] == [{"key": "E1", "label": "x", "share": 0.2308, "base": 52}]

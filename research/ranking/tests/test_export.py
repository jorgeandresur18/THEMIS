"""Pruebas del conjunto FICTICIO del explorador (038)."""

from __future__ import annotations

import json
import unittest

from ranking_proto.export import build
from ranking_proto.indicators import INDICATORS, evaluate
from ranking_proto.synth import organisations, responses

CANTONS = {f"{p:02d}": [f"{p:02d}01", f"{p:02d}02"] for p in range(1, 25)}


class Export(unittest.TestCase):
    doc: dict[str, object]

    @classmethod
    def setUpClass(cls) -> None:
        cls.doc = build(seed=7, count=60, cantons=CANTONS)

    def test_deterministic(self) -> None:
        again = build(seed=7, count=60, cantons=CANTONS)
        self.assertEqual(json.dumps(self.doc, sort_keys=True), json.dumps(again, sort_keys=True))

    def test_matches_engine(self) -> None:
        """Los grupos del conjunto son los del motor de 037, sin recalcularlos de otra forma."""
        orgs = organisations(60, 7)
        rows = responses(orgs, 8)
        cells = {o["ref"]: o["indicators"] for o in self.doc["organisations"]}  # type: ignore[attr-defined]
        tiers = {"more": "MORE", "indistinct": "INDISTINCT", "less": "LESS"}
        for ind in INDICATORS:
            ev = evaluate(rows, ind)
            self.assertEqual(
                ev.suppressed, sum(1 for c in cells.values() if c[ind.code]["global"] is None)
            )
            for r in ev.results:
                est = cells[r.org][ind.code]["global"]
                self.assertEqual(tiers[est["tier"]], r.tier.name)
                self.assertAlmostEqual(est["low"], r.low, places=4)

    def test_counts_kept_apart(self) -> None:
        """Desfavorables, favorables y fuera del denominador se conservan por separado."""
        for org in self.doc["organisations"]:  # type: ignore[attr-defined]
            for cell in org["indicators"].values():
                self.assertLessEqual(cell["k"], cell["n"])
                self.assertEqual(cell["n"] + cell["excluded"], org["responses"])

    def test_no_composite_score_and_synthetic(self) -> None:
        text = json.dumps(self.doc, ensure_ascii=False).lower()
        for word in ("score", "rank\"", "puntuaci", "infract", "incumpl"):
            self.assertNotIn(word, text)
        for org in self.doc["organisations"]:  # type: ignore[attr-defined]
            self.assertTrue(org["ref"].startswith("SYN-") and "SINTÉTICA" in org["name"])
            self.assertEqual(set(org["indicators"]), {i.code for i in INDICATORS})

    def test_territories(self) -> None:
        groups = self.doc["groups"]
        provinces = groups["province"]  # type: ignore[index]
        self.assertNotIn("14", provinces)  # sin organizaciones simuladas
        total = sum(p["responses"] for p in provinces.values())
        self.assertEqual(total, self.doc["responses"])
        for code, p in groups["canton"].items():  # type: ignore[index]
            self.assertIn(code, CANTONS[code[:2]])
            self.assertGreater(p["responses"], 0)


if __name__ == "__main__":
    unittest.main()

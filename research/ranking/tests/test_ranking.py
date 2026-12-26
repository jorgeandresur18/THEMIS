"""Pruebas del prototipo de clasificación (037). Solo datos FICTICIOS."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

from ranking_proto import indicators
from ranking_proto.indicators import INDICATORS, Tier, classify, evaluate, wilson
from ranking_proto.report import render
from ranking_proto.synth import Organisation, organisations, responses

ROOT = Path(__file__).resolve().parents[1]
IND = {i.code: i for i in INDICATORS}


def rows_for(org: str, answers: list[object], variable: str = "V05") -> list[dict[str, object]]:
    return [{"ORG": org, "V20": "act_g01", variable: a} for a in answers]


class Wilson(unittest.TestCase):
    def test_known_values(self) -> None:
        low, high = wilson(5, 10)
        self.assertAlmostEqual(low, 0.2366, places=4)
        self.assertAlmostEqual(high, 0.7634, places=4)
        low, high = wilson(0, 10)
        self.assertEqual(low, 0.0)
        self.assertAlmostEqual(high, 0.2775, places=4)


class Denominator(unittest.TestCase):
    def test_nonsubstantive_and_not_due_yet_are_excluded(self) -> None:
        for state in ("NS", "PNR", "OM", "AB", "NA", "SE", "not_due_yet", None):
            self.assertIsNone(classify(IND["IND-D13"], state), state)
        self.assertTrue(classify(IND["IND-D13"], "not_received"))
        self.assertFalse(classify(IND["IND-D13"], "received"))
        self.assertTrue(classify(IND["IND-DES"], ["ss_contribution", "other_unexplained"]))
        self.assertFalse(classify(IND["IND-DES"], ["none"]))
        self.assertIsNone(classify(IND["IND-DES"], "NS"))

    def test_profit_sharing_and_hours_are_not_indicators(self) -> None:
        self.assertFalse({"V14_04", "V08"} & {i.variable for i in INDICATORS})


class Classification(unittest.TestCase):
    def test_small_organisations_are_suppressed(self) -> None:
        rows = rows_for("SYN-ORG-A", ["no"] * 9) + rows_for("SYN-ORG-B", ["yes"] * 40)
        ev = evaluate(rows, IND["IND-AFI"], n_min=10)
        self.assertEqual(ev.suppressed, 1)
        self.assertEqual([r.org for r in ev.results], ["SYN-ORG-B"])

    def test_extreme_latent_rates_are_recovered(self) -> None:
        rates = {"low": 0.02, "high": 0.8}
        orgs = [
            Organisation(
                f"SYN-ORG-{k}",
                f"ORGANIZACIÓN SINTÉTICA {k}",
                "act_g01",
                tuple((v, rate) for v in ("V05", "V12", "V14_02", "V14_03", "V14_01", "V13")),
            )
            for k, rate in rates.items()
        ] + organisations(
            30, 7, fixed=dict.fromkeys(("V05", "V12", "V14_02", "V14_03", "V14_01", "V13"), 0.3)
        )
        rows = responses(orgs, 8, per_org=(80, 80))
        for indicator in INDICATORS:
            tiers = {r.org: r.tier for r in evaluate(rows, indicator).results}
            self.assertIs(tiers["SYN-ORG-high"], Tier.MORE, indicator.code)
            self.assertIs(tiers["SYN-ORG-low"], Tier.LESS, indicator.code)

    def test_false_classifications_with_homogeneous_organisations(self) -> None:
        fixed = dict.fromkeys(("V05", "V12", "V14_02", "V14_03", "V14_01", "V13"), 0.3)
        rows = responses(organisations(300, 11, fixed=fixed), 12, per_org=(30, 30))
        ev = evaluate(rows, IND["IND-AFI"])
        more = sum(r.tier is Tier.MORE for r in ev.results) / len(ev.results)
        # Nominal: cerca del 2,5 %. Sirve para dimensionar D-RK-03, no para fijarla.
        self.assertLess(more, 0.06)

    def test_reference_by_activity(self) -> None:
        rows = rows_for("SYN-ORG-A", ["no"] * 20) + rows_for("SYN-ORG-B", ["yes"] * 20)
        rows += [{"ORG": "SYN-ORG-C", "V20": "act_g02", "V05": "no"} for _ in range(20)]
        ev = evaluate(rows, IND["IND-AFI"], by_activity=True)
        refs = {r.org: r.reference for r in ev.results}
        self.assertEqual((refs["SYN-ORG-A"], refs["SYN-ORG-C"]), (0.5, 1.0))


class Safeguards(unittest.TestCase):
    def test_no_composite_score(self) -> None:
        names = {n.lower() for n in dir(indicators)}
        self.assertFalse({n for n in names if any(w in n for w in ("score", "composite", "index"))})

    def test_report_is_deterministic_fictitious_and_never_says_infringer(self) -> None:
        orgs = organisations(20, 3)
        rows = responses(orgs, 4)
        names = {o.ref: o.name for o in orgs}
        text = render([evaluate(rows, i) for i in INDICATORS], names)
        again = render([evaluate(responses(orgs, 4), i) for i in INDICATORS], names)
        self.assertEqual(text, again)
        self.assertNotRegex(text.lower(), r"infract|\bincumple\b|\bincumplidora")
        self.assertTrue(all(o.ref.startswith("SYN-") and "SINTÉTICA" in o.name for o in orgs))

    def test_isolated_imports(self) -> None:
        allowed = {
            "__future__",
            "argparse",
            "ast",
            "collections",
            "dataclasses",
            "enum",
            "hashlib",
            "json",
            "math",
            "pathlib",
            "random",
            "unittest",
            "ranking_proto",
        }
        for path in [*ROOT.glob("ranking_proto/*.py"), *ROOT.glob("tests/*.py")]:
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Import):
                    mods = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    mods = [node.module]
                else:
                    continue
                for mod in mods:
                    self.assertIn(mod.split(".")[0], allowed, f"{path.name}: {mod}")


if __name__ == "__main__":
    unittest.main()

"""MNE-08: reproducibilidad, coherencia, cobertura de RF-42, PA-16 y aislamiento."""

from __future__ import annotations

import ast
import copy
import dataclasses
import pathlib
from collections import Counter
from unittest import mock

from mnemosyne_synth import instrument
from mnemosyne_synth.analysis import denominators, marginal
from mnemosyne_synth.catalog import syn_cat_v1
from mnemosyne_synth.generator import (
    GENERATOR_VERSION,
    ImportLedger,
    canonical_bytes,
    generate,
    import_batch,
    to_csv,
)
from mnemosyne_synth.instrument import (
    ITEM_BY_VAR,
    ITEMS,
    RECORD_COLUMNS,
    STATE_CODES,
    VARIABLES,
    VersionIntegrityError,
    check_version_integrity,
    default_registry,
    spec_fingerprint,
)
from mnemosyne_synth.rules import Rejection, derive, presentation_condition, validate_snapshot_kind

from .support import CAT, REG, Case

SEED, N = 20261216, 500
# Huella de referencia de GENERATOR_VERSION con (SEED, N). Cambiarla exige versión nueva.
GOLDEN_SHA256 = "276e217c224fcaf1b492d7808aca4cd9e437f35876fca198de50f04e0330aa49"
# v0.1.0 (S0 v0.1) producía e39eee3b…b6d8; la diferencia se debe solo a HARM-02 y a M01a.
DATA = generate(SEED, N, syn_cat_v1())


class Reproducibility(Case):
    def test_same_seed_same_bytes(self) -> None:
        again = generate(SEED, N, syn_cat_v1())
        self.assertEqual(canonical_bytes(again.records), canonical_bytes(DATA.records))
        self.assertEqual(again.manifest, DATA.manifest)

    def test_golden_digest(self) -> None:
        self.assertEqual(DATA.manifest["records_sha256"], GOLDEN_SHA256)
        self.assertEqual(DATA.manifest["generator_version"], GENERATOR_VERSION)

    def test_other_seed_differs(self) -> None:
        other = generate(SEED + 1, N, syn_cat_v1())
        self.assertNotEqual(other.manifest["records_sha256"], DATA.manifest["records_sha256"])

    def test_seed_must_be_explicit_int(self) -> None:
        with self.assertRaises(TypeError):
            # Violación de tipo intencionada: la semilla debe ser un entero explícito.
            generate("1", 5, syn_cat_v1())  # type: ignore[arg-type]


class Consistency(Case):
    def test_every_record_valid_and_synthetic(self) -> None:
        for r in DATA.records:
            self.assertValid(r)
            self.assertEqual(tuple(r), RECORD_COLUMNS)  # ningún hecho latente sale del generador
            self.assertTrue(str(r["K01"]).startswith("SYN") and str(r["K02"]).startswith("SYN"))
        self.assertTrue(DATA.manifest["synthetic"])

    def test_applicability_rules(self) -> None:
        for r in DATA.records:
            for var in ("V02", "V16", "V06b", "V06c"):
                self.assertEqual(r[var] == "SE", not presentation_condition(var, r, CAT))
            for var in VARIABLES:
                v = r[var]
                if isinstance(v, str) and v in STATE_CODES:
                    self.assertIn(v, ITEM_BY_VAR[var].states)

    def test_denominators_close(self) -> None:
        n = len(DATA.records)
        for var in VARIABLES:
            self.assertEqual(sum(marginal(DATA.records, var).values()), n)
            d = denominators(DATA.records, var)
            self.assertEqual(d.N_apl, n - d.NA - d.SE)
            self.assertGreaterEqual(d.N_sus, 0)
        self.assertEqual(
            denominators(DATA.records, "V06b").N_apl, marginal(DATA.records, "V06a")["yes"]
        )

    def test_derivations_never_impute(self) -> None:
        for r in DATA.records:
            before = copy.deepcopy(r)
            d = derive(r, CAT)
            self.assertEqual(r, before)
            self.assertIn(d.V01, {"SYN-R1", "SYN-R2", "SYN-R4", "region_multi", "region_unknown"})


class Coverage(Case):
    """RF-42: no respuesta, contradicción, duplicado, celda pequeña; requisitos de §4 del prompt."""

    def test_profiles_and_exits(self) -> None:
        profiles = Counter(lbl["profile"] for lbl in DATA.labels)
        for p in (
            "complete",
            "nonresponse",
            "partial",
            "contradiction",
            "territorial",
            "small_cell",
            "empty_submission",
            "duplicate",
        ):
            self.assertGreater(profiles[p], 0, p)
        self.assertTrue(
            {"declined_c1", "ended_f1", "ended_f2", "abandoned"}
            <= set(DATA.sessions_without_record)
        )

    def test_all_states_and_codes_present(self) -> None:
        seen = Counter[str]()
        for var in VARIABLES:
            seen.update(marginal(DATA.records, var).keys())
        for state in STATE_CODES:
            self.assertGreater(seen[state], 0, state)
        for var in ("V17", "V04", "V08", "V09", "V11", "V12"):
            self.assertTrue(set(ITEM_BY_VAR[var].codes) <= set(marginal(DATA.records, var)), var)
        v02 = marginal(DATA.records, "V02")
        for code in ("multi_province", "special_or_undetermined", "SYN-P05"):
            self.assertGreater(v02[code], 0, code)

    def test_edge_cases(self) -> None:
        derived = [derive(r, CAT) for r in DATA.records]
        self.assertTrue(any(d.IL1 for d in derived))
        self.assertTrue(any(d.CD5 == "V" for d in derived))
        self.assertTrue(any(d.JV for d in derived))
        for p in ("P1", "P2", "P3"):
            self.assertTrue(any(d.P == p for d in derived), p)
        k02 = Counter(r["K02"] for r in DATA.records)
        self.assertTrue(any(c > 1 for c in k02.values()))  # duplicados técnicos
        # Cantón no reencontrado tras cambiar la provincia: AB con ítems posteriores respondidos
        self.assertTrue(any(r["V16"] == "AB" and r["V03"] != "AB" for r in DATA.records))
        self.assertTrue(any(r["V06c"] == "yes" and r["V05"] == "no" for r in DATA.records))


class ChannelC(Case):
    def test_csv_round_trip_and_rl07(self) -> None:
        text = to_csv(DATA.records)
        ledger = ImportLedger()
        res = import_batch(text, CAT, REG, ledger)
        self.assertIsNone(res.batch_rejected)
        self.assertEqual(res.rejected, [])
        unique = len({r["K02"] for r in DATA.records})
        self.assertEqual(len(res.accepted), unique)
        self.assertEqual(len(res.duplicates), len(DATA.records) - unique)
        again = import_batch(text, CAT, REG, ledger)  # mismo lote: RL-07 por huella y posición
        self.assertEqual(again.accepted, [])

    def test_rejected_rows_do_not_copy_values(self) -> None:
        bad = dict(DATA.records[0], V05="maybe")
        res = import_batch(to_csv([bad]), CAT, REG, ImportLedger())
        self.assertEqual(res.rejected, [(1, "RL-04 (a)")])

    def test_rl11_real_snapshot(self) -> None:
        with self.assertRaises(Rejection):
            validate_snapshot_kind(DATA.records, "real")
        validate_snapshot_kind(DATA.records, "synthetic")


class PA16(Case):
    def test_version_fingerprint_pinned(self) -> None:
        check_version_integrity(default_registry())
        self.assertEqual(DATA.manifest["instrument_fingerprint"], spec_fingerprint())

    def test_changed_instrument_requires_new_version(self) -> None:
        altered = (dataclasses.replace(ITEMS[0], codes=ITEMS[0].codes + ("new_code",)),) + ITEMS[1:]
        with mock.patch.object(instrument, "ITEMS", altered):
            with self.assertRaises(VersionIntegrityError):
                check_version_integrity(default_registry())

    def test_items_are_immutable(self) -> None:
        with self.assertRaises(dataclasses.FrozenInstanceError):
            # Violación intencionada: los ítems son inmutables (PA-16).
            ITEMS[0].codes = ()  # type: ignore[misc]

    def test_state_codes_disjoint_from_values(self) -> None:
        for item in ITEMS:
            self.assertFalse(set(item.codes) & STATE_CODES, item.item_id)

    def test_historical_fingerprints_reproducible(self) -> None:
        reg = default_registry()
        v01 = instrument.fingerprint_of(
            instrument.s0_v01_items(),
            version="SYN-INSTR-S0-v0.1",
            catalog=instrument.CATALOG_VERSION,
            dictionary=None,
            algorithm=instrument.FP_V1,
        )
        self.assertEqual(v01, reg["SYN-INSTR-S0-v0.1"].fingerprint)
        self.assertEqual(reg["SYN-INSTR-S0-v0.1"].fingerprint_algorithm, instrument.FP_V1)
        self.assertEqual(reg[instrument.INSTRUMENT_VERSION].fingerprint_algorithm, instrument.FP_V2)
        self.assertEqual(spec_fingerprint(), reg[instrument.INSTRUMENT_VERSION].fingerprint)

    def test_fingerprint_algorithm_guards(self) -> None:
        common = {"version": "SYN-X", "catalog": "SYN-CAT-v1"}
        with self.assertRaises(ValueError):
            instrument.fingerprint_of(ITEMS, dictionary=None, algorithm=instrument.FP_V2, **common)
        with self.assertRaises(ValueError):
            instrument.fingerprint_of(ITEMS, dictionary="SYN-D", algorithm="SYN-FP-9", **common)
        # Los dos algoritmos producen huellas distintas para el mismo contenido.
        a = instrument.fingerprint_of(
            ITEMS, dictionary="SYN-D", algorithm=instrument.FP_V2, **common
        )
        b = instrument.fingerprint_of(ITEMS, dictionary=None, algorithm=instrument.FP_V1, **common)
        self.assertNotEqual(a, b)

    def test_reintroduced_retired_code_fails_integrity(self) -> None:
        idx = next(n for n, i in enumerate(ITEMS) if i.variable == "V14_01")
        altered = list(ITEMS)
        altered[idx] = dataclasses.replace(ITEMS[idx], codes=("included", "receives"))
        with mock.patch.object(instrument, "ITEMS", tuple(altered)):
            reg = default_registry()
            entry = reg[instrument.INSTRUMENT_VERSION]
            reg[instrument.INSTRUMENT_VERSION] = dataclasses.replace(
                entry, fingerprint=spec_fingerprint()
            )
            with self.assertRaises(VersionIntegrityError) as ctx:
                check_version_integrity(reg)
            self.assertIn("retirado", str(ctx.exception))

    def test_retired_version_rejected(self) -> None:
        r = dict(DATA.records[0], M01a="SYN-INSTR-S0-v0.0", M01b="SYN-CONSENT-S0-v0.0")
        self.assertRejected(r, "RL-03")


class Isolation(Case):
    """O-05: lista cerrada de importaciones permitidas para el paquete y las pruebas."""

    # Biblioteca estándar efectivamente usada, más el propio paquete y las pruebas.
    ALLOWED = frozenset(
        {
            "__future__",
            "ast",
            "collections",
            "copy",
            "csv",
            "dataclasses",
            "decimal",
            "fractions",
            "hashlib",
            "io",
            "json",
            "pathlib",
            "random",
            "re",
            "types",
            "typing",
            "unicodedata",
            "unittest",
            "mnemosyne_synth",
            "tests",
        }
    )

    def _imports(self, path: pathlib.Path) -> list[str]:
        names: list[str] = []
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names += [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    names.append(node.module)
                elif node.level > 1:
                    names.append("..")  # nunca se sale del paquete
            elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == "__import__":
                names.append("__import__")
        return names

    def test_allowlisted_imports_only(self) -> None:
        root = pathlib.Path(instrument.__file__).parent.parent
        paths = sorted((root / "mnemosyne_synth").glob("*.py")) + sorted(
            (root / "tests").glob("*.py")
        )
        self.assertGreaterEqual(len(paths), 15)
        for path in paths:
            for name in self._imports(path):
                self.assertIn(name.split(".")[0], self.ALLOWED, f"{path.name}: {name}")

    def test_package_does_not_import_tests(self) -> None:
        pkg = pathlib.Path(instrument.__file__).parent
        for path in pkg.glob("*.py"):
            for name in self._imports(path):
                self.assertNotEqual(name.split(".")[0], "tests", path.name)

    def test_synthetic_names(self) -> None:
        for u in CAT.units:
            self.assertTrue(u.unit_code.startswith("SYN") and "SINTÉTICA" in u.official_name)

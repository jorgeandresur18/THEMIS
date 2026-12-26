"""Reproducible scientific inventory for the disposable R0/S0 profile."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Literal

from .catalog import syn_cat_v1
from .instrument import (
    CATALOG_VERSION,
    CONSENT_VERSION,
    DICTIONARY_VERSION,
    DPA_CATALOG_FILE,
    DPA_CATALOG_SHA256,
    DPA_CATALOG_VERSION,
    DPA_SOURCE_SHA256,
    FP_V1,
    FP_V2,
    INSTRUMENT_VERSION,
    ITEMS,
    RETIRED_CODES,
    S1_DICTIONARY_VERSION,
    S1_INSTRUMENT_VERSION,
    S1_ITEMS,
    S1_V02_INSTRUMENT_VERSION,
    S1_V03_DICTIONARY_VERSION,
    S1_V03_INSTRUMENT_VERSION,
    S1_V03_ITEMS,
    S1_V04_DICTIONARY_VERSION,
    S1_V04_INSTRUMENT_VERSION,
    S1_V04_ITEMS,
    Item,
    canonical_instrument_payload,
    s0_v01_items,
)
from .profile import REAL, REAL_CHECK, DatasetProfile

HISTORICAL_INSTRUMENT = "SYN-INSTR-S0-v0.1"
HISTORICAL_DICTIONARY = "SYN-DICT-v0.1"


@dataclass(frozen=True)
class Artifact:
    code: str
    kind: Literal["algorithm", "dictionary", "catalog", "consent", "instrument"]
    algorithm: str
    payload: bytes
    dictionary: str | None = None
    catalog: str | None = None
    consents: tuple[str, ...] = ()
    retired: bool = False

    @property
    def digest(self) -> str:
        return hashlib.sha256(self.payload).hexdigest()

    @property
    def key(self) -> str:
        return f"algorithm:{self.code}" if self.kind == "algorithm" else self.code


def _canonical(payload: object) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _dictionary(code: str, items: tuple[Item, ...]) -> Artifact:
    variables = {
        i.variable: {
            "codes": i.codes,
            "states": sorted(i.states),
            "territorial": i.territorial,
            "multi": i.multi,
        }
        for i in items
    }
    return Artifact(
        code, "dictionary", FP_V2, _canonical({"version": code, "variables": variables})
    )


def _instrument(
    code: str,
    items: tuple[Item, ...],
    dictionary: str,
    algorithm: str,
    catalog: str = CATALOG_VERSION,
) -> Artifact:
    return Artifact(
        code,
        "instrument",
        algorithm,
        canonical_instrument_payload(
            items, version=code, catalog=catalog, dictionary=dictionary, algorithm=algorithm
        ),
        dictionary,
        catalog,
        (CONSENT_VERSION,),
        retired=code == HISTORICAL_INSTRUMENT,
    )


def scientific_inventory() -> tuple[Artifact, ...]:
    """Historical v0.1 is registered before the retired codes are activated."""
    old_items = s0_v01_items()
    fields = ["catalog", "items", "version"]
    return (
        Artifact(FP_V1, "algorithm", FP_V1, _canonical({"fields": fields, "hash": "SHA-256"})),
        Artifact(
            FP_V2,
            "algorithm",
            FP_V2,
            _canonical({"fields": sorted([*fields, "dictionary"]), "hash": "SHA-256"}),
        ),
        _dictionary(HISTORICAL_DICTIONARY, old_items),
        _dictionary(DICTIONARY_VERSION, ITEMS),
        Artifact(CATALOG_VERSION, "catalog", FP_V2, _canonical(asdict(syn_cat_v1()))),
        Artifact(
            CONSENT_VERSION,
            "consent",
            FP_V2,
            _canonical(
                {
                    "version": CONSENT_VERSION,
                    "scope": "synthetic_r0",
                    "affirmation": "Consentimiento SINTÉTICO afirmado para esta prueba.",
                }
            ),
        ),
        _instrument(HISTORICAL_INSTRUMENT, old_items, HISTORICAL_DICTIONARY, FP_V1),
        _instrument(INSTRUMENT_VERSION, ITEMS, DICTIONARY_VERSION, FP_V2),
        # HER-10b: synthetic S1 variant, with the same consent and catalogue as S0 v0.2.
        _dictionary(S1_DICTIONARY_VERSION, S1_ITEMS),
        _instrument(S1_INSTRUMENT_VERSION, S1_ITEMS, S1_DICTIONARY_VERSION, FP_V2),
        # 029 (ADR-0031): the DPA 2026 catalogue lives in an external custody file; the artifact
        # pins it by SHA-256 and never carries its content.
        Artifact(
            DPA_CATALOG_VERSION,
            "catalog",
            FP_V2,
            _canonical(
                {
                    "version": DPA_CATALOG_VERSION,
                    "file": DPA_CATALOG_FILE,
                    "sha256": DPA_CATALOG_SHA256,
                    "source": {"file": "cdpa2026.xlsx", "sha256": DPA_SOURCE_SHA256},
                }
            ),
        ),
        _instrument(
            S1_V02_INSTRUMENT_VERSION, S1_ITEMS, S1_DICTIONARY_VERSION, FP_V2, DPA_CATALOG_VERSION
        ),
        # 030 (ADR-0032): S1 v0.3 with occupation, affiliation provenance and benefits.
        _dictionary(S1_V03_DICTIONARY_VERSION, S1_V03_ITEMS),
        _instrument(
            S1_V03_INSTRUMENT_VERSION,
            S1_V03_ITEMS,
            S1_V03_DICTIONARY_VERSION,
            FP_V2,
            DPA_CATALOG_VERSION,
        ),
        # 035 (ADR-0032 D32-14): S1 v0.4, one more V04 code (services without an agreed invoice).
        _dictionary(S1_V04_DICTIONARY_VERSION, S1_V04_ITEMS),
        _instrument(
            S1_V04_INSTRUMENT_VERSION,
            S1_V04_ITEMS,
            S1_V04_DICTIONARY_VERSION,
            FP_V2,
            DPA_CATALOG_VERSION,
        ),
    )


def retired_scientific_codes() -> tuple[tuple[str, str, str], ...]:
    return tuple(
        (variable, code, INSTRUMENT_VERSION)
        for variable, codes in sorted(RETIRED_CODES.items())
        for code in codes
    )


# --- Puerta B (ADR-0033, Proposed): inventories of the real profiles -------------------------
# The visible text P-v0.8 (036) that the consent of the verification twin names. Its fingerprint
# is the SHA-256 of textPayload() in apps/web/app/research-prototype/text-version.ts.
TEXT_VERSION = "P-v0.8"
TEXT_FINGERPRINT = "e04c95771956beed25f7e89e92ae5afba776733e31e95fc1e430e0ce39d6a406"

# Verification twin of S1 v0.4 for the real_check profile: the same items, codes and catalogue
# file as SYN-INSTR-S1-v0.4, under THM-CHECK- codes, so the real profile can be checked end to end
# with fabricated answers. It is not the frozen instrument of R1 (B-6) and the production cluster
# refuses every THM-CHECK- code.
REAL_CHECK_INSTRUMENT_VERSION = "THM-CHECK-INSTR-S1-v0.4"
REAL_CHECK_DICTIONARY_VERSION = "THM-CHECK-DICT-S1-v0.4"
REAL_CHECK_CONSENT_VERSION = "THM-CHECK-CONSENT-S1-v0.4"
REAL_CHECK_CATALOG_VERSION = "THM-CHECK-CAT-DPA2026"
# Each served real version and the synthetic version whose items it reproduces exactly.
REAL_CHECK_TWINS: dict[str, str] = {REAL_CHECK_INSTRUMENT_VERSION: S1_V04_INSTRUMENT_VERSION}
REAL_CHECK_CONSENTS: dict[str, str] = {REAL_CHECK_INSTRUMENT_VERSION: REAL_CHECK_CONSENT_VERSION}

# Production (real_r1): empty until the owner freezes the non-SYN versions after CP-10 (B-6).
# With an empty inventory the startup gate refuses to open, so no real campaign can be served.
REAL_PRODUCTION_INSTRUMENTS: tuple[str, ...] = ()


def _fp_v2() -> Artifact:
    fields = sorted(["catalog", "items", "version", "dictionary"])
    return Artifact(FP_V2, "algorithm", FP_V2, _canonical({"fields": fields, "hash": "SHA-256"}))


def real_check_inventory() -> tuple[Artifact, ...]:
    return (
        _fp_v2(),
        _dictionary(REAL_CHECK_DICTIONARY_VERSION, S1_V04_ITEMS),
        Artifact(
            REAL_CHECK_CATALOG_VERSION,
            "catalog",
            FP_V2,
            _canonical(
                {
                    "version": REAL_CHECK_CATALOG_VERSION,
                    "file": DPA_CATALOG_FILE,
                    "sha256": DPA_CATALOG_SHA256,
                    "source": {"file": "cdpa2026.xlsx", "sha256": DPA_SOURCE_SHA256},
                }
            ),
        ),
        Artifact(
            REAL_CHECK_CONSENT_VERSION,
            "consent",
            FP_V2,
            _canonical(
                {
                    "version": REAL_CHECK_CONSENT_VERSION,
                    "scope": "real_verification",
                    "text": {"version": TEXT_VERSION, "sha256": TEXT_FINGERPRINT},
                    "affirmation": "Consentimiento de PRUEBA del perfil real: nadie responde.",
                }
            ),
        ),
        Artifact(
            REAL_CHECK_INSTRUMENT_VERSION,
            "instrument",
            FP_V2,
            canonical_instrument_payload(
                S1_V04_ITEMS,
                version=REAL_CHECK_INSTRUMENT_VERSION,
                catalog=REAL_CHECK_CATALOG_VERSION,
                dictionary=REAL_CHECK_DICTIONARY_VERSION,
                algorithm=FP_V2,
            ),
            REAL_CHECK_DICTIONARY_VERSION,
            REAL_CHECK_CATALOG_VERSION,
            (REAL_CHECK_CONSENT_VERSION,),
        ),
    )


def inventory_for(profile: DatasetProfile) -> tuple[Artifact, ...]:
    if profile == REAL_CHECK:
        return real_check_inventory()
    if profile == REAL:
        return ()
    return scientific_inventory()


def retired_codes_for(profile: DatasetProfile) -> tuple[tuple[str, str, str], ...]:
    return () if profile.real else retired_scientific_codes()

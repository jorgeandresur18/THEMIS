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


# --- Puerta B (ADR-0033): inventories of the real profiles ----------------------------------
# 053 (B-6): the visible text P-v1.0 that both real consents name (information sheet without
# pending markers). Its fingerprint is the SHA-256 of textPayload() in
# apps/web/app/research-prototype/text-version.ts; test_research_dataset_profile checks both agree.
TEXT_VERSION = "P-v1.0"
TEXT_FINGERPRINT = "c4b8a26cba3952fcc1c7e0aee00f62d0b10131234f71290bfdf878ce6efe0fe4"

# Production (real_r1), frozen in 053 (B-6): the items, options and codes of S1 v0.4 and the DPA
# 2026 custody file, under THM- codes, with the consent of the information sheet P-v1.0. A change
# of any visible text or item needs a new version (v1.1) and its anchors.
R1_INSTRUMENT_VERSION = "THM-INSTR-S1-v1.0"
R1_DICTIONARY_VERSION = "THM-DICT-S1-v1.0"
R1_CONSENT_VERSION = "THM-CONSENT-S1-v1.0"
R1_CATALOG_VERSION = "THM-CAT-DPA2026"

# Verification twin (real_check): an exact copy of the production versions under THM-CHECK- codes,
# so the real profile and the opening procedure are checked end to end with fabricated answers in a
# disposable cluster. The production cluster refuses every THM-CHECK- code, and the verification
# cluster refuses every production THM- code.
REAL_CHECK_INSTRUMENT_VERSION = "THM-CHECK-INSTR-S1-v1.0"
REAL_CHECK_DICTIONARY_VERSION = "THM-CHECK-DICT-S1-v1.0"
REAL_CHECK_CONSENT_VERSION = "THM-CHECK-CONSENT-S1-v1.0"
REAL_CHECK_CATALOG_VERSION = "THM-CHECK-CAT-DPA2026"

# Each served real version and the synthetic version whose items it reproduces exactly.
REAL_CHECK_TWINS: dict[str, str] = {REAL_CHECK_INSTRUMENT_VERSION: S1_V04_INSTRUMENT_VERSION}
R1_TWINS: dict[str, str] = {R1_INSTRUMENT_VERSION: S1_V04_INSTRUMENT_VERSION}
REAL_TWINS: dict[str, str] = {**REAL_CHECK_TWINS, **R1_TWINS}
REAL_CONSENTS: dict[str, str] = {
    REAL_CHECK_INSTRUMENT_VERSION: REAL_CHECK_CONSENT_VERSION,
    R1_INSTRUMENT_VERSION: R1_CONSENT_VERSION,
}
# The catalogue code each real profile registers for the DPA 2026 custody file.
REAL_CATALOGS: dict[str, str] = {
    "real_check": REAL_CHECK_CATALOG_VERSION,
    "real_r1": R1_CATALOG_VERSION,
}

REAL_PRODUCTION_INSTRUMENTS: tuple[str, ...] = (R1_INSTRUMENT_VERSION,)


def _fp_v2() -> Artifact:
    fields = sorted(["catalog", "items", "version", "dictionary"])
    return Artifact(FP_V2, "algorithm", FP_V2, _canonical({"fields": fields, "hash": "SHA-256"}))


def _real_inventory(
    instrument: str, dictionary: str, consent: str, catalog: str, scope: str, affirmation: str
) -> tuple[Artifact, ...]:
    return (
        _fp_v2(),
        _dictionary(dictionary, S1_V04_ITEMS),
        Artifact(
            catalog,
            "catalog",
            FP_V2,
            _canonical(
                {
                    "version": catalog,
                    "file": DPA_CATALOG_FILE,
                    "sha256": DPA_CATALOG_SHA256,
                    "source": {"file": "cdpa2026.xlsx", "sha256": DPA_SOURCE_SHA256},
                }
            ),
        ),
        Artifact(
            consent,
            "consent",
            FP_V2,
            _canonical(
                {
                    "version": consent,
                    "scope": scope,
                    "text": {"version": TEXT_VERSION, "sha256": TEXT_FINGERPRINT},
                    "affirmation": affirmation,
                }
            ),
        ),
        Artifact(
            instrument,
            "instrument",
            FP_V2,
            canonical_instrument_payload(
                S1_V04_ITEMS,
                version=instrument,
                catalog=catalog,
                dictionary=dictionary,
                algorithm=FP_V2,
            ),
            dictionary,
            catalog,
            (consent,),
        ),
    )


def real_check_inventory() -> tuple[Artifact, ...]:
    return _real_inventory(
        REAL_CHECK_INSTRUMENT_VERSION,
        REAL_CHECK_DICTIONARY_VERSION,
        REAL_CHECK_CONSENT_VERSION,
        REAL_CHECK_CATALOG_VERSION,
        "real_verification",
        "Consentimiento de PRUEBA del perfil real: nadie responde.",
    )


def real_production_inventory() -> tuple[Artifact, ...]:
    return _real_inventory(
        R1_INSTRUMENT_VERSION,
        R1_DICTIONARY_VERSION,
        R1_CONSENT_VERSION,
        R1_CATALOG_VERSION,
        "real_production",
        "Consentimiento informado afirmado por la persona participante con la hoja P-v1.0.",
    )


def inventory_for(profile: DatasetProfile) -> tuple[Artifact, ...]:
    if profile == REAL_CHECK:
        return real_check_inventory()
    if profile == REAL:
        return real_production_inventory()
    return scientific_inventory()


def retired_codes_for(profile: DatasetProfile) -> tuple[tuple[str, str, str], ...]:
    return () if profile.real else retired_scientific_codes()

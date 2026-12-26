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

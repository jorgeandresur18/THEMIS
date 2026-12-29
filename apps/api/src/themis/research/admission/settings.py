"""Configuration of the channel A form in the shared API process (ADR-0021 §2.2, DH4-02).

The research form is enabled only by a known dataset profile (ADR-0033, Proposed):
``synthetic_test`` (R0/S0), ``real_check`` (disposable verification of the real profile with
fabricated answers) or ``real_r1`` (real cluster). The API process may hold the research_app
credential and, since ADR-0027 D27-03 (Proposed), the secret that derives the withdrawal codes
of channel A; nothing else from the research domain (AC-17, negative test 9): any other research
credential in its environment disables the form.

Each profile serves only its own versions: the synthetic ones, the THM-CHECK- twin of S1 v0.4,
or the frozen real versions (053, B-6: THM-INSTR-S1-v1.0). A real campaign still opens only with
the R1 act recorded in the database (ADR-0033 D33-07).
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from ..domain.instrument import (
    INSTRUMENT_VERSION,
    REFERENCE_INSTRUMENTS,
    S1_INSTRUMENTS,
)
from ..domain.inventory import REAL_CHECK_TWINS, REAL_PRODUCTION_INSTRUMENTS, REAL_TWINS
from ..domain.profile import REAL, REAL_CHECK, SYNTHETIC, DatasetProfile, profile_for_mode

APP_CREDENTIAL = "RESEARCH_DB_APP_PASSWORD"
# 256 bits in hexadecimal; never given to the web, the database, logs or backups.
CODE_SECRET = "RESEARCH_FORM_CODE_SECRET"
# 029 (ADR-0031): independent key of the stable organisation reference (256 bits in hexadecimal);
# required with S1 v0.2, never given to the web, the database, logs or backups.
ORG_KEY = "RESEARCH_FORM_ORG_KEY"
ALLOWED_CREDENTIALS = frozenset({APP_CREDENTIAL, CODE_SECRET, ORG_KEY})
# 029: read-only custody folder with the DPA catalogue and the pinned H11 snapshot (S1 v0.2).
CATALOG_DIR = "RESEARCH_FORM_CATALOG_DIR"
_CREDENTIAL = re.compile(r"RESEARCH_[A-Z0-9_]*(PASSWORD|SECRET|TOKEN|KEY)[A-Z0-9_]*", re.ASCII)
_CODE_SECRET = re.compile(r"[0-9a-f]{64}", re.ASCII)
# ADR-0033: the versions each profile may serve.
_SERVED: dict[DatasetProfile, tuple[str, ...]] = {
    SYNTHETIC: (INSTRUMENT_VERSION, *S1_INSTRUMENTS),
    REAL_CHECK: tuple(REAL_CHECK_TWINS),
    REAL: REAL_PRODUCTION_INSTRUMENTS,
}


def credential_violations(environ: Mapping[str, str]) -> list[str]:
    """Names (never values) of research credentials the API process must not hold."""
    return sorted(
        name for name in environ if _CREDENTIAL.fullmatch(name) and name not in ALLOWED_CREDENTIALS
    )


def base_version(instrument: str) -> str:
    """The synthetic version whose items a served real version reproduces (itself otherwise)."""
    return REAL_TWINS.get(instrument, instrument)


@dataclass(frozen=True)
class FormSettings:
    password: str = field(repr=False)
    campaign: str
    anchors: Path
    code_key: bytes = field(repr=False)
    # HER-10b: the synthetic S1 variant is served only when declared; S0 v0.2 otherwise.
    instrument: str = INSTRUMENT_VERSION
    org_key: bytes | None = field(default=None, repr=False)
    catalog_dir: Path | None = None
    profile: DatasetProfile = field(default=SYNTHETIC, repr=False)

    @classmethod
    def load(cls, environ: Mapping[str, str]) -> FormSettings | None:
        """``None`` when the form is not configured; ``ValueError`` when misconfigured."""
        profile = profile_for_mode(environ.get("RESEARCH_FORM_MODE"))
        if profile is None:
            return None
        if credential_violations(environ):
            raise ValueError("Credenciales científicas no permitidas en el proceso de la API")
        password = environ.get(APP_CREDENTIAL, "")
        campaign = environ.get("RESEARCH_FORM_CAMPAIGN", "")
        secret = environ.get(CODE_SECRET, "")
        default = INSTRUMENT_VERSION if profile == SYNTHETIC else ""
        instrument = environ.get("RESEARCH_FORM_INSTRUMENT", default)
        org_key = environ.get(ORG_KEY, "")
        catalog_dir = environ.get(CATALOG_DIR, "")
        # S1 v0.2 and later (and their real twins) carry the organisation reference and the
        # DPA 2026 catalogue.
        s1_v02 = base_version(instrument) in REFERENCE_INSTRUMENTS
        if (
            not password
            or not profile.campaign.fullmatch(campaign)
            or not _CODE_SECRET.fullmatch(secret)
            or instrument not in _SERVED[profile]
            # S1 v0.2 and v0.3 need the key and the custody folder; the others take neither.
            or s1_v02 != bool(org_key)
            or s1_v02 != bool(catalog_dir)
            or (org_key and not _CODE_SECRET.fullmatch(org_key))
            or (catalog_dir and not Path(catalog_dir).is_absolute())
        ):
            raise ValueError("Configuración del formulario científico incompleta")
        return cls(
            password,
            campaign,
            Path(environ.get("RESEARCH_ANCHORS", "/research/anchors.json")),
            bytes.fromhex(secret),
            instrument,
            bytes.fromhex(org_key) if org_key else None,
            Path(catalog_dir) if catalog_dir else None,
            profile,
        )

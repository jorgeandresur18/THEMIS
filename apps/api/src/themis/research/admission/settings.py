"""Configuration of the channel A form in the shared API process (ADR-0021 §2.2, DH4-02).

The research form is enabled only in a disposable synthetic profile. The API process may hold
the research_app credential and, since ADR-0027 D27-03 (Proposed), the secret that derives the
withdrawal codes of channel A; nothing else from the research domain (AC-17, negative test 9):
any other research credential in its environment disables the form.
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
_CAMPAIGN = re.compile(r"SYN-CAMP-[A-Za-z0-9][A-Za-z0-9._-]{0,63}", re.ASCII)
_CODE_SECRET = re.compile(r"[0-9a-f]{64}", re.ASCII)


def credential_violations(environ: Mapping[str, str]) -> list[str]:
    """Names (never values) of research credentials the API process must not hold."""
    return sorted(
        name for name in environ if _CREDENTIAL.fullmatch(name) and name not in ALLOWED_CREDENTIALS
    )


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

    @classmethod
    def load(cls, environ: Mapping[str, str]) -> FormSettings | None:
        """``None`` when the form is not configured; ``ValueError`` when misconfigured."""
        if environ.get("RESEARCH_FORM_MODE") != "synthetic_test":
            return None
        if credential_violations(environ):
            raise ValueError("Credenciales científicas no permitidas en el proceso de la API")
        password = environ.get(APP_CREDENTIAL, "")
        campaign = environ.get("RESEARCH_FORM_CAMPAIGN", "")
        secret = environ.get(CODE_SECRET, "")
        instrument = environ.get("RESEARCH_FORM_INSTRUMENT", INSTRUMENT_VERSION)
        org_key = environ.get(ORG_KEY, "")
        catalog_dir = environ.get(CATALOG_DIR, "")
        # S1 v0.2 and v0.3 (030) carry the organisation reference and the DPA 2026 catalogue.
        s1_v02 = instrument in REFERENCE_INSTRUMENTS
        if (
            not password
            or not _CAMPAIGN.fullmatch(campaign)
            or not _CODE_SECRET.fullmatch(secret)
            or instrument not in (INSTRUMENT_VERSION, *S1_INSTRUMENTS)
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
        )

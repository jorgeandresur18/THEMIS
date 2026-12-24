"""Configuration of the channel A form in the shared API process (ADR-0021 §2.2, DH4-02).

The research form is enabled only in a disposable synthetic profile. The API process may hold
the research_app credential and nothing else from the research domain (AC-17, negative test
9): any other research credential in its environment disables the form.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from ..domain.instrument import INSTRUMENT_VERSION, S1_INSTRUMENT_VERSION

APP_CREDENTIAL = "RESEARCH_DB_APP_PASSWORD"
_CREDENTIAL = re.compile(r"RESEARCH_[A-Z0-9_]*(PASSWORD|SECRET|TOKEN|KEY)[A-Z0-9_]*", re.ASCII)
_CAMPAIGN = re.compile(r"SYN-CAMP-[A-Za-z0-9][A-Za-z0-9._-]{0,63}", re.ASCII)


def credential_violations(environ: Mapping[str, str]) -> list[str]:
    """Names (never values) of research credentials other than research_app's."""
    return sorted(
        name for name in environ if _CREDENTIAL.fullmatch(name) and name != APP_CREDENTIAL
    )


@dataclass(frozen=True)
class FormSettings:
    password: str
    campaign: str
    anchors: Path
    # HER-10b: the synthetic S1 variant is served only when declared; S0 v0.2 otherwise.
    instrument: str = INSTRUMENT_VERSION

    @classmethod
    def load(cls, environ: Mapping[str, str]) -> FormSettings | None:
        """``None`` when the form is not configured; ``ValueError`` when misconfigured."""
        if environ.get("RESEARCH_FORM_MODE") != "synthetic_test":
            return None
        if credential_violations(environ):
            raise ValueError("Credenciales científicas no permitidas en el proceso de la API")
        password = environ.get(APP_CREDENTIAL, "")
        campaign = environ.get("RESEARCH_FORM_CAMPAIGN", "")
        instrument = environ.get("RESEARCH_FORM_INSTRUMENT", INSTRUMENT_VERSION)
        if (
            not password
            or not _CAMPAIGN.fullmatch(campaign)
            or instrument not in (INSTRUMENT_VERSION, S1_INSTRUMENT_VERSION)
        ):
            raise ValueError("Configuración del formulario científico incompleta")
        return cls(
            password,
            campaign,
            Path(environ.get("RESEARCH_ANCHORS", "/research/anchors.json")),
            instrument,
        )

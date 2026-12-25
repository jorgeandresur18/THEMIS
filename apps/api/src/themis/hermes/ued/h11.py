"""H11 mode: local test of the search with one real P1 source (ADR-0029 *Proposed*, HER-11).

Disabled by default. :func:`activate` is the only way to obtain an :class:`H11` value, and it
needs both an explicit act identifier (the command-line option) and the same identifier in the
``THEMIS_H11_ACT`` environment variable. Every function of the pipeline, the release and the
snapshot keeps its ordinary synthetic rules unless it receives that value. In H11 mode:

* the only source is ``SRI-RUC`` (licence ``permitted``, minimised contract, P1 file);
* identifiers are opaque: 13 digits, optionally prefixed ``SYN`` so that the tests stay
  synthetic (ADR-0010); names need no synthetic marker;
* release and snapshot codes are ``H11-UED-x.y.z`` and ``H11-UED-SEL-x.y.z``, never ``SYN-``;
* the command line refuses any input or output inside the repository.

The vocabulary of the type and status columns is read from a configuration file outside the
repository that must be ``enabled`` (format ``H11-SRI-RUC-VOCABULARY v1``, shared with the
minimiser). Nothing is inferred from the RUC.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from themis.hermes.ued.canonical import OrganizationClass, RegistryStatus
from themis.hermes.ued.file_provider import FileProvider
from themis.hermes.ued.provider import Descriptor, LicenseStatus, Mode
from themis.hermes.ued.sri_ruc import DELIVERY_CONTRACT, Vocabulary, mapper

ENVIRONMENT = "THEMIS_H11_ACT"
ACT = re.compile(r"[A-Z0-9][A-Z0-9.-]{1,31}")
ID_KIND = "h11_ruc"
RELEASE_CODE = re.compile(r"H11-UED-[0-9]+\.[0-9]+\.[0-9]+")
SNAPSHOT_CODE = re.compile(r"H11-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+")
SOURCES = frozenset({DELIVERY_CONTRACT.source_code})
VOCABULARY_FORMAT = "H11-SRI-RUC-VOCABULARY v1"
# 025-G: a national synthetic scenario of 400 000 organisations gives about 109 MB; the ordinary
# 32 MB cap stays for synthetic snapshots. Same value in the web loader and route.
SNAPSHOT_MAX_BYTES = 160 * 1024 * 1024
STATUS = {status.value: status for status in RegistryStatus}
_HERE = Path(__file__).resolve()


def _repository() -> Path:
    """The working copy (the first ancestor with ``AGENTS.md``), or the code tree when deployed."""
    return next((p for p in _HERE.parents if (p / "AGENTS.md").is_file()), _HERE.parents[3])


REPOSITORY = _repository()


class H11Refused(Exception):
    """Closed code; never a value or a path."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class H11:
    """Proof that H11 mode was activated for one act. Built only by :func:`activate`."""

    act: str
    _token: object

    def __post_init__(self) -> None:
        if self._token is not _TOKEN or not ACT.fullmatch(self.act):
            raise H11Refused("not_activated")


_TOKEN = object()


def activate(act: str | None, environ: Mapping[str, str]) -> H11 | None:
    """``None`` (ordinary mode) without an act; otherwise the act must match the environment."""
    if act is None:
        return None
    if not ACT.fullmatch(act) or environ.get(ENVIRONMENT) != act:
        raise H11Refused("not_activated")
    return H11(act, _TOKEN)


def outside_repository(path: Path) -> Path:
    resolved = path.resolve()
    if resolved.is_relative_to(REPOSITORY):
        raise H11Refused("inside_repository")
    return resolved


def load_vocabulary(path: Path) -> Vocabulary:
    """Importer vocabulary from the enabled configuration (organisations: ``other_non_natural``)."""
    try:
        config = json.loads(outside_repository(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise H11Refused("vocabulary_unreadable") from None
    if not isinstance(config, dict) or config.get("format") != VOCABULARY_FORMAT:
        raise H11Refused("vocabulary_invalid")
    if config.get("enabled") is not True:
        raise H11Refused("vocabulary_disabled")
    natural = config.get("natural_person_values")
    organization = config.get("organization_values")
    status = config.get("status_values")
    reference = config.get("reference")
    try:
        if not (
            isinstance(natural, list)
            and isinstance(organization, list)
            and isinstance(status, dict)
            and isinstance(reference, str)
        ):
            raise ValueError
        return Vocabulary(
            organization={
                str(value): OrganizationClass.OTHER_NON_NATURAL for value in organization
            },
            natural_person=frozenset(str(value) for value in natural),
            status={str(value): STATUS[meaning] for value, meaning in status.items()},
            reference=reference,
        )
    except (ValueError, KeyError, TypeError):
        raise H11Refused("vocabulary_incomplete") from None


def provider(vocabulary: Vocabulary) -> FileProvider:
    """P1 provider of the minimised SRI RUC delivery (D29-05)."""
    descriptor = Descriptor(
        source_code=DELIVERY_CONTRACT.source_code,
        institution="Servicio de Rentas Internas (SRI)",
        dataset="Catastro RUC por provincia, entrega minimizada (DD-08-2022-V01)",
        mode=Mode.FILE,
        license_status=LicenseStatus.PERMITTED,
        terms_reference="CC-BY-4.0 (PM-08-2022-V01); " + vocabulary.reference,
        contract=DELIVERY_CONTRACT,
    )
    return FileProvider(descriptor, mapper(vocabulary, id_kind=ID_KIND))

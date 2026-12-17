"""Comprobación de huellas versionadas, independiente de la conexión a la base."""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class StoredVersion:
    algorithm: str
    fingerprint: str
    canonical_payload: bytes


def verify_anchors(
    expected: Mapping[str, tuple[str, str]], stored: Mapping[str, StoredVersion]
) -> None:
    """Requiere coincidencia exacta con el conjunto de versiones que debe anclarse."""
    if not expected or expected.keys() != stored.keys():
        raise ValueError("Inventario de anclajes incompatible")
    for version, (algorithm, fingerprint) in expected.items():
        record = stored[version]
        if (
            record.algorithm != algorithm
            or record.fingerprint != fingerprint
            or hashlib.sha256(record.canonical_payload).hexdigest() != fingerprint
        ):
            raise ValueError("Huella científica incompatible")

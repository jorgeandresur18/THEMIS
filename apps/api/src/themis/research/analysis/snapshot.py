"""Frozen snapshot as the analysis sees it (ADR-0021 §6.1, AC-25, ADR-0024).

A snapshot carries no K01 nor K02, no insertion order and no per-response timestamps. Rows
are ordered by a key derived from a salt of the snapshot (sorted here again, so the result
never depends on the order in which rows were read). Counters and the versions used are
copied at freeze time, so T-14 and the manifest come from the same frozen state.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from ..domain.instrument import Item, instrument_from_payload

_SYN = re.compile(r"SYN-[A-Za-z0-9][A-Za-z0-9._-]{0,126}", re.ASCII)
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", re.ASCII)
_HEX = re.compile(r"[0-9a-f]{64}", re.ASCII)
_FORBIDDEN_KEYS = frozenset({"K01", "K02", "M01a", "M01b", "response_id"})


class SnapshotError(ValueError):
    """The snapshot is not analysable: never analysed partially."""


@dataclass(frozen=True)
class VersionRef:
    code: str
    kind: str
    algorithm: str
    fingerprint: str
    payload: bytes


@dataclass(frozen=True)
class SnapshotRow:
    sort_key: str
    instrument_version: str
    consent_version: str
    answers: Mapping[str, object]


@dataclass(frozen=True)
class CounterValue:
    code: str
    instrument_version: str | None
    channel: str | None
    value: int


@dataclass(frozen=True)
class Snapshot:
    code: str
    campaign: str
    campaign_status: str
    campaign_opens_on: str
    campaign_deadline_on: str
    frozen_on: str
    versions: tuple[VersionRef, ...]
    rows: tuple[SnapshotRow, ...]
    counters: tuple[CounterValue, ...]
    dataset_kind: str = "synthetic"


def _check_code(value: object, what: str) -> str:
    if not isinstance(value, str) or not _SYN.fullmatch(value):
        raise SnapshotError(f"{what} no es un código sintético")
    return value


def validate(snapshot: Snapshot) -> None:
    """Fail closed on anything that is not a synthetic, K01-free, complete snapshot (RL-11)."""
    if snapshot.dataset_kind != "synthetic":
        raise SnapshotError("RL-11: solo se analizan instantáneas sintéticas en R0/S0")
    _check_code(snapshot.code, "la instantánea")
    _check_code(snapshot.campaign, "la campaña")
    if snapshot.campaign_status not in ("paused", "closed"):
        raise SnapshotError("solo se congela una campaña en pausa o cerrada")
    for day in (snapshot.campaign_opens_on, snapshot.campaign_deadline_on, snapshot.frozen_on):
        if not _DATE.fullmatch(day):
            raise SnapshotError("fecha sin formato ISO de día")
    known = {v.code: v for v in snapshot.versions}
    if len(known) != len(snapshot.versions):
        raise SnapshotError("versiones repetidas en la instantánea")
    for ref in snapshot.versions:
        _check_code(ref.code, "una versión")
        if not _HEX.fullmatch(ref.fingerprint) or (
            hashlib.sha256(ref.payload).hexdigest() != ref.fingerprint
        ):
            raise SnapshotError(f"huella incoherente en {ref.code}")
    keys = [row.sort_key for row in snapshot.rows]
    if len(set(keys)) != len(keys) or not all(_HEX.fullmatch(k) for k in keys):
        raise SnapshotError("claves de orden repetidas o mal formadas")
    for row in snapshot.rows:
        version = known.get(row.instrument_version)
        if version is None or version.kind != "instrument":
            raise SnapshotError("fila con una versión de instrumento no incluida")
        _check_code(row.consent_version, "el consentimiento")
        if set(row.answers) & _FORBIDDEN_KEYS:
            raise SnapshotError("la instantánea contiene identificadores técnicos")
    for counter in snapshot.counters:
        if counter.value < 0:
            raise SnapshotError("contador negativo")


def instrument_items(snapshot: Snapshot) -> Mapping[str, Item]:
    """Items shared by every instrument version with rows; versions must coincide (DD-45)."""
    used = sorted({row.instrument_version for row in snapshot.rows})
    refs = {v.code: v for v in snapshot.versions}
    parsed: dict[str, Mapping[str, Item]] = {}
    for code in used or [v.code for v in snapshot.versions if v.kind == "instrument"][:1]:
        ref = refs[code]
        items = instrument_from_payload(ref.payload, algorithm=ref.algorithm).items
        parsed[code] = MappingProxyType({item.variable: item for item in items})
    if not parsed:
        raise SnapshotError("la instantánea no incluye ninguna versión de instrumento")
    first = next(iter(parsed.values()))
    for code, variables in parsed.items():
        if variables != first:
            raise SnapshotError(
                f"versiones con ítems distintos sin regla de comparabilidad: {code}"
            )
        for row in snapshot.rows:
            if row.instrument_version == code and set(row.answers) != set(variables):
                raise SnapshotError("fila cuyas variables no coinciden con su versión")
    return first


def ordered_rows(snapshot: Snapshot) -> tuple[SnapshotRow, ...]:
    return tuple(sorted(snapshot.rows, key=lambda row: row.sort_key))


def _plain(value: object) -> object:
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value


def canonical_bytes(snapshot: Snapshot) -> bytes:
    """Canonical serialization of the frozen content, used only for its fingerprint."""
    document = {
        "campaign": snapshot.campaign,
        "campaign_deadline_on": snapshot.campaign_deadline_on,
        "campaign_opens_on": snapshot.campaign_opens_on,
        "campaign_status": snapshot.campaign_status,
        "code": snapshot.code,
        "counters": sorted(
            [c.code, c.instrument_version or "", c.channel or "", c.value]
            for c in snapshot.counters
        ),
        "dataset_kind": snapshot.dataset_kind,
        "frozen_on": snapshot.frozen_on,
        "rows": [
            [
                row.sort_key,
                row.instrument_version,
                row.consent_version,
                {k: _plain(v) for k, v in sorted(row.answers.items())},
            ]
            for row in ordered_rows(snapshot)
        ],
        "versions": sorted([v.code, v.kind, v.algorithm, v.fingerprint] for v in snapshot.versions),
    }
    return dumps(document)


def dumps(document: object) -> bytes:
    """Canonical JSON: sorted keys, no insignificant spaces, UTF-8, trailing LF."""
    text = json.dumps(document, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return text.encode("utf-8") + b"\n"


def fingerprint(snapshot: Snapshot) -> str:
    return hashlib.sha256(canonical_bytes(snapshot)).hexdigest()


def by_version(rows: Sequence[SnapshotRow]) -> dict[str, list[SnapshotRow]]:
    out: dict[str, list[SnapshotRow]] = {}
    for row in rows:
        out.setdefault(row.instrument_version, []).append(row)
    return out

"""Volume and performance measurement of the common pipeline (HER-09; DU-02).

Generates a synthetic catalogue of the requested size, builds and renders it in memory and
reports times, sizes and an *estimate* of the selector snapshot size. The estimate only projects
the fields the design lists for the snapshot (§6.2); it is not the HER-10 format. Peak memory
is the process maximum resident size where the platform reports it, so each size should run in
its own process. Outputs counts and sizes only, never names or identifiers.
"""

from __future__ import annotations

import gzip
import time
from dataclasses import replace
from datetime import date
from hashlib import sha256
from pathlib import Path

from themis.hermes.ued.canonical import Reason
from themis.hermes.ued.contract import Contract
from themis.hermes.ued.file_provider import FileProvider
from themis.hermes.ued.generator import GENERATOR_VERSION, generate
from themis.hermes.ued.pipeline import (
    PREC_0_2,
    CatalogRelease,
    SourceInput,
    SourceResult,
    assemble,
    ingest,
)
from themis.hermes.ued.provider import AcquireRequest, Delivery, FileRequest
from themis.hermes.ued.release import dumps, fingerprint, render
from themis.hermes.ued.sources import MAPPERS, PROVIDERS

MEASURED_SOURCES = ("SYN-TAX", "SYN-SOC", "SYN-EPS", "SYN-NFL", "SYN-PUB", "SYN-HEALTH")
ON = date(2026, 12, 23)

try:  # POSIX only; Windows reports no peak resident size here.
    import resource as _resource
except ImportError:  # pragma: no cover
    _resource = None  # type: ignore[assignment]


class _MemoryProvider(FileProvider):
    """P1 over bytes already in memory, so the measurement does not depend on a disk."""

    def __init__(self, source_code: str, content: bytes, max_bytes: int) -> None:
        base = PROVIDERS[source_code]().describe()
        descriptor = replace(base, contract=_limits(base.contract, max_bytes))
        super().__init__(descriptor, MAPPERS[source_code])
        self.content = content

    def acquire(self, request: AcquireRequest) -> Delivery:
        return Delivery(
            source_code=self.describe().source_code,
            content=self.content,
            sha256=sha256(self.content).hexdigest(),
            published_version="SYN-MEASURE",
            obtained_on=ON,
            origin="operator_file",
        )


def _limits(contract: Contract, max_bytes: int) -> Contract:
    # Only the measurement raises the limits; the contracts of a release keep theirs.
    return replace(contract, max_bytes=max_bytes, max_rows=max(contract.max_rows, max_bytes // 20))


def snapshot_estimate(release: CatalogRelease) -> dict[str, int]:
    """Bytes of the fields §6.2 lists for the selector, raw and gzip-compressed (DU-02)."""
    lines = []
    for item in release.organizations:
        if item["registry_status"] == "closed" and not item["sources"]:
            continue
        lines.append(
            dumps(
                [
                    item["id"],
                    item["legal_name"],
                    item["former_names"],
                    item["trade_name"],
                    item["v18_group"],
                    item["v20_group"],
                    item["registry_province"],
                    item["registry_status"] == "active",
                ]
            )
        )
    raw = b"\n".join(lines) + b"\n"
    return {
        "entries": len(lines),
        "bytes": len(raw),
        "gzip_bytes": len(gzip.compress(raw, compresslevel=9, mtime=0)),
    }


def _peak_rss_kib() -> int | None:
    if _resource is None:
        return None
    return int(_resource.getrusage(_resource.RUSAGE_SELF).ru_maxrss)


def measure(size: int, max_bytes: int = 512 * 1024 * 1024) -> dict[str, object]:
    started = time.perf_counter()
    files = generate(size, "1.0.0")
    generated = time.perf_counter()
    results: list[SourceResult] = []
    for code in MEASURED_SOURCES:
        provider = _MemoryProvider(code, files[code], max_bytes)
        results.append(ingest_from(provider))
    ingested = time.perf_counter()
    release = assemble("SYN-UED-1.0.0", results, PREC_0_2)
    assembled = time.perf_counter()
    rendered = render(release)
    finished = time.perf_counter()
    return {
        "generator": GENERATOR_VERSION,
        "size": size,
        "seconds": {
            "generate": round(generated - started, 3),
            "ingest": round(ingested - generated, 3),
            "assemble": round(assembled - ingested, 3),
            "render": round(finished - assembled, 3),
        },
        "source_bytes": {code: len(files[code]) for code in MEASURED_SOURCES},
        "source_rows": {result.descriptor.source_code: result.rows for result in results},
        "natural_person_rows": sum(
            result.rejections.get(Reason.NATURAL_PERSON.value, 0) for result in results
        ),
        "organizations": len(release.organizations),
        "claims": len(release.claims),
        "release_bytes": {name: len(content) for name, content in sorted(rendered.items())},
        "fingerprint": fingerprint(rendered),
        "snapshot_estimate": snapshot_estimate(release),
        "peak_rss_kib": _peak_rss_kib(),
    }


def ingest_from(provider: FileProvider) -> SourceResult:
    # The request is never read: the content is already in memory.
    return ingest(SourceInput(provider, FileRequest(Path("unused"), "SYN-MEASURE", ON)))

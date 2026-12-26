"""Manifiesto reproducible por fuente (``HERMES-OBS-MANIFEST v1``).

Cada fuente tiene ``manifests/<FUENTE>.json`` con tres bloques separados:
- ``source``: institución, portal, licencia, restricciones, cobertura y limitaciones (catálogo).
- ``acquisition``: un registro por archivo con URL, fecha de descarga (UTC), fecha de
  modificación declarada por el servidor, tamaño, SHA-256, formato y estado de validación.
- ``processing``: periodo estadístico, fecha de publicación, esquema, registros y validación de
  contenido, escritos por ``build.py``.

La fecha de descarga (``downloaded_at``) y el periodo de los datos (``period``) son campos
distintos y nunca se infieren el uno del otro.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .catalog import Source

FORMAT = "HERMES-OBS-MANIFEST v1"


def now_utc() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def source_meta(src: Source) -> dict[str, Any]:
    meta = asdict(src)
    meta.pop("files")
    meta.pop("ckan")
    meta["limitations"] = list(src.limitations)
    return meta


def manifest_path(custody: Path, code: str) -> Path:
    return custody / "manifests" / f"{code}.json"


def load_manifest(custody: Path, code: str) -> dict[str, Any]:
    path = manifest_path(custody, code)
    if path.exists():
        data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
        return data
    return {"format": FORMAT, "code": code}


def write_manifest(custody: Path, code: str, manifest: dict[str, Any]) -> None:
    manifest["format"] = FORMAT
    manifest["code"] = code
    path = manifest_path(custody, code)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)

"""Tipos y utilidades compartidos por los constructores de cada fuente."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Any

OK_STATUSES = frozenset({"new", "reused", "unchanged", "replaced", "kept_previous"})


class SourceError(RuntimeError):
    """La fuente no se pudo procesar; se conserva la última versión válida."""


@dataclass
class Context:
    custody: Path
    manifests: dict[str, dict[str, Any]]
    dpa_path: Path
    release_dir: Path | None


@dataclass
class Partial:
    """Resultado de una fuente: datos agregados y metadatos de procesamiento."""

    data: dict[str, Any]
    processing: dict[str, Any]
    files: dict[str, list[dict[str, Any]]] = field(default_factory=dict)  # jsonl grandes


def inputs(ctx: Context, code: str) -> list[dict[str, Any]]:
    acq = ctx.manifests.get(code, {}).get("acquisition", {})
    return [f for f in acq.get("files", []) if f.get("status") in OK_STATUSES]


def input_path(ctx: Context, code: str, contains: str) -> tuple[Path, dict[str, Any]]:
    for f in inputs(ctx, code):
        if contains.lower() in str(f.get("name", "")).lower():
            return ctx.custody / f["path"], f
    raise SourceError(f"{code}: falta el archivo «{contains}» en la custodia")


def dec(value: Decimal | None, places: int | None = None) -> str | None:
    """Decimal → cadena JSON (ADR-0007); ``None`` se conserva como ausencia, nunca como cero."""
    if value is None:
        return None
    if places is not None:
        value = value.quantize(Decimal(1).scaleb(-places))
    text = format(value, "f")
    return text.rstrip("0").rstrip(".") if "." in text and places is None else text


def dump(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    tmp.replace(path)

"""Procesamiento reproducible: normaliza cada fuente, conserva la última versión válida y genera
los agregados ligeros que lee el observatorio local.

    python -B -m hermes_obs.build --custody D:/H11-CUSTODIA/fuentes-abiertas
        --dpa D:/H11-CUSTODIA/servir/SYN-CAT-DPA2026.json
        [--release D:/H11-CUSTODIA/release-nacional] [--force SCVS ...]

Estructura en ``procesados/``:
- ``<build>/src/<FUENTE>/``: resultado de cada fuente (``partial.json`` y ``*.jsonl``).
- ``<build>/web/``: archivos que la web puede leer (solo fuentes con ``exposure=local``).
- ``<build>/custody-only/``: agregados de fuentes con licencia pendiente; nunca se sirven.
- ``<build>/build-manifest.json`` y ``current.json`` (puntero atómico a la última construcción).

Importación incremental: si las huellas de entrada de una fuente no cambiaron, se reutiliza su
resultado anterior. Si una fuente falla, se conserva su último resultado válido y se registra.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import traceback
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from . import enemdu, iess, mdt, reess, scvs, sri, suios
from .catalog import AUTHORIZATION, SOURCES
from .common import Context, Partial, dump, inputs
from .manifest import load_manifest, now_utc, write_manifest

BUILDER_VERSION = "039.2"
KEEP_BUILDS = 3
BUILDERS: dict[str, Callable[[Context], Partial]] = {
    "ENEMDU-M": enemdu.build_monthly,
    "ENEMDU-A": enemdu.build_annual,
    "REESS": reess.build,
    "IESS": iess.build,
    "MDT": mdt.build,
    "SRI": sri.build,
    "SCVS": scvs.build,
    # 039-A: organizaciones sociales sin fines de lucro.
    "SUIOS": suios.build_suios,
    "SDH-OS": suios.build_sdh,
    "SGDPN": suios.build_sgdpn,
}
# Versión propia de los constructores añadidos en 039-A: cambiarla no reprocesa las fuentes de 039.
# 039-B: SUIOS y SDH-OS conservan el texto completo del ámbito y de los fines (antes, recorte a 600).
BUILDER_VERSIONS = {"SUIOS": "039B.1", "SDH-OS": "039B.1", "SGDPN": "039A.1"}
EXPOSURE = {s.code: s.exposure for s in SOURCES}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def fingerprint(ctx: Context, code: str) -> str:
    parts = sorted(f"{f['path']}:{f.get('sha256')}" for f in inputs(ctx, code))
    extra = [BUILDER_VERSIONS.get(code, BUILDER_VERSION), str(ctx.dpa_path.name)]
    if code == "SRI" and ctx.release_dir is not None:
        mf = ctx.release_dir / "manifest.json"
        extra.append(sha256_file(mf) if mf.exists() else "-")
    return hashlib.sha256("\n".join(parts + extra).encode()).hexdigest()


def write_partial(target: Path, partial: Partial) -> None:
    target.mkdir(parents=True, exist_ok=True)
    dump(target / "partial.json", {"data": partial.data, "processing": partial.processing})
    for name, rows in partial.files.items():
        tmp = target / f"{name}.jsonl.tmp"
        with tmp.open("w", encoding="utf-8") as fh:
            for row in rows:
                fh.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
        tmp.replace(target / f"{name}.jsonl")


def read_partial(src: Path) -> dict[str, Any]:
    data: dict[str, Any] = json.loads((src / "partial.json").read_text(encoding="utf-8"))
    return data


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


def run(custody: Path, dpa_path: Path, release: Path | None, force: set[str]) -> dict[str, Any]:
    out_root = custody / "procesados"
    out_root.mkdir(parents=True, exist_ok=True)
    manifests = {s.code: load_manifest(custody, s.code) for s in SOURCES}
    ctx = Context(custody=custody, manifests=manifests, dpa_path=dpa_path, release_dir=release)
    previous = _current(out_root)
    prev_manifest = (
        json.loads((out_root / previous / "build-manifest.json").read_text("utf-8")) if previous else {}
    )
    build_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    build_dir = out_root / build_id
    src_root = build_dir / "src"
    src_root.mkdir(parents=True, exist_ok=False)
    status: dict[str, dict[str, Any]] = {}
    for code, builder in BUILDERS.items():
        fp = fingerprint(ctx, code)
        prev_entry = prev_manifest.get("sources", {}).get(code, {})
        prev_src = out_root / str(previous) / "src" / code if previous else None
        entry: dict[str, Any] = {
            "fingerprint": fp,
            "exposure": EXPOSURE[code],
            "inputs": [{"path": f["path"], "sha256": f.get("sha256")} for f in inputs(ctx, code)],
        }
        reusable = prev_src is not None and (prev_src / "partial.json").exists()
        if code not in force and reusable and prev_entry.get("fingerprint") == fp:
            shutil.copytree(prev_src, src_root / code)  # type: ignore[arg-type]
            entry["status"] = "reused_unchanged"
            entry["from_build"] = prev_entry.get("from_build", previous)
        else:
            try:
                partial = builder(ctx)
                write_partial(src_root / code, partial)
                entry["status"] = "built"
                entry["from_build"] = build_id
            except Exception as exc:  # noqa: BLE001 - se conserva la última versión válida
                entry["error"] = f"{exc.__class__.__name__}: {exc}"
                entry["trace"] = traceback.format_exc(limit=3)[-800:]
                if reusable:
                    shutil.copytree(prev_src, src_root / code)  # type: ignore[arg-type]
                    entry["status"] = "failed_kept_previous"
                    entry["from_build"] = prev_entry.get("from_build", previous)
                else:
                    entry["status"] = "failed_no_data"
        if (src_root / code / "partial.json").exists():
            proc = read_partial(src_root / code)["processing"]
            entry["processing"] = proc
            _schema_change(entry, prev_entry)
        status[code] = entry
        print(f"[{code}] {entry['status']}", flush=True)

    from .assemble import assemble  # import diferido: depende de los resultados anteriores

    exposed, custody_only = assemble(build_dir, status, ctx)
    manifest: dict[str, Any] = {
        "format": "HERMES-OBS-BUILD v1",
        "build": build_id,
        "built_at": now_utc(),
        "authorization": AUTHORIZATION,
        "builder_version": BUILDER_VERSION,
        "previous_build": previous,
        "sources": status,
        "exposed": {p: sha256_file(build_dir / "web" / p) for p in exposed},
        "custody_only": {p: sha256_file(build_dir / "custody-only" / p) for p in custody_only},
    }
    dump(build_dir / "build-manifest.json", manifest)
    pointer = {"build": build_id, "manifest_sha256": sha256_file(build_dir / "build-manifest.json")}
    tmp = out_root / "current.json.tmp"
    tmp.write_text(json.dumps(pointer), encoding="utf-8")
    os.replace(tmp, out_root / "current.json")
    for code, entry in status.items():
        m = load_manifest(custody, code)
        m["processing"] = {
            "build": build_id,
            "status": entry["status"],
            **entry.get("processing", {}),
            "error": entry.get("error"),
        }
        write_manifest(custody, code, m)
    _prune(out_root, keep={build_id, str(previous)})
    # 039-A: versión normalizada de las organizaciones sociales en SUIOS/processed y registro de cambios.
    snapshot = suios.publish(custody, build_dir, status)
    if snapshot is not None:
        manifest["suios_snapshot"] = {"build": build_id, "changes": snapshot.get("changes_suios")}
    return manifest


def _schema_change(entry: dict[str, Any], prev_entry: dict[str, Any]) -> None:
    prev = (prev_entry.get("processing") or {}).get("schema")
    cur = (entry.get("processing") or {}).get("schema")
    if prev is not None and cur is not None and prev != cur:
        entry["schema_changed"] = {"previous": prev, "current": cur}


def _current(out_root: Path) -> str | None:
    p = out_root / "current.json"
    if not p.exists():
        return None
    build = json.loads(p.read_text(encoding="utf-8")).get("build")
    return build if build and (out_root / build / "build-manifest.json").exists() else None


def _prune(out_root: Path, keep: set[str]) -> None:
    builds = sorted(d.name for d in out_root.iterdir() if d.is_dir() and (d / "build-manifest.json").exists())
    for name in builds[:-KEEP_BUILDS]:
        if name not in keep:
            shutil.rmtree(out_root / name)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--custody", type=Path, required=True)
    ap.add_argument("--dpa", type=Path, required=True)
    ap.add_argument("--release", type=Path)
    ap.add_argument("--force", action="append", default=[])
    a = ap.parse_args(argv)
    if not a.custody.is_absolute():
        ap.error("--custody debe ser una ruta absoluta fuera del repositorio")
    manifest = run(a.custody, a.dpa, a.release, set(a.force))
    summary = {k: v["status"] for k, v in manifest["sources"].items()}
    print(
        json.dumps(
            {"build": manifest["build"], "sources": summary, "exposed": len(manifest["exposed"])},
            ensure_ascii=False,
        )
    )
    return 0 if all(not s.startswith("failed_no") for s in summary.values()) else 1


if __name__ == "__main__":
    sys.exit(main())

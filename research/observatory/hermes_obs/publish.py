"""Construcción pública del observatorio (051): solo las fuentes con difusión autorizada.

    python -B -m hermes_obs.publish --custody D:/H11-CUSTODIA/fuentes-abiertas
        --dpa D:/H11-CUSTODIA/servir/SYN-CAT-DPA2026.json

Parte de la construcción local vigente (``procesados/current.json``) y no vuelve a descargar ni a
procesar nada. Copia únicamente los resultados de las fuentes de ``catalog.PUBLISHED``, vuelve a
ensamblar los agregados y las fichas sin las demás y escribe en ``procesados-publico/``:

- ``<build>/web/``: lo único que se sirve; ``<build>/src/`` se borra al terminar.
- ``<build>/build-manifest.json`` con ``profile: "public"`` y la lista de fuentes publicadas.
- ``current.json``: puntero atómico, como en la construcción local.

La web del perfil público solo acepta una construcción con ese perfil (store.ts). Una fuente no
publicada no puede aparecer: no se copia, y el ensamblado falla si algo va a ``custody-only``.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .build import KEEP_BUILDS, _current, sha256_file
from .catalog import AUTHORIZATION_PUBLICATION, PUBLISHED, SOURCES
from .common import Context, dump
from .manifest import load_manifest, now_utc

PROFILE = "public"


def run(custody: Path, dpa_path: Path) -> dict[str, Any]:
    local_root = custody / "procesados"
    local = _current(local_root)
    if local is None:
        raise SystemExit("No hay una construcción local vigente en procesados/current.json")
    local_manifest = json.loads((local_root / local / "build-manifest.json").read_text("utf-8"))
    out_root = custody / "procesados-publico"
    out_root.mkdir(parents=True, exist_ok=True)
    build_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    build_dir = out_root / build_id
    (build_dir / "src").mkdir(parents=True, exist_ok=False)
    status: dict[str, dict[str, Any]] = {}
    for code in sorted(PUBLISHED):
        entry = local_manifest.get("sources", {}).get(code)
        src = local_root / local / "src" / code
        if entry is None or not (src / "partial.json").exists():
            continue  # sin resultado válido: la fuente no aparece
        shutil.copytree(src, build_dir / "src" / code)
        status[code] = {**{k: v for k, v in entry.items() if k != "trace"}, "exposure": "local"}

    from .assemble import assemble  # import diferido, como en build.py

    manifests = {s.code: load_manifest(custody, s.code) for s in SOURCES if s.code in PUBLISHED}
    ctx = Context(custody=custody, manifests=manifests, dpa_path=dpa_path, release_dir=None)
    exposed, custody_only = assemble(build_dir, status, ctx, listed=PUBLISHED)
    if custody_only:
        raise SystemExit(f"La construcción pública no admite custodia: {custody_only}")
    shutil.rmtree(build_dir / "src")
    manifest = {
        "format": "HERMES-OBS-BUILD v1",
        "profile": PROFILE,
        "build": build_id,
        "built_at": now_utc(),
        "authorization": AUTHORIZATION_PUBLICATION,
        "from_local_build": local,
        "published_sources": sorted(status),
        "sources": {
            code: {k: entry.get(k) for k in ("status", "from_build", "fingerprint")}
            for code, entry in status.items()
        },
        "exposed": {p: sha256_file(build_dir / "web" / p) for p in exposed},
    }
    dump(build_dir / "build-manifest.json", manifest)
    pointer = {"build": build_id, "manifest_sha256": sha256_file(build_dir / "build-manifest.json")}
    tmp = out_root / "current.json.tmp"
    tmp.write_text(json.dumps(pointer), encoding="utf-8")
    os.replace(tmp, out_root / "current.json")
    builds = sorted(d.name for d in out_root.iterdir() if (d / "build-manifest.json").exists())
    for name in builds[:-KEEP_BUILDS]:
        shutil.rmtree(out_root / name)
    return manifest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--custody", type=Path, required=True)
    ap.add_argument("--dpa", type=Path, required=True)
    a = ap.parse_args(argv)
    if not a.custody.is_absolute():
        ap.error("--custody debe ser una ruta absoluta fuera del repositorio")
    manifest = run(a.custody, a.dpa)
    print(
        json.dumps(
            {
                "build": manifest["build"],
                "profile": PROFILE,
                "published_sources": manifest["published_sources"],
                "exposed": len(manifest["exposed"]),
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

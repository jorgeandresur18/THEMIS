"""Pruebas de 051 (construcción pública del observatorio). Solo datos SINTÉTICOS construidos aquí:
no se lee la custodia ni se descarga nada."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from hermes_obs import assemble as assemble_mod
from hermes_obs import publish
from hermes_obs.build import sha256_file
from hermes_obs.catalog import PUBLISHED, SOURCES

EXCLUDED = {"SCVS", "MDT", "SUIOS", "SDH-OS", "SGDPN"}


def test_published_sources_have_verified_licences_and_exclude_restricted() -> None:
    by_code = {s.code: s for s in SOURCES}
    assert PUBLISHED <= set(by_code)
    for code in PUBLISHED:
        assert by_code[code].license_status == "verified", code
    assert not (PUBLISHED & EXCLUDED)


def _local_build(custody: Path) -> None:
    root = custody / "procesados"
    build = "20260101T000000Z"
    for code in ("SRI", "SCVS", "SUIOS"):
        src = root / build / "src" / code
        src.mkdir(parents=True)
        (src / "partial.json").write_text(json.dumps({"code": code}), encoding="utf-8")
    sources = {
        c: {"status": "processed", "from_build": build, "fingerprint": "0" * 64, "trace": ["x"]}
        for c in ("SRI", "SCVS", "SUIOS")
    }
    (root / build / "build-manifest.json").write_text(json.dumps({"sources": sources}), encoding="utf-8")
    (root / "current.json").write_text(json.dumps({"build": build}), encoding="utf-8")


def test_publish_copies_only_published_sources(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    custody = tmp_path / "SYN-CUSTODIA"
    _local_build(custody)
    seen: dict[str, Any] = {}

    def fake_assemble(
        build_dir: Path, status: dict[str, Any], ctx: Any, listed: Any = None
    ) -> tuple[list[str], list[str]]:
        seen["src"] = sorted(p.name for p in (build_dir / "src").iterdir())
        seen["status"] = sorted(status)
        seen["listed"] = listed
        (build_dir / "web").mkdir()
        (build_dir / "web" / "panorama.json").write_text("{}", encoding="utf-8")
        return ["panorama.json"], []

    monkeypatch.setattr(assemble_mod, "assemble", fake_assemble)
    monkeypatch.setattr(publish, "load_manifest", lambda custody, code: None)
    manifest = publish.run(custody, tmp_path / "SYN-DPA.json")
    assert seen["src"] == ["SRI"] and seen["status"] == ["SRI"] and seen["listed"] == PUBLISHED
    assert manifest["profile"] == "public" and manifest["published_sources"] == ["SRI"]
    assert "trace" not in json.dumps(manifest["sources"])
    out = custody / "procesados-publico"
    build_dir = out / manifest["build"]
    assert not (build_dir / "src").exists()
    pointer = json.loads((out / "current.json").read_text(encoding="utf-8"))
    assert pointer["manifest_sha256"] == sha256_file(build_dir / "build-manifest.json")


def test_publish_refuses_custody_only_outputs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    custody = tmp_path / "SYN-CUSTODIA"
    _local_build(custody)

    def leaking(build_dir: Path, status: Any, ctx: Any, listed: Any = None) -> tuple[list[str], list[str]]:
        return ["panorama.json"], ["custody-only/x.json"]

    monkeypatch.setattr(assemble_mod, "assemble", leaking)
    monkeypatch.setattr(publish, "load_manifest", lambda custody, code: None)
    with pytest.raises(SystemExit):
        publish.run(custody, tmp_path / "SYN-DPA.json")
    assert not (custody / "procesados-publico" / "current.json").exists()

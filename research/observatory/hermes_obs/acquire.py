"""Adquisición autorizada (PROMPT 039) de las fuentes de `catalog.py` hacia la custodia local.

- Solo anfitriones de `ALLOWED_HOSTS`, también tras redirecciones.
- Cada archivo se descarga a ``.part``, se valida y solo entonces sustituye al anterior; la
  versión previa se conserva en ``_anteriores/``. Ante un fallo se conserva la última válida.
- Registra procedencia y huellas en ``manifests/<FUENTE>.json`` y en el diario
  ``manifests/acquisition-log.jsonl`` (solo se añade).
- No programa tareas recurrentes: cada ejecución es manual.

Uso (desde research/observatory):
    python -I -m hermes_obs.acquire --custody D:/H11-CUSTODIA/fuentes-abiertas [--source SCVS ...]
        [--include-large] [--reuse-existing] [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import unicodedata
import urllib.parse
import urllib.request
from collections.abc import Iterable
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

from .catalog import ALLOWED_HOSTS, AUTHORIZATION, SOURCES, CkanSpec, FileSpec, Source
from .common import OK_STATUSES
from .manifest import load_manifest, now_utc, source_meta, write_manifest
from .validate import sha256_of, validate

UA = "THEMIS-HERMES-observatorio/0.1 (investigacion local)"
CKAN_API = "https://www.datosabiertos.gob.ec/api/3/action/"
TIMEOUT = 120
MONTHS = {m: i + 1 for i, m in enumerate(
    "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre"
    .split())}
KIND_BY_EXT = {".csv": "csv", ".zip": "zip", ".xlsx": "xlsx", ".ods": "ods", ".pdf": "pdf"}


def _check_host(url: str) -> str:
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme not in ("https", "http") or parsed.hostname not in ALLOWED_HOSTS:
        raise PermissionError(f"anfitrión no autorizado: {parsed.hostname}")
    if parsed.scheme == "http":  # el portal CKAN enlaza algunos recursos del SRI por http
        url = urllib.parse.urlunsplit(("https", *parsed[1:]))
    return url


def _open(url: str, method: str = "GET") -> Any:
    url = _check_host(url)
    quoted = urllib.parse.quote(url, safe=":/?&=%#~+-._")
    req = urllib.request.Request(quoted, method=method, headers={"User-Agent": UA})
    resp = urllib.request.urlopen(req, timeout=TIMEOUT)  # noqa: S310 (anfitriones verificados)
    _check_host(resp.geturl())
    return resp


def _ckan(action: str, **params: str) -> Any:
    with _open(CKAN_API + action + "?" + urllib.parse.urlencode(params)) as r:
        body = json.load(r)
    if not body.get("success"):
        raise RuntimeError(f"CKAN {action} sin éxito")
    return body["result"]


def _month_of(name: str) -> tuple[int, int] | None:
    norm = unicodedata.normalize("NFKD", name.lower()).encode("ascii", "ignore").decode()
    m = re.search(r"(" + "|".join(MONTHS) + r")\D{0,4}(20\d\d)", norm)
    return (int(m.group(2)), MONTHS[m.group(1)]) if m else None


def resolve_ckan(spec: CkanSpec) -> list[tuple[FileSpec, dict[str, Any]]]:
    if spec.package:
        packages = [_ckan("package_show", id=spec.package)]
    else:
        packages = _ckan("package_search", fq=spec.search_fq or "", rows="500")["results"]
    if spec.name_prefix:
        packages = [p for p in packages if p["name"].startswith(spec.name_prefix)]
    out: list[tuple[FileSpec, dict[str, Any]]] = []
    seen: set[str] = set()
    dated: list[tuple[tuple[int, int], FileSpec, dict[str, Any]]] = []
    for p in packages:
        for r in p.get("resources", []):
            url = r.get("url") or ""
            ext = Path(urllib.parse.urlsplit(url).path).suffix.lower()
            kind = KIND_BY_EXT.get(ext)
            if not kind or url in seen:
                continue
            seen.add(url)
            name = r.get("name") or ""
            role = ("diccionario" if re.search(r"(_dd|diccionario)", (name + url).lower())
                    else "metodologia" if re.search(r"(_pm|ficha|metodolog)", (name + url).lower())
                    else "datos")
            meta = {"package": p["name"], "resource": name, "resource_modified":
                    r.get("last_modified") or r.get("created"), "package_license": p.get("license_id")}
            fs = FileSpec(url, spec.subdir, kind, role, large=spec.large and role == "datos")
            month = _month_of(name)
            if spec.months and role == "datos" and month:
                meta["period"] = f"{month[0]:04d}-{month[1]:02d}"
                dated.append((month, fs, meta))
            else:
                out.append((fs, meta))
    if spec.months:
        dated.sort(key=lambda t: t[0])
        out += [(fs, meta) for _, fs, meta in dated[-spec.months:]]
    return out


def _file_name(url: str) -> str:
    return urllib.parse.unquote(Path(urllib.parse.urlsplit(url).path).name)


def _server_info(url: str) -> tuple[int | None, str | None]:
    try:
        with _open(url, "HEAD") as r:
            length = r.headers.get("Content-Length")
            lm = r.headers.get("Last-Modified")
    except Exception:  # noqa: BLE001 - algunos servidores no admiten HEAD
        return None, None
    iso = parsedate_to_datetime(lm).astimezone(UTC).isoformat() if lm else None
    return (int(length) if length else None), iso


def fetch(spec: FileSpec, custody: Path, meta: dict[str, Any], *, reuse: bool,
          dry: bool) -> dict[str, Any]:
    urls = (spec.url, *spec.fallback)
    record: dict[str, Any] = {"url": spec.url, "kind": spec.kind, "role": spec.role, **meta}
    last_error = "sin intento"
    for url in urls:
        try:
            length, last_modified = _server_info(url)
            subdir = spec.subdir.replace("{lm}", (last_modified or now_utc())[:10])
            target = custody / subdir / _file_name(url)
            record.update(url=url, path=target.relative_to(custody).as_posix(),
                          name=target.name, server_last_modified=last_modified)
            if dry:
                record.update(status="planned", announced_size=length)
                return record
            target.parent.mkdir(parents=True, exist_ok=True)
            if reuse and target.exists():
                ok, detail = validate(target, spec.kind, length)
                if ok:
                    record.update(status="reused", size=target.stat().st_size,
                                  sha256=sha256_of(target), validation=detail,
                                  downloaded_at=datetime.fromtimestamp(
                                      target.stat().st_mtime, UTC).isoformat(),
                                  note="descarga preliminar de esta misma sesión, revalidada")
                    return record
            part = target.with_name(target.name + ".part")
            with _open(url) as r, part.open("wb") as f:
                shutil.copyfileobj(r, f, 1 << 20)
            downloaded_at = now_utc()
            ok, detail = validate(part, spec.kind, length)
            if not ok:
                rejected = custody / "manifests" / "_rechazados"
                rejected.mkdir(parents=True, exist_ok=True)
                part.replace(rejected / f"{downloaded_at[:19].replace(':', '')}-{target.name}")
                last_error = f"validación fallida: {detail}"
                continue
            digest = sha256_of(part)
            status = "new"
            if target.exists():
                if sha256_of(target) == digest:
                    part.unlink()
                    status = "unchanged"
                else:
                    old = target.parent / "_anteriores"
                    old.mkdir(exist_ok=True)
                    target.replace(old / f"{downloaded_at[:19].replace(':', '')}-{target.name}")
                    status = "replaced"
            if status != "unchanged":
                part.replace(target)
            record.update(status=status, size=target.stat().st_size, sha256=digest,
                          validation=detail, downloaded_at=downloaded_at)
            return record
        except PermissionError:
            raise
        except Exception as exc:  # noqa: BLE001 - se registra y se sigue con la siguiente
            last_error = f"{exc.__class__.__name__}: {str(exc)[:160]}"
    record.update(status="failed", error=last_error)
    return record


def plan(src: Source) -> Iterable[tuple[FileSpec, dict[str, Any]]]:
    for fs in src.files:
        yield fs, {}
    for spec in src.ckan:
        yield from resolve_ckan(spec)


def run(custody: Path, codes: list[str] | None, *, include_large: bool, reuse: bool,
        dry: bool) -> list[dict[str, Any]]:
    custody.mkdir(parents=True, exist_ok=True)
    (custody / "manifests").mkdir(exist_ok=True)
    summary = []
    for src in SOURCES:
        if codes and src.code not in codes:
            continue
        files: list[dict[str, Any]] = []
        try:
            items = list(plan(src))
        except Exception as exc:  # noqa: BLE001 - fuente no disponible: se sigue
            items = []
            files.append({"status": "failed", "error": f"catálogo no disponible: {exc}"})
        manifest = load_manifest(custody, src.code)
        # Última versión válida de cada recurso: si ahora falla o se omite, se conserva la anterior
        # (el archivo sigue en la custodia con su huella registrada).
        previous = {f.get("url"): f for f in manifest.get("acquisition", {}).get("files", [])
                    if f.get("status") in OK_STATUSES and f.get("path")
                    and (custody / f["path"]).exists()}
        for fs, meta in items:
            if fs.large and not include_large:
                rec = {"url": fs.url, "status": "skipped_large", "role": fs.role}
            else:
                rec = fetch(fs, custody, meta, reuse=reuse, dry=dry)
            if rec.get("status") in ("failed", "skipped_large") and rec.get("url") in previous:
                prev = previous[rec["url"]]
                files.append({**prev, "status": "kept_previous", "kept_from": prev.get("downloaded_at"),
                              "attempt": {k: rec.get(k) for k in ("status", "error")}})
            files.append(rec)
            print(f"[{src.code}] {rec.get('status'):>13} {rec.get('name', fs.url)}", flush=True)
        if dry:
            continue
        manifest["source"] = source_meta(src)
        manifest["acquisition"] = {"run_at": now_utc(), "authorization": AUTHORIZATION,
                                   "files": files}
        write_manifest(custody, src.code, manifest)
        with (custody / "manifests" / "acquisition-log.jsonl").open("a", encoding="utf-8") as log:
            for rec in files:
                log.write(json.dumps({"source": src.code, **rec}, ensure_ascii=False) + "\n")
        summary.append({"source": src.code, "files": len(files),
                        "failed": sum(f["status"] == "failed" for f in files)})
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--custody", type=Path, required=True)
    ap.add_argument("--source", action="append")
    ap.add_argument("--include-large", action="store_true")
    ap.add_argument("--reuse-existing", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    if not a.custody.is_absolute():
        ap.error("--custody debe ser una ruta absoluta fuera del repositorio")
    summary = run(a.custody, a.source, include_large=a.include_large, reuse=a.reuse_existing,
                  dry=a.dry_run)
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

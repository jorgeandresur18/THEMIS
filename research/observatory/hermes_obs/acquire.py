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
import gzip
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

from .catalog import ALLOWED_HOSTS, SOURCES, CkanSpec, FileSpec, Source
from .common import OK_STATUSES
from .manifest import load_manifest, now_utc, source_meta, write_manifest
from .validate import sha256_of, validate

UA = "THEMIS-HERMES-observatorio/0.1 (investigacion local)"
CKAN_API = "https://www.datosabiertos.gob.ec/api/3/action/"
TIMEOUT = 300  # las exportaciones del SUIOS se generan en el servidor al pedirlas
MONTHS = {
    m: i + 1
    for i, m in enumerate(
        "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
    )
}
KIND_BY_EXT = {".csv": "csv", ".zip": "zip", ".xlsx": "xlsx", ".ods": "ods", ".pdf": "pdf", ".xls": "xls"}
# 039-A: rutas públicas del directorio SUIOS que usa su propia página (botón «Descargar» y
# recuento «Total de Organizaciones Sociales»). No se consulta ninguna organización individual.
SUIOS_EXPORT = "https://sociedadcivil.gob.ec/organizaciones/descargarOrganizaciones/null/null/{id}/null//"
SUIOS_COUNT = "https://sociedadcivil.gob.ec/organizaciones/loadOrgDirectory"
GUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"


def _check_host(url: str) -> str:
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme not in ("https", "http") or parsed.hostname not in ALLOWED_HOSTS:
        raise PermissionError(f"anfitrión no autorizado: {parsed.hostname}")
    if parsed.scheme == "http":  # el portal CKAN enlaza algunos recursos del SRI por http
        url = urllib.parse.urlunsplit(("https", *parsed[1:]))
    return url


def _open(url: str, method: str = "GET", data: dict[str, str] | None = None) -> Any:
    url = _check_host(url)
    quoted = urllib.parse.quote(url, safe=":/?&=%#~+-._")
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    headers = {"User-Agent": UA}
    if body is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
        headers["X-Requested-With"] = "XMLHttpRequest"
    req = urllib.request.Request(quoted, data=body, method=method, headers=headers)
    resp = urllib.request.urlopen(req, timeout=TIMEOUT)  # noqa: S310 (anfitriones verificados)
    _check_host(resp.geturl())
    return resp


def _stream(resp: Any) -> Any:
    """Cuerpo de la respuesta; descomprime si el servidor envía gzip sin haberlo pedido (SUIOS)."""
    if (resp.headers.get("Content-Encoding") or "").lower() == "gzip":
        return gzip.GzipFile(fileobj=resp)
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
    latest: dict[str, tuple[str, FileSpec, dict[str, Any]]] = {}
    for p in packages:
        for r in p.get("resources", []):
            url = r.get("url") or ""
            ext = Path(urllib.parse.urlsplit(url).path).suffix.lower()
            kind = KIND_BY_EXT.get(ext)
            if not kind or url in seen:
                continue
            seen.add(url)
            name = r.get("name") or ""
            role = resource_role(name, url)
            modified = r.get("last_modified") or r.get("created")
            meta = {
                "package": p["name"],
                "resource": name,
                "resource_modified": modified,
                "package_license": p.get("license_id"),
                "package_modified": p.get("metadata_modified"),
            }
            fs = FileSpec(url, spec.subdir, kind, role, large=spec.large and role == "datos")
            month = _month_of(name)
            if spec.latest_only and role == "datos":
                # Serie acumulada del año: solo el recurso más reciente (CSV si hay CSV y ODS).
                key = f"{p['name']}"
                rank = f"{modified or ''}|{1 if kind == 'csv' else 0}"
                if kind == "csv" and (key not in latest or rank > latest[key][0]):
                    latest[key] = (rank, fs, {**meta, "selection": "último recurso mensual acumulado"})
                continue
            if spec.months and role == "datos" and month:
                meta["period"] = f"{month[0]:04d}-{month[1]:02d}"
                dated.append((month, fs, meta))
            else:
                out.append((fs, meta))
    if spec.months:
        dated.sort(key=lambda t: t[0])
        out += [(fs, meta) for _, fs, meta in dated[-spec.months :]]
    out += [(fs, meta) for _, fs, meta in latest.values()]
    return out


def resource_role(name: str, url: str) -> str:
    text = (name + " " + url).lower()
    if re.search(r"(_dd|diccionario)", text):
        return "diccionario"
    if re.search(r"(_pm|_md|metadato|ficha|metodolog)", text):
        return "metodologia"
    return "datos"


def resolve_suios() -> tuple[list[tuple[FileSpec, dict[str, Any]]], dict[str, Any]]:
    """Una exportación oficial por institución del selector «Institución» del directorio público.

    Usa las mismas rutas que la página (botón «Descargar», que el directorio muestra al elegir una
    institución). No hay autenticación ni CAPTCHA; no se recorre ninguna ficha individual.
    """
    with _open(SUIOS_EXPORT.split("organizaciones/")[0] + "directorio") as r:
        html = _stream(r).read().decode("utf-8", errors="replace")
    select = re.search(r'<select[^>]*id="Ministerio"[\s\S]*?</select>', html)
    if not select:
        raise RuntimeError("SUIOS: el directorio no tiene el selector de instituciones esperado")
    options = re.findall(r'<option[^>]*value="(' + GUID + r')"[^>]*>([^<]*)</option>', select.group(0))
    if not options:
        raise RuntimeError("SUIOS: sin instituciones en el directorio")
    items: list[tuple[FileSpec, dict[str, Any]]] = []
    for gid, label in options:
        label = " ".join(html_unescape(label).split())
        fs = FileSpec(
            SUIOS_EXPORT.format(id=gid),
            "SUIOS/original/directorio",
            "xlsx",
            "datos",
            name=f"suios_{gid}.xlsx",
            head=False,
        )
        items.append((fs, {"institution": label, "institution_id": gid}))
    return items, {"institutions": len(options), "total": suios_total()}


def suios_total() -> dict[str, Any]:
    """Recuento «Total de Organizaciones Sociales» que la página muestra sin filtros (una sola
    petición, un único registro de muestra que se descarta)."""
    try:
        with _open(SUIOS_COUNT, "POST", {"start": "0", "limit": "1", "search[value]": "", "letter": ""}) as r:
            body = json.load(_stream(r))
        return {
            "total": int(body["total"]),
            "queried_at": now_utc(),
            "method": "recuento del directorio público sin filtros",
        }
    except Exception as exc:  # noqa: BLE001 - sin recuento, la completitud queda sin verificar
        return {"total": None, "error": f"{exc.__class__.__name__}: {str(exc)[:120]}"}


def html_unescape(text: str) -> str:
    import html

    return html.unescape(text)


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


def fetch(spec: FileSpec, custody: Path, meta: dict[str, Any], *, reuse: bool, dry: bool) -> dict[str, Any]:
    urls = (spec.url, *spec.fallback)
    record: dict[str, Any] = {"url": spec.url, "kind": spec.kind, "role": spec.role, **meta}
    last_error = "sin intento"
    for url in urls:
        try:
            length, last_modified = _server_info(url) if spec.head else (None, None)
            subdir = spec.subdir.replace("{lm}", (last_modified or now_utc())[:10])
            target = custody / subdir / (spec.name or _file_name(url))
            record.update(
                url=url,
                path=target.relative_to(custody).as_posix(),
                name=target.name,
                server_last_modified=last_modified,
            )
            if dry:
                record.update(status="planned", announced_size=length)
                return record
            target.parent.mkdir(parents=True, exist_ok=True)
            if reuse and target.exists():
                ok, detail = validate(target, spec.kind, length)
                if ok:
                    record.update(
                        status="reused",
                        size=target.stat().st_size,
                        sha256=sha256_of(target),
                        validation=detail,
                        downloaded_at=datetime.fromtimestamp(target.stat().st_mtime, UTC).isoformat(),
                        note="descarga preliminar de esta misma sesión, revalidada",
                    )
                    return record
            part = target.with_name(target.name + ".part")
            with _open(url) as r, part.open("wb") as f:
                shutil.copyfileobj(_stream(r), f, 1 << 20)
            downloaded_at = now_utc()
            ok, detail = validate(part, spec.kind, length)
            if not ok and (empty := _empty_export(part)):
                # 039-A: la institución no tiene organizaciones en el directorio (respuesta oficial
                # en JSON). Se registra como «sin registros», con su huella, y no como fallo.
                record.update(
                    status="no_records",
                    size=part.stat().st_size,
                    sha256=sha256_of(part),
                    validation=f"respuesta oficial sin registros: {empty}",
                    downloaded_at=downloaded_at,
                )
                part.unlink()
                return record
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
            record.update(
                status=status,
                size=target.stat().st_size,
                sha256=digest,
                validation=detail,
                downloaded_at=downloaded_at,
            )
            return record
        except PermissionError:
            raise
        except Exception as exc:  # noqa: BLE001 - se registra y se sigue con la siguiente
            last_error = f"{exc.__class__.__name__}: {str(exc)[:160]}"
    record.update(status="failed", error=last_error)
    return record


def _empty_export(path: Path) -> str | None:
    """Mensaje del SUIOS cuando una institución no tiene organizaciones; ``None`` si no lo es."""
    if path.stat().st_size > 1024:
        return None
    try:
        body = json.loads(path.read_bytes().decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    msg = body.get("error") if isinstance(body, dict) else None
    return msg if isinstance(msg, str) and "no se encontraron organizaciones" in msg.lower() else None


def plan(src: Source, extra: dict[str, Any] | None = None) -> Iterable[tuple[FileSpec, dict[str, Any]]]:
    for fs in src.files:
        yield fs, {}
    for spec in src.ckan:
        yield from resolve_ckan(spec)
    if src.suios_directory:
        items, info = resolve_suios()
        if extra is not None:
            extra["directory"] = info
        yield from items


def run(
    custody: Path, codes: list[str] | None, *, include_large: bool, reuse: bool, dry: bool
) -> list[dict[str, Any]]:
    custody.mkdir(parents=True, exist_ok=True)
    (custody / "manifests").mkdir(exist_ok=True)
    summary = []
    for src in SOURCES:
        if codes and src.code not in codes:
            continue
        files: list[dict[str, Any]] = []
        extra: dict[str, Any] = {}
        try:
            items = list(plan(src, extra))
        except Exception as exc:  # noqa: BLE001 - fuente no disponible: se sigue
            items = []
            files.append({"status": "failed", "error": f"catálogo no disponible: {exc}"})
        manifest = load_manifest(custody, src.code)
        # Última versión válida de cada recurso: si ahora falla o se omite, se conserva la anterior
        # (el archivo sigue en la custodia con su huella registrada).
        previous = {
            f.get("url"): f
            for f in manifest.get("acquisition", {}).get("files", [])
            if f.get("status") in OK_STATUSES and f.get("path") and (custody / f["path"]).exists()
        }
        for fs, meta in items:
            if fs.large and not include_large:
                rec = {"url": fs.url, "status": "skipped_large", "role": fs.role}
            else:
                rec = fetch(fs, custody, meta, reuse=reuse, dry=dry)
            if rec.get("status") in ("failed", "skipped_large") and rec.get("url") in previous:
                prev = previous[rec["url"]]
                files.append(
                    {
                        **prev,
                        "status": "kept_previous",
                        "kept_from": prev.get("downloaded_at"),
                        "attempt": {k: rec.get(k) for k in ("status", "error")},
                    }
                )
            files.append(rec)
            print(f"[{src.code}] {rec.get('status'):>13} {rec.get('name', fs.url)}", flush=True)
        if dry:
            continue
        manifest["source"] = source_meta(src)
        manifest["acquisition"] = {
            "run_at": now_utc(),
            "authorization": src.authorization,
            "files": files,
            **extra,
        }
        write_manifest(custody, src.code, manifest)
        logs = [custody / "manifests" / "acquisition-log.jsonl"]
        if src.mirror:
            logs.append(custody / src.mirror / "acquisition-log.jsonl")
        for path in logs:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8") as log:
                for rec in files:
                    log.write(json.dumps({"source": src.code, **rec}, ensure_ascii=False) + "\n")
        summary.append(
            {"source": src.code, "files": len(files), "failed": sum(f["status"] == "failed" for f in files)}
        )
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
    summary = run(a.custody, a.source, include_large=a.include_large, reuse=a.reuse_existing, dry=a.dry_run)
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

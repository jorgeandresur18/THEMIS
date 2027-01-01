"""SRI: catastro del RUC por provincia, versión más reciente del portal, solo **sociedades**.

- Las filas de personas naturales se descartan al leerlas: no se guardan nombres, RUC ni
  establecimientos de personas (solo su recuento global, para documentar el filtro).
- La versión anclada al piloto RC1 (``release-nacional``) se lee sin modificarla, solo para
  registrar las diferencias de RUC y de estado con la versión nueva.
- Cada fila es un establecimiento. Por RUC se conserva el establecimiento 1 (matriz) para la
  actividad CIIU y la ubicación, y el número de establecimientos abiertos.
"""

from __future__ import annotations

import csv
import io
import json
import re
import zipfile
from collections import Counter
from typing import Any

from . import dpa as dpa_mod
from .common import Context, Partial, SourceError, inputs
from .parse import header_signature

REQUIRED = (
    "NUMERO_RUC",
    "RAZON_SOCIAL",
    "ESTADO_CONTRIBUYENTE",
    "TIPO_CONTRIBUYENTE",
    "NUMERO_ESTABLECIMIENTO",
    "ESTADO_ESTABLECIMIENTO",
    "DESCRIPCION_PROVINCIA_EST",
    "DESCRIPCION_CANTON_EST",
    "CODIGO_CIIU",
    "FECHA_INICIO_ACTIVIDADES",
)
STATUS = {"ACTIVO": "active", "PASIVO": "inactive", "SUSPENDIDO": "suspended"}


def split_line(line: str) -> list[str]:
    """Una línea del archivo separado por barras.

    Los campos con comillas siguen la convención CSV: comillas dobladas dentro del campo y, si las
    hay, barras dentro. Cada línea se analiza por separado: una comilla sin cerrar nunca absorbe
    las líneas siguientes.
    """
    if '"' not in line:
        return line.split("|")
    return next(csv.reader([line], delimiter="|"), [])


def unquote(field: str) -> str:
    """Espacios simples; el texto del nombre no se modifica de otra forma."""
    return " ".join(field.split())


def _version(files: list[dict[str, Any]]) -> str:
    dates = sorted({str(f.get("server_last_modified") or "")[:10] for f in files} - {""})
    return dates[-1] if dates else "desconocida"


def build(ctx: Context) -> Partial:
    files = [f for f in inputs(ctx, "SRI") if f.get("kind") == "zip"]
    if len(files) < 24:
        raise SourceError(f"SRI: se esperaban 24 provincias y hay {len(files)}")
    dpa = dpa_mod.load(ctx.dpa_path)
    orgs: dict[str, list[Any]] = {}
    natural = rejected = 0
    unmatched: Counter[str] = Counter()
    schemas: set[str] = set()
    open_by_canton: Counter[str] = Counter()
    for f in sorted(files, key=lambda x: x["name"]):
        with zipfile.ZipFile(ctx.custody / f["path"]) as z:
            member = next(n for n in z.namelist() if n.lower().endswith(".csv"))
            with z.open(member) as raw:
                text = io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline="")
                head = text.readline().rstrip("\r\n").split("|")
                schemas.add(header_signature(head))
                if any(c not in head for c in REQUIRED):
                    raise SourceError(f"SRI: cambio de esquema en {f['name']}")
                ix = {c: head.index(c) for c in head}
                width = len(head)
                for line in text:
                    r = split_line(line.rstrip("\r\n"))
                    if len(r) != width:
                        rejected += 1
                        continue
                    if r[ix["TIPO_CONTRIBUYENTE"]] != "SOCIEDAD":
                        natural += 1
                        continue
                    ruc = r[ix["NUMERO_RUC"]].strip()
                    if not re.fullmatch(r"\d{13}", ruc) or ruc[2] not in "69":
                        rejected += 1  # un RUC de sociedad tiene 6 o 9 en el tercer dígito
                        continue
                    prov_name = r[ix["DESCRIPCION_PROVINCIA_EST"]]
                    pcode = dpa.province_code(prov_name)
                    ccode = dpa.canton_code(pcode, r[ix["DESCRIPCION_CANTON_EST"]])
                    if pcode is None or ccode is None:
                        unmatched[f"{prov_name.strip()} / {r[ix['DESCRIPCION_CANTON_EST']].strip()}"] += 1
                    is_open = r[ix["ESTADO_ESTABLECIMIENTO"]] == "ABI"
                    if is_open and ccode:
                        open_by_canton[ccode] += 1
                    rec = orgs.get(ruc)
                    if rec is None:
                        rec = orgs[ruc] = [
                            unquote(r[ix["RAZON_SOCIAL"]]),
                            STATUS.get(r[ix["ESTADO_CONTRIBUYENTE"]], "other"),
                            None,
                            None,
                            None,
                            None,
                            0,
                            0,
                        ]
                    rec[7] += 1
                    if is_open:
                        rec[6] += 1
                    num = r[ix["NUMERO_ESTABLECIMIENTO"]].strip().lstrip("0")
                    if num == "1" or rec[2] is None:
                        rec[2] = pcode
                        rec[3] = ccode
                        rec[4] = r[ix["CODIGO_CIIU"]].strip() or None
                        rec[5] = r[ix["FECHA_INICIO_ACTIVIDADES"]][:10] or None
    if not orgs:
        raise SourceError("SRI: sin sociedades")
    status_count = Counter(v[1] for v in orgs.values())
    active_by_canton: Counter[str] = Counter()
    active_by_province: Counter[str] = Counter()
    for v in orgs.values():
        if v[1] == "active":
            if v[3]:
                active_by_canton[v[3]] += 1
            if v[2]:
                active_by_province[v[2]] += 1
    diff = _diff_with_anchored(ctx, orgs)
    version = _version(files)
    records = [
        {
            "ruc": k,
            "name": v[0],
            "status": v[1],
            "province": v[2],
            "canton": v[3],
            "ciiu": v[4],
            "since": v[5],
            "open_establishments": v[6],
            "establishments": v[7],
        }
        for k, v in sorted(orgs.items())
    ]
    return Partial(
        data={
            "version": version,
            "organizations": len(orgs),
            "status": dict(status_count),
            "active_by_canton": dict(active_by_canton),
            "active_by_province": dict(active_by_province),
            "open_establishments_by_canton": dict(open_by_canton),
            "diff_with_anchored": diff,
        },
        processing={
            "period": version,
            "period_kind": "versión del catastro (fecha del archivo publicado)",
            "coverage": "Nacional; sociedades por provincia y cantón del establecimiento matriz",
            "records": len(orgs),
            "schema": {"variants": sorted(schemas)},
            "published": version,
            "validation": {
                "status": "ok" if len(schemas) == 1 else "review",
                "natural_person_rows_discarded": natural,
                "rejected_rows": rejected,
                "unmatched_locations": sum(unmatched.values()),
                "unmatched_examples": [f"{k} ({n})" for k, n in unmatched.most_common(40)],
            },
        },
        files={"orgs": records},
    )


def _diff_with_anchored(ctx: Context, orgs: dict[str, list[Any]]) -> dict[str, Any]:
    """Diferencias con la versión anclada a RC1, que solo se lee."""
    if ctx.release_dir is None:
        return {"available": False}
    path = ctx.release_dir / "organizations.jsonl"
    manifest = ctx.release_dir / "manifest.json"
    if not path.exists() or not manifest.exists():
        return {"available": False}
    meta = json.loads(manifest.read_text(encoding="utf-8"))
    anchored: dict[str, str] = {}
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            if row.get("id_kind") == "h11_ruc":
                anchored[row["id"]] = row.get("registry_status") or ""
    both = anchored.keys() & orgs.keys()
    changed = sum(1 for k in both if (orgs[k][1] == "active") != (anchored[k] == "active"))
    return {
        "available": True,
        "anchored_release": meta.get("release"),
        "anchored_version": next((s.get("published_version") for s in meta.get("sources", [])), None),
        "anchored_organizations": len(anchored),
        "new_version_organizations": len(orgs),
        "in_both": len(both),
        "only_in_new_version": len(orgs.keys() - anchored.keys()),
        "only_in_anchored": len(anchored.keys() - orgs.keys()),
        "active_flag_changed": changed,
        "note": (
            "La versión anclada a RC1 no se sustituye. La comparación usa el RUC exacto y el "
            "indicador activo/no activo; las clases de la versión anclada pueden diferir."
        ),
    }

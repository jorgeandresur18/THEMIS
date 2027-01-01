"""039-A: organizaciones sociales sin fines de lucro.

Tres fuentes, normalizadas por separado y nunca fusionadas aquí (la vinculación se hace en
``assemble`` y solo por identificadores oficiales exactos):

- ``SUIOS``: exportación oficial del directorio del Ministerio de Gobierno, una por institución
  que otorga la personalidad jurídica. Esquema ``HERMES-OBS-OS v1`` (``build_suios``).
- ``SDH-OS``: extracto histórico del SUIOS publicado por la Secretaría de Derechos Humanos
  (agosto de 2022). Solo complementa por código SUIOS exacto (``build_sdh``).
- ``SGDPN``: actos de personería jurídica y certificaciones de existencia legal de la Secretaría
  de Pueblos y Nacionalidades (2025-2026). Sin identificadores (``build_sgdpn``).

Datos personales: nunca se leen ni se guardan la dirección, la referencia del domicilio, el
representante legal ni el asunto de los actos. Un número con forma de RUC de persona natural
(tercer dígito de 0 a 5) se descarta sin guardarse: puede ser el RUC de una persona.

Un valor ausente se conserva como ``None`` (nunca cero ni cadena inventada).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import shutil
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from typing import Any

from . import dpa as dpa_mod
from .common import Context, Partial, SourceError, dump, inputs
from .parse import fold, header_signature
from .xlsx import sheets

SCHEMA = "HERMES-OBS-OS v1"
KEEP_SNAPSHOTS = 3

# Clasificaciones publicadas por el SUIOS → tipo normalizado. Solo las categorías oficiales.
TYPE_BY_CLASS = {
    "fundaciones": "fundacion",
    "corporacion nivel 1": "corporacion_1",
    "corporacion nivel 2": "corporacion_2",
    "corporacion nivel 3": "corporacion_3",
    "otras formas de os": "otras_os",
}
STATUS_BY_LABEL = {
    "registrada": "registered",
    "en proceso de registro": "in_process",
    "disuelta": "dissolved",
    "liquidada": "liquidated",
    "convenio finalizado": "agreement_ended",
}
NO_INFO = {"", "sin informacion", "no aplica", "n a", "na", "s n", "sn", "no definido", "ninguno"}
UNLOCATED = {"no definido", "zonas no delimitadas"}
MONTHS = {
    m: i + 1
    for i, m in enumerate(
        "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
    )
}
# 039-B: el texto de la fuente (ámbito, fines) se conserva completo. Solo un texto anómalo por encima
# de este límite se recorta, con la marca explícita TRUNCATION_MARK (el original sigue en la custodia).
TEXT_LIMIT = 8000
TRUNCATION_MARK = " […]"
# Formas del nombre del cantón usadas por el SUIOS, cada una comprobada contra cdpa2026 dentro de
# su provincia. No incluye cabeceras parroquiales (p. ej. «PUYO»): esas quedan sin código.
SUIOS_CANTON_ALIASES: dict[tuple[str, str], str] = {
    ("23", "santodomingodelostsachilas"): "santodomingo",
    ("24", "libertad"): "lalibertad",
    ("18", "banos"): "banosdeaguasanta",
    ("15", "carlosjulioarosemena"): "carlosjulioarosemenatola",
}


# ---------------------------------------------------------------------------------------------
# Utilidades comunes


def clean(value: str | None) -> str | None:
    """Espacios simples; ``None`` si la fuente no informa el dato."""
    if value is None:
        return None
    text = " ".join(str(value).split())
    return None if fold(text) in NO_INFO else text


def raw(value: str | None) -> str | None:
    """Texto con espacios simples, sin interpretar «sin información» (etiquetas territoriales)."""
    text = " ".join((value or "").split())
    return text or None


def name_key(name: str) -> str:
    """Denominación normalizada para coincidencias candidatas: sin tildes, signos ni mayúsculas.

    No se quitan palabras («FUNDACIÓN», «S.A.», «CIA. LTDA.»): dos denominaciones distintas solo
    por la forma jurídica nunca comparten clave.
    """
    return fold(name)


def ruc_of(raw: str | None) -> tuple[str | None, str]:
    """RUC institucional válido por forma, o ``None`` con el motivo.

    Motivos: ``absent``, ``juridical`` (válido), ``natural_form`` (tercer dígito 0-5: se descarta
    sin guardarse), ``scientific`` (publicado en notación científica, irrecuperable) y
    ``malformed``. El dígito verificador no se comprueba: el SRI emite RUC de sociedades que no lo
    cumplen.
    """
    text = (raw or "").strip()
    if fold(text) in NO_INFO:
        return None, "absent"
    if re.search(r"[eE][+-]?\d", text):
        return None, "scientific"
    if not re.fullmatch(r"\d{13}", text):
        return None, "malformed"
    province = int(text[:2])
    if not (1 <= province <= 24 or province == 30) or not text.endswith("001"):
        return None, "malformed"
    if text[2] in "69":
        return text, "juridical"
    return None, "natural_form"


def parse_date(raw: str | None) -> str | None:
    """``dd-mm-aaaa``, ``d/m/aaaa`` o «7 de enero de 2026» → ISO; ``None`` si no es válida."""
    text = fold(raw or "")
    m = re.fullmatch(r"(\d{1,2}) (\d{1,2}) (\d{4})", text)
    if m:
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
    else:
        m = re.fullmatch(r"(\d{1,2}) de (\w+) (?:de|del) (\d{4})", text)
        if not m or m.group(2) not in MONTHS:
            return None
        d, mo, y = int(m.group(1)), MONTHS[m.group(2)], int(m.group(3))
    try:
        return date(y, mo, d).isoformat() if 1900 <= y <= 2100 else None
    except ValueError:
        return None


SPANISH = set("ÁÉÍÓÚÑÜáéíóúñü")


def _text(data: bytes) -> str:
    """UTF-8 si es válido; si no, Windows-1252 o CP850 (DOS), la que produzca más letras del
    español. Algunos CSV de la SGDPN se publican en CP850 («RESOLUCI\\xe0N» = «RESOLUCIÓN»)."""
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        pass
    candidates = [data.decode(enc, errors="replace") for enc in ("cp1252", "cp850")]
    return max(candidates, key=lambda t: sum(ch in SPANISH for ch in t))


def _clip(text: str | None) -> str | None:
    if text is None:
        return None
    return text if len(text) <= TEXT_LIMIT else text[:TEXT_LIMIT].rstrip() + TRUNCATION_MARK


def content_sha256(rows: list[dict[str, Any]]) -> str:
    """Huella del contenido normalizado (independiente de las marcas de tiempo del XLSX)."""
    h = hashlib.sha256()
    for r in rows:
        h.update(json.dumps(r, ensure_ascii=False, sort_keys=True).encode())
        h.update(b"\n")
    return h.hexdigest()


def _locate(
    dpa: dpa_mod.Dpa, province: str | None, canton: str | None
) -> tuple[str | None, str | None, str | None]:
    """Códigos DPA por nombre normalizado exacto; si no empareja, se devuelve la etiqueta original."""
    if province is None or fold(province).strip() in UNLOCATED or fold(province) == "":
        return None, None, province
    pcode = dpa.province_code(province)
    if pcode is None:
        return None, None, province
    ccode = None
    if canton and fold(canton) not in UNLOCATED:
        ccode = dpa.canton_code(pcode, canton)
        alias = SUIOS_CANTON_ALIASES.get((pcode, dpa_mod.compact(canton)))
        if ccode is None and alias:
            ccode = dpa.by_canton_name.get((pcode, alias))
    note = None if ccode or not canton else f"{province} / {canton}"
    return pcode, ccode, note


# ---------------------------------------------------------------------------------------------
# SUIOS (directorio vigente)

SUIOS_COLUMNS = {
    "codigo": "code",
    "no de acuerdo ministerial": "agreement",
    "fecha acuerdo fecha constitucion": "date",
    "ruc": "ruc",
    "razon social": "name",
    "clasificacion": "classification",
    "estado": "status",
    "provincia": "province",
    "canton": "canton",
    "ambito de accion": "scope",
}
# Columnas que existen en la exportación y nunca se leen (domicilio).
SUIOS_EXCLUDED = ("parroquia", "calle principal", "referencia")


def _suios_rows(rows: list[list[str]]) -> tuple[dict[str, int], list[list[str]], str]:
    header_at = next((i for i, r in enumerate(rows[:10]) if "codigo" in [fold(c) for c in r]), None)
    if header_at is None:
        raise SourceError("SUIOS: exportación sin la cabecera esperada")
    head = [fold(c) for c in rows[header_at]]
    missing = [k for k in SUIOS_COLUMNS if k not in head]
    if missing:
        raise SourceError(f"SUIOS: cambio de esquema; faltan {missing}")
    ix = {SUIOS_COLUMNS[k]: head.index(k) for k in SUIOS_COLUMNS}
    return ix, rows[header_at + 1 :], header_signature([c for c in rows[header_at] if c])


def normalize_suios_row(
    r: list[str], ix: dict[str, int], institution: str, dpa: dpa_mod.Dpa, stats: Counter[str]
) -> dict[str, Any] | None:
    def cell(k: str) -> str:
        return r[ix[k]] if ix[k] < len(r) else ""

    code_raw = cell("code").strip()
    if not re.fullmatch(r"\d{1,12}", code_raw):
        stats["rows_without_code"] += 1
        return None
    name = clean(cell("name"))
    if name is None:
        stats["rows_without_name"] += 1
        return None
    ruc, ruc_note = ruc_of(cell("ruc"))
    stats[f"ruc_{ruc_note}"] += 1
    classification = clean(cell("classification"))
    status_label = clean(cell("status"))
    date_raw = clean(cell("date"))
    when = parse_date(date_raw)
    if date_raw and when is None:
        stats["invalid_dates"] += 1
    pcode, ccode, note = _locate(dpa, raw(cell("province")), raw(cell("canton")))
    if pcode is None:
        stats["unlocated_province"] += 1
    elif ccode is None:
        stats["unlocated_canton"] += 1
    return {
        "code": code_raw.zfill(10),
        "name": name,
        "ruc": ruc,
        "ruc_note": ruc_note,
        "type": TYPE_BY_CLASS.get(fold(classification or ""), "no_determinado"),
        "classification": classification,
        "status": STATUS_BY_LABEL.get(fold(status_label or ""), "other" if status_label else None),
        "status_label": status_label,
        "agreement": clean(cell("agreement")),
        "date": when,
        # Fecha publicada que no es una fecha válida (p. ej. año 0031): se muestra tal cual.
        "date_raw": date_raw if date_raw and when is None else None,
        "institution": institution,
        "province": pcode,
        "canton": ccode,
        "location_note": note,
        "scope": _clip(clean(cell("scope"))),
    }


def build_suios(ctx: Context) -> Partial:
    acq = ctx.manifests.get("SUIOS", {}).get("acquisition", {})
    files = [f for f in inputs(ctx, "SUIOS") if f.get("kind") == "xlsx" and f.get("role") == "datos"]
    if not files:
        raise SourceError("SUIOS: sin exportaciones válidas en la custodia")
    empty = sorted(
        f.get("institution") or "" for f in acq.get("files", []) if f.get("status") == "no_records"
    )
    dpa = dpa_mod.load(ctx.dpa_path)
    stats: Counter[str] = Counter()
    schemas: set[str] = set()
    by_code: dict[str, dict[str, Any]] = {}
    exported = 0
    per_institution: Counter[str] = Counter()
    for f in sorted(files, key=lambda x: str(x.get("institution"))):
        institution = " ".join(str(f.get("institution") or "Institución no declarada").split())
        for _sheet, rows in sheets(ctx.custody / f["path"]).items():
            ix, body, sig = _suios_rows(rows)
            schemas.add(sig)
            for row in body:
                if not any(c.strip() for c in row):
                    continue
                exported += 1
                rec = normalize_suios_row(row, ix, institution, dpa, stats)
                if rec is None:
                    continue
                per_institution[institution] += 1
                prev = by_code.get(rec["code"])
                if prev is None:
                    by_code[rec["code"]] = rec
                elif prev == rec:
                    stats["duplicate_identical"] += 1
                else:
                    stats["duplicate_conflicting"] += 1
                    prev["conflict"] = True
    if not by_code:
        raise SourceError("SUIOS: sin organizaciones")
    records = [by_code[k] for k in sorted(by_code)]
    ruc_codes: dict[str, list[str]] = defaultdict(list)
    for r in records:
        if r["ruc"]:
            ruc_codes[r["ruc"]].append(r["code"])
    shared = {ruc for ruc, codes in ruc_codes.items() if len(codes) > 1}
    for r in records:
        r["shared_ruc"] = bool(r["ruc"] and r["ruc"] in shared)

    def tally(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
        return dict(Counter(str(r[key]) for r in rows if r[key] is not None))

    by_province: dict[str, dict[str, Any]] = {}
    by_canton: dict[str, dict[str, int]] = {}
    for r in records:
        if r["province"]:
            p = by_province.setdefault(
                r["province"],
                {"all": 0, "registered": 0, "by_type": Counter(), "by_institution": Counter(), "with_ruc": 0},
            )
            p["all"] += 1
            p["registered"] += r["status"] == "registered"
            p["by_type"][r["type"]] += 1
            p["by_institution"][r["institution"]] += 1
            p["with_ruc"] += bool(r["ruc"])
        if r["canton"]:
            c = by_canton.setdefault(r["canton"], {"all": 0, "registered": 0})
            c["all"] += 1
            c["registered"] += r["status"] == "registered"
    for p in by_province.values():
        p["by_type"] = dict(p["by_type"])
        p["by_institution"] = dict(p["by_institution"].most_common())
    version = max(str(f.get("downloaded_at") or "") for f in files)[:10] or "desconocida"
    directory = acq.get("directory") or {}
    official_total = (directory.get("total") or {}).get("total")
    gap = official_total - exported if isinstance(official_total, int) else None
    unlocated = Counter(r["location_note"] for r in records if r["province"] is None)
    complete = gap == 0
    return Partial(
        data={
            "version": version,
            "organizations": len(records),
            "exported_rows": exported,
            "directory_total": official_total,
            "gap": gap,
            "by_type": tally(records, "type"),
            "by_status": tally(records, "status"),
            "status_labels": {r["status"]: r["status_label"] for r in records if r["status"]},
            "by_institution": dict(per_institution.most_common()),
            "institutions_without_records": empty,
            "by_province": by_province,
            "by_canton": by_canton,
            "unlocated": sum(unlocated.values()),
            "unlocated_labels": {str(k): n for k, n in unlocated.most_common(10)},
            "with_ruc": sum(1 for r in records if r["ruc"]),
            "shared_ruc": len(shared),
        },
        processing={
            "schema_format": SCHEMA,
            "period": version,
            "period_kind": "fecha de exportación del directorio (corte del registro vigente)",
            "coverage": (
                "Nacional; todas las instituciones del selector del directorio "
                f"({len(files)} con organizaciones y {len(empty)} sin registros)"
            ),
            "records": {"organizations": len(records)},
            "schema": {"variants": sorted(schemas)},
            "content_sha256": content_sha256(records),
            "validation": {
                "status": "ok" if complete and len(schemas) == 1 else "review",
                "directory_total": official_total,
                "exported_rows": exported,
                "gap": gap,
                "gap_note": (
                    None
                    if complete
                    else "El recuento oficial sin filtros supera la suma de las exportaciones por "
                    "institución; la diferencia puede corresponder a organizaciones sin "
                    "institución asignada. No se completa."
                ),
                "excluded_columns": list(SUIOS_EXCLUDED),
                **{k: v for k, v in sorted(stats.items())},
                "shared_ruc": len(shared),
                "unlocated_examples": [f"{k} ({n})" for k, n in unlocated.most_common(10)],
            },
        },
        files={"orgs": records},
    )


# ---------------------------------------------------------------------------------------------
# SDH 2022 (histórico)

SDH_COLUMNS = {
    "codigo de organizacion": "code",
    "nombre de organizacion": "name",
    "provincia": "province",
    "canton": "canton",
    "ruc": "ruc",
    "ministerio de registro": "institution",
    "clasificacion": "classification",
    "ambito": "scope",
    "fines": "purpose",
    "fecha de actualizacion": "updated",
    "estado": "status",
}
SDH_EXCLUDED = ("direccion", "representante legal")


def build_sdh(ctx: Context) -> Partial:
    files = [f for f in inputs(ctx, "SDH-OS") if f.get("kind") == "csv" and f.get("role") == "datos"]
    if not files:
        raise SourceError("SDH-OS: falta el CSV en la custodia")
    dpa = dpa_mod.load(ctx.dpa_path)
    stats: Counter[str] = Counter()
    best: dict[str, dict[str, Any]] = {}
    rows_read = 0
    signature = ""
    for f in files:
        text = _text((ctx.custody / f["path"]).read_bytes())
        reader = csv.reader(io.StringIO(text, newline=""), delimiter=";")
        head = [fold(c) for c in next(reader)]
        missing = [k for k in SDH_COLUMNS if k not in head]
        if missing:
            raise SourceError(f"SDH-OS: cambio de esquema; faltan {missing}")
        signature = header_signature(head)
        ix = {v: head.index(k) for k, v in SDH_COLUMNS.items()}
        for r in reader:
            if len(r) < len(head):
                stats["short_rows"] += 1
                continue
            rows_read += 1
            code = r[ix["code"]].strip()
            name = clean(r[ix["name"]])
            if not code.isdigit() or name is None:
                stats["rows_without_code_or_name"] += 1
                continue
            ruc, note = ruc_of(r[ix["ruc"]])
            pcode, ccode, loc = _locate(dpa, raw(r[ix["province"]]), raw(r[ix["canton"]]))
            classification = clean(r[ix["classification"]])
            status_label = clean(r[ix["status"]])
            rec: dict[str, Any] = {
                "code": code.zfill(10),
                "name": name,
                "ruc": ruc,
                "ruc_note": note,
                "institution": clean(r[ix["institution"]]),
                "type": TYPE_BY_CLASS.get(fold(classification or ""), "no_determinado"),
                "classification": classification,
                "scope": _clip(clean(r[ix["scope"]])),
                "purpose": _clip(clean(r[ix["purpose"]])),
                "updated": parse_date(r[ix["updated"]]),
                "status": STATUS_BY_LABEL.get(fold(status_label or ""), "other" if status_label else None),
                "status_label": status_label,
                "province": pcode,
                "canton": ccode,
                "location_note": loc,
            }
            prev = best.get(rec["code"])
            if prev is None:
                best[rec["code"]] = rec
                stats[f"ruc_{note}"] += 1
            else:
                stats["duplicate_code_rows"] += 1
                if (rec["updated"] or "") > (prev["updated"] or ""):
                    best[rec["code"]] = rec
    records = [best[k] for k in sorted(best)]
    if not records:
        raise SourceError("SDH-OS: sin organizaciones")
    return Partial(
        data={
            "organizations": len(records),
            "cut": "2022-08",
            "with_ruc": sum(1 for r in records if r["ruc"]),
            "by_status": dict(Counter(str(r["status"]) for r in records)),
        },
        processing={
            "schema_format": SCHEMA,
            "period": "2022-08",
            "period_kind": "corte del extracto publicado (agosto de 2022)",
            "coverage": "Nacional; registro histórico de organizaciones sociales (2022)",
            "records": {"organizations": len(records)},
            "schema": {"variants": [signature]},
            "content_sha256": content_sha256(records),
            "validation": {
                "status": "ok",
                "rows_read": rows_read,
                "excluded_columns": list(SDH_EXCLUDED),
                **dict(sorted(stats.items())),
            },
        },
        files={"orgs": records},
    )


# ---------------------------------------------------------------------------------------------
# SGDPN (actos administrativos)


def build_sgdpn(ctx: Context) -> Partial:
    files = [f for f in inputs(ctx, "SGDPN") if f.get("kind") == "csv" and f.get("role") == "datos"]
    if not files:
        raise SourceError("SGDPN: sin archivos de datos")
    dpa = dpa_mod.load(ctx.dpa_path)
    stats: Counter[str] = Counter()
    acts: dict[tuple[str, str, str], dict[str, Any]] = {}
    signatures: set[str] = set()
    for f in files:
        package = str(f.get("package") or "")
        kind = "personeria" if re.search(r"persone|personal", package) else "certificacion"
        rows = list(
            csv.reader(io.StringIO(_text((ctx.custody / f["path"]).read_bytes()), newline=""), delimiter=";")
        )
        at = next(
            (i for i, r in enumerate(rows[:12]) if any("nombre de la organizacion" in fold(c) for c in r)),
            None,
        )
        if at is None:
            raise SourceError(f"SGDPN: cabecera no encontrada en {f.get('name')}")
        head = [fold(c) for c in rows[at]]
        signatures.add(header_signature([c for c in rows[at] if c.strip()]))

        def col(*names: str, _head: list[str] = head) -> int | None:
            return next((i for i, h in enumerate(_head) if any(h.startswith(n) for n in names)), None)

        i_num, i_date = col("nro resolucion", "nro oficio"), col("fecha de emision")
        i_name, i_service = col("nombre de la organizacion"), col("tipo de servicio")
        i_prov, i_canton = col("provincia"), col("canton")
        if i_name is None or i_date is None:
            raise SourceError(f"SGDPN: columnas esperadas ausentes en {f.get('name')}")
        for r in rows[at + 1 :]:
            if len(r) <= i_name:
                continue
            name = clean(r[i_name])
            if name is None:
                stats["rows_without_name"] += 1
                continue
            when = parse_date(r[i_date]) if i_date < len(r) else None
            if when is None:
                stats["invalid_dates"] += 1
            province = clean(r[i_prov]) if i_prov is not None and i_prov < len(r) else None
            canton = clean(r[i_canton]) if i_canton is not None and i_canton < len(r) else None
            pcode, ccode, _ = _locate(dpa, province, canton)
            # 057: a short row may end before the number column (it used to raise IndexError).
            raw_number = clean(r[i_num]) if i_num is not None and i_num < len(r) else None
            number = raw_number.strip(" ?") if raw_number else None
            rec: dict[str, Any] = {
                "kind": kind,
                "number": number,
                "date": when,
                "name": name,
                "name_key": name_key(name),
                "service": clean(r[i_service]) if i_service is not None and i_service < len(r) else None,
                "province": pcode,
                "canton": ccode,
                "package": package,
            }
            key = (kind, number or "", rec["name_key"])
            if key in acts:
                stats["duplicate_acts"] += 1
                continue
            acts[key] = rec
    records = sorted(acts.values(), key=lambda a: (a["date"] or "", a["number"] or "", a["name_key"]))
    if not records:
        raise SourceError("SGDPN: sin actos")
    periods = sorted({a["date"][:7] for a in records if a["date"]})
    return Partial(
        data={
            "acts": len(records),
            "by_kind": dict(Counter(a["kind"] for a in records)),
            "first": periods[0] if periods else None,
            "last": periods[-1] if periods else None,
        },
        processing={
            "schema_format": SCHEMA,
            "period": f"{periods[0]} a {periods[-1]}" if periods else None,
            "period_kind": "fechas de emisión de los actos publicados",
            "coverage": "Parcial: actos de la SGDPN (pueblos y nacionalidades)",
            "records": {"acts": len(records)},
            "schema": {"variants": sorted(signatures)},
            "content_sha256": content_sha256(records),
            "validation": {
                "status": "ok" if not stats.get("invalid_dates") else "review",
                "excluded_columns": ["asunto"],
                **dict(sorted(stats.items())),
            },
        },
        files={"acts": records},
    )


# ---------------------------------------------------------------------------------------------
# Custodia normalizada (SUIOS/processed) y registro de cambios

FAMILY_FILES = {"SUIOS": "orgs", "SDH-OS": "orgs", "SGDPN": "acts"}
TRACKED = ("name", "ruc", "status", "type", "institution", "province", "canton", "agreement", "date")


def changes_between(old: list[dict[str, Any]], new: list[dict[str, Any]]) -> dict[str, Any]:
    """Altas, bajas y cambios por código SUIOS entre dos versiones normalizadas."""
    a = {r["code"]: r for r in old}
    b = {r["code"]: r for r in new}
    added = sorted(b.keys() - a.keys())
    removed = sorted(a.keys() - b.keys())
    changed: Counter[str] = Counter()
    examples: dict[str, list[str]] = defaultdict(list)
    for code in sorted(a.keys() & b.keys()):
        for field in TRACKED:
            if a[code].get(field) != b[code].get(field):
                changed[field] += 1
                if len(examples[field]) < 10:
                    examples[field].append(code)
    return {
        "added": len(added),
        "removed": len(removed),
        "changed": dict(changed),
        "added_examples": added[:10],
        "removed_examples": removed[:10],
        "changed_examples": dict(examples),
    }


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


def publish(custody: Path, build_dir: Path, status: dict[str, dict[str, Any]]) -> dict[str, Any] | None:
    """Copia la versión normalizada a ``SUIOS/processed/<construcción>/`` con huellas y registra
    los cambios respecto de la versión anterior. No hace nada si ninguna fuente cambió."""
    root = custody / "SUIOS" / "processed"
    root.mkdir(parents=True, exist_ok=True)
    pointer = root / "current.json"
    previous = json.loads(pointer.read_text(encoding="utf-8")).get("snapshot") if pointer.exists() else None
    built = any(status.get(c, {}).get("status") == "built" for c in FAMILY_FILES)
    if previous and not built and (root / previous).exists():
        return None
    snap = root / build_dir.name
    snap.mkdir(parents=True, exist_ok=True)
    summary: dict[str, Any] = {
        "format": "HERMES-OBS-OS-SNAPSHOT v1",
        "schema": SCHEMA,
        "build": build_dir.name,
        "previous": previous,
        "sources": {},
    }
    for code, name in FAMILY_FILES.items():
        src = build_dir / "src" / code / f"{name}.jsonl"
        if not src.exists():
            continue
        target = snap / f"{code}.jsonl"
        shutil.copyfile(src, target)
        entry = status.get(code, {})
        summary["sources"][code] = {
            "status": entry.get("status"),
            "from_build": entry.get("from_build"),
            "inputs": entry.get("inputs"),
            "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            "records": sum(1 for _ in target.open(encoding="utf-8")),
            "content_sha256": (entry.get("processing") or {}).get("content_sha256"),
        }
    if previous and (root / previous / "SUIOS.jsonl").exists() and (snap / "SUIOS.jsonl").exists():
        summary["changes_suios"] = changes_between(
            _read_jsonl(root / previous / "SUIOS.jsonl"), _read_jsonl(snap / "SUIOS.jsonl")
        )
    else:
        summary["changes_suios"] = {"initial_import": True}
    dump(snap / "snapshot.json", summary)
    log = custody / "SUIOS" / "manifests" / "changes-log.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as fh:
        fh.write(
            json.dumps(
                {
                    "build": build_dir.name,
                    "previous": previous,
                    "changes_suios": summary["changes_suios"],
                    "sources": {
                        k: {x: v.get(x) for x in ("status", "records", "content_sha256")}
                        for k, v in summary["sources"].items()
                    },
                },
                ensure_ascii=False,
            )
            + "\n"
        )
    tmp = root / "current.json.tmp"
    tmp.write_text(
        json.dumps(
            {
                "snapshot": build_dir.name,
                "snapshot_sha256": hashlib.sha256((snap / "snapshot.json").read_bytes()).hexdigest(),
            }
        ),
        encoding="utf-8",
    )
    tmp.replace(pointer)
    snaps = sorted(d.name for d in root.iterdir() if d.is_dir() and (d / "snapshot.json").exists())
    for old in snaps[:-KEEP_SNAPSHOTS]:
        if old not in (build_dir.name, previous):
            shutil.rmtree(root / old)
    return summary

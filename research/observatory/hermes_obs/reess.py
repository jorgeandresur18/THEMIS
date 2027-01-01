"""REESS (INEC): empleo y plazas de empleo registrados en la seguridad social, salario promedio y
masa salarial, desde los tabulados oficiales.

Unidades distintas que nunca se mezclan: **empleo registrado** (personas) y **plazas** (puestos de
trabajo; una persona puede ocupar varios). El salario promedio y la masa salarial se publican para
el empleo registrado. La brecha salarial por sexo es un derivado de THEMIS a partir de los
salarios promedio publicados: (hombres − mujeres) / hombres.
"""

from __future__ import annotations

import zipfile
from decimal import Decimal
from typing import Any

from .common import Context, Partial, SourceError, dec, input_path
from .parse import csv_rows, fold, header_signature, month_label, number
from .validate import decode_text

# Estado de los meses según los nombres de las bases publicadas en la edición de mayo de 2026.
STATUS_RANGES = (
    ("2009-01", "2024-12", "definitiva"),
    ("2025-01", "2025-06", "semidefinitiva"),
    ("2025-07", "2026-05", "provisional"),
)
TABLES = {
    "province": "1_1_8",
    "section": "1_1_1",
    "affiliation": "1_1_5",
    "wage_sex": "4_1_1",
    "wage_section": "4_2_1",
    "mass_sex": "5_1_5",
    "mass_section": "5_1_1",
}


def month_status(period: str) -> str | None:
    for start, end, status in STATUS_RANGES:
        if start <= period <= end:
            return status
    return None


def parse_table(text: str) -> tuple[list[str], dict[str, dict[str, Any]], str]:
    """Devuelve (meses, filas por clave, firma de la cabecera). Valores como Decimal o None."""
    rows = csv_rows(text, ",")
    idx = next(i for i, r in enumerate(rows) if len(r) > 2 and fold(r[1]).startswith("desagregaciones"))
    head = rows[idx]
    has_desc = fold(head[2]).startswith("descrip")
    first = 3 if has_desc else 2
    months = [month_label(h) or "" for h in head[first:]]
    out: dict[str, dict[str, Any]] = {}
    for row in rows[idx + 1 :]:
        if len(row) < first or not row[1].strip():
            if out:
                break
            continue
        key = row[1].strip()
        values = {m: number(v, "en") for m, v in zip(months, row[first:], strict=False) if m}
        out[key] = {"label": row[2].strip() if has_desc else key, "values": values}
    return [m for m in months if m], out, header_signature(head)


def _read(z: zipfile.ZipFile, folder: str, table: str) -> tuple[list[str], dict[str, dict[str, Any]], str]:
    for n in z.namelist():
        if folder in n and n.endswith(f"/{table}.csv"):
            return parse_table(decode_text(z.read(n)))
    raise SourceError(f"REESS: falta el cuadro {table} de {folder}")


def _series(row: dict[str, Any] | None) -> dict[str, str | None]:
    if not row:
        return {}
    return {m: dec(v) for m, v in row["values"].items() if v is not None}


def build(ctx: Context) -> Partial:
    path, meta = input_path(ctx, "REESS", "REESS_Tabulados_CSV")
    with zipfile.ZipFile(path) as z:
        emp = {k: _read(z, "Empleo_", t) for k, t in TABLES.items()}
        jobs = {k: _read(z, "Plazas_", TABLES[k]) for k in ("province", "section")}
    months, prov_rows, sig = emp["province"]
    latest = months[-1]
    year_ago = f"{int(latest[:4]) - 1}{latest[4:]}"

    def total(rows: dict[str, dict[str, Any]], label: str) -> dict[str, Any] | None:
        return next((r for k, r in rows.items() if fold(k).startswith(fold(label))), None)

    sec_rows = emp["section"][1]
    emp_total = total(sec_rows, "Total Empleo registrado")
    if emp_total is None:
        raise SourceError("REESS: sin fila «Total Empleo registrado»")
    provinces: dict[str, dict[str, str | None]] = {}
    prov_sum = Decimal(0)
    for key, row in prov_rows.items():
        if len(key) == 2 and key.isdigit():
            cur = row["values"].get(latest)
            provinces[key] = {"latest": dec(cur), "year_ago": dec(row["values"].get(year_ago))}
            if cur is not None:
                prov_sum += cur
    jobs_prov = {
        k: dec(r["values"].get(latest)) for k, r in jobs["province"][1].items() if len(k) == 2 and k.isdigit()
    }
    for k, v in jobs_prov.items():
        provinces.setdefault(k, {})["jobs_latest"] = v
    jobs_total = total(jobs["section"][1], "Total Plazas") or total(jobs["section"][1], "Total")
    sections = {}
    for key, row in sec_rows.items():
        if len(key) == 1 and key.isalpha():
            sections[key] = {"label": row["label"], "employment": dec(row["values"].get(latest))}
    for key, row in emp["wage_section"][1].items():
        if key in sections:
            sections[key]["wage"] = dec(row["values"].get(latest))
    for key, row in emp["mass_section"][1].items():
        if key in sections:
            sections[key]["mass"] = dec(row["values"].get(latest))
    wage = emp["wage_sex"][1]
    men, women = total(wage, "1_Hombre"), total(wage, "2_Mujer")
    gap: dict[str, str | None] = {}
    if men and women:
        for m, hv in men["values"].items():
            wv = women["values"].get(m)
            if hv and wv is not None:
                gap[m] = dec((hv - wv) / hv * 100, 1)
    mass = emp["mass_sex"][1]
    affiliation = {k: _series(r) for k, r in emp["affiliation"][1].items()}
    # Coherencias internas de la misma publicación.
    national = emp_total["values"][latest]
    checks: dict[str, bool | None] = {
        "provinces_plus_unlocated_equal_total": None,
        "mass_by_sex_equals_total": None,
        "jobs_at_least_employment": None,
    }
    # El cuadro por provincia publica sin provincia el empleo doméstico, el Seguro Social
    # Campesino y lo no ubicado (filas Z0 a Z2), antes de «Total Empleo registrado».
    unlocated = Decimal(0)
    unlocated_rows: dict[str, str | None] = {}
    prov_total: Decimal | None = None
    for key, row in prov_rows.items():
        if fold(key).startswith("total empleo registrado"):
            prov_total = row["values"].get(latest)
            break
        if not (len(key) == 2 and key.isdigit()):
            unlocated += row["values"].get(latest) or Decimal(0)
            unlocated_rows[key] = dec(row["values"].get(latest))
    checks["provinces_plus_unlocated_equal_total"] = prov_sum + unlocated == (prov_total or national)
    mt, mm, mw = total(mass, "Total"), total(mass, "1_Hombre"), total(mass, "2_Mujer")
    if mt and mm and mw:
        checks["mass_by_sex_equals_total"] = (
            abs(mm["values"][latest] + mw["values"][latest] - mt["values"][latest]) <= 1
        )
    if jobs_total:
        checks["jobs_at_least_employment"] = jobs_total["values"][latest] >= national
    status = "ok" if all(v is not False for v in checks.values()) else "discrepancy"
    return Partial(
        data={
            "latest": latest,
            "year_ago": year_ago,
            "month_status": {m: month_status(m) for m in months},
            "employment": _series(emp_total),
            "jobs": _series(jobs_total),
            "wage": {
                "total": _series(total(wage, "Total")),
                "men": _series(men),
                "women": _series(women),
                "gap_pct": gap,
            },
            "mass": _series(mt),
            "affiliation": affiliation,
            "provinces": provinces,
            "unlocated": unlocated_rows,
            "sections": sections,
        },
        processing={
            "period": latest,
            "period_kind": "mes de registro (serie 2009 a la fecha)",
            "period_status": month_status(latest),
            "coverage": "Nacional, 24 provincias (y zonas no delimitadas) y secciones CIIU 4.1",
            "records": sum(len(r[1]) * len(r[0]) for r in emp.values()),
            "schema": {"1_1_8": sig},
            "published": meta.get("server_last_modified"),
            "validation": {"checks": checks, "status": status},
        },
    )

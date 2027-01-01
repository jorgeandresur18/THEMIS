"""SCVS: compañías y estados financieros del ranking empresarial publicado.

- ``bi_compania``: expediente, RUC, razón social, tipo y provincia del domicilio.
- ``bi_ranking``: un estado financiero por compañía y año fiscal (ingresos por ventas, activos,
  patrimonio, utilidades, empleados declarados, segmento y CIIU).

Se omiten la posición del ranking y los indicadores financieros derivados. Los importes se
conservan como cadenas decimales (ADR-0007). Un valor ausente sigue ausente: nunca es cero.
El RUC solo se conserva si tiene forma de RUC de sociedad (13 dígitos, tercer dígito 6 o 9);
en otro caso se omite para no exponer un posible número personal.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from decimal import Decimal
from typing import Any

from . import dpa as dpa_mod
from .common import Context, Partial, SourceError, dec, input_path
from .parse import csv_dicts, header_signature

HISTORY_FROM = 2015
# Convención de lectura de THEMIS (no oficial): un número de empleados declarado por encima de
# este umbral se muestra con aviso de posible error de captura en la fuente. No se corrige ni se
# suma: por eso los agregados territoriales no suman empleados declarados.
EMPLOYEES_WARNING = 100_000
REQUIRED_RANKING = (
    "anio",
    "expediente",
    "ingresos_ventas",
    "activos",
    "patrimonio",
    "n_empleados",
    "cod_segmento",
    "ciiu_n1",
    "ciiu_n6",
    "utilidad_an_imp",
    "utilidad_neta",
)
REQUIRED_COMPANY = ("expediente", "ruc", "nombre", "tipo", "pro_codigo", "provincia")
FIELDS = ("ingresos_ventas", "utilidad_neta", "utilidad_an_imp", "activos", "patrimonio")


def _dec(raw: str | None) -> Decimal | None:
    if raw is None or raw.strip() == "":
        return None
    try:
        return Decimal(raw.strip())
    except ArithmeticError:
        return None


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def build(ctx: Context) -> Partial:
    dpa = dpa_mod.load(ctx.dpa_path)
    p_comp, _ = input_path(ctx, "SCVS", "bi_compania.csv")
    p_rank, meta_rank = input_path(ctx, "SCVS", "bi_ranking.csv")
    p_ciiu, _ = input_path(ctx, "SCVS", "bi_ciiu.csv")
    p_seg, _ = input_path(ctx, "SCVS", "bi_segmento.csv")
    segments = {r["id_segmento"].strip(): _clean(r["segmento"]) for r in csv_dicts(p_seg)}
    ciiu = {r["ciiu"].strip(): _clean(r["descripcion"]) for r in csv_dicts(p_ciiu)}

    companies: dict[str, dict[str, Any]] = {}
    dup_exp = 0
    ruc_seen: Counter[str] = Counter()
    ruc_omitted = 0
    province_mismatch = 0
    comp_iter = csv_dicts(p_comp)
    first = True
    for row in comp_iter:
        if first:
            if any(c not in row for c in REQUIRED_COMPANY):
                raise SourceError("SCVS: cambio de esquema en bi_compania")
            schema_comp = header_signature(list(row.keys()))
            first = False
        exp = row["expediente"].strip()
        if exp in companies:
            dup_exp += 1
            continue
        ruc = row["ruc"].strip()
        if not (re.fullmatch(r"\d{13}", ruc) and ruc[2] in "69"):
            ruc_omitted += 1
            ruc = ""
        if ruc:
            ruc_seen[ruc] += 1
        code = row["pro_codigo"].strip().zfill(2)
        if dpa.provinces.get(code) is None or dpa.province_code(row["provincia"]) != code:
            province_mismatch += 1
            code = dpa.province_code(row["provincia"]) or ""
        companies[exp] = {
            "exp": exp,
            "ruc": ruc or None,
            "name": _clean(row["nombre"]),
            "type": _clean(row["tipo"]),
            "province": code or None,
        }
    if first:
        raise SourceError("SCVS: bi_compania vacío")
    dup_ruc = {r for r, n in ruc_seen.items() if n > 1}

    history: dict[str, dict[int, dict[str, Any]]] = defaultdict(dict)
    years: Counter[int] = Counter()
    dup_year = orphans = 0
    first = True
    for row in csv_dicts(p_rank):
        if first:
            if any(c not in row for c in REQUIRED_RANKING):
                raise SourceError("SCVS: cambio de esquema en bi_ranking")
            schema_rank = header_signature(list(row.keys()))
            first = False
        exp = row["expediente"].strip()
        if exp not in companies:
            orphans += 1
            continue
        try:
            year = int(row["anio"])
        except ValueError:
            continue
        years[year] += 1
        if year in history[exp]:
            dup_year += 1
        employees = _dec(row["n_empleados"])
        history[exp][year] = {
            "year": year,
            **{k: _dec(row.get(k)) for k in FIELDS},
            "employees": int(employees) if employees is not None else None,
            "segment": row["cod_segmento"].strip() or None,
            "ciiu": row["ciiu_n6"].strip() or None,
            "section": row["ciiu_n1"].strip() or None,
        }
    latest_year = max(years)
    out_companies = []
    out_history = []
    agg_prov: dict[str, dict[str, int]] = defaultdict(lambda: Counter())
    agg_section: dict[str, Counter[str]] = defaultdict(Counter)
    agg_segment: Counter[str] = Counter()
    outliers = 0
    for exp, c in companies.items():
        h = history.get(exp, {})
        last = h[max(h)] if h else None
        rec = dict(c)
        rec["dup_ruc"] = bool(c["ruc"] and c["ruc"] in dup_ruc)
        if last:
            rec.update(
                {
                    "year": last["year"],
                    "segment": last["segment"],
                    "ciiu": last["ciiu"],
                    "section": last["section"],
                    "employees": last["employees"],
                    **{k: dec(last[k]) for k in FIELDS},
                }
            )
        out_companies.append(rec)
        hist = [
            {
                "year": y["year"],
                "employees": y["employees"],
                "segment": y["segment"],
                **{k: dec(y[k]) for k in FIELDS},
            }
            for yr, y in sorted(h.items())
            if yr >= HISTORY_FROM
        ]
        if hist:
            out_history.append({"exp": exp, "years": hist})
        prov = c["province"] or "sin"
        agg_prov[prov]["companies"] += 1
        if last and last["employees"] is not None and last["employees"] > EMPLOYEES_WARNING:
            outliers += 1
        if last and last["year"] == latest_year:
            agg_prov[prov]["with_statement"] += 1
            if last["segment"]:
                agg_segment[last["segment"]] += 1
                agg_prov[prov][f"segment_{last['segment']}"] += 1
            if last["section"]:
                agg_section[last["section"]]["companies"] += 1
    used_codes = {c.get("ciiu") for c in out_companies} | {c.get("section") for c in out_companies}
    return Partial(
        data={
            "latest_year": latest_year,
            "years": {str(k): v for k, v in sorted(years.items())},
            "segments": segments,
            "ciiu": {k: v for k, v in ciiu.items() if k in used_codes},
            "by_province": {k: dict(v) for k, v in agg_prov.items()},
            "by_section": {k: dict(v) for k, v in agg_section.items()},
            "by_segment": dict(agg_segment),
            "companies": len(out_companies),
            "employees_warning": EMPLOYEES_WARNING,
        },
        processing={
            "period": str(latest_year),
            "period_kind": "año fiscal del estado financiero",
            "coverage": "Nacional; compañías bajo control de la SCVS, provincia del domicilio",
            "records": {"companies": len(out_companies), "statements": sum(years.values())},
            "schema": {"bi_compania": schema_comp, "bi_ranking": schema_rank},
            "published": meta_rank.get("downloaded_at"),
            "validation": {
                "status": "ok" if dup_exp == 0 and dup_year == 0 else "review",
                "duplicate_expedientes": dup_exp,
                "duplicate_company_years": dup_year,
                "ranking_rows_without_company": orphans,
                "ruc_omitted_not_juridical": ruc_omitted,
                "ruc_shared_by_several_expedientes": len(dup_ruc),
                "province_code_name_mismatch": province_mismatch,
                "employees_above_warning_threshold": outliers,
                "employees_warning_threshold": EMPLOYEES_WARNING,
            },
        },
        files={"companies": out_companies, "history": out_history},
    )

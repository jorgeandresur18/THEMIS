"""ENEMDU (INEC): indicadores tomados de los tabulados oficiales, sin recalcular microdatos.

- Mensual: series nacionales, urbana, rural y por sexo («2. Tasas»), sector formal e informal
  («4. Sectorización del Empleo») y poblaciones («1. Poblaciones»). Nunca provinciales.
- Anual: estimadores provinciales con error estándar, límites y coeficiente de variación
  («1. Estimadores»), contrastados con «2. Territorio».

Ingreso laboral y cobertura de seguridad social no figuran en estos tabulados ni en la sintaxis
oficial publicada con la edición; quedan pendientes en lugar de calcularse con una definición
propia (ver ``PENDING``).
"""

from __future__ import annotations

import zipfile
from decimal import Decimal
from typing import Any

from . import dpa as dpa_mod
from .common import Context, Partial, SourceError, dec, input_path
from .parse import csv_rows, fold, header_signature, month_label, number
from .validate import decode_text

MONTHLY_RATES = {
    "empleo adecuado pleno": "adecuado",
    "subempleo": "subempleo",
    "otro empleo no pleno": "otro_no_pleno",
    "empleo no remunerado": "no_remunerado",
    "desempleo": "desempleo",
    "participacion global": "participacion_global",
    "empleo bruto": "empleo_bruto",
}
MONTHLY_COLUMNS = ("nacional", "urbana", "rural", "hombre", "mujer")
POPULATIONS = {
    "poblacion en edad de trabajar pet": "pet",
    "poblacion economicamente activa": "pea",
    "empleo": "empleo",
    "empleo adecuado pleno": "adecuado",
    "desempleo": "desempleo",
}
ANNUAL = {
    "empleo adecuado pleno": "adecuado",
    "empleo adecuado": "adecuado",  # rótulo de «2. Territorio»
    "subempleo": "subempleo",
    "otro empleo no pleno": "otro_no_pleno",
    "empleo no remunerado": "no_remunerado",
    "desempleo": "desempleo",
    "participacion global": "participacion_global",
    "empleo bruto": "empleo_bruto",
    "sector informal": "informal",
}
ESTIMATORS = {
    "indicador": "value",
    "error estandar": "se",
    "limite inferior": "low",
    "limite superior": "high",
    "coeficiente de variacion": "cv",
}
# Cifras del Boletín Técnico N.° 18-2026-ENEMDU (noviembre de 2026), págs. 5 a 10, transcritas
# para contrastar el procesamiento de los tabulados con la publicación oficial.
BULLETIN_2026_11 = {
    ("participacion_global", "nacional"): Decimal("63.5"),
    ("adecuado", "nacional"): Decimal("41.3"),
    ("adecuado", "urbana"): Decimal("52.2"),
    ("adecuado", "rural"): Decimal("20.5"),
    ("subempleo", "nacional"): Decimal("14.2"),
    ("otro_no_pleno", "nacional"): Decimal("30.9"),
    ("no_remunerado", "nacional"): Decimal("10.6"),
    ("desempleo", "nacional"): Decimal("2.8"),
    ("desempleo", "urbana"): Decimal("3.5"),
    ("desempleo", "rural"): Decimal("1.4"),
    ("desempleo", "hombre"): Decimal("2.3"),
    ("desempleo", "mujer"): Decimal("3.4"),
    ("empleo_bruto", "nacional"): Decimal("61.7"),
    ("formal", "nacional"): Decimal("43.7"),
    ("informal", "nacional"): Decimal("51.8"),
}
PENDING = [
    "Ingreso laboral promedio: sin tabulado ni definición operativa en la sintaxis oficial de estas "
    "ediciones; no se calcula con una definición propia.",
    "Cobertura de seguridad social de las personas con empleo: misma situación; la afiliación se "
    "describe con el IESS y el empleo registrado con el REESS.",
]


def _member(z: zipfile.ZipFile, folder: str, name: str) -> list[list[str]]:
    for n in z.namelist():
        if folder in n and fold(n.rsplit("/", 1)[-1]).startswith(fold(name)):
            return csv_rows(decode_text(z.read(n)), ";")
    raise SourceError(f"falta el tabulado «{name}»")


def _key(label: str, table: dict[str, str]) -> str | None:
    return table.get(fold(label))


def build_monthly(ctx: Context) -> Partial:
    path, meta = input_path(ctx, "ENEMDU-M", "Tabulados_Mercado_Laboral_CSV")
    with zipfile.ZipFile(path) as z:
        rates = _member(z, "", "2. Tasas")
        sectors = _member(z, "", "4. Sectorizaci")
        pops = _member(z, "", "1. Poblaciones")
    header = next(r for r in rates if r and fold(r[0]) == "encuesta")
    series: dict[str, dict[str, dict[str, str | None]]] = {}
    flags: dict[str, str] = {}
    for row in rates:
        if len(row) < 8 or not row[0].strip().upper().startswith("ENEMDU"):
            continue
        period = month_label(row[1])
        key = _key(row[2].replace("(%)", "").replace("%", ""), MONTHLY_RATES)
        if period is None or key is None:
            continue
        flags[period] = row[0].strip()
        cell = series.setdefault(key, {}).setdefault(period, {})
        for i, col in enumerate(MONTHLY_COLUMNS):
            cell[col] = dec(number(row[3 + i], "auto"))
    # Sectorización: filas «Nacional/Urbano/Rural» seguidas de sus sectores; columnas = meses.
    head = next(r for r in sectors if r and fold(r[0]) == "caracteristica")
    months = [month_label(h) for h in head]
    area = ""
    for row in sectors:
        if row and row[0].strip():
            area = fold(row[0])
        if area != "nacional" or len(row) < 3:
            continue
        sector = {"sector formal": "formal", "sector informal": "informal"}.get(fold(row[1]))
        if not sector:
            continue
        for i, m in enumerate(months):
            if m and i < len(row):
                v = number(row[i], "auto")
                if v is not None:
                    series.setdefault(sector, {}).setdefault(m, {})["nacional"] = dec(v)
    populations: dict[str, dict[str, str | None]] = {}
    for row in pops:
        if len(row) < 4 or not row[0].strip().upper().startswith("ENEMDU"):
            continue
        period = month_label(row[1])
        key = _key(row[2], POPULATIONS)
        if period and key:
            populations.setdefault(period, {})[key] = dec(number(row[3], "es"))
    if "desempleo" not in series or "informal" not in series:
        raise SourceError("ENEMDU mensual: estructura de tabulados no reconocida")
    latest = max(series["desempleo"])
    checks = []
    for (indicator, column), expected in BULLETIN_2026_11.items():
        got = series.get(indicator, {}).get("2026-11", {}).get(column)
        ok = got is not None and abs(Decimal(got) - expected) <= Decimal("0.05")
        checks.append(
            {"indicator": indicator, "column": column, "bulletin": str(expected), "tabulated": got, "ok": ok}
        )
    return Partial(
        data={
            "series": series,
            "survey_flag": flags,
            "populations": populations,
            "latest": latest,
            "pending": PENDING,
        },
        processing={
            "period": latest,
            "period_kind": "mes de levantamiento",
            "coverage": "Nacional, urbana, rural y por sexo (no provincial)",
            "records": sum(len(v) for v in series.values()),
            "schema": {"2. Tasas": header_signature(header)},
            "published": meta.get("server_last_modified"),
            "validation": {
                "bulletin_checks": checks,
                "status": "ok" if all(c["ok"] for c in checks) else "discrepancy",
            },
        },
    )


def build_annual(ctx: Context) -> Partial:
    path, meta = input_path(ctx, "ENEMDU-A", "Tabulados_anual_2025-CSV")
    dpa = dpa_mod.load(ctx.dpa_path)
    with zipfile.ZipFile(path) as z:
        est = _member(z, "Mercado_Laboral", "1. Estimadores")
        terr = _member(z, "Mercado_Laboral", "2. Territorio")

    def columns(rows: list[list[str]]) -> tuple[int, dict[int, str], list[str]]:
        idx = next(i for i, r in enumerate(rows) if r and fold(r[0]) == "periodo")
        groups, names = rows[idx], rows[idx + 1]
        mapping: dict[int, str] = {}
        group = ""
        unmatched = []
        for i, name in enumerate(names):
            if i < len(groups) and groups[i].strip():
                group = fold(groups[i])
            if group == "nacional" and fold(name) == "total":
                mapping[i] = "EC"
            elif group == "provincias" and name.strip():
                code = dpa.province_code(name)
                if code:
                    mapping[i] = code
                else:
                    unmatched.append(name)
        return idx + 2, mapping, unmatched

    start, cols, unmatched = columns(est)
    data: dict[str, dict[str, dict[str, dict[str, str | None]]]] = {}
    for row in est[start:]:
        if len(row) < 4 or not row[0].strip().isdigit():
            continue
        year, ind, kind = row[0].strip(), _key(row[1], ANNUAL), ESTIMATORS.get(fold(row[2]))
        if not ind or not kind:
            continue
        for i, code in cols.items():
            if i < len(row):
                v = number(row[i], "auto")
                data.setdefault(ind, {}).setdefault(year, {}).setdefault(code, {})[kind] = dec(v)
    # Contraste con «2. Territorio» (misma publicación): el indicador debe coincidir.
    tstart, tcols, _ = columns(terr)
    compared = mismatched = 0
    examples: list[dict[str, Any]] = []
    for row in terr[tstart:]:
        if len(row) < 4 or not row[0].strip().isdigit():
            continue
        year = row[0].strip()
        ind = _key(row[1].replace("Tasa de ", ""), ANNUAL)
        if not ind:
            continue
        for i, code in tcols.items():
            a = number(row[i], "auto") if i < len(row) else None
            b_raw = data.get(ind, {}).get(year, {}).get(code, {}).get("value")
            if a is None or b_raw is None:
                continue
            compared += 1
            if abs(a - Decimal(b_raw)) > Decimal("0.05"):
                mismatched += 1
                if len(examples) < 8:
                    examples.append(
                        {
                            "indicator": ind,
                            "year": year,
                            "territory": code,
                            "territorio": str(a),
                            "estimadores": b_raw,
                        }
                    )
    years = sorted({y for v in data.values() for y in v})
    if not years or len([c for c in cols.values() if c != "EC"]) < 24:
        raise SourceError("ENEMDU anual: no se reconocieron las 24 provincias")
    return Partial(
        data={"indicators": data, "years": years, "pending": PENDING},
        processing={
            "period": years[-1],
            "period_kind": "año calendario (enero a diciembre)",
            "coverage": "Nacional y 24 provincias",
            "records": sum(len(t) for v in data.values() for t in v.values()),
            "schema": {"1. Estimadores": header_signature(est[start - 1])},
            "published": meta.get("server_last_modified"),
            "validation": {
                "territory_vs_estimators": {
                    "compared": compared,
                    "mismatched": mismatched,
                    "examples": examples,
                },
                "unmatched_columns": unmatched,
                "status": "ok" if mismatched == 0 and not unmatched else "review",
            },
        },
    )

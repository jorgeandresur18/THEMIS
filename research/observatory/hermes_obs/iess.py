"""IESS: afiliados activos del Seguro General Obligatorio y del Régimen Especial Voluntario.

Estadística nacional agregada por sexo, grupo de edad y régimen; no contiene empleadores ni
provincias. Cada mes es un archivo con el mismo cuadro (CSV o XLSX). Si un mes aparece dos veces,
se conserva el recurso modificado más recientemente y se registra el duplicado.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

from .common import Context, Partial, SourceError, dec, inputs
from .parse import csv_rows, fold, header_signature, number, read_text
from .xlsx import sheets

REGIMES = (
    "publica",
    "privada",
    "independientes",
    "semi_contributivo",
    "voluntarios_ecuador",
    "voluntarios_exterior",
)
BLOCK = {
    "mujer": "women",
    "mujeres": "women",
    "femenino": "women",
    "hombre": "men",
    "hombres": "men",
    "masculino": "men",
    "total": "total",
}


def _rows(path: Path) -> list[list[str]]:
    if path.suffix.lower() == ".xlsx":
        return next(iter(sheets(path).values()))
    return csv_rows(read_text(path), ";")


def parse_month(path: Path) -> dict[str, Any]:
    rows = _rows(path)
    start = next((i for i, r in enumerate(rows) if r and fold(r[0]) == "sexo"), None)
    if start is None:
        raise SourceError(f"IESS: cabecera no reconocida en {path.name}")
    sig = header_signature(rows[start] + rows[start + 1])
    out: dict[str, Any] = {"schema": sig, "ages": {}}
    block = ""
    for row in rows[start + 2 :]:
        if len(row) < 9:
            continue
        if row[0].strip():
            block = fold(row[0])
        label = fold(row[1])
        values = [number(v, "es") for v in row[2:9]]
        if any(v is None for v in values):
            continue
        # Subtotal de cada bloque: «Total Mujeres», «Total General» o, en 2024, «Rango Edad».
        key = BLOCK.get(block) if (label.startswith("total") or label == "rango edad") else None
        if key:
            out[key] = {"regimes": dict(zip(REGIMES, values[:6], strict=True)), "total": values[6]}
        elif block == "total" and label.startswith("de "):
            out["ages"][row[1].strip()] = values[6]
    for k in ("total", "women", "men"):
        if k not in out:
            raise SourceError(f"IESS: falta «{k}» en {path.name}")
    return out


def build(ctx: Context) -> Partial:
    files = [f for f in inputs(ctx, "IESS") if f.get("role") == "datos" and f.get("period")]
    if not files:
        raise SourceError("IESS: sin archivos mensuales")
    by_period: dict[str, dict[str, Any]] = {}
    duplicates = []
    for f in files:
        prev = by_period.get(f["period"])
        if prev is not None:
            duplicates.append(f["period"])
            if str(f.get("resource_modified")) <= str(prev.get("resource_modified")):
                continue
        by_period[f["period"]] = f
    series: dict[str, dict[str, Any]] = {}
    checks = []
    schemas: dict[str, str] = {}
    for period in sorted(by_period):
        f = by_period[period]
        m = parse_month(ctx.custody / f["path"])
        schemas[period] = m["schema"]
        tot, women, men = m["total"], m["women"], m["men"]
        row_ok = sum(tot["regimes"].values(), Decimal(0)) == tot["total"]
        sex_ok = women["total"] + men["total"] == tot["total"]
        checks.append({"period": period, "regimes_sum": row_ok, "sexes_sum": sex_ok})
        series[period] = {
            "total": dec(tot["total"]),
            "regimes": {k: dec(v) for k, v in tot["regimes"].items()},
            "women": dec(women["total"]),
            "men": dec(men["total"]),
            "ages": {k: dec(v) for k, v in m["ages"].items()},
            "file": f["name"],
        }
    latest = max(series)
    changes = sorted({s for s in schemas.values()})
    return Partial(
        data={"series": series, "latest": latest},
        processing={
            "period": latest,
            "period_kind": "mes de corte (último día del mes)",
            "coverage": "Nacional; por sexo, grupo de edad y régimen (sin provincia ni empleador)",
            "records": len(series),
            "schema": {"variants": len(changes), "by_period": schemas},
            "published": by_period[latest].get("resource_modified"),
            "validation": {
                "checks": checks,
                "duplicates": duplicates,
                "status": "ok" if all(c["regimes_sum"] and c["sexes_sum"] for c in checks) else "discrepancy",
            },
        },
    )

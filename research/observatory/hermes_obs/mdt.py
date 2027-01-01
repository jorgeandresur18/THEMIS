"""Ministerio del Trabajo: contratos vigentes en el Sistema Único de Trabajo (SUT).

Licencia no declarada en el portal (2026-12-26): el agregado se calcula para custodia y nunca se
incluye entre los archivos que la web puede leer. Unidad: contratos (no personas ni afiliados).
"""

from __future__ import annotations

import re
from collections import Counter
from decimal import Decimal

from . import dpa as dpa_mod
from .common import Context, Partial, SourceError, dec, input_path
from .parse import csv_rows, fold, header_signature, number, read_text

REQUIRED = ("genero", "provincia_contrato", "tipo_contrato", "cantidad de contratos")


def build(ctx: Context) -> Partial:
    path, meta = input_path(ctx, "MDT", "contratosvigentessistemaunicotrabajo_20")
    rows = csv_rows(read_text(path), ";")
    head = [fold(h) for h in rows[0]]
    if any(fold(r) not in head for r in REQUIRED):
        raise SourceError("MDT: cambio de esquema; faltan columnas requeridas")
    ix = {name: head.index(fold(name)) for name in REQUIRED}
    act = next((i for i, h in enumerate(head) if "activ" in h), None)
    dpa = dpa_mod.load(ctx.dpa_path)
    by_prov: Counter[str] = Counter()
    by_type: Counter[str] = Counter()
    by_sex: Counter[str] = Counter()
    by_act: Counter[str] = Counter()
    unmatched: Counter[str] = Counter()
    total = Decimal(0)
    published_total: Decimal | None = None
    for row in rows[1:]:
        if len(row) <= max(ix.values()):
            continue
        n = number(row[ix["cantidad de contratos"]], "es")  # recuentos con punto de miles
        if n is None:
            continue
        if fold(row[ix["genero"]]) == "total":  # fila de total publicada: se usa para contrastar
            published_total = n
            continue
        total += n
        code = dpa.province_code(row[ix["provincia_contrato"]])
        if code:
            by_prov[code] += int(n)
        else:
            unmatched[row[ix["provincia_contrato"]].strip()] += int(n)
        by_type[row[ix["tipo_contrato"]].strip()] += int(n)
        by_sex[row[ix["genero"]].strip()] += int(n)
        if act is not None:
            by_act[row[act].strip()] += int(n)
    label = re.search(r"_(\d{4})([a-z]+)\.csv$", path.name.lower())
    period = f"{label.group(1)} {label.group(2)}" if label else None
    return Partial(
        data={
            "total": dec(total),
            "provinces": dict(by_prov),
            "types": dict(by_type.most_common()),
            "sex": dict(by_sex),
            "activities": dict(by_act.most_common()),
            "unmatched_provinces": dict(unmatched),
        },
        processing={
            "period": period,
            "period_kind": "etiqueta del recurso publicado (corte no declarado)",
            "coverage": "Nacional; por provincia del contrato, tipo, sexo y actividad",
            "records": len(rows) - 1,
            "schema": {"csv": header_signature(rows[0])},
            "published": meta.get("resource_modified"),
            "validation": {
                "status": "ok" if not unmatched and published_total == total else "review",
                "detail_equals_published_total": published_total == total,
                "unmatched_provinces": len(unmatched),
                "unmatched_note": "Etiquetas como «AZUAY (REGIMEN COSTA)» no se asignan a un código "
                "DPA: se conservan aparte sin inferir el territorio.",
            },
            "custody_only": True,
        },
    )

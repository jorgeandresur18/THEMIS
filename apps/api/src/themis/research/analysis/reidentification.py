"""PA-23: internal assessment of the re-identification risk of a frozen snapshot (MNE-10).

PA-23 asks, before R1, for a documented assessment of the re-identification risk over
combinations of the instrument's variables: canton x sector x remuneration x seniority, small
cantons, remote workers (whose workplace may be their home) and the decision to keep or reduce
each territorial variable; also attribute disclosure, retaliation and reconstruction by
difference. This module measures, on the rows of a snapshot:

- for each preregistered combination of quasi-identifiers (``COMBINATIONS``), the equivalence
  classes of responses that share every value (states such as PNR count as values): how many
  responses are unique, and how many are in classes smaller than k;
- in the classes of at least k, how many are homogeneous in E1 (fewer than k substantive
  answers differ from the dominant value of V05): an attribute disclosure if the class were
  published (ATR-1);
- the variables that reach each table of the publication (``TABLE_EXPOSURE``): no preregistered
  table crosses more than one grouping or territorial variable with an outcome.

It is a diagnosis for the author's decisions, never a publication: it returns aggregates only
(no row, no class value), it does not change the analysis and its figures are not subject to
the publication's disclosure control. Synthetic data only in R0/S0. Standard library only.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping
from dataclasses import dataclass

from ..domain.catalog import derive_region
from ..domain.instrument import STATE_CODES
from ..domain.rules import require_derivable
from .disclosure import K_THRESHOLD
from .report import ANALYSIS_VERSION, AnalysisError, _catalog_for
from .snapshot import Snapshot, dumps, fingerprint, instrument_items, ordered_rows, validate

ASSESSMENT_VERSION = "SYN-PA23-S0-v0.1"
Record = Mapping[str, object]


@dataclass(frozen=True)
class Combination:
    id: str
    title: str
    variables: tuple[str, ...]
    only: str | None = None  # V17 value the assessment is restricted to


COMBINATIONS: tuple[Combination, ...] = (
    Combination(
        "QC-01", "Cantón × sector × remuneración × antigüedad", ("V16", "V03", "V09", "V07")
    ),
    Combination(
        "QC-02", "Provincia × sector × remuneración × antigüedad", ("V02", "V03", "V09", "V07")
    ),
    Combination(
        "QC-03", "Región × sector × remuneración × antigüedad", ("V01", "V03", "V09", "V07")
    ),
    Combination("QC-04", "Sector × remuneración × antigüedad", ("V03", "V09", "V07")),
    Combination("QC-05", "Cantón (lugar fijo)", ("V16",), "fixed_site"),
    Combination("QC-06", "Provincia", ("V02",)),
    Combination("QC-07", "Provincia de los trabajadores remotos", ("V02",), "remote"),
    Combination("QC-08", "Provincia × modalidad × jornada", ("V02", "V04", "V08")),
    Combination("QC-09", "Región × modalidad", ("V01", "V04")),
)

# Variables that each published table crosses (the outcome first). Protocol §13.3.
TABLE_EXPOSURE: Mapping[str, tuple[str, ...]] = {
    "T-01": ("una variable",),
    "T-02": ("V05", "V06a", "V06b", "V06c"),
    "T-03": ("V05", "V04"),
    "T-04": ("V05", "V03"),
    "T-05": ("V05", "V08"),
    "T-06": ("V05", "V09"),
    "T-07a": ("V05", "V01"),
    "T-07b": ("V04", "V01"),
    "T-08": ("CD-1 a CD-4",),
    "T-09": ("CD-4 / V06b / V06c", "V07"),
    "T-10": ("V05", "V12"),
    "T-11": ("estados de respuesta",),
    "T-12a": ("V05", "V02"),
    "T-12b": ("V04", "V02"),
    "T-13": ("V05", "V16"),
    "T-14": ("contadores",),
    "T-15": ("IL-1", "CD-5"),
}


def _value(record: Record, var: str, region: Callable[[object], str]) -> str:
    if var == "V01":
        return region(record.get("V02"))
    value = record.get(var)
    if isinstance(value, (list, tuple)):
        return "+".join(sorted(str(v) for v in value))
    return str(value)


def _substantive(value: object) -> bool:
    return isinstance(value, str) and value not in STATE_CODES


def assess(snapshot: Snapshot, k: int = K_THRESHOLD) -> dict[str, object]:
    """Aggregated PA-23 indicators of one snapshot (internal).

    F29-A03 (024-F.30): the same instrument check as the analysis (``build_tables``). S1 is
    admitted only (decision 024-F.15): its assessment would omit V18, P18, V20 and PAR, so it
    stops here until S1 has its own authorized methodology.
    """
    validate(snapshot)
    try:
        require_derivable(instrument_items(snapshot))
    except ValueError as error:
        raise AnalysisError(str(error)) from None
    catalog = _catalog_for(snapshot)
    records = [dict(row.answers) for row in ordered_rows(snapshot)]

    def region(v02: object) -> str:
        try:
            return derive_region(catalog, v02)
        except ValueError:
            return "no_derivable"

    results: list[dict[str, object]] = []
    for combo in COMBINATIONS:
        scope = [r for r in records if combo.only is None or r.get("V17") == combo.only]
        classes: dict[tuple[str, ...], list[Record]] = {}
        for record in scope:
            key = tuple(_value(record, var, region) for var in combo.variables)
            classes.setdefault(key, []).append(record)
        sizes = Counter(len(members) for members in classes.values())
        at_risk = sum(size * count for size, count in sizes.items() if size < k)
        homogeneous = 0
        for members in classes.values():
            if len(members) < k:
                continue
            answers = Counter(str(r["V05"]) for r in members if _substantive(r.get("V05")))
            if answers and sum(answers.values()) - max(answers.values()) < k:
                homogeneous += 1
        results.append(
            {
                "id": combo.id,
                "combinacion": combo.title,
                "variables": list(combo.variables),
                "restriccion": f"V17 = {combo.only}" if combo.only else "ninguna",
                "respuestas": len(scope),
                "clases": len(classes),
                "respuestas_unicas": sizes.get(1, 0),
                "respuestas_en_clases_menores_que_k": at_risk,
                "proporcion_en_riesgo": _share(at_risk, len(scope)),
                "clases_por_tamano": {
                    "1": sizes.get(1, 0),
                    "2-4": sum(c for s, c in sizes.items() if 2 <= s <= 4),
                    "5-9": sum(c for s, c in sizes.items() if 5 <= s < k),
                    ">=k": sum(c for s, c in sizes.items() if s >= k),
                },
                "clases_homogeneas_en_E1_con_n_mayor_o_igual_k": homogeneous,
            }
        )
    cantons = Counter(
        str(r["V16"])
        for r in records
        if r.get("V17") == "fixed_site" and _substantive(r.get("V16"))
    )
    return {
        "version_de_evaluacion": ASSESSMENT_VERSION,
        "version_de_analisis": ANALYSIS_VERSION,
        "instantanea": {"codigo": snapshot.code, "huella_sha256": fingerprint(snapshot)},
        "umbral_k": k,
        "caracter": (
            "Evaluación interna de PA-23 sobre datos SINTÉTICOS. No es una publicación: no se "
            "aplica el control de divulgación a estas cifras y no debe difundirse."
        ),
        "combinaciones": results,
        "cantones": {
            "con_respuestas": len(cantons),
            "con_menos_de_k_respuestas": sum(1 for n in cantons.values() if n < k),
        },
        "exposicion_por_tabla": {t: list(v) for t, v in TABLE_EXPOSURE.items()},
        "no_aplicable": [
            "Organizaciones únicas o pequeñas en su territorio, naturaleza jurídica (V18), "
            "actividad registrada y procedencia (V19): solo S1, con el selector inactivo.",
        ],
    }


def _share(part: int, whole: int) -> str:
    if whole == 0:
        return "n.c."
    return f"{(100 * part) / whole:.1f}"


def render(assessment: Mapping[str, object]) -> tuple[bytes, bytes]:
    """Canonical JSON and its Markdown view."""
    body = dumps(assessment)
    combos = assessment["combinaciones"]
    assert isinstance(combos, list)
    lines = [
        "# PA-23: evaluación interna del riesgo de reidentificación (sintética)",
        "",
        str(assessment["caracter"]),
        "",
        "| Id | Combinación | Restricción | Respuestas | Clases | Únicas | En clases < k | % | "
        "Homogéneas en E1 (n >= k) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for c in combos:
        lines.append(
            f"| {c['id']} | {c['combinacion']} | {c['restriccion']} | {c['respuestas']} | "
            f"{c['clases']} | {c['respuestas_unicas']} | {c['respuestas_en_clases_menores_que_k']}"
            f" | {c['proporcion_en_riesgo']}"
            f" | {c['clases_homogeneas_en_E1_con_n_mayor_o_igual_k']} |"
        )
    cantons = assessment["cantones"]
    assert isinstance(cantons, dict)
    lines += [
        "",
        f"Cantones con respuestas: {cantons['con_respuestas']}; con menos de k: "
        f"{cantons['con_menos_de_k_respuestas']}.",
        "",
    ]
    return body, ("\n".join(lines) + "\n").encode("utf-8")


__all__ = ["ASSESSMENT_VERSION", "COMBINATIONS", "TABLE_EXPOSURE", "assess", "render"]

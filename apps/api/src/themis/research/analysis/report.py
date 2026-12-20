"""Run the preregistered analysis of a frozen snapshot and render canonical outputs.

Same snapshot, protocol and analysis version produce the same bytes (RF-37, RNF-20, PA-21):
no clock, no randomness, no floats, sorted keys and a fixed rounding of percentages. The
JSON document is the result; the Markdown view is derived from it and cites its fingerprint.
Suppression is applied before anything is rendered (protocol §13.8). No microdata leave.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from decimal import ROUND_HALF_EVEN, Decimal
from functools import lru_cache
from types import MappingProxyType

from ..domain.catalog import Catalog, syn_cat_v1
from ..domain.instrument import instrument_from_payload
from ..domain.rules import require_derivable
from .disclosure import K_THRESHOLD, Ledger, LedgerError, Suppression, suppress
from .snapshot import (
    CounterValue,
    Snapshot,
    VersionRef,
    dumps,
    fingerprint,
    instrument_items,
    ordered_rows,
    validate,
)
from .structural import Cond, ZeroProver, derived_in, negate, zero_proof
from .tables import (
    Builder,
    Row,
    Table,
    contingency_table,
    geography,
    t01,
    t02,
    t08,
    t09,
    t11,
    t14,
    t15,
    value_in,
)
from .universe import synthetic_universe

ANALYSIS_VERSION = "SYN-ANALYSIS-S0-v0.1"
SUPPRESSED = "suprimido"
NOT_CALCULABLE = "n.c."
SA03_LABEL = "límites bajo supuestos extremos; no es estimación"
SENSITIVITY = (
    ("SA-01", "Excluye las respuestas con IL-1 (RL-06)"),
    ("SA-02", "Excluye las prácticas y pasantías remuneradas (V04 = paid_internship, PP-02)"),
)
DECLARATIONS: Mapping[str, object] = {
    "linea": (
        "R0/S0. Datos exclusivamente sintéticos (SYN): ninguna salida describe personas reales."
    ),
    "poblacion_alcanzada": (
        "Respuestas válidas de la instantánea congelada (N_val). No es la población objetivo: "
        "el análisis es descriptivo de la muestra alcanzada, sin estimaciones poblacionales, "
        "intervalos de confianza, valores p ni inferencias causales."
    ),
    "sesgos": [
        "Autoselección: participa quien accede y decide responder.",
        "Declaraciones sin verificación: no se contrastan con registros institucionales.",
        "Sin representatividad: no se pondera ni se generaliza a la población ecuatoriana.",
    ],
    "desviaciones_del_preregistro": "Ninguna desviación registrada (DV-nn).",
    "desviaciones_provisionales": [
        "DV-M09-01 (RB-17, provisional y exclusiva de R0/S0; 024-E.6): esta salida no declara "
        "el tamaño N_val, porque la supresión complementaria lo suprime (F-01). RB-17 no se "
        "declara satisfecha. Su resolución definitiva corresponde a MNE-10.",
    ],
    "empirico_y_experimental": (
        "Todas las salidas son descriptivas y empíricas sobre la instantánea. No hay resultados "
        "experimentales: APOLLO (RF-39) queda fuera de este protocolo."
    ),
    "riesgo_residual": [
        "Cumplir el umbral k no garantiza la anonimización (protocolo §15.2, regla 7).",
        "La supresión complementaria y la auditoría exacta impiden recalcular una celda con "
        "cualquier combinación lineal de las relaciones registradas (totales, tablas, geografías "
        "anidadas, igualdades por definición, invariantes de contadores y análisis de "
        "sensibilidad); no consideran las cotas por no negatividad (divulgación por intervalos).",
        "Las igualdades entre recuentos que se cumplen en los datos y en un universo sintético "
        "determinista de respuestas válidas se registran como relaciones adicionales: solo "
        "amplían la supresión. Ninguna igualdad observada exime de la auditoría; solo los "
        "ceros por definición demostrados por enumeración exhaustiva de las reglas del "
        "instrumento. Ante cualquier otra celda fijada por las relaciones, no se publica nada.",
        "Los ceros por definición (por ejemplo, NAp de una configuración siempre aplicable) "
        "figuran como suprimidos, pero su valor se conoce sin la publicación (F-01, limitación "
        "provisional de R0/S0; tratamiento en MNE-10). Por la regla de compañera arrastran a "
        "N_val, de modo que esta salida no declara el tamaño que exige RB-17 (DV-M09-01).",
        "No protege frente a la comparación con publicaciones sucesivas de otras instantáneas.",
        "El criterio de divulgación de atributos (regla 4) depende de PA-23 (MNE-10) y no se "
        "aplica en esta versión de análisis.",
    ],
    "no_ejecutado": [
        "SA-04: requiere la revisión antiabuso aprobada (RL-09, CP-17, PP-10).",
        "SA-05: desactivado (PP-08).",
        "SA-06 y T-16: solo S1.",
        "V03-AGG (PP-14): sin ratificar; T-04 usa las categorías de V03 sin agregar.",
    ],
}


class AnalysisError(ValueError):
    """The analysis cannot run on this snapshot; nothing is produced."""


@dataclass(frozen=True)
class Report:
    document: bytes
    markdown: bytes
    snapshot_fingerprint: str

    @property
    def document_fingerprint(self) -> str:
        return hashlib.sha256(self.document).hexdigest()

    @property
    def markdown_fingerprint(self) -> str:
        return hashlib.sha256(self.markdown).hexdigest()


def _catalog_for(snapshot: Snapshot) -> Catalog:
    catalog = syn_cat_v1()
    for ref in snapshot.versions:
        if ref.kind == "instrument":
            parsed = instrument_from_payload(ref.payload, algorithm=ref.algorithm)
            if parsed.catalog != catalog.catalog_version:
                raise AnalysisError(
                    "catálogo territorial no soportado por esta versión de análisis"
                )
    return catalog


def _mirror(ledger: Ledger, prefix: str, excluded_prefix: str, excluded: Cond) -> None:
    """main = sensitivity subset + excluded subset, for every cell the subset analysis shows.

    The excluded cell is defined as the main cell restricted to the excluded records."""
    for key in sorted(k for k in ledger.cells if k.startswith(prefix)):
        main = key[len(prefix) :]
        if main not in ledger.cells:
            continue
        rows = ledger.members.get(main), ledger.members.get(key)
        rest = ledger.cell(
            excluded_prefix + main,
            ledger.cells[main] - ledger.cells[key],
            None if rows[0] is None or rows[1] is None else rows[0] - rows[1],
        )
        if main in ledger.definitions and rows[0] is not None and rows[1] is not None:
            ledger.definitions.setdefault(rest, (*ledger.definitions[main], excluded))
        ledger.constrain(main, [key, rest])


def build_tables(
    ledger: Ledger,
    records: Sequence[Mapping[str, object]],
    snapshot: Snapshot,
    catalog: Catalog,
    definitional: Mapping[str, frozenset[int]] | None = None,
    versions: Sequence[str] | None = None,
) -> tuple[list[Table], list[tuple[str, str, list[Table]]]]:
    """Tables and sensitivity analyses; ``definitional=None`` registers no identities.

    ``versions`` defaults to the instrument versions of the snapshot rows.
    """
    items = instrument_items(snapshot)
    try:
        require_derivable(items)
    except ValueError as error:
        raise AnalysisError(str(error)) from None
    b = Builder(ledger, records, items, catalog)
    tables = [t01(b), t02(b)]
    tables.append(contingency_table(b, "T-03", "E1 por modalidad", "V05", "V04"))
    tables.append(contingency_table(b, "T-04", "E1 por sector", "V05", "V03"))
    tables.append(contingency_table(b, "T-05", "E1 por jornada", "V05", "V08"))
    tables.append(contingency_table(b, "T-06", "E1 por remuneración", "V05", "V09"))
    tables.extend(geography(b))
    tables.append(t08(b))
    tables.extend(t09(b))
    tables.append(
        contingency_table(
            b,
            "T-10",
            "E1 por retrasos",
            "V05",
            "V12",
            groups=(
                ("grupo_bajo", ("never", "occasional")),
                ("grupo_alto", ("frequent", "always")),
            ),
        )
    )
    tables.append(t11(b))
    if versions is None:
        versions = sorted({row.instrument_version for row in snapshot.rows})
    tables.append(t14(b, snapshot.counters, list(versions)))
    tables.append(t15(b))
    order = {t.id: i for i, t in enumerate(sorted(tables, key=lambda t: t.id))}
    tables.sort(key=lambda t: order[t.id])

    subsets = (
        [r for r in records if not b.d(r).IL1],
        [r for r in records if r.get("V04") != "paid_internship"],
    )
    # Definitions of the subsets and of the excluded records (024-E.6, ``structural.py``).
    internship = value_in("V04", ["paid_internship"])
    kept = (derived_in("IL1", [False]), negate(internship))
    dropped = (derived_in("IL1", [True]), internship)
    sensitivity: list[tuple[str, str, list[Table]]] = []
    for (sa_id, title), subset, keep, drop in zip(SENSITIVITY, subsets, kept, dropped, strict=True):
        prefix = sa_id.replace("-", "") + ":"
        sa_tables = [
            t02(b, prefix, subset, (keep,)),
            contingency_table(
                b, "T-03", "E1 por modalidad", "V05", "V04", prefix, subset, where=(keep,)
            ),
            t08(b, prefix, subset, (keep,)),
        ]
        _mirror(ledger, prefix, sa_id.replace("-", "") + "x:", drop)
        # Protocol §15.2 rule 3 ("nivel superior"): a sensitivity analysis is published whole
        # or omitted, so that a small excluded subset never drags suppression into the main
        # tables cell by cell.
        ledger.all_or_nothing(sa_id, [k for k in ledger.cells if k.startswith(prefix)])
        for table in sa_tables:
            table.group = sa_id
        sensitivity.append((sa_id, title, sa_tables))
    if definitional is not None:
        ledger.register_identities(definitional)
    prover = ZeroProver(items, catalog, _proof_versions(snapshot, versions))
    ledger.zero_proof = zero_proof(prover, ledger.definitions, ledger.cells)
    return tables, sensitivity


def _proof_versions(snapshot: Snapshot, versions: Sequence[str]) -> list[str]:
    """Versions whose valid records the proofs enumerate: those analysed or, without rows,
    the instrument version whose items are used (``instrument_items``)."""
    if versions:
        return sorted(versions)
    return [v.code for v in snapshot.versions if v.kind == "instrument"][:1]


def definitional_rows(snapshot: Snapshot) -> Mapping[str, frozenset[int]]:
    """Rows of every record count over the synthetic universe of this snapshot's versions.

    Positions are the universe's own. ``Ledger.register_identities`` compares them next to
    the rows of the snapshot: equal on both is equal on their union, a set of valid records
    that contains the snapshot rows, so an equality by definition always passes and a count
    that is not zero in the snapshot is never taken for a zero by definition (024-E.5
    SDC-6). Depends only on the instrument, catalogue and versions; cached. Never output.
    """
    used = sorted({row.instrument_version for row in snapshot.rows})
    versions = tuple(_proof_versions(snapshot, used))
    refs = tuple(v for v in snapshot.versions if v.kind != "instrument" or v.code in versions)
    return _universe_rows(refs, versions)


@lru_cache(maxsize=4)
def _universe_rows(
    refs: tuple[VersionRef, ...], versions: tuple[str, ...]
) -> Mapping[str, frozenset[int]]:
    if not versions:
        return MappingProxyType({})
    bare = Snapshot(
        code="SYN-UNIVERSE",
        campaign="SYN-UNIVERSE",
        campaign_status="closed",
        campaign_opens_on="",
        campaign_deadline_on="",
        frozen_on="",
        versions=refs,
        rows=(),
        counters=(),
    )
    catalog = _catalog_for(bare)
    records = synthetic_universe(instrument_items(bare), catalog, versions)
    # CNT-06 = rows + CNT-10 must hold; counters have no rows, so nothing else matters.
    counters = tuple(
        CounterValue("CNT-06", ver, None, sum(1 for r in records if r["M01a"] == ver))
        for ver in versions
    )
    ledger = Ledger()
    build_tables(ledger, records, replace(bare, counters=counters), catalog, versions=versions)
    return MappingProxyType(dict(ledger.members))


def _pct(num: int, den: int) -> str:
    value = (Decimal(num) * 100 / Decimal(den)).quantize(Decimal("0.1"), ROUND_HALF_EVEN)
    return f"{value}"


Path = tuple[object, ...]


class _Render:
    def __init__(self, ledger: Ledger, result: Suppression) -> None:
        self.cells = ledger.cells
        self.result = result
        # Where each ledger cell appears in the document (verification only, never output).
        self.trace: list[tuple[Path, str, str | None]] = []

    def count(self, key: str, path: Path = ()) -> object:
        self.trace.append((path, key, None))
        return SUPPRESSED if self.result.hidden(key) else self.cells[key]

    def traced_ratio(self, num: str, den: str, path: Path) -> object:
        self.trace.append((path, num, den))
        return self.ratio(num, den)

    def ratio(self, num: str, den: str) -> object:
        # Suppression first (SDC-3): "n.c." would otherwise publish a suppressed null base.
        if self.result.hidden(num) or self.result.hidden(den):
            return SUPPRESSED
        if self.cells[den] == 0:
            return NOT_CALCULABLE
        n, d = self.cells[num], self.cells[den]
        return {"n": n, "d": d, "pct": _pct(n, d)}

    def row(self, row: Row, path: Path) -> dict[str, object]:
        out: dict[str, object] = {
            "etiqueta": row.label,
            "conteos": {
                col: self.count(key, (*path, "conteos", col)) for col, key in row.counts.items()
            },
        }
        if row.base is not None:
            out["base"] = self.count(row.base, (*path, "base"))
        if row.ratios:
            out["proporciones"] = {
                name: self.traced_ratio(num, den, (*path, "proporciones", name))
                for name, (num, den) in row.ratios.items()
            }
        return out

    def table(self, table: Table, path: Path) -> dict[str, object]:
        out: dict[str, object] = {
            "id": table.id,
            "titulo": table.title,
            "denominador": table.denominator,
            "textos": list(table.texts),
        }
        if table.group is not None and table.group in self.result.omitted_groups:
            out["estado"] = "omitida"
            out["motivo"] = "alguna celda no cumple el umbral; la tabla completa se omite"
            return out
        out["estado"] = "publicada"
        out["filas"] = [self.row(r, (*path, "filas", i)) for i, r in enumerate(table.rows)]
        out["notas"] = [
            {"etiqueta": label, "valor": self.count(key, (*path, "notas", i, "valor"))}
            for i, (label, key) in enumerate(table.notes)
        ]
        if table.values:
            out["valores"] = dict(table.values)
        return out


@dataclass(frozen=True)
class Trace:
    """Verification view of one analysis (never output): the ledger, the suppression and
    the ledger cell behind every number position of the document."""

    report: Report
    ledger: Ledger
    result: Suppression
    positions: tuple[tuple[Path, str, str | None], ...]


def analyse(
    snapshot: Snapshot,
    *,
    protocol_fingerprint: str,
    preregistration_fingerprint: str,
    k: int = K_THRESHOLD,
) -> Report:
    return analyse_traced(
        snapshot,
        protocol_fingerprint=protocol_fingerprint,
        preregistration_fingerprint=preregistration_fingerprint,
        k=k,
    ).report


def analyse_traced(
    snapshot: Snapshot,
    *,
    protocol_fingerprint: str,
    preregistration_fingerprint: str,
    k: int = K_THRESHOLD,
) -> Trace:
    validate(snapshot)
    catalog = _catalog_for(snapshot)
    records = [{**row.answers, "M01a": row.instrument_version} for row in ordered_rows(snapshot)]
    ledger = Ledger(k)
    try:
        tables, sensitivity = build_tables(
            ledger, records, snapshot, catalog, definitional_rows(snapshot)
        )
    except ValueError as error:
        raise AnalysisError(str(error)) from None
    try:
        result = suppress(ledger)
    except LedgerError as error:
        # Fail closed (024-E.6): a cell the audit cannot protect is never published.
        raise AnalysisError(str(error)) from None
    render = _Render(ledger, result)
    snap_fp = fingerprint(snapshot)
    document = {
        "manifiesto": {
            "version_de_analisis": ANALYSIS_VERSION,
            "instantanea": {
                "codigo": snapshot.code,
                "campana": snapshot.campaign,
                "huella_sha256": snap_fp,
                "tipo": snapshot.dataset_kind,
            },
            "versiones": [
                {
                    "codigo": v.code,
                    "tipo": v.kind,
                    "algoritmo": v.algorithm,
                    "huella": v.fingerprint,
                }
                for v in sorted(snapshot.versions, key=lambda v: v.code)
            ],
            "protocolo_huella_sha256": protocol_fingerprint,
            "preregistro_huella_sha256": preregistration_fingerprint,
            "umbral_k": k,
            "supresion_complementaria": (
                "menor celda compañera (024-E.3) con auditoría lineal exacta (ADR-0024)"
            ),
        },
        "declaraciones": {
            **DECLARATIONS,
            "tamano_N_val": render.count("all|n", ("declaraciones", "tamano_N_val")),
            "fechas": {
                "apertura_campana": snapshot.campaign_opens_on,
                "plazo_campana": snapshot.campaign_deadline_on,
                "congelamiento": snapshot.frozen_on,
            },
            "sa03": SA03_LABEL,
        },
        "tablas": [render.table(t, ("tablas", i)) for i, t in enumerate(tables)],
        "sensibilidad": [
            {
                "id": sa_id,
                "descripcion": title,
                "tablas": [
                    render.table(t, ("sensibilidad", s, "tablas", i))
                    for i, t in enumerate(sa_tables)
                ],
            }
            for s, (sa_id, title, sa_tables) in enumerate(sensitivity)
        ],
        "divulgacion": {
            "celdas": len(ledger.cells),
            "relaciones": len(ledger.constraints),
            "supresion_primaria": len(result.primary),
            "supresion_total": len(result.suppressed),
            "suprimidas_fijadas_por_las_relaciones": len(result.a_priori),
            "tablas_omitidas": sorted(result.omitted_groups),
        },
    }
    body = dumps(document)
    report = Report(body, render_markdown(document, hashlib.sha256(body).hexdigest()), snap_fp)
    return Trace(report, ledger, result, tuple(render.trace))


def _cell_text(value: object) -> str:
    if isinstance(value, dict):
        return f"{value['n']}/{value['d']} ({value['pct']} %)"
    return str(value)


def _md_table(table: Mapping[str, object]) -> list[str]:
    lines = [f"### {table['id']}. {table['titulo']}", "", f"Denominador: {table['denominador']}."]
    if table["estado"] == "omitida":
        lines += ["", f"**Omitida:** {table['motivo']}."]
    else:
        rows = table["filas"]
        assert isinstance(rows, list)
        columns: list[str] = []
        ratios: list[str] = []
        for row in rows:
            for col in row["conteos"]:
                if col not in columns:
                    columns.append(col)
            for name in row.get("proporciones", {}):
                if name not in ratios:
                    ratios.append(name)
        header = ["Fila", *columns, "Base", *ratios]
        lines += ["", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
        for row in rows:
            cells = [str(row["etiqueta"])]
            cells += [_cell_text(row["conteos"].get(c, "")) for c in columns]
            cells.append(_cell_text(row.get("base", "")))
            cells += [_cell_text(row.get("proporciones", {}).get(r, "")) for r in ratios]
            lines.append("| " + " | ".join(cells) + " |")
        notes = table.get("notas", [])
        assert isinstance(notes, list)
        for note in notes:
            lines.append(f"- Nota: {note['etiqueta']}: {_cell_text(note['valor'])}.")
        values = table.get("valores", {})
        assert isinstance(values, dict)
        for name, value in sorted(values.items()):
            lines.append(f"- {name}: {value}.")
    texts = table.get("textos", [])
    assert isinstance(texts, list)
    lines += [f"- {text}" for text in texts]
    return [*lines, ""]


def render_markdown(document: Mapping[str, object], document_fingerprint: str) -> bytes:
    manifest = document["manifiesto"]
    declarations = document["declaraciones"]
    assert isinstance(manifest, dict) and isinstance(declarations, dict)
    snapshot = manifest["instantanea"]
    lines = [
        "# MNEMOSYNE: análisis descriptivo de una instantánea sintética",
        "",
        f"Vista derivada del documento JSON con huella SHA-256 `{document_fingerprint}`.",
        "",
        "## Declaraciones",
        "",
        f"- Línea: {declarations['linea']}",
        f"- Población alcanzada: {declarations['poblacion_alcanzada']}",
        f"- Tamaño (N_val): {declarations['tamano_N_val']}",
        "- Fechas: apertura {apertura_campana}, plazo {plazo_campana}, congelamiento "
        "{congelamiento}.".format(**declarations["fechas"]),
        f"- Desviaciones: {declarations['desviaciones_del_preregistro']}",
        "- Desviaciones provisionales:",
        *[f"  - {s}" for s in declarations["desviaciones_provisionales"]],
        f"- Empírico y experimental: {declarations['empirico_y_experimental']}",
        f"- SA-03: {declarations['sa03']}.",
        "- Sesgos:",
        *[f"  - {s}" for s in declarations["sesgos"]],
        "- Riesgo residual:",
        *[f"  - {s}" for s in declarations["riesgo_residual"]],
        "- No ejecutado:",
        *[f"  - {s}" for s in declarations["no_ejecutado"]],
        "",
        "## Manifiesto",
        "",
        f"- Versión de análisis: {manifest['version_de_analisis']}",
        f"- Instantánea: {snapshot['codigo']} (campaña {snapshot['campana']}), "
        f"huella `{snapshot['huella_sha256']}`",
        f"- Protocolo: `{manifest['protocolo_huella_sha256']}`",
        f"- Preregistro: `{manifest['preregistro_huella_sha256']}`",
        f"- Umbral k = {manifest['umbral_k']}; supresión complementaria: "
        f"{manifest['supresion_complementaria']}",
        *[f"- {v['tipo']}: {v['codigo']} `{v['huella']}`" for v in manifest["versiones"]],
        "",
        "## Tablas preregistradas",
        "",
    ]
    tables = document["tablas"]
    assert isinstance(tables, list)
    for table in tables:
        lines += _md_table(table)
    lines += ["## Análisis de sensibilidad (internos)", ""]
    sensitivity = document["sensibilidad"]
    assert isinstance(sensitivity, list)
    for block in sensitivity:
        lines += [f"## {block['id']}: {block['descripcion']}", ""]
        for table in block["tablas"]:
            lines += _md_table(table)
    disclosure = document["divulgacion"]
    assert isinstance(disclosure, dict)
    lines += [
        "## Control de divulgación",
        "",
        f"- Celdas: {disclosure['celdas']}; relaciones: {disclosure['relaciones']}.",
        f"- Supresión primaria: {disclosure['supresion_primaria']}; total suprimido: "
        f"{disclosure['supresion_total']}.",
        f"- Tablas omitidas: {', '.join(disclosure['tablas_omitidas']) or 'ninguna'}.",
    ]
    return ("\n".join(lines) + "\n").encode("utf-8")

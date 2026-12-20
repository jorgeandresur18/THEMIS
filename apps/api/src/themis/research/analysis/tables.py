"""Preregistered tables T-01 to T-15 of S0 and sensitivity analyses (protocol §13, ADR-0024).

Every count is registered in a ``Ledger`` with the exact relations it takes part in, so that
disclosure control sees the whole output at once. Denominators follow protocol §13.2; null
bases are "n.c." (never 0 %). Derivations use the item codes of the snapshot version (O-A).
No p-values, no inference, no population estimates (RF-37, §13.4, §13.7).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from fractions import Fraction

from ..domain.catalog import REGION_MULTI, REGION_UNKNOWN, Catalog, parent_from_code
from ..domain.instrument import AB, NA, NS, OM, PNR, SE, STATE_CODES, Item
from ..domain.rules import IND, NAP, Derived, F, V, derive
from .disclosure import Ledger
from .snapshot import CounterValue
from .structural import DERIVED_INPUTS, Cond, Where, derived_in, negate

Record = Mapping[str, object]
UNKNOWN = (NS, PNR, OM, AB)
EXCLUDED = (NA, SE)
CONFIG_STATES = (V, F, IND, NAP)
NONSUBSTANTIVE = "sin_valor_sustantivo"

# Outcomes of T-02 (protocol §7.2): the code that makes the outcome true.
OUTCOMES: tuple[tuple[str, str, str], ...] = (
    ("E1", "V05", "no"),
    ("E2", "V06a", "no"),
    ("E3", "V06b", "after_start"),
    ("E4", "V06c", "yes"),
)
LEGAL_HE4 = ("V04", "V06a", "V06b", "V06c")
FACTUAL_HE4 = ("V07", "V08")
HE4_MIN_BASE = 20  # PP-12, proposed and not ratified: declared in the output
# Outcomes whose homogeneity in a group is an attribute disclosure (protocol §15.2 rule 4,
# ATR-1): affiliation states and trajectory (E1 to E4) and the configurations CD-1 to CD-5.
SENSITIVE_OUTCOMES = frozenset({"V05", "V06a", "V06b", "V06c", "CD1", "CD2", "CD3", "CD4", "CD5"})


@dataclass
class Row:
    label: str
    counts: dict[str, str] = field(default_factory=dict)
    base: str | None = None
    ratios: dict[str, tuple[str, str]] = field(default_factory=dict)
    # Sensitive outcome of a group row and the cells of its substantive values (ATR-1, PA-23).
    outcome: str | None = None
    values: tuple[str, ...] = ()


@dataclass
class Table:
    id: str
    title: str
    denominator: str
    columns: list[str]
    rows: list[Row] = field(default_factory=list)
    notes: list[tuple[str, str]] = field(default_factory=list)
    texts: list[str] = field(default_factory=list)
    group: str | None = None
    values: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class RowsBy:
    groups: Mapping[object, frozenset[int]]

    def __getitem__(self, value: object) -> frozenset[int]:
        return self.groups.get(value, frozenset())


@dataclass(frozen=True)
class Block:
    """Cells of one variable (or configuration) over one subset of records, and the
    definition of that subset (``structural.Where``)."""

    roles: Mapping[str, str]
    variable: str = ""
    where: Where = ()

    def __getitem__(self, role: str) -> str:
        return self.roles[role]


# ---- definitions of record counts (structural.py, 024-E.6) -----------------------------------
# Each condition mirrors the selection the builder applies to the records, so that zeros by
# definition can be proven from the instrument's rules. ``test_research_analysis`` checks that
# every definition selects exactly the rows of its count.


def value_in(var: str, values: Sequence[str] | frozenset[str]) -> Cond:
    accepted = frozenset(values)
    return Cond(frozenset({var}), lambda r, d: isinstance(r[var], str) and r[var] in accepted)


def substantive(var: str) -> Cond:
    return Cond(
        frozenset({var}), lambda r, d: not (isinstance(r[var], str) and r[var] in STATE_CODES)
    )


def chosen(var: str, code: str) -> Cond:
    def test(r: Record, d: Derived | None) -> bool:
        answer = r[var]
        return isinstance(answer, (list, tuple)) and code in answer

    return Cond(frozenset({var}), test)


def applicable(var: str, unknown: Sequence[str]) -> Cond:
    """Substantive or unknown (N_apl)."""
    sus, unk = substantive(var), value_in(var, unknown)
    return Cond(frozenset({var}), lambda r, d: sus.test(r, d) or unk.test(r, d))


def all_of(*conds: Cond) -> Cond:
    return Cond(
        frozenset().union(*(c.variables for c in conds)),
        lambda r, d: all(c.test(r, d) for c in conds),
        any(c.derived for c in conds),
    )


def any_of(*conds: Cond) -> Cond:
    return Cond(
        frozenset().union(*(c.variables for c in conds)),
        lambda r, d: any(c.test(r, d) for c in conds),
        any(c.derived for c in conds),
    )


@dataclass(frozen=True)
class Category:
    """How a contingency table assigns a record to a row, and the variables it reads."""

    variables: frozenset[str]
    label: Callable[[Record, Derived | None], str]
    derived: bool = False

    def is_(self, labels: Sequence[str]) -> Cond:
        accepted = frozenset(labels)

        def test(r: Record, d: Derived | None) -> bool:
            if self.derived and d is None:
                return False
            return self.label(r, d) in accepted

        return Cond(self.variables, test, self.derived)


class Builder:
    def __init__(
        self,
        ledger: Ledger,
        records: Sequence[Record],
        items: Mapping[str, Item],
        catalog: Catalog,
    ) -> None:
        self.L = ledger
        self.items = items
        self.cat = catalog
        self.records = list(records)
        self.position = {id(r): i for i, r in enumerate(self.records)}
        try:
            self.derived = {id(r): derive(r, catalog, items) for r in self.records}
        except (KeyError, TypeError, ValueError):
            # Admitted rows always derive; anything else is not analysed partially.
            raise InvariantError("fila de la instantánea sin derivación posible") from None

    # ---- blocks -----------------------------------------------------------------------

    def d(self, rec: Record) -> Derived:
        return self.derived[id(rec)]

    def rows_of(
        self, recs: Sequence[Record], keep: Callable[[Record], bool] | None = None
    ) -> frozenset[int]:
        return frozenset(self.position[id(r)] for r in recs if keep is None or keep(r))

    def count(self, key: str, rows: frozenset[int], where: Where | None = None) -> str:
        """A record count: the cell, the rows it counts and, if known, its definition."""
        self.L.cell(key, len(rows), rows)
        if where is not None:
            self.L.definitions.setdefault(key, where)
        return key

    def rows(self, *keys: str) -> frozenset[int]:
        return frozenset().union(*(self.L.members[k] for k in keys))

    def rows_by(self, recs: Sequence[Record], value: Callable[[Record], object]) -> RowsBy:
        """Rows of ``recs`` grouped by a hashable value (lists and tuples are not grouped)."""
        groups: dict[object, set[int]] = {}
        for r in recs:
            v = value(r)
            if not isinstance(v, (list, tuple)):
                groups.setdefault(v, set()).add(self.position[id(r)])
        return RowsBy({v: frozenset(rows) for v, rows in groups.items()})

    def n_cell(self, scope: str, recs: Sequence[Record], where: Where = ()) -> str:
        return self.count(f"{scope}|n", self.rows_of(recs), where)

    def item_block(self, scope: str, recs: Sequence[Record], var: str, where: Where = ()) -> Block:
        item = self.items[var]
        L = self.L
        key = f"{scope}|{var}"
        roles: dict[str, str] = {"n": self.n_cell(scope, recs, where)}
        unknown = [s for s in UNKNOWN if s in item.states]
        excluded = [s for s in EXCLUDED if s in item.states]
        by_value = self.rows_by(recs, lambda r: r[var])
        for s in (*unknown, *excluded):
            roles[s] = self.count(f"{key}|{s}", by_value[s], (*where, value_in(var, [s])))
        substantive_rows = self.rows_of(
            recs, lambda r: not (isinstance(r[var], str) and r[var] in STATE_CODES)
        )
        roles["N_sus"] = self.count(f"{key}|N_sus", substantive_rows, (*where, substantive(var)))
        roles["unk"] = self.count(
            f"{key}|unk", self.rows(*(roles[s] for s in unknown)), (*where, value_in(var, unknown))
        )
        roles["N_apl"] = self.count(
            f"{key}|N_apl",
            substantive_rows | L.members[roles["unk"]],
            (*where, applicable(var, unknown)),
        )
        L.constrain(roles["n"], [roles["N_apl"], *(roles[s] for s in excluded)])
        L.constrain(roles["N_apl"], [roles["N_sus"], roles["unk"]])
        if unknown:
            L.constrain(roles["unk"], [roles[s] for s in unknown])
        if not item.territorial:
            if item.multi:
                chosen_by: dict[str, set[int]] = {c: set() for c in item.codes}
                for r in recs:
                    answer = r[var]
                    if isinstance(answer, (list, tuple)):
                        for c in item.codes:
                            if c in answer:
                                chosen_by[c].add(self.position[id(r)])
                for c in item.codes:
                    picked = frozenset(chosen_by[c])
                    roles[c] = self.count(f"{key}|{c}", picked, (*where, chosen(var, c)))
                    rest = self.count(
                        f"{key}|{c}|not",
                        substantive_rows - picked,
                        (*where, substantive(var), negate(chosen(var, c))),
                    )
                    L.constrain(roles["N_sus"], [roles[c], rest])
            else:
                for c in item.codes:
                    roles[c] = self.count(f"{key}|{c}", by_value[c], (*where, value_in(var, [c])))
                L.constrain(roles["N_sus"], [roles[c] for c in item.codes])
        return Block(roles, var, where)

    def config_block(
        self, scope: str, recs: Sequence[Record], name: str, where: Where = ()
    ) -> Block:
        L = self.L
        key = f"{scope}|{name}"
        roles = {"n": self.n_cell(scope, recs, where)}
        by_state = self.rows_by(recs, lambda r: getattr(self.d(r), name))
        for s in CONFIG_STATES:
            roles[s] = self.count(f"{key}|{s}", by_state[s], (*where, derived_in(name, [s])))
        roles["N_det"] = self.count(
            f"{key}|N_det", self.rows(roles[V], roles[F]), (*where, derived_in(name, [V, F]))
        )
        roles["N_apl"] = self.count(
            f"{key}|N_apl",
            self.rows(roles[V], roles[F], roles[IND]),
            (*where, derived_in(name, [V, F, IND])),
        )
        L.constrain(roles["n"], [roles["N_apl"], roles[NAP]])
        L.constrain(roles["N_apl"], [roles["N_det"], roles[IND]])
        L.constrain(roles["N_det"], [roles[V], roles[F]])
        if name == "CD2":
            jv = self.rows_of(recs, lambda r: bool(self.d(r).JV))
            roles["JV"] = self.count(f"{key}|JV", jv, (*where, derived_in("JV", [True])))
            rest = self.count(
                f"{key}|IND_not_JV",
                L.members[roles[IND]] - jv,
                (*where, derived_in(name, [IND]), derived_in("JV", [False])),
            )
            L.constrain(roles[IND], [roles["JV"], rest])
        if name == "CD4":
            by_p = self.rows_by(recs, lambda r: self.d(r).P)
            for p in ("P1", "P2", "P3", "P4", "P5"):
                roles[p] = self.count(f"{key}|{p}", by_p[p], (*where, derived_in("P", [p])))
            L.constrain(roles[V], [roles[p] for p in ("P1", "P2", "P3", "P4", "P5")])
        return Block(roles, name, where)

    def block(self, scope: str, recs: Sequence[Record], y: str, where: Where = ()) -> Block:
        return (
            self.config_block(scope, recs, y, where)
            if y.startswith("CD")
            else self.item_block(scope, recs, y, where)
        )

    def link(self, parent: Block, children: Sequence[Block]) -> None:
        """parent[role] = sum of children[role] for every role they all have."""
        for role, key in parent.roles.items():
            if all(role in c.roles for c in children):
                self.L.constrain(key, [c[role] for c in children])

    def positive_with_unknown(self, scope: str, var: str, block: Block, positive: str) -> str:
        L = self.L
        unknown = [s for s in UNKNOWN if s in self.items[var].states]
        key = self.count(
            f"{scope}|{var}|{positive}+unk",
            self.rows(block[positive], block["unk"]),
            (*block.where, value_in(var, [positive, *unknown])),
        )
        L.constrain(key, [block[positive], block["unk"]])
        # The upper bound and N_apl together reveal the complement of the positive code:
        # declare that relation explicitly so the complementary rule sees it.
        others = [block[c] for c in self.items[var].codes if c != positive]
        rest = self.count(
            f"{scope}|{var}|not_{positive}",
            L.members[block["N_sus"]] - L.members[block[positive]],
            (*block.where, substantive(var), negate(value_in(var, [positive]))),
        )
        L.constrain(block["N_sus"], [block[positive], rest])
        L.constrain(block["N_apl"], [key, rest])
        L.constrain(rest, others)
        return key

    # ---- rows -------------------------------------------------------------------------

    def item_row(
        self, label: str, scope: str, block: Block, var: str, positive: str | None, sa03: bool
    ) -> Row:
        item = self.items[var]
        cols = [
            *([] if item.territorial else item.codes),
            *[s for s in UNKNOWN if s in block.roles],
        ]
        row = Row(label, {c: block[c] for c in cols if c in block.roles}, block["N_apl"])
        if var in SENSITIVE_OUTCOMES and not item.territorial and not item.multi:
            row.outcome = var
            row.values = tuple(block[c] for c in item.codes)
        if positive is not None:
            row.ratios["principal"] = (block[positive], block["N_apl"])
            row.ratios["secundaria"] = (block[positive], block["N_sus"])
            if sa03:
                upper = self.positive_with_unknown(scope, var, block, positive)
                row.ratios["sa03_inferior"] = (block[positive], block["N_apl"])
                row.ratios["sa03_superior"] = (upper, block["N_apl"])
        else:
            for c in row.counts:
                row.ratios[c] = (block[c], block["N_apl"])
        return row

    def config_row(self, label: str, block: Block, sa03: bool) -> Row:
        counts = {s: block[s] for s in (V, F, IND)}
        for extra in ("JV", "P1", "P2", "P3", "P4", "P5"):
            if extra in block.roles:
                counts[extra] = block[extra]
        row = Row(label, counts, block["N_apl"])
        if block.variable in SENSITIVE_OUTCOMES:
            row.outcome = block.variable
            row.values = (block[V], block[F])
        row.ratios["principal"] = (block[V], block["N_apl"])
        row.ratios["secundaria"] = (block[V], block["N_det"])
        if sa03:
            key = block[V].rsplit("|", 1)[0]
            upper = self.count(
                f"{key}|V+IND",
                self.rows(block[V], block[IND]),
                (*block.where, derived_in(block.variable, [V, IND])),
            )
            self.L.constrain(upper, [block[V], block[IND]])
            self.L.constrain(block["N_apl"], [upper, block[F]])
            row.ratios["sa03_inferior"] = (block[V], block["N_apl"])
            row.ratios["sa03_superior"] = (upper, block["N_apl"])
        return row

    # ---- contingency ------------------------------------------------------------------

    def crosstab(
        self,
        prefix: str,
        recs: Sequence[Record],
        y: str,
        x: str,
        category: Category,
        rows: Sequence[str],
        excluded: Sequence[str],
        groups: Sequence[tuple[str, tuple[str, ...]]] = (),
        positive: str | None = None,
        sa03: bool = False,
        marginal: Callable[[str], list[str]] | None = None,
        where: Where = (),
    ) -> tuple[Block, dict[str, Block], list[Row], list[tuple[str, str]]]:
        """Y by X (protocol §13.2, use 5): one row per category, NA/SE of X in a note."""
        national = self.block(f"{prefix}all", recs, y, where)
        parts: dict[str, list[Record]] = {label: [] for label in (*rows, *excluded)}
        for r in recs:
            parts[category.label(r, self.d(r))].append(r)
        blocks = {
            label: self.block(
                f"{prefix}{x}={label}", parts[label], y, (*where, category.is_([label]))
            )
            for label in parts
        }
        self.link(national, list(blocks.values()))
        if marginal is not None:
            for label, block in blocks.items():
                keys = marginal(label)
                if keys:
                    self.L.constrain(block["n"], keys)
        out_rows = [
            self.make_row(label, prefix, x, blocks[label], y, positive, sa03) for label in rows
        ]
        for label, members in groups:
            subset = [r for m in members for r in parts[m]]
            gblock = self.block(f"{prefix}{x}={label}", subset, y, (*where, category.is_(members)))
            self.link(gblock, [blocks[m] for m in members])
            blocks[label] = gblock
            out_rows.append(self.make_row(label, prefix, x, gblock, y, positive, sa03))
        out_rows.append(self.make_row("total", prefix, x, national, y, positive, sa03))
        notes = [(f"{x} = {label}", blocks[label]["n"]) for label in excluded]
        return national, blocks, out_rows, notes

    def make_row(
        self,
        label: str,
        prefix: str,
        x: str,
        block: Block,
        y: str,
        positive: str | None,
        sa03: bool,
    ) -> Row:
        if y.startswith("CD"):
            return self.config_row(label, block, sa03)
        return self.item_row(label, f"{prefix}{x}={label}", block, y, positive, sa03)

    def x_category(self, x: str) -> Category:
        def category(r: Record, d: Derived | None) -> str:
            value = r[x]
            if isinstance(value, str) and value in EXCLUDED:
                return value
            if isinstance(value, str) and value in UNKNOWN:
                return NONSUBSTANTIVE
            return str(value)

        return Category(frozenset({x}), category)

    def x_rows(self, x: str) -> tuple[list[str], list[str]]:
        item = self.items[x]
        return [*item.codes, NONSUBSTANTIVE], [s for s in EXCLUDED if s in item.states]

    def x_marginal(self, prefix: str, x: str) -> Callable[[str], list[str]]:
        def keys(label: str) -> list[str]:
            if prefix:
                return []
            if label == NONSUBSTANTIVE:
                total = self.L.cells
                parts = [f"all|{x}|{s}" for s in UNKNOWN if f"all|{x}|{s}" in total]
                if not parts:
                    return []
                key = self.count(
                    f"all|{x}|{NONSUBSTANTIVE}",
                    self.rows(*parts),
                    (value_in(x, [s for s in UNKNOWN if f"all|{x}|{s}" in total]),),
                )
                self.L.constrain(key, parts)
                return [key]
            key = f"all|{x}|{label}"
            return [key] if key in self.L.cells else []

        return keys


# ---- table builders ----------------------------------------------------------------------


def t01(b: Builder) -> Table:
    table = Table(
        "T-01",
        "Marginales completas",
        "N_val; todos los estados (la suma de cada fila es N_val)",
        ["valores", *UNKNOWN, *EXCLUDED, "N_val"],
    )
    for var, item in b.items.items():
        block = b.item_block("all", b.records, var)
        counts = {}
        if item.territorial:
            counts["valor_sustantivo"] = block["N_sus"]
        else:
            counts.update({c: block[c] for c in item.codes})
        counts.update({s: block[s] for s in (*UNKNOWN, *EXCLUDED) if s in block.roles})
        counts["N_val"] = block["n"]
        table.rows.append(Row(var, counts, block["n"]))
    table.texts.append(
        "Las variables territoriales (V02, V16) solo muestran el total sustantivo; el detalle "
        "territorial está en T-07, T-12 y T-13 con sus reglas."
    )
    if any(item.multi for item in b.items.values()):
        table.texts.append("V13 es de selección múltiple: sus códigos no suman N_val.")
    return table


def t02(
    b: Builder, prefix: str = "", recs: Sequence[Record] | None = None, where: Where = ()
) -> Table:
    recs = b.records if recs is None else recs
    table = Table(
        "T-02",
        "Último estado y trayectoria (E1 a E4)",
        "N_apl(V05); N_apl(V06a); N_apl(V06b) y N_apl(V06c) = respuestas con V06a = Sí",
        ["códigos", *UNKNOWN],
    )
    for outcome, var, positive in OUTCOMES:
        block = b.item_block(f"{prefix}all", recs, var, where)
        row = b.item_row(
            f"{outcome} ({var} = {positive})", f"{prefix}all", block, var, positive, True
        )
        table.rows.append(row)
        for s in EXCLUDED:
            if s in block.roles:
                table.notes.append((f"{var}: {s}", block[s]))
    return table


def contingency_table(
    b: Builder,
    tid: str,
    title: str,
    y: str,
    x: str,
    prefix: str = "",
    recs: Sequence[Record] | None = None,
    groups: Sequence[tuple[str, tuple[str, ...]]] = (),
    sa03: bool = True,
    where: Where = (),
) -> Table:
    recs = b.records if recs is None else recs
    rows, excluded = b.x_rows(x)
    positive = "no" if y == "V05" else None
    _, _, out, notes = b.crosstab(
        prefix,
        recs,
        y,
        x,
        b.x_category(x),
        rows,
        excluded,
        groups,
        positive,
        sa03,
        b.x_marginal(prefix, x),
        where,
    )
    table = Table(tid, title, f"N_apl({y}; {x} = x)", ["códigos", *UNKNOWN], out, notes)
    table.texts.append(f"NA y SE de {x} se excluyen de las filas y se cuentan en nota.")
    return table


def geography(b: Builder) -> list[Table]:
    """T-12 (province), T-07 (region) and T-13 (canton), linked to each other."""
    cat = b.cat
    provinces = sorted(cat.region_mapping)
    v02 = b.items["V02"]
    prov_rows = [*provinces, *v02.codes, NONSUBSTANTIVE]
    prov_excluded = [s for s in EXCLUDED if s in v02.states]
    regions = sorted(set(cat.region_mapping.values()))
    unknown_region = "desconocida_o_varias"
    tables: list[Table] = []
    t12: list[Table] = []
    t07: list[Table] = []
    for tag, y, sa03 in (("a", "V05", True), ("b", "V04", False)):
        positive = "no" if y == "V05" else None
        _, pblocks, prows, pnotes = b.crosstab(
            "",
            b.records,
            y,
            "V02",
            b.x_category("V02"),
            prov_rows,
            prov_excluded,
            positive=positive,
            sa03=False,
        )
        table12 = Table(
            f"T-12{tag}",
            f"{y} por provincia",
            f"N_apl({y}; V02 = p)",
            ["códigos", *UNKNOWN],
            prows,
            pnotes,
            group="T-12",
        )
        table12.texts.append(
            "Solo se publica si todas sus celdas cumplen el umbral; si no, se omite (protocolo "
            "§13.3). «multi_province» es la categoría «Varias provincias»."
        )
        own = [k for blk in pblocks.values() for k in blk.roles.values()]
        b.L.all_or_nothing("T-12", own)

        def region_of(r: Record, d: Derived | None) -> str:
            assert d is not None
            region = d.V01
            return unknown_region if region in (REGION_MULTI, REGION_UNKNOWN) else region

        _, rblocks, rrows, rnotes = b.crosstab(
            "",
            b.records,
            y,
            "V01",
            Category(DERIVED_INPUTS["V01"], region_of, True),
            [*regions, unknown_region],
            [],
            positive=positive,
            sa03=sa03,
        )
        for region in regions:
            members = [p for p in provinces if cat.region_mapping[p] == region]
            b.link(rblocks[region], [pblocks[p] for p in members])
        rest = [label for label in pblocks if label not in provinces]
        b.link(rblocks[unknown_region], [pblocks[label] for label in rest])
        table07 = Table(
            f"T-07{tag}",
            f"{y} por región",
            f"N_apl({y}; V01 = r)",
            ["códigos", *UNKNOWN],
            rrows,
            rnotes,
        )
        table07.texts.append("Fila «desconocida_o_varias»: región desconocida o varias provincias.")
        t12.append(table12)
        t07.append(table07)
    tables.extend(t07)
    tables.extend(t12)
    tables.append(t13(b))
    return tables


def t13(b: Builder) -> Table:
    """E1 by canton among fixed workplaces with a substantive V16 (exceptional)."""
    cat = b.cat
    cantons = sorted(u.unit_code for u in cat.units if u.level == "canton")
    inside = [
        r
        for r in b.records
        if r.get("V17") == "fixed_site"
        and isinstance(r.get("V16"), str)
        and r["V16"] not in STATE_CODES
    ]
    parts: dict[str, list[Record]] = {c: [] for c in cantons}
    for r in inside:
        parts.setdefault(str(r["V16"]), []).append(r)

    def is_inside(r: Record, d: Derived | None) -> bool:
        v16 = r.get("V16")
        return r.get("V17") == "fixed_site" and isinstance(v16, str) and v16 not in STATE_CODES

    def is_own(r: Record, d: Derived | None) -> bool:
        """Inside, in the province its canton code belongs to (TC-12)."""
        province = parent_from_code(str(r["V16"])) if is_inside(r, d) else None
        return province is not None and r.get("V02") == province

    inside_c = Cond(frozenset({"V17", "V16"}), is_inside)
    own_c = Cond(frozenset({"V17", "V16", "V02"}), is_own)
    national = b.item_block("T13:all", inside, "V05", (inside_c,))
    blocks = {
        c: b.item_block(f"T13:V16={c}", parts[c], "V05", (inside_c, value_in("V16", [c])))
        for c in parts
    }
    b.link(national, list(blocks.values()))
    # Exact nesting with T-12a: a canton splits into its records declared in its own province
    # and the others (for example "multi_province"); a province of T-12a is the first part of
    # its cantons plus the rest of its records. All these hidden cells take part in control.
    own_ids: set[int] = set()
    own: dict[str, list[Record]] = {}
    own_where: dict[str, Where] = {}
    for canton, records in parts.items():
        province = parent_from_code(canton)
        own[canton] = [r for r in records if province is not None and r.get("V02") == province]
        own_ids.update(id(r) for r in own[canton])
        other = [r for r in records if not (province is not None and r.get("V02") == province)]
        canton_where = (inside_c, value_in("V16", [canton]))
        own_where[canton] = (*canton_where, own_c)
        b.link(
            blocks[canton],
            [
                b.item_block(f"T13:V16={canton}&own", own[canton], "V05", own_where[canton]),
                b.item_block(
                    f"T13:V16={canton}&other", other, "V05", (*canton_where, negate(own_c))
                ),
            ],
        )
    for province in sorted(cat.region_mapping):
        mine = [c for c in parts if parent_from_code(c) == province]
        prov_records = [r for r in b.records if r.get("V02") == province]
        rest_records = [r for r in prov_records if id(r) not in own_ids]
        in_province = value_in("V02", [province])
        rest = b.item_block(
            f"T13:rest={province}", rest_records, "V05", (in_province, negate(own_c))
        )
        children = [b.item_block(f"T13:V16={c}&own", own[c], "V05", own_where[c]) for c in mine]
        b.link(
            b.item_block(f"V02={province}", prov_records, "V05", (in_province,)),
            [*children, rest],
        )
    rows = [b.item_row(c, f"T13:V16={c}", blocks[c], "V05", "no", False) for c in parts]
    rows.append(b.item_row("total", "T13:all", national, "V05", "no", False))
    published = [k for blk in (national, *blocks.values()) for k in blk.roles.values()]
    b.L.all_or_nothing("T-13", published)
    table = Table(
        "T-13",
        "E1 por cantón (excepcional)",
        "N_apl(V05; V16 = c) entre respuestas con lugar fijo y V16 sustantivo",
        ["códigos", *UNKNOWN],
        rows,
        group="T-13",
    )
    table.texts.append("Solo se publica si todas sus celdas cumplen el umbral; si no, se omite.")
    return table


def t08(
    b: Builder, prefix: str = "", recs: Sequence[Record] | None = None, where: Where = ()
) -> Table:
    recs = b.records if recs is None else recs
    table = Table(
        "T-08",
        "Configuraciones CD-1 a CD-4",
        "N_apl(CD) de cada configuración; secundaria N_det(CD); NAp en nota",
        [V, F, IND, "JV", "P1", "P2", "P3", "P4", "P5"],
    )
    for name in ("CD1", "CD2", "CD3", "CD4"):
        block = b.config_block(f"{prefix}all", recs, name, where)
        table.rows.append(b.config_row(name, block, True))
        table.notes.append((f"{name}: NAp", block[NAP]))
    table.texts.append(
        "JV: de los cuales «jornada variable» (CD-2). P1 a P5: patrones de CD-4 verdadera. "
        "El desglose regional de CD-1 y CD-4 no se genera en esta versión de análisis."
    )
    return table


def t09(b: Builder) -> list[Table]:
    groups = (("baja", ("b1", "b2")), ("no_baja", ("b3", "b4", "b5")))
    out: list[Table] = []
    for tag, y in (("a", "CD4"), ("b", "V06b"), ("c", "V06c")):
        rows, excluded = b.x_rows("V07")
        _, _, table_rows, notes = b.crosstab(
            "",
            b.records,
            y,
            "V07",
            b.x_category("V07"),
            rows,
            excluded,
            groups,
            None,
            False,
            b.x_marginal("", "V07"),
        )
        out.append(
            Table(
                f"T-09{tag}",
                f"{y} por duración (V07)",
                f"N_apl({y}; V07 = b)",
                ["códigos", *UNKNOWN],
                table_rows,
                notes,
            )
        )
    return out


def t11(b: Builder) -> Table:
    table = Table(
        "T-11",
        "Estados de respuesta y HE-4",
        "N_apl(v) para NS, PNR, OM, AB y m(v); N_val para NA y SE",
        [*UNKNOWN, "N_apl", *EXCLUDED, "N_val"],
    )
    raw: dict[str, tuple[int, int, int, bool, bool]] = {}
    for var, item in b.items.items():
        block = b.item_block("all", b.records, var)
        counts = {s: block[s] for s in (*UNKNOWN, *EXCLUDED) if s in block.roles}
        counts["N_apl"] = block["N_apl"]
        counts["N_val"] = block["n"]
        row = Row(var, counts, block["N_apl"])
        members = [block[s] for s in (NS, PNR) if s in block.roles]
        if members:
            m_key = b.count(
                f"all|{var}|NS+PNR",
                b.rows(*members),
                (value_in(var, [s for s in (NS, PNR) if s in block.roles]),),
            )
            b.L.constrain(m_key, members)
            row.ratios["m(v)"] = (m_key, block["N_apl"])
        table.rows.append(row)
        cells = b.L.cells
        raw[var] = (
            cells.get(block.roles.get(NS, ""), 0),
            cells.get(block.roles.get(PNR, ""), 0),
            cells[block["N_apl"]],
            NS in item.states,
            PNR in item.states,
        )
    legal = [
        v for v in (*LEGAL_HE4, *sorted(v for v in b.items if v.startswith("V14"))) if v in raw
    ]
    factual = [v for v in FACTUAL_HE4 if v in raw]
    table.values["HE-4"] = he4_state([raw[v] for v in legal], [raw[v] for v in factual])
    table.texts.append(
        "HE-4 se evalúa internamente con fracciones exactas y base mínima N_apl(v) >= 20 "
        "(PP-12, propuesta sin ratificar); la supresión no cambia su estado."
    )
    return table


def he4_state(
    legal: Sequence[tuple[int, int, int, bool, bool]],
    factual: Sequence[tuple[int, int, int, bool, bool]],
) -> str:
    items = [*legal, *factual]
    if not items or any(not offers_pnr for *_, offers_pnr in items):
        return "no_evaluable"
    pnr_only = any(not offers_ns for *_, offers_ns, _ in items)

    def m(state: tuple[int, int, int, bool, bool]) -> Fraction | None:
        ns, pnr, base, *_ = state
        if base == 0 or base < HE4_MIN_BASE:
            return None
        return Fraction(pnr if pnr_only else ns + pnr, base)

    lj = [x for x in map(m, legal) if x is not None]
    fj = [x for x in map(m, factual) if x is not None]
    if not lj or not fj:
        return "no_evaluable"
    if min(lj) > max(fj):
        return "coherente"
    if max(lj) <= min(fj):
        return "no_coherente"
    return "mixto"


def t15(b: Builder) -> Table:
    il1 = b.rows_of(b.records, lambda r: bool(b.d(r).IL1))
    n = b.n_cell("all", b.records)
    yes = b.count("all|IL1|yes", il1, (derived_in("IL1", [True]),))
    no = b.count("all|IL1|no", b.L.members[n] - il1, (derived_in("IL1", [False]),))
    b.L.constrain(n, [yes, no])
    table = Table(
        "T-15",
        "Calidad",
        "N_val para IL-1; N_apl(CD-5) para CD-5",
        [V, F, IND, "IL-1"],
    )
    table.rows.append(
        Row("IL-1 (incoherencia lógica marcada)", {"IL-1": yes}, n, {"proporcion": (yes, n)})
    )
    cd5 = b.config_block("all", b.records, "CD5")
    table.rows.append(b.config_row("CD-5 (señal de revisión)", cd5, False))
    table.notes.append(("CD-5: NAp", cd5[NAP]))
    table.texts.append(
        "RL-09 no se informa: la revisión antiabuso (CP-17, PP-10) no está aprobada. RL-08 solo "
        "aplica a S1. CD-5 es una señal, no una incoherencia."
    )
    return table


# ---- T-14 -----------------------------------------------------------------------------

COUNTER_LABELS: Mapping[str, str] = {
    "CNT-01": "info_opened",
    "CNT-01c": "info_opened_by_channel",
    "CNT-02": "consent_accepted",
    "CNT-03": "consent_declined",
    "CNT-04": "ended_by_f1",
    "CNT-05": "ended_by_f2",
    "CNT-06": "responses_saved (C_g)",
    "CNT-07": "duplicates_pre_save",
    "CNT-08": "duplicates_post_save",
    "CNT-09": "rejected_rl03_rl04",
    "CNT-10": "withdrawals",
    "CNT-11": "rejected_after_limit",
    "CNT-12": "rejected_after_deadline",
    "CNT-16": "rejected_rl01_no_consent",
    "CNT-17": "rejected_after_early_termination",
}
BATCH_LABELS: Mapping[str, str] = {
    "CNT-13": "batches_rejected_capacity",
    "CNT-19": "batches_admitted",
    "CNT-20": "batches_rejected_content",
}
RESIDUAL = "version_no_reconocida"
# Codes whose counter may have a residual slot (r0002 ``01_batches.sql``): for the others the
# residual is structurally zero, so it is not a cell (it would hide the version for nothing).
RESIDUAL_CODES = frozenset(
    {"CNT-07", "CNT-09", "CNT-11", "CNT-12", "CNT-13", "CNT-16", "CNT-17", "CNT-19", "CNT-20"}
)
T14_DECLARATION = (
    "Los envíos y los lotes presentados con la campaña sin abrir o en pausa, los manifiestos "
    "rechazados por integridad, las reimportaciones de lotes ya admitidos, las simulaciones y "
    "los eventos previos al envío fuera de la campaña abierta no se contabilizan."
)
T14_NOTE = (
    "La diferencia CNT-02 - CNT-06 no mide exclusivamente abandonos: incluye terminaciones "
    "por filtros, envíos rechazados por cierre (CNT-11, CNT-12 y CNT-17), envíos rechazados "
    "por RL-03 o RL-04 (CNT-09), duplicados (CNT-07), abandonos sin envío y los escenarios no "
    "contabilizados. CNT-16 puede incluir envíos sin un CNT-02 previo, por lo que no se resta "
    "de esa diferencia. No se atribuye a causas individuales."
)


class InvariantError(ValueError):
    """ADR-0021 §7.7 does not hold: the snapshot is not analysed."""


def t14(b: Builder, counters: Sequence[CounterValue], versions: Sequence[str]) -> Table:
    L = b.L
    columns = [*versions, RESIDUAL, "total"]
    table = Table("T-14", "Participación y flujo", "Conteos agregados por versión", columns)
    values: dict[tuple[str, str | None, str | None], int] = {}
    for c in counters:
        values[(c.code, c.instrument_version, c.channel)] = (
            values.get((c.code, c.instrument_version, c.channel), 0) + c.value
        )
    channels = sorted({c.channel for c in counters if c.code == "CNT-01c" and c.channel})

    def counter_row(code: str, label: str, channel: str | None = None) -> Row:
        tag = f"{code}|{channel}" if channel else code
        cells = {
            ver: L.cell(f"cnt|{tag}|{ver}", values.get((code, ver, channel), 0)) for ver in versions
        }
        if code in RESIDUAL_CODES:
            cells[RESIDUAL] = L.cell(f"cnt|{tag}|residual", values.get((code, None, channel), 0))
        elif values.get((code, None, channel), 0):
            raise InvariantError(f"{code} no admite casilla residual")
        total = L.cell(f"cnt|{tag}|total", sum(L.cells[k] for k in cells.values()))
        L.constrain(total, list(cells.values()))
        cells["total"] = total
        return Row(f"{tag} {label}", cells)

    for code, label in COUNTER_LABELS.items():
        if code == "CNT-01c":
            for ch in channels:
                table.rows.append(counter_row(code, label, ch))
            continue
        table.rows.append(counter_row(code, label))
    rows_by_version = {ver: [r for r in b.records if r.get("M01a") == ver] for ver in versions}
    for ver in versions:
        saved = values.get(("CNT-06", ver, None), 0)
        withdrawn = values.get(("CNT-10", ver, None), 0)
        if saved != len(rows_by_version[ver]) + withdrawn:
            raise InvariantError(f"CNT-06 != filas + CNT-10 en {ver}")
    # Computed on the snapshot (CNT-14 N_val, CNT-15 U(Y)); totals are the national cells.
    nval = Row("CNT-14 responses_valid (N_val)", {})
    for ver in versions:
        nval.counts[ver] = b.n_cell(f"M01a={ver}", rows_by_version[ver], (value_in("M01a", [ver]),))
    nval.counts["total"] = b.n_cell("all", b.records)
    L.constrain(nval.counts["total"], [nval.counts[v] for v in versions])
    table.rows.append(nval)
    # Published identities between counters and the snapshot (SDC-1, SDC-4): registered so
    # that a suppressed counter is never their difference. CNT-06 = rows + CNT-10 always holds
    # (checked above); CNT-01 = sum of CNT-01c is written atomically since HER-06 (V-08) and
    # is registered whenever it holds (when it does not, it reconstructs nothing exactly).
    for col in (*versions, "total"):
        L.constrain(f"cnt|CNT-06|{col}", [nval.counts[col], f"cnt|CNT-10|{col}"])
        by_channel = [f"cnt|CNT-01c|{ch}|{col}" for ch in channels]
        if by_channel and L.cells[f"cnt|CNT-01|{col}"] == sum(L.cells[k] for k in by_channel):
            L.constrain(f"cnt|CNT-01|{col}", by_channel)
    for outcome, y, role in (
        ("E1", "V05", "N_sus"),
        ("E3", "V06b", "N_sus"),
        ("E4", "V06c", "N_sus"),
        ("CD-1", "CD1", "N_det"),
        ("CD-4", "CD4", "N_det"),
    ):
        row = Row(f"CNT-15 useful_by_outcome U({outcome})", {})
        for ver in versions:
            row.counts[ver] = b.block(
                f"M01a={ver}", rows_by_version[ver], y, (value_in("M01a", [ver]),)
            )[role]
        row.counts["total"] = b.block("all", b.records, y)[role]
        L.constrain(row.counts["total"], [row.counts[v] for v in versions])
        table.rows.append(row)
    for code, label in BATCH_LABELS.items():
        row = counter_row(code, label)
        row.label = f"Lotes del canal C · {row.label}"
        table.rows.append(row)
    table.texts.extend(
        [
            T14_DECLARATION,
            T14_NOTE,
            "Los lotes del canal C no se suman a los contadores de envíos. CNT-06 y CNT-07 no se "
            "desglosan por canal en esta versión de análisis (PL-CH2).",
            "La casilla residual nunca se reparte; el total es la suma de las versiones y del "
            "residual.",
        ]
    )
    return table

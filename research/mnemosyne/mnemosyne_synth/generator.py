"""Generador determinista de respuestas SINTÉTICAS (RF-42) y canal C de importación.

- Personajes SINTÉTICOS con trabajos latentes; nada procede de personas ni organizaciones
  reales. Los hechos latentes (horas, importes, fechas relativas) nunca salen del generador:
  solo se emiten códigos y estados del instrumento.
- Sin IA generativa: ``random.Random(seed)`` con semilla entera explícita.
- El mismo (versión del generador, semilla, n, perfiles) produce los mismos bytes.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import random
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from decimal import Decimal

from .catalog import Catalog
from .flow import Answer, new_session
from .instrument import (
    CATALOG_VERSION,
    CONSENT_VERSION,
    INSTRUMENT_VERSION,
    ITEM_BY_ID,
    ITEM_ORDER,
    MULTI_PROVINCE,
    NA,
    NS,
    PNR,
    RECORD_COLUMNS,
    SPECIAL_OR_UNDETERMINED,
    STATE_CODES,
    V13_NONEXCLUSIVE,
    VersionEntry,
    spec_fingerprint,
)
from .rules import Rejection, delay_frequency, hours_band, pay_band, tenure_band, validate_record

GENERATOR_VERSION = "SYN-GEN-MNE08-v0.2.0"  # S0 v0.2: HARM-01 y HARM-02

# --------------------------------------------------------------------------------------
# Trabajos latentes y selección del trabajo de referencia (PP-01, ratificada para R0)
# --------------------------------------------------------------------------------------

ELIGIBLE_KINDS = frozenset(
    {"employee", "domestic_paid", "public_sector", "paid_internship", "self_employed_principal"}
)
EXCLUDED_KINDS = frozenset(
    {"unpaid_internship", "volunteer", "family_unpaid", "self_employed_no_principal"}
)


@dataclass(frozen=True)
class Job:
    label: str  # siempre «… SINTÉTICA …»
    kind: str
    hours_ec_window: Decimal  # horas en Ecuador dentro de los últimos 12 meses
    last_day: int  # orden relativo de la última jornada (mayor = más reciente)
    start_day: int  # orden relativo del inicio (menor = más temprano)
    recall: int  # orden de recuerdo en la lista mental
    paid_agreed: bool = True  # un pago acordado adeudado sigue contando
    hours_abroad_window: Decimal = Decimal(0)
    hours_ec_before_window: Decimal = Decimal(0)


def f2_eligible(job: Job) -> bool:
    """F2: trabajo en Ecuador, para otra parte reconocible, a cambio de pago acordado."""
    return job.kind in ELIGIBLE_KINDS and job.paid_agreed and job.hours_ec_window > 0


def select_reference(jobs: Sequence[Job]) -> Job | None:
    """PP-01: más horas en Ecuador en la ventana; desempates secuenciales."""
    eligible = [j for j in jobs if f2_eligible(j)]
    if not eligible:
        return None
    return sorted(eligible, key=lambda j: (-j.hours_ec_window, -j.last_day, j.start_day, j.recall))[
        0
    ]


@dataclass(frozen=True)
class Site:
    activity: str  # act_gNN del lugar (actividad principal conocida) o NS
    hours: Decimal
    last_day: int


def site_activity(sites: Sequence[Site]) -> str:
    """Q4: actividad principal del lugar con más horas; empate → último lugar trabajado."""
    best = sorted(sites, key=lambda s: (-s.hours, -s.last_day))[0]
    return best.activity


# --------------------------------------------------------------------------------------
# Hechos latentes del trabajo de referencia y respuesta veraz
# --------------------------------------------------------------------------------------


@dataclass
class Facts:
    workplace_type: str
    province: str
    canton: str | None
    activity: str
    modality: str
    invoices: bool
    schedule: str
    tenure: tuple[int, int]
    weekly_hours: Decimal | None  # None = variable
    aff_last: bool
    aff_ever: bool
    aff_from_start: bool
    aff_interrupted: bool
    gross_monthly: Decimal | None  # None = solo recuerda el líquido
    payments_due: int
    payments_not_on_time: int
    knows_due: bool
    received_payments: bool
    deductions: tuple[str, ...]
    vacation: str  # contemplated | not_contemplated | unknown | single_delivery


def truthful_answer(item_id: str, f: Facts) -> Answer:
    if item_id == "Q1":
        return f.workplace_type
    if item_id == "Q2":
        return f.province
    if item_id == "Q3":
        return f.canton or NS
    if item_id == "Q4":
        return f.activity
    if item_id == "Q5":
        return f.modality
    if item_id == "Q6":
        return "yes" if f.invoices else "no"
    if item_id == "Q7":
        return f.schedule
    if item_id == "Q8":
        return tenure_band(*f.tenure)
    if item_id == "Q9":
        return "variable" if f.weekly_hours is None else hours_band(f.weekly_hours)
    if item_id == "Q10":
        return "yes" if f.aff_last else "no"
    if item_id == "Q11a":
        return "yes" if f.aff_ever else "no"
    if item_id == "Q11b":
        return "from_start" if f.aff_from_start else "after_start"
    if item_id == "Q11c":
        return "yes" if f.aff_interrupted else "no"
    if item_id == "Q12":
        return NS if f.gross_monthly is None else pay_band(f.gross_monthly)
    if item_id == "Q13":
        # HARM-01: NA solo si se sabe que no venció ningún pago; si no se sabe, NS.
        return NS if not f.knows_due else delay_frequency(f.payments_due, f.payments_not_on_time)
    if item_id == "Q14":
        if not f.received_payments:
            return NS  # no `none` por falta de información (SYN-07-38)
        if not f.deductions:
            return ("none",)
        return tuple(c for c in V13_NONEXCLUSIVE if c in f.deductions)
    if item_id == "Q15.01":
        return {
            "contemplated": "included",
            "not_contemplated": "not_included",
            "unknown": NS,
            "single_delivery": NA,
        }[f.vacation]
    raise KeyError(item_id)


# --------------------------------------------------------------------------------------
# Perfiles de generación
# --------------------------------------------------------------------------------------

PROFILES: tuple[tuple[str, int], ...] = (
    ("complete", 40),
    ("nonresponse", 12),
    ("partial", 12),
    ("contradiction", 6),
    ("territorial", 12),
    ("small_cell", 6),
    ("empty_submission", 2),
    ("duplicate", 4),
    ("exit", 6),
)

_PROVINCES = (("SYN-P01", 60), ("SYN-P02", 25), ("SYN-P05", 15))
_CANTONS = {
    "SYN-P01": (("SYN-P01-C01", 70), ("SYN-P01-C02", 15), ("SYN-P01-C03", 15)),
    "SYN-P02": (("SYN-P02-C01", 100),),
    "SYN-P05": (("SYN-P05-C01", 100),),
}
_ACTIVITIES = tuple((f"act_g{n:02d}", 2 if n == 11 else 8) for n in range(1, 13))


def _pick(rng: random.Random, options: Sequence[tuple[str, int]]) -> str:
    return rng.choices([o for o, _ in options], weights=[w for _, w in options], k=1)[0]


def _latent_jobs(rng: random.Random, idx: int) -> list[Job]:
    """De uno a tres trabajos SINTÉTICOS; a veces con trabajos excluidos por F2."""
    jobs = []
    for j in range(rng.randint(1, 3)):
        kind = _pick(
            rng,
            (
                ("employee", 50),
                ("domestic_paid", 6),
                ("public_sector", 10),
                ("paid_internship", 4),
                ("self_employed_principal", 12),
                ("self_employed_no_principal", 6),
                ("volunteer", 4),
                ("family_unpaid", 4),
                ("unpaid_internship", 4),
            ),
        )
        jobs.append(
            Job(
                label=f"TRABAJO SINTÉTICA {idx}-{j + 1}",
                kind=kind,
                hours_ec_window=Decimal(rng.randrange(0, 2400, 10)),
                last_day=rng.randrange(0, 365),
                start_day=rng.randrange(-3000, 365),
                recall=j,
                hours_abroad_window=Decimal(rng.choice((0, 0, 0, 200))),
            )
        )
    return jobs


def _facts(rng: random.Random, profile: str) -> Facts:
    wtype = _pick(
        rng, (("fixed_site", 60), ("remote", 12), ("itinerant", 14), ("no_fixed_site", 14))
    )
    if profile == "small_cell":
        province = "SYN-P05"
    else:
        province = _pick(rng, _PROVINCES)
    if wtype in ("itinerant", "no_fixed_site") and rng.random() < 0.3:
        province = MULTI_PROVINCE
    elif profile == "territorial" and rng.random() < 0.3:
        province = SPECIAL_OR_UNDETERMINED
    canton = None
    if wtype == "fixed_site" and province.startswith("SYN-P"):
        canton = _pick(rng, _CANTONS[province])
    sites = [
        Site(_pick(rng, _ACTIVITIES), Decimal(rng.randrange(10, 1000, 10)), rng.randrange(365))
        for _ in range(rng.randint(1, 2))
    ]
    if rng.random() < 0.05:
        sites = [Site(NS, Decimal(100), 1)]  # no distingue la actividad del lugar
    modality = _pick(
        rng,
        (
            ("dependent_contract", 50),
            ("invoiced_services", 18),
            ("verbal_agreement", 18),
            ("paid_internship", 5),
            ("other", 4),
            (NS, 5),
        ),
    )
    ever = rng.random() < 0.65
    last = ever and rng.random() < 0.8
    from_start = rng.random() < 0.6
    interrupted = ever and rng.random() < 0.25
    if last is False and ever and not interrupted and rng.random() < 0.5:
        interrupted = True  # afiliación perdida durante el trabajo (SYN-07-41 a)
    hours = None if rng.random() < 0.1 else Decimal(rng.randrange(10, 130)) / 2
    gross = None if rng.random() < 0.08 else Decimal(rng.randrange(20000, 250000)) / 100
    due = rng.choice((0, 1, 1, 3, 6, 12))
    received = rng.random() < 0.95
    deductions: tuple[str, ...] = ()
    if received:
        pool = [
            c for c in V13_NONEXCLUSIVE if rng.random() < (0.6 if c == "ss_contribution" else 0.15)
        ]
        deductions = tuple(pool)
    return Facts(
        workplace_type=wtype,
        province=province,
        canton=canton,
        activity=site_activity(sites),
        modality=modality,
        invoices=modality == "invoiced_services" or rng.random() < 0.1,
        schedule=_pick(rng, (("yes", 60), ("partial", 20), ("no", 20))),
        tenure=(rng.randrange(0, 120), rng.choice((0, 0, 1, 15))),
        weekly_hours=hours,
        aff_last=last,
        aff_ever=ever,
        aff_from_start=from_start,
        aff_interrupted=interrupted,
        gross_monthly=gross,
        payments_due=due,
        payments_not_on_time=rng.randint(0, due),
        knows_due=rng.random() < 0.93,
        received_payments=received,
        deductions=deductions,
        vacation=_pick(
            rng,
            (
                ("contemplated", 55),
                ("not_contemplated", 25),
                ("unknown", 15),
                ("single_delivery", 5),
            ),
        ),
    )


@dataclass
class Behaviour:
    p_ns: float = 0.03
    p_pnr: float = 0.02
    p_blank: float = 0.02
    stop_at: str | None = None  # ítem en el que se envía de forma anticipada
    stop_presented_blank: bool = False


def _behaviour(rng: random.Random, profile: str) -> Behaviour:
    if profile == "nonresponse":
        return Behaviour(p_ns=0.25, p_pnr=0.2, p_blank=0.15)
    if profile == "partial":
        return Behaviour(
            stop_at=rng.choice(ITEM_ORDER[1:]), stop_presented_blank=rng.random() < 0.5
        )
    if profile == "empty_submission":
        return Behaviour(stop_at="Q1")
    return Behaviour()


def _respond(rng: random.Random, item_id: str, truth: Answer, b: Behaviour) -> Answer | None:
    states = ITEM_BY_ID[item_id].states
    r = rng.random()
    if r < b.p_blank:
        return None
    if r < b.p_blank + b.p_pnr and "PNR" in states:
        return PNR
    if r < b.p_blank + b.p_pnr + b.p_ns and "NS" in states:
        return NS
    return truth


# --------------------------------------------------------------------------------------
# Conjunto de datos
# --------------------------------------------------------------------------------------


@dataclass
class Dataset:
    manifest: dict[str, object]
    records: list[dict[str, object]]
    labels: list[dict[str, str]] = field(default_factory=list)
    sessions_without_record: dict[str, int] = field(default_factory=dict)


def canonical_bytes(records: Sequence[Mapping[str, object]]) -> bytes:
    norm = [{k: list(v) if isinstance(v, tuple) else v for k, v in r.items()} for r in records]
    return json.dumps(norm, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode(
        "utf-8"
    )


def generate(seed: int, n: int, catalog: Catalog) -> Dataset:
    """Genera ``n`` sesiones SINTÉTICAS. Las salidas sin envío no crean fila (PP-11)."""
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise TypeError("la semilla debe ser un entero explícito")
    rng = random.Random(seed)
    current = frozenset({CONSENT_VERSION})
    records: list[dict[str, object]] = []
    labels: list[dict[str, str]] = []
    exits: dict[str, int] = {}
    for i in range(n):
        profile = _pick(rng, PROFILES)
        if profile == "duplicate" and records:
            dup = dict(records[rng.randrange(len(records))])
            dup["K01"] = f"SYN-K01-{seed}-{i:05d}"  # reintento: misma K02, otra copia
            records.append(dup)
            labels.append({"K01": str(dup["K01"]), "profile": "duplicate"})
            continue
        if profile == "exit":
            kind = rng.choice(("declined_c1", "ended_f1", "ended_f2", "abandoned"))
            exits[kind] = exits.get(kind, 0) + 1
            continue
        jobs = _latent_jobs(rng, i)
        if select_reference(jobs) is None:
            exits["ended_f2"] = exits.get("ended_f2", 0) + 1
            continue
        facts = _facts(rng, profile)
        b = _behaviour(rng, profile)
        s = new_session(catalog, current)
        edited = False
        for item_id in ITEM_ORDER:
            if b.stop_at == item_id:
                if b.stop_presented_blank and s.is_enabled(item_id):
                    s.present(item_id)
                break
            if not s.is_enabled(item_id):
                continue
            truth = truthful_answer(item_id, facts)
            if (
                item_id == "Q2"
                and truth == MULTI_PROVINCE
                and s.answers.get("Q1") not in ("itinerant", "no_fixed_site")
            ):
                truth = "SYN-P01"  # «Varias provincias» solo se ofrece en esas ramas
            if profile == "contradiction":
                if item_id == "Q10":
                    truth = "yes"  # IL-1: último estado afiliado…
                if item_id == "Q11a":
                    truth = "no"  # …y nunca afiliado por ese trabajo
                if item_id == "Q14" and rng.random() < 0.5:
                    truth = ("ss_contribution",)  # con Q11a = No: señal CD-5
            ans = _respond(rng, item_id, truth, b)
            s.answer(item_id, ans)
            if (
                profile == "territorial"
                and item_id == "Q3"
                and not edited
                and s.answers.get("Q2") == "SYN-P01"
            ):
                s.answer("Q2", "SYN-P02")  # vuelve atrás: Q3 se borra y queda AB
                edited = True
        out = s.submit(
            k01=f"SYN-K01-{seed}-{i:05d}",
            k02=f"SYN-K02-{seed}-{i:05d}",
            current_consent=current,
        )
        if out.record is None:  # comprobación explícita, también válida con python -O (O-07)
            raise RuntimeError(f"envío no admitido en la sesión sintética {i}: {out.kind}")
        records.append(out.record)
        labels.append({"K01": str(out.record["K01"]), "profile": profile})
    digest = hashlib.sha256(canonical_bytes(records)).hexdigest()
    manifest: dict[str, object] = {
        "generator_version": GENERATOR_VERSION,
        "instrument_version": INSTRUMENT_VERSION,
        "instrument_fingerprint": spec_fingerprint(),
        "consent_version": CONSENT_VERSION,
        "catalog_version": CATALOG_VERSION,
        "seed": seed,
        "sessions": n,
        "records": len(records),
        "records_sha256": digest,
        "synthetic": True,
    }
    return Dataset(manifest, records, labels, exits)


# --------------------------------------------------------------------------------------
# Canal C: archivo sintético de importación (D-17) y RL-07
# --------------------------------------------------------------------------------------


def to_csv(records: Sequence[Mapping[str, object]]) -> str:
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(RECORD_COLUMNS)
    for r in records:
        w.writerow(
            [
                "+".join(v) if isinstance(v, (tuple, list)) else v
                for v in (r[c] for c in RECORD_COLUMNS)
            ]
        )
    return buf.getvalue()


def _parse(col: str, raw: str) -> object:
    if col == "V13" and raw not in STATE_CODES:
        return tuple(raw.split("+"))
    return raw


@dataclass
class ImportResult:
    batch_sha256: str
    accepted: list[dict[str, object]]
    rejected: list[tuple[int, str]]  # (posición, regla); nunca se copian valores
    duplicates: list[int]
    batch_rejected: str | None = None


@dataclass
class ImportLedger:
    """Claves ya admitidas: K02 de envíos y (huella de lote, posición) de importaciones."""

    k02: set[str] = field(default_factory=set)
    rows: set[tuple[str, int]] = field(default_factory=set)


def import_batch(
    text: str,
    catalog: Catalog,
    registry: Mapping[str, VersionEntry],
    ledger: ImportLedger,
) -> ImportResult:
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    reader = csv.reader(io.StringIO(text, newline=""))
    header = next(reader, [])
    if tuple(header) != RECORD_COLUMNS:
        return ImportResult(sha, [], [], [], "RL-04 (b): cabecera no admitida; lote rechazado")
    accepted: list[dict[str, object]] = []
    rejected: list[tuple[int, str]] = []
    duplicates: list[int] = []
    for pos, row in enumerate(reader, start=1):
        if (sha, pos) in ledger.rows:
            duplicates.append(pos)
            continue
        rec = {c: _parse(c, v) for c, v in zip(RECORD_COLUMNS, row, strict=True)}
        try:
            validate_record(rec, catalog, registry)
        except Rejection as exc:
            rejected.append((pos, exc.rule))
            continue
        if str(rec["K02"]) in ledger.k02:
            duplicates.append(pos)
            continue
        ledger.k02.add(str(rec["K02"]))
        ledger.rows.add((sha, pos))
        accepted.append(rec)
    return ImportResult(sha, accepted, rejected, duplicates)

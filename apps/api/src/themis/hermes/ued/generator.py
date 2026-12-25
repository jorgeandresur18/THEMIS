"""Synthetic catalogue generator for SYN-UED 1.0.0 and 1.1.0 (HER-09; ADR-0010, ADR-0028 R0/S0).

Deterministic for a given size, edition and seed: every organisation draws from its own seeded
generator, so both editions describe the same universe and differ only by the planned changes
(renames, closures, disappearances and new organisations). Every name carries «SINTÉTICA» or
«SINTÉTICO», every identifier is ``SYN`` + 10 digits starting at ``SYN1000000001``, and no value
has the shape of a real identity, phone or address. Natural persons appear only in ``SYN-TAX``,
some of them also as companies in ``SYN-SOC`` (exclusion, O-3); the minimised sources, including
the minimised company registry ``SYN-SOC2``, never contain them. Standard library only.
"""

from __future__ import annotations

import csv
import io
import random
from collections.abc import Iterator
from dataclasses import dataclass, field

from themis.hermes.ued.sources import (
    EPS_CONTRACT,
    HEALTH_CONTRACT,
    NFL_CONTRACT,
    PUB_CONTRACT,
    SOC2_CONTRACT,
    SOC_CONTRACT,
    TAX2_CONTRACT,
    TAX_CONTRACT,
)

GENERATOR_VERSION = "SYN-UED-GEN-1"
EDITIONS = ("1.0.0", "1.1.0")
FIRST_ID = 1_000_000_000
MAX_SIZE = 1_000_000

WORDS = (
    "ANDINA",
    "AURORA",
    "BAHÍA",
    "CEIBO",
    "CÓNDOR",
    "COSTA",
    "CUMBRE",
    "ESTRELLA",
    "GUAYACÁN",
    "LAGUNA",
    "LITORAL",
    "MANGLAR",
    "ORIENTE",
    "PÁRAMO",
    "PLAYA",
    "PRIMAVERA",
    "RÍO",
    "SELVA",
    "SIERRA",
    "SOL",
    "VALLE",
    "VOLCÁN",
    "ÑANDÚ",
    "QUINDE",
)
PREFIX = {
    "SOC": ("COMERCIAL", "INDUSTRIAL", "CONSULTORA", "DISTRIBUIDORA", "CONSTRUCTORA"),
    "PUB": ("ENTIDAD PÚBLICA", "GOBIERNO AUTÓNOMO", "EMPRESA PÚBLICA", "UNIVERSIDAD"),
    "EPS": ("COOPERATIVA", "ASOCIACIÓN", "CAJA COMUNAL"),
    "SFL": ("FUNDACIÓN", "CORPORACIÓN", "ASOCIACIÓN CIVIL"),
    "OTR": ("ORGANIZACIÓN", "CONSORCIO", "PATRIMONIO"),
}
ACTIVITIES = {
    "SOC": ("C1010", "F4100", "G4711", "G4719", "H4921", "I5610", "J6201", "M7020", "Q8610"),
    "PUB": ("O8412", "P8530", "Q8610"),
    "EPS": ("A0111", "K6419", "C1010"),
    "SFL": ("P8530", "Q8690", "S9499"),
    "OTR": ("S9499",),
}
SOC_FORMS = {"SA": "S.A.", "LTDA": "CÍA. LTDA.", "SAS": "S.A.S."}
CLASS_WEIGHTS = (("SOC", 55), ("PUB", 8), ("EPS", 12), ("SFL", 15), ("OTR", 4), ("PNA", 6))
TAX_STATUS_CODE = {"active": "ACT", "suspended": "SUS", "closed": "CAN"}
SOC_STATUS_CODE = {"active": "ACTIVA", "suspended": "DISOLUCION", "closed": "CANCELADA"}
EPS_STATUS_CODE = {"active": "ACTIVA", "suspended": "INACTIVA", "closed": "LIQUIDADA"}
NFL_STATUS_CODE = {"active": "VIGENTE", "suspended": "VIGENTE", "closed": "DISUELTA"}
PUB_STATUS_CODE = {"active": "VIGENTE", "suspended": "VIGENTE", "closed": "SUPRIMIDA"}
TAX2_CLASS = {"SOC": "J", "PUB": "P", "EPS": "E", "SFL": "F", "OTR": "O"}
TAX2_STATUS = {"active": "A", "suspended": "S", "closed": "C"}
KIND_TAX = {"main": "MAT", "branch": "SUC", "other": "OTR"}
KIND_TAX2 = {"main": "M", "branch": "S", "other": "O"}


@dataclass
class _Site:
    code: str
    kind: str
    open: bool
    province: str
    canton: str


@dataclass
class _Org:
    index: int
    klass: str
    name: str
    trade_name: str | None
    activity: str | None
    status: str
    province: str
    sites: list[_Site]
    soc_type: str | None = None
    soc_activity: str | None = None
    in_soc: bool = False
    nature: str = ""
    health_units: int = 0
    health_unlinked: int = 0
    former: list[str] = field(default_factory=list)

    @property
    def identifier(self) -> str:
        return f"SYN{FIRST_ID + self.index:010d}"


def _province(rng: random.Random) -> tuple[str, str]:
    number = rng.randint(1, 24)
    return f"SYN-PROV-{number:02d}", f"SYN-CANT-{number:02d}{rng.randint(1, 20):02d}"


def _weighted(rng: random.Random) -> str:
    roll = rng.randrange(100)
    for klass, weight in CLASS_WEIGHTS:
        if roll < weight:
            return klass
        roll -= weight
    raise AssertionError("weights must add up to 100")


def _name(rng: random.Random, klass: str) -> str:
    words = " ".join(rng.sample(WORDS, 2))
    if klass == "PNA":
        return f"PERSONA NATURAL SINTÉTICA {words}"
    marker = "SINTÉTICO" if klass in ("OTR",) and rng.random() < 0.5 else "SINTÉTICA"
    return f"{rng.choice(PREFIX[klass])} {marker} {words}"


def _organization(seed: str, index: int) -> _Org:
    rng = random.Random(f"{seed}:{index}")
    klass = _weighted(rng)
    name = _name(rng, klass)
    province, canton = _province(rng)
    activity = (
        None
        if klass == "PNA" or rng.random() < 0.05
        else rng.choice(ACTIVITIES.get(klass, ACTIVITIES["SOC"]))
    )
    org = _Org(
        index=index,
        klass=klass,
        name=name,
        trade_name=None,
        activity=activity,
        status="active" if rng.random() < 0.93 else "suspended",
        province=province,
        sites=[],
    )
    if klass == "SOC":
        org.soc_type = rng.choice(tuple(SOC_FORMS))
        org.name = f"{name} {SOC_FORMS[org.soc_type]}"
        org.in_soc = rng.random() < 0.9
        if org.in_soc and rng.random() < 0.03 and activity is not None:
            org.soc_activity = rng.choice(ACTIVITIES["SOC"])  # cross-source conflict
        if rng.random() < 0.2:
            org.trade_name = f"Marca SINTÉTICA {rng.choice(WORDS).title()}"
    elif klass == "PNA":
        org.in_soc = rng.random() < 0.1  # same identifier published as a company (O-3)
    org.nature = {
        "SOC": org.soc_type or "SA",
        "PUB": rng.choice(("CEN", "GAD", "EPU", "UNI")),
        "EPS": rng.choice(("COAC", "COOP", "ASO", "CMU")),
        "SFL": rng.choice(("FUN", "COR", "ASC")),
        "OTR": "OTR",
        "PNA": "",
    }[klass]
    if klass != "PNA" and rng.random() < 0.3:
        for number in range(1, rng.randint(2, 4)):
            site_province, site_canton = _province(rng)
            org.sites.append(
                _Site(
                    f"{number:03d}",
                    "main" if number == 1 else rng.choice(("branch", "other")),
                    rng.random() < 0.95,
                    site_province,
                    site_canton,
                )
            )
    if klass in ("SOC", "PUB", "SFL") and rng.random() < 0.08:
        org.health_units = 1
        org.health_unlinked = 1 if rng.random() < 0.25 else 0
    if klass in ("SFL", "EPS") and rng.random() < 0.05:
        org.former = [_name(rng, klass)]
    # Homonyms: some companies reuse the exact name of the previous company (AC28-09).
    if index > 1 and klass == "SOC" and rng.random() < 0.016:
        previous = _organization(seed, index - 1)
        if previous.klass == "SOC":
            org.name = previous.name
    return org


def _edition_1_1(seed: str, org: _Org) -> _Org | None:
    """Planned differences of 1.1.0: about 3 % renamed, 2 % closed and 1 % gone."""
    rng = random.Random(f"{seed}:{org.index}:1.1.0")
    roll = rng.random()
    if org.klass == "PNA":
        return org
    if roll < 0.01:
        return None
    if roll < 0.03:
        org.status = "closed"
        org.sites = [_Site(s.code, s.kind, False, s.province, s.canton) for s in org.sites]
    elif roll < 0.06:
        suffix = f" {SOC_FORMS[org.soc_type]}" if org.soc_type else ""
        org.name = f"{_name(rng, org.klass)}{suffix}"
    return org


def universe(size: int, edition: str, seed: str = "SYN-UED") -> Iterator[_Org]:
    if not 1 <= size <= MAX_SIZE or edition not in EDITIONS:
        raise ValueError("invalid generator parameters")
    total = size if edition == "1.0.0" else size + max(1, size // 50)
    for index in range(1, total + 1):
        org = _organization(seed, index)
        if edition == "1.1.0":
            changed = _edition_1_1(seed, org)
            if changed is None:
                continue
            org = changed
        yield org


def _csv(header: tuple[str, ...], rows: list[list[str]]) -> bytes:
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return stream.getvalue().encode()


def _tax_rows(org: _Org) -> Iterator[list[str]]:
    status = TAX_STATUS_CODE[org.status]
    former = "|".join(org.former)
    base = [
        org.identifier,
        "",
        org.name,
        org.trade_name or "",
        former,
        org.klass,
        org.nature,
        org.activity or "",
        status,
        org.province,
    ]
    contact = [f"DOMICILIO SINTÉTICO QX{org.index}", f"TELÉFONO SINTÉTICO QX{org.index}", ""]
    if not org.sites:
        yield [*base, "", "", "", "", *contact]
        return
    for site in org.sites:
        row = list(base)
        row[1] = site.code
        kind = KIND_TAX[site.kind]
        state = "ABI" if site.open else "CER"
        yield [*row, kind, state, site.province, site.canton, *contact]


def _tax2_rows(org: _Org) -> Iterator[list[str]]:
    base = [
        org.identifier,
        "",
        org.name,
        org.trade_name or "",
        "|".join(org.former),
        TAX2_CLASS[org.klass],
        org.activity or "",
        TAX2_STATUS[org.status],
        org.province,
    ]
    if not org.sites:
        yield [*base, "", "", "", ""]
        return
    for site in org.sites:
        row = list(base)
        row[1] = site.code
        yield [*row, KIND_TAX2[site.kind], "A" if site.open else "C", site.province, site.canton]


def generate(size: int, edition: str, seed: str = "SYN-UED") -> dict[str, bytes]:
    """CSV deliveries of every synthetic source, keyed by source code."""
    tax: list[list[str]] = []
    tax2: list[list[str]] = []
    soc: list[list[str]] = []
    soc2: list[list[str]] = []
    eps: list[list[str]] = []
    nfl: list[list[str]] = []
    pub: list[list[str]] = []
    health: list[list[str]] = []
    for org in universe(size, edition, seed):
        tax.extend(_tax_rows(org))
        if org.klass == "PNA":
            if org.in_soc:
                soc.append(
                    [
                        f"SYN-EXP-{org.index}",
                        org.identifier,
                        f"{org.name} S.A.",
                        "SA",
                        "ACTIVA",
                        "",
                        org.province,
                        f"REPRESENTANTE SINTÉTICO QX{org.index}",
                        "",
                        "",
                        "",
                        "",
                    ]
                )
            continue
        tax2.extend(_tax2_rows(org))
        if org.klass == "SOC" and org.in_soc:
            soc.append(
                [
                    f"SYN-EXP-{org.index}",
                    org.identifier,
                    org.name,
                    org.soc_type or "SA",
                    SOC_STATUS_CODE[org.status],
                    org.soc_activity or org.activity or "",
                    org.province,
                    f"REPRESENTANTE SINTÉTICO QX{org.index}",
                    f"CARGO SINTÉTICO QX{org.index}",
                    f"TELÉFONO SINTÉTICO QX{org.index}",
                    f"DIRECCIÓN SINTÉTICA QX{org.index}",
                    f"CAPITAL SINTÉTICO QX{org.index}",
                ]
            )
            soc2.append(
                [
                    org.identifier,
                    org.name,
                    org.soc_type or "SA",
                    SOC_STATUS_CODE[org.status],
                    org.soc_activity or org.activity or "",
                    org.province,
                ]
            )
        elif org.klass == "EPS":
            eps.append(
                [
                    org.identifier,
                    org.name,
                    org.nature,
                    EPS_STATUS_CODE[org.status],
                    org.activity or "",
                    org.province,
                ]
            )
        elif org.klass == "SFL":
            nfl.append(
                [
                    org.identifier,
                    org.name,
                    org.nature,
                    NFL_STATUS_CODE[org.status],
                    org.activity or "",
                    org.province,
                ]
            )
        elif org.klass == "PUB":
            pub.append(
                [
                    org.identifier,
                    org.name,
                    org.nature,
                    PUB_STATUS_CODE[org.status],
                    org.activity or "",
                    org.province,
                ]
            )
        for unit in range(org.health_units):
            site = org.sites[0] if org.sites else _Site("001", "main", True, org.province, "")
            owner = "" if unit < org.health_unlinked else org.identifier
            health.append(
                [
                    owner,
                    site.code,
                    org.name,
                    {"SOC": "PRI", "PUB": "PUB", "SFL": "SFL"}[org.klass],
                    TAX_STATUS_CODE[org.status],
                    KIND_TAX[site.kind],
                    "ABI" if site.open else "CER",
                    site.province,
                    site.canton,
                ]
            )
    tax_header = (*TAX_CONTRACT.admitted, *TAX_CONTRACT.discarded[:2], TAX_CONTRACT.discarded[3])
    soc_header = ("expediente_SYN", *SOC_CONTRACT.admitted[:6], *SOC_CONTRACT.discarded[1:])
    return {
        "SYN-TAX": _csv(tax_header, tax),
        "SYN-SOC": _csv(soc_header, soc),
        "SYN-EPS": _csv(EPS_CONTRACT.admitted, eps),
        "SYN-NFL": _csv(NFL_CONTRACT.admitted, nfl),
        "SYN-PUB": _csv(PUB_CONTRACT.admitted, pub),
        "SYN-HEALTH": _csv(HEALTH_CONTRACT.admitted, health),
        "SYN-TAX2": _csv(TAX2_CONTRACT.admitted, tax2),
        "SYN-SOC2": _csv(SOC2_CONTRACT.admitted, soc2),
    }

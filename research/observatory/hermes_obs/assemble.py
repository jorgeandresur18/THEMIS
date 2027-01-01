"""Ensamblado de los agregados ligeros del observatorio a partir del resultado de cada fuente.

Solo intervienen las fuentes con ``exposure=local``; el resto va a ``custody-only/``. La web no
descarga catálogos completos: el índice de organizaciones se consulta en el servidor local y las
fichas se leen por fragmentos.

Relación SCVS–SRI: únicamente por RUC exacto y único. Si varios expedientes comparten un RUC, la
relación es ambigua y no se establece.
"""

from __future__ import annotations

import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import dpa as dpa_mod
from . import suios as sx
from .build import read_jsonl, read_partial
from .catalog import SOURCES
from .common import OK_STATUSES, Context, dump
from .manifest import source_meta
from .parse import fold

FORMAT = "HERMES-OBS-WEB v1"
SHARDS = 256
# 039-A añade al final: tipo de organización, estado registral (SUIOS), institución que otorgó la
# personalidad jurídica (índice en ``institutions``) y base de la vinculación.
INDEX_COLUMNS = (
    "id",
    "name",
    "ruc",
    "province",
    "canton",
    "section",
    "segment",
    "year",
    "revenue",
    "employees",
    "sources",
    "sri_status",
    "kind",
    "reg_status",
    "inst",
    "link",
)
MAX_CANDIDATES = 5


def shard_of(identifier: str) -> str:
    return hashlib.sha256(identifier.encode()).hexdigest()[:2]


def _load(build_dir: Path, status: dict[str, dict[str, Any]], code: str) -> dict[str, Any] | None:
    entry = status.get(code, {})
    if entry.get("exposure") != "local":
        return None
    src = build_dir / "src" / code
    return read_partial(src) if (src / "partial.json").exists() else None


def _since(series: dict[str, Any], start: str) -> list[list[Any]]:
    return [[p, v] for p, v in sorted(series.items()) if p >= start]


def assemble(
    build_dir: Path, status: dict[str, dict[str, Any]], ctx: Context, listed: frozenset[str] | None = None
) -> tuple[list[str], list[str]]:
    """``listed`` (051): fuentes descritas en sources.json; por omisión, todas las del catálogo."""
    web = build_dir / "web"
    dpa = dpa_mod.load(ctx.dpa_path)
    exposed: list[str] = []
    custody_only: list[str] = []
    part = {code: _load(build_dir, status, code) for code in status}
    for code, entry in status.items():
        src = build_dir / "src" / code / "partial.json"
        if entry.get("exposure") != "local" and src.exists():
            dump(build_dir / "custody-only" / f"{code}.json", read_partial(src.parent))
            custody_only.append(f"{code}.json")

    def put(name: str, obj: Any) -> None:
        dump(web / name, {"format": FORMAT, "build": build_dir.name, **obj})
        if name not in exposed:
            exposed.append(name)

    # Panorama nacional.
    pano: dict[str, Any] = {}
    if m := part.get("ENEMDU-M"):
        d = m["data"]
        cols = ("nacional", "urbana", "rural", "hombre", "mujer")
        pano["enemdu_monthly"] = {
            "latest": d["latest"],
            "survey_flag": d["survey_flag"],
            "series": {
                k: [[p, *[v.get(c) for c in cols]] for p, v in sorted(s.items())]
                for k, s in d["series"].items()
            },
            "columns": list(cols),
            "populations": d["populations"].get(d["latest"], {}),
            "pending": d["pending"],
        }
    if r := part.get("REESS"):
        d = r["data"]
        pano["reess"] = {
            "latest": d["latest"],
            "month_status": d["month_status"],
            "employment": _since(d["employment"], "2015-01"),
            "jobs": _since(d["jobs"], "2015-01"),
            "wage_total": _since(d["wage"]["total"], "2015-01"),
            "wage_men": _since(d["wage"]["men"], "2015-01"),
            "wage_women": _since(d["wage"]["women"], "2015-01"),
            "gap_pct": _since(d["wage"]["gap_pct"], "2015-01"),
            "mass": _since(d["mass"], "2015-01"),
            "affiliation_latest": {k: v.get(d["latest"]) for k, v in d["affiliation"].items()},
        }
    if i := part.get("IESS"):
        d = i["data"]
        pano["iess"] = {
            "latest": d["latest"],
            "series": [
                [p, v["total"], v["women"], v["men"], v["regimes"]] for p, v in sorted(d["series"].items())
            ],
            "ages_latest": d["series"][d["latest"]]["ages"],
        }
    put("panorama.json", pano)

    # Territorio: provincias y cantones del catálogo DPA 2026.
    provinces: dict[str, dict[str, Any]] = {c: {"name": n} for c, n in dpa.provinces.items()}
    cantons: dict[str, dict[str, Any]] = {c: {"name": n, "province": p} for c, (n, p) in dpa.cantons.items()}
    national: dict[str, Any] = {}
    indicators: list[dict[str, Any]] = []
    if a := part.get("ENEMDU-A"):
        d = a["data"]
        labels = {
            "adecuado": "Empleo adecuado",
            "subempleo": "Subempleo",
            "desempleo": "Desempleo",
            "informal": "Empleo en el sector informal",
            "participacion_global": "Participación global",
            "no_remunerado": "Empleo no remunerado",
            "otro_no_pleno": "Otro empleo no pleno",
            "empleo_bruto": "Empleo bruto",
        }
        units = {
            "informal": "% de las personas con empleo",
            "participacion_global": "% de la PET",
            "empleo_bruto": "% de la PET",
        }
        for ind, years in d["indicators"].items():
            for year, byterr in years.items():
                for code, est in byterr.items():
                    target = national if code == "EC" else provinces.setdefault(code, {})
                    target.setdefault("enemdu_a", {}).setdefault(ind, {})[year] = est
            indicators.append(
                {
                    "id": f"enemdu_a.{ind}",
                    "label": labels.get(ind, ind),
                    "unit": units.get(ind, "% de la PEA"),
                    "source": "ENEMDU-A",
                    "period": d["years"][-1],
                    "years": d["years"],
                    "level": "province",
                    "kind": "rate",
                    "estimate": True,
                }
            )
    if r := part.get("REESS"):
        d = r["data"]
        for code, v in d["provinces"].items():
            provinces.setdefault(code, {})["reess"] = v
        national["reess"] = {
            "latest": d["employment"].get(d["latest"]),
            "year_ago": d["employment"].get(d["year_ago"]),
            "jobs_latest": d["jobs"].get(d["latest"]),
            "unlocated": d["unlocated"],
        }
        st = d["month_status"].get(d["latest"])
        indicators += [
            {
                "id": "reess.employment",
                "label": "Empleo registrado en la seguridad social",
                "unit": "personas",
                "source": "REESS",
                "period": d["latest"],
                "period_status": st,
                "level": "province",
                "kind": "count",
            },
            {
                "id": "reess.growth",
                "label": "Variación interanual del empleo registrado",
                "unit": "%",
                "source": "REESS",
                "period": d["latest"],
                "period_status": st,
                "level": "province",
                "kind": "change",
                "derived": True,
            },
            {
                "id": "reess.jobs",
                "label": "Plazas de empleo registrado",
                "unit": "plazas",
                "source": "REESS",
                "period": d["latest"],
                "period_status": st,
                "level": "province",
                "kind": "count",
            },
        ]
    if s := part.get("SCVS"):
        d = s["data"]
        for code, v in d["by_province"].items():
            if code in provinces:
                provinces[code]["scvs"] = v
        national["scvs"] = {
            "companies": d["companies"],
            "by_segment": d["by_segment"],
            "latest_year": d["latest_year"],
        }
        indicators.append(
            {
                "id": "scvs.with_statement",
                "label": f"Compañías con estado financiero {d['latest_year']}",
                "unit": "compañías",
                "source": "SCVS",
                "period": str(d["latest_year"]),
                "level": "province",
                "kind": "count",
            }
        )
    if q := part.get("SRI"):
        d = q["data"]
        for code, n in d["active_by_province"].items():
            provinces.setdefault(code, {})["sri"] = {"active": n}
        for code, n in d["active_by_canton"].items():
            cantons.setdefault(code, {})["sri"] = {
                "active": n,
                "open_establishments": d["open_establishments_by_canton"].get(code),
            }
        national["sri"] = {
            "organizations": d["organizations"],
            "status": d["status"],
            "version": d["version"],
        }
        indicators.append(
            {
                "id": "sri.active",
                "label": "Sociedades activas en el RUC",
                "unit": "sociedades",
                "source": "SRI",
                "period": d["version"],
                "level": "canton",
                "kind": "count",
            }
        )
    o = part.get("SUIOS")
    sri_rows: dict[str, dict[str, Any]] = (
        {r["ruc"]: r for r in read_jsonl(build_dir / "src" / "SRI" / "orgs.jsonl")} if q else {}
    )
    companies = read_jsonl(build_dir / "src" / "SCVS" / "companies.jsonl") if s else []
    links = link_social_orgs(build_dir, part, sri_rows, companies) if o else None
    if o and links:
        d = o["data"]
        for code, v in d["by_province"].items():
            if code in provinces:
                provinces[code]["suios"] = {**v, "linked": links.linked_by_province.get(code, 0)}
        for code, v in d["by_canton"].items():
            if code in cantons:
                cantons[code]["suios"] = v
        national["suios"] = {
            k: d.get(k)
            for k in (
                "organizations",
                "by_type",
                "by_status",
                "status_labels",
                "by_institution",
                "institutions_without_records",
                "unlocated",
                "version",
                "directory_total",
                "gap",
                "exported_rows",
                "with_ruc",
                "shared_ruc",
            )
        }
        v = d["version"]
        indicators += [
            {
                "id": "suios.registered",
                "label": "Organizaciones sociales en estado «Registrada»",
                "unit": "organizaciones",
                "source": "SUIOS",
                "period": v,
                "level": "canton",
                "kind": "count",
            },
            {
                "id": "suios.all",
                "label": "Organizaciones sociales en el SUIOS (todos los estados)",
                "unit": "organizaciones",
                "source": "SUIOS",
                "period": v,
                "level": "canton",
                "kind": "count",
            },
            {
                "id": "suios.fundacion",
                "label": "Fundaciones",
                "unit": "organizaciones",
                "source": "SUIOS",
                "period": v,
                "level": "province",
                "kind": "count",
            },
            {
                "id": "suios.corporacion",
                "label": "Corporaciones (primer, segundo y tercer grado)",
                "unit": "organizaciones",
                "source": "SUIOS",
                "period": v,
                "level": "province",
                "kind": "count",
            },
            {
                "id": "suios.linked_pct",
                "label": "Organizaciones sociales enlazadas por RUC exacto con el SRI o la SCVS",
                "unit": "% de las organizaciones del SUIOS de la provincia",
                "source": "SUIOS",
                "period": v,
                "level": "province",
                "kind": "rate",
                "derived": True,
            },
        ]
    put(
        "territory.json",
        {"provinces": provinces, "cantons": cantons, "national": national, "indicators": indicators},
    )

    # Sectores (secciones CIIU 4.1).
    sections: dict[str, dict[str, Any]] = defaultdict(dict)
    if r:
        for k, v in r["data"]["sections"].items():
            sections[k].update(
                {"label": v["label"], "reess": {x: v.get(x) for x in ("employment", "wage", "mass")}}
            )
    if s:
        for k, v in s["data"]["by_section"].items():
            sections[k]["scvs"] = v
            sections[k].setdefault("label", s["data"]["ciiu"].get(k, k))
    put(
        "sectors.json",
        {
            "sections": dict(sorted(sections.items())),
            "reess_period": r["data"]["latest"] if r else None,
            "scvs_year": s["data"]["latest_year"] if s else None,
        },
    )

    # 039-A: organizaciones sociales en el panorama (registro vigente y fuentes complementarias).
    if o and links:
        pano_social = {
            **national["suios"],
            "linking": links.summary,
            "sdh": (part.get("SDH-OS") or {}).get("data"),
            "sgdpn": (part.get("SGDPN") or {}).get("data"),
        }
        pano["social_orgs"] = pano_social
        put("panorama.json", pano)

    # Organizaciones: índice consultable en el servidor y fichas por fragmentos.
    if s or q or o:
        _organizations(build_dir, web, s, q, exposed, sri_rows, companies, links, part)

    # Fuentes y actualizaciones (metadatos de todas, incluidas las que solo están en custodia).
    put(
        "sources.json",
        {
            "sources": [
                _source_summary(src.code, ctx, status)
                for src in SOURCES
                if listed is None or src.code in listed
            ]
        },
    )
    return exposed, custody_only


@dataclass
class SocialLinks:
    """Vinculación de las organizaciones sociales (039-A) con el SRI y la SCVS.

    - ``by_ruc``: organización del SUIOS enlazada por RUC exacto y único (en el SUIOS) que existe
      como sociedad en el SRI o como compañía en la SCVS. Base ``ruc_suios``; si el SUIOS vigente
      no informa el RUC y el extracto SDH 2022 sí lo informa para el mismo código SUIOS, base
      ``ruc_sdh2022`` (identificadores oficiales exactos en ambos pasos).
    - El resto de organizaciones del SUIOS quedan como registros separados. Las coincidencias por
      denominación normalizada idéntica son solo candidatas y nunca se fusionan.
    """

    records: list[dict[str, Any]]
    sdh: dict[str, dict[str, Any]]
    by_ruc: dict[str, tuple[dict[str, Any], str]]
    linked_by_province: dict[str, int]
    summary: dict[str, Any]
    acts_by_key: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    shared_rucs: set[str] = field(default_factory=set)


def link_social_orgs(
    build_dir: Path,
    part: dict[str, Any],
    sri_rows: dict[str, dict[str, Any]],
    companies: list[dict[str, Any]],
) -> SocialLinks:
    records = read_jsonl(build_dir / "src" / "SUIOS" / "orgs.jsonl")
    sdh = (
        {r["code"]: r for r in read_jsonl(build_dir / "src" / "SDH-OS" / "orgs.jsonl")}
        if part.get("SDH-OS")
        else {}
    )
    acts = read_jsonl(build_dir / "src" / "SGDPN" / "acts.jsonl") if part.get("SGDPN") else []
    scvs_rucs = Counter(c["ruc"] for c in companies if c.get("ruc"))
    proposed: dict[str, tuple[str, str]] = {}  # código → (RUC, base)
    for r in records:
        if r["ruc"]:
            proposed[r["code"]] = (r["ruc"], "ruc_suios")
        elif (h := sdh.get(r["code"])) and h.get("ruc"):
            proposed[r["code"]] = (h["ruc"], "ruc_sdh2022")
    uses = Counter(ruc for ruc, _ in proposed.values())
    by_ruc: dict[str, tuple[dict[str, Any], str]] = {}
    stats: Counter[str] = Counter()
    linked_by_province: Counter[str] = Counter()
    for r in records:
        if r["code"] not in proposed:
            stats["without_ruc"] += 1
            continue
        ruc, basis = proposed[r["code"]]
        if uses[ruc] > 1:
            stats["ruc_shared_in_suios"] += 1  # ambiguo: no se enlaza
            continue
        if ruc in sri_rows or scvs_rucs.get(ruc) == 1:
            by_ruc[ruc] = (r, basis)
            stats[f"linked_{basis}"] += 1
            stats["linked_scvs"] += ruc in scvs_rucs
            stats["linked_sri"] += ruc in sri_rows
            if r["province"]:
                linked_by_province[r["province"]] += 1
        else:
            stats["ruc_not_found"] += 1
    acts_by_key: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for a in acts:
        acts_by_key[a["name_key"]].append(a)
    stats["sdh_codes_in_suios"] = sum(1 for r in records if r["code"] in sdh)
    stats["sdh_codes_not_in_suios"] = len(sdh.keys() - {r["code"] for r in records})
    return SocialLinks(
        records=records,
        sdh=sdh,
        by_ruc=by_ruc,
        linked_by_province=dict(linked_by_province),
        summary=dict(sorted(stats.items())),
        acts_by_key=dict(acts_by_key),
        shared_rucs={ruc for ruc, n in uses.items() if n > 1},
    )


def _social_detail(rec: dict[str, Any], links: SocialLinks, basis: str | None) -> dict[str, Any]:
    out: dict[str, Any] = {"suios": rec}
    if basis:
        out["suios_link"] = {
            "basis": basis,
            "ruc": rec["ruc"] or (links.sdh.get(rec["code"]) or {}).get("ruc"),
        }
    if (h := links.sdh.get(rec["code"])) is not None:
        out["suios_2022"] = {
            k: h.get(k)
            for k in (
                "ruc",
                "ruc_note",
                "institution",
                "classification",
                "scope",
                "purpose",
                "updated",
                "status",
                "status_label",
                "province",
                "canton",
            )
        }
    acts = links.acts_by_key.get(sx.name_key(rec["name"]), [])
    if acts:
        out["sgdpn_acts"] = [
            {k: a.get(k) for k in ("kind", "number", "date", "service", "province")} for a in acts[:10]
        ]
        out["sgdpn_acts_total"] = len(acts)
    return out


def _organizations(
    build_dir: Path,
    web: Path,
    s: dict[str, Any] | None,
    q: dict[str, Any] | None,
    exposed: list[str],
    sri_rows: dict[str, dict[str, Any]],
    companies: list[dict[str, Any]],
    links: SocialLinks | None,
    part: dict[str, Any],
) -> None:
    history = (
        {h["exp"]: h["years"] for h in read_jsonl(build_dir / "src" / "SCVS" / "history.jsonl")} if s else {}
    )
    index: list[list[Any]] = []
    shards: dict[str, dict[str, Any]] = defaultdict(dict)
    linked: set[str] = set()
    social_used: set[str] = set()
    institutions: list[str] = sorted({r["institution"] for r in links.records}) if links else []
    inst_ix = {name: i for i, name in enumerate(institutions)}

    def social_cols(rec: dict[str, Any] | None, basis: str | None) -> list[Any]:
        if rec is None:
            return [None, None, None, None]
        return [rec["type"], rec["status"], inst_ix.get(rec["institution"]), basis]

    def social_for(ruc: str | None) -> tuple[dict[str, Any] | None, str | None]:
        if not links or not ruc or ruc not in links.by_ruc:
            return None, None
        rec, basis = links.by_ruc[ruc]
        social_used.add(rec["code"])
        return rec, basis

    for c in companies:
        ident = f"E{c['exp']}"
        sri_rec = None
        if c.get("ruc") and not c.get("dup_ruc"):
            sri_rec = sri_rows.get(c["ruc"])
            if sri_rec:
                linked.add(c["ruc"])
        soc, basis = social_for(c.get("ruc") if not c.get("dup_ruc") else None)
        sources = "S" + ("R" if sri_rec else "") + ("O" if soc else "")
        index.append(
            [
                ident,
                c["name"],
                c.get("ruc"),
                c.get("province"),
                sri_rec["canton"] if sri_rec else None,
                c.get("section"),
                c.get("segment"),
                c.get("year"),
                c.get("ingresos_ventas"),
                c.get("employees"),
                sources,
                sri_rec["status"] if sri_rec else None,
                *(social_cols(soc, basis) if soc else ["mercantil", None, None, None]),
            ]
        )
        item: dict[str, Any] = {
            "scvs": {
                k: c.get(k)
                for k in (
                    "exp",
                    "ruc",
                    "name",
                    "type",
                    "province",
                    "year",
                    "segment",
                    "ciiu",
                    "section",
                    "employees",
                    "ingresos_ventas",
                    "utilidad_neta",
                    "utilidad_an_imp",
                    "activos",
                    "patrimonio",
                    "dup_ruc",
                )
            },
            "history": history.get(c["exp"], []),
            "sri": sri_rec,
        }
        if soc and links:
            item.update(_social_detail(soc, links, basis))
        shards[shard_of(ident)][ident] = item
    ambiguous = {c["ruc"] for c in companies if c.get("dup_ruc") and c.get("ruc")}
    for ruc, rec in sri_rows.items():
        if ruc in linked:
            continue
        ident = f"R{ruc}"
        section = rec["ciiu"][0] if rec.get("ciiu") and rec["ciiu"][0].isalpha() else None
        soc, basis = social_for(ruc)
        index.append(
            [
                ident,
                rec["name"],
                ruc,
                rec.get("province"),
                rec.get("canton"),
                section,
                None,
                None,
                None,
                None,
                "R" + ("O" if soc else ""),
                rec["status"],
                *(social_cols(soc, basis) if soc else ["no_determinado", None, None, None]),
            ]
        )
        item = {"sri": rec, "ambiguous_scvs_link": ruc in ambiguous}
        if soc and links:
            item.update(_social_detail(soc, links, basis))
        shards[shard_of(ident)][ident] = item

    candidates_total = 0
    if links:
        # Registros del SUIOS sin vinculación por RUC: entidades separadas. Coincidencias
        # candidatas por denominación normalizada idéntica (nunca se fusionan).
        by_name: dict[str, list[int]] = defaultdict(list)
        for i, row in enumerate(index):
            by_name[sx.name_key(str(row[1]))].append(i)
        homonyms = Counter(sx.name_key(r["name"]) for r in links.records)
        for rec in links.records:
            if rec["code"] in social_used:
                continue
            ident = f"O{rec['code']}"
            key = sx.name_key(rec["name"])
            found = [index[i] for i in by_name.get(key, [])]
            # Un RUC distinto en ambas fuentes demuestra que son entidades jurídicas diferentes.
            # Tampoco se propone una entidad ya enlazada por RUC con otra organización del SUIOS.
            found = [
                f for f in found if "O" not in str(f[10]) and not (rec["ruc"] and f[2] and f[2] != rec["ruc"])
            ]
            item = _social_detail(rec, links, None)
            item["homonyms_in_suios"] = homonyms[key] - 1
            if rec["ruc"]:
                item["suios_ruc_status"] = (
                    "shared_in_suios" if rec["ruc"] in links.shared_rucs else "not_found_in_sri_scvs"
                )
            if found:
                candidates_total += 1
                item["entity_candidates"] = [
                    {
                        "id": f[0],
                        "name": f[1],
                        "ruc": f[2],
                        "province": f[3],
                        "sources": f[10],
                        "same_province": bool(rec["province"] and f[3] == rec["province"]),
                    }
                    for f in found[:MAX_CANDIDATES]
                ]
                item["entity_candidates_total"] = len(found)
                for f in found[:MAX_CANDIDATES]:
                    target = shards[shard_of(str(f[0]))].get(str(f[0]))
                    if target is not None:
                        target.setdefault("suios_candidates", []).append(
                            {
                                "id": ident,
                                "name": rec["name"],
                                "code": rec["code"],
                                "province": rec["province"],
                                "status": rec["status"],
                            }
                        )
            index.append(
                [
                    ident,
                    rec["name"],
                    rec["ruc"],
                    rec["province"],
                    rec["canton"],
                    None,
                    None,
                    None,
                    None,
                    None,
                    "O",
                    None,
                    *social_cols(rec, "candidate" if found else None),
                ]
            )
            shards[shard_of(ident)][ident] = item
        # Marca de candidata también en las entidades SRI/SCVS que recibieron una propuesta.
        flagged = {
            ident for shard in shards.values() for ident, it in shard.items() if it.get("suios_candidates")
        }
        for row in index:
            if row[0] in flagged and row[15] is None:
                row[15] = "candidate"
        links.summary["suios_without_link_with_candidates"] = candidates_total
        links.summary["suios_separate_records"] = len(links.records) - len(social_used)
    # Orden alfabético sin signos iniciales (comillas, guiones), sin alterar el nombre mostrado.
    index.sort(key=lambda r: (fold(str(r[1])), r[0]))
    o = part.get("SUIOS")
    dump(
        web / "companies" / "index.json",
        {
            "format": FORMAT,
            "build": build_dir.name,
            "columns": list(INDEX_COLUMNS),
            "rows": index,
            "scvs_year": s["data"]["latest_year"] if s else None,
            "sri_version": q["data"]["version"] if q else None,
            "suios_version": o["data"]["version"] if o else None,
            "sdh_cut": "2022-08" if part.get("SDH-OS") else None,
            "institutions": institutions,
            "employees_warning": s["data"]["employees_warning"] if s else None,
            "segments": s["data"]["segments"] if s else {},
            "ciiu": s["data"]["ciiu"] if s else {},
        },
    )
    exposed.append("companies/index.json")
    for key in (f"{i:02x}" for i in range(SHARDS)):
        dump(
            web / "companies" / "detail" / f"{key}.json",
            {"format": FORMAT, "build": build_dir.name, "items": shards.get(key, {})},
        )
        exposed.append(f"companies/detail/{key}.json")


def _source_summary(code: str, ctx: Context, status: dict[str, dict[str, Any]]) -> dict[str, Any]:
    src = next(x for x in SOURCES if x.code == code)
    meta = source_meta(src)
    acq = ctx.manifests.get(code, {}).get("acquisition", {})
    files = acq.get("files", [])
    ok = [f for f in files if f.get("status") in OK_STATUSES]
    entry = status.get(code, {})
    proc = entry.get("processing") or {}
    return {
        **meta,
        "acquisition": {
            "run_at": acq.get("run_at"),
            "files": len(files),
            "valid_files": len(ok),
            "failed": [f.get("url") for f in files if f.get("status") == "failed"],
            "skipped_large": sum(1 for f in files if f.get("status") == "skipped_large"),
            "last_download": max((str(f.get("downloaded_at")) for f in ok), default=None),
            "server_last_modified": max((str(f.get("server_last_modified") or "") for f in ok), default=None)
            or None,
            "listing": [
                {
                    "name": f.get("name"),
                    "role": f.get("role"),
                    "size": f.get("size"),
                    "sha256": f.get("sha256"),
                    "downloaded_at": f.get("downloaded_at"),
                    "period": f.get("period"),
                }
                for f in ok
            ],
        },
        "processing": {
            "status": entry.get("status"),
            "period": proc.get("period"),
            "period_kind": proc.get("period_kind"),
            "period_status": proc.get("period_status"),
            "coverage": proc.get("coverage"),
            "records": proc.get("records"),
            "validation_status": (proc.get("validation") or {}).get("status"),
            "validation": proc.get("validation"),
            "schema_changed": entry.get("schema_changed"),
            "error": entry.get("error"),
        },
    }

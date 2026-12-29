"""Conjunto FICTICIO para el explorador visual del ranking (038). Nunca se publica.

Uso (desde research/ranking):
    python -m ranking_proto.export --out out/SYN-RANK-0.1.json [--dpa <custodia>/SYN-CAT-DPA2026.json]

Reutiliza el motor de ``indicators`` (Wilson, contracción, ``n_min`` y grupos frente a la
referencia) sobre las organizaciones y respuestas de ``synth``. Solo añade, con generadores
aleatorios propios, una ubicación y una composición por modalidad (V04) simuladas.

Territorio: con ``--dpa`` usa los códigos de provincia y cantón del catálogo DPA 2026 de la
carpeta de custodia, comprobado por su huella; el archivo resultante solo contiene códigos, nunca
nombres ni geometrías. Sin ``--dpa``, solo códigos de provincia (01 a 24) y ningún cantón.

Para el análisis neutrosófico futuro (no implementado) se conservan por separado, en cada
organización e indicador, las respuestas desfavorables (``k``), las favorables (``n - k``) y las
que quedan fuera del denominador (``excluded``: NS, PNR, OM, AB, NA y «todavía no me
correspondía»). La incertidumbre estadística es el intervalo. Ninguna se equipara con otra.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections.abc import Iterable, Mapping
from pathlib import Path

from .indicators import INDICATORS, Indicator, Tier, classify, shrink, wilson
from .synth import ACTIVITIES, organisations, responses

FORMAT = "THEMIS-RANK-PROTO v1"
VERSION = "SYN-RANK-0.1"
DPA_SHA256 = "64f4b6af317e7c13c62b4970a19ee739e58748e3a7b69da0e6b433192d358a9c"
PROVINCES = tuple(f"{n:02d}" for n in range(1, 25))
# Peso simulado de cada provincia en la muestra ficticia (no es un dato poblacional).
WEIGHTS = {"09": 9.0, "17": 9.0, "01": 3.0, "13": 3.0, "07": 2.0, "18": 2.0, "11": 2.0}
# Provincias sin ninguna organización simulada: ejercitan el estado «sin información».
EMPTY = frozenset({"14"})
SPARSE = frozenset({"20", "22", "16"})  # pocas organizaciones: territorio con datos insuficientes
MODALITIES = (
    "dependent_contract",
    "invoiced_services",
    "uninvoiced_services",
    "verbal_agreement",
    "paid_internship",
    "other",
)
TIER_CODE = {Tier.MORE: "more", Tier.INDISTINCT: "indistinct", Tier.LESS: "less"}


def load_cantons(path: Path) -> dict[str, list[str]]:
    """Cantones regulares por provincia del catálogo de custodia, solo si su huella es la anclada."""
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DPA_SHA256:
        raise SystemExit("El catálogo DPA no tiene la huella anclada.")
    doc = json.loads(data)
    if doc.get("format") != "THEMIS-DPA v1":
        raise SystemExit("Formato DPA inesperado.")
    out: dict[str, list[str]] = {p: [] for p in PROVINCES}
    for unit in doc["units"]:
        if unit["level"] == "canton" and unit["selectable"] and unit["parent"] in out:
            out[unit["parent"]].append(unit["code"])
    return out


def assign_territory(
    refs: list[str], cantons: Mapping[str, list[str]] | None, seed: int
) -> dict[str, tuple[str, str | None]]:
    rng = random.Random(seed)
    pool = [p for p in PROVINCES if p not in EMPTY and p not in SPARSE]
    weights = [WEIGHTS.get(p, 1.0) for p in pool]
    out: dict[str, tuple[str, str | None]] = {}
    sparse = sorted(SPARSE)
    for i, ref in enumerate(refs):
        # Las primeras organizaciones cubren las provincias escasas, una cada una.
        province = sparse[i] if i < len(sparse) else rng.choices(pool, weights)[0]
        options = (cantons or {}).get(province) or []
        # Las cabeceras (primer cantón) concentran más organizaciones simuladas.
        canton = (options[0] if rng.random() < 0.5 else rng.choice(options)) if options else None
        out[ref] = (province, canton)
    return out


def modality_mix(rng: random.Random, n: int) -> dict[str, int]:
    weights = [rng.uniform(0.2, 1.0) * w for w in (6, 2, 1, 1.5, 0.5, 0.3)]
    mix = dict.fromkeys(MODALITIES, 0)
    for code in rng.choices(MODALITIES, weights, k=n):
        mix[code] += 1
    return {k: v for k, v in mix.items() if v}


def tally(
    rows: Iterable[Mapping[str, object]], indicator: Indicator, key: str
) -> dict[str, tuple[int, int, int]]:
    """(desfavorables, válidas, fuera del denominador) por grupo."""
    out: dict[str, tuple[int, int, int]] = {}
    for row in rows:
        group = row.get(key)
        if group is None:
            continue
        k, n, x = out.get(str(group), (0, 0, 0))
        verdict = classify(indicator, row.get(indicator.variable))
        if verdict is None:
            out[str(group)] = (k, n, x + 1)
        else:
            out[str(group)] = (k + int(verdict), n + 1, x)
    return out


def estimate(k: int, n: int, ref: float, *, n_min: int, z: float, strength: float) -> object:
    if n < n_min:
        return None
    low, high = wilson(k, n, z)
    tier = Tier.MORE if low > ref else Tier.LESS if high < ref else Tier.INDISTINCT
    return {
        "p": round(k / n, 4),
        "adjusted": round(shrink(k, n, ref, strength), 4),
        "low": round(low, 4),
        "high": round(high, 4),
        "reference": round(ref, 4),
        "tier": TIER_CODE[tier],
    }


def build(
    *,
    seed: int,
    count: int,
    cantons: Mapping[str, list[str]] | None,
    n_min: int = 10,
    n_min_territory: int = 30,
    min_orgs_territory: int = 3,
    z: float = 1.96,
    strength: float = 10.0,
) -> dict[str, object]:
    orgs = organisations(count, seed)
    rows = responses(orgs, seed + 1)
    where = assign_territory([o.ref for o in orgs], cantons, seed + 2)
    for row in rows:
        province, canton = where[str(row["ORG"])]
        row["PROV"] = province
        row["CANT"] = canton
    rng = random.Random(seed + 3)
    per_org_rows: dict[str, int] = {}
    for row in rows:
        per_org_rows[str(row["ORG"])] = per_org_rows.get(str(row["ORG"]), 0) + 1

    org_count: dict[str, dict[str, int]] = {"province": {}, "canton": {}, "sector": {}}
    for org in orgs:
        province, canton = where[org.ref]
        for level, group in (("province", province), ("canton", canton), ("sector", org.activity)):
            if group is not None:
                org_count[level][group] = org_count[level].get(group, 0) + 1
    references: dict[str, object] = {}
    org_cells: dict[str, dict[str, object]] = {o.ref: {} for o in orgs}
    territory: dict[str, dict[str, dict[str, object]]] = {"province": {}, "canton": {}, "sector": {}}
    for ind in INDICATORS:
        per_org = tally(rows, ind, "ORG")
        k_all = sum(k for k, _, _ in per_org.values())
        n_all = sum(n for _, n, _ in per_org.values())
        overall = k_all / n_all if n_all else 0.0
        by_act = {a: (k / n if n else overall) for a, (k, n, _) in tally(rows, ind, "V20").items()}
        references[ind.code] = {
            "global": round(overall, 4),
            "activity": {a: round(v, 4) for a, v in sorted(by_act.items())},
        }
        for org in orgs:
            k, n, x = per_org.get(org.ref, (0, 0, 0))
            org_cells[org.ref][ind.code] = {
                "k": k,
                "n": n,
                "excluded": x,
                "global": estimate(k, n, overall, n_min=n_min, z=z, strength=strength),
                "activity": estimate(
                    k, n, by_act[org.activity], n_min=n_min, z=z, strength=strength
                ),
            }
        for level, key in (("province", "PROV"), ("canton", "CANT"), ("sector", "V20")):
            for group, (k, n, x) in tally(rows, ind, key).items():
                cell = territory[level].setdefault(group, {})
                # Con menos de `min_orgs_territory` organizaciones, el valor del territorio
                # revelaría el de una organización concreta: datos insuficientes.
                enough = org_count[level].get(group, 0) >= min_orgs_territory
                cell[ind.code] = {
                    "k": k,
                    "n": n,
                    "excluded": x,
                    "estimate": estimate(
                        k, n, overall, n_min=n_min_territory, z=z, strength=strength
                    )
                    if enough
                    else None,
                }

    def members(key: str) -> dict[str, dict[str, int]]:
        out: dict[str, dict[str, int]] = {}
        for row in rows:
            group = row.get(key)
            if group is None:
                continue
            entry = out.setdefault(str(group), {"responses": 0})
            entry["responses"] += 1
        for org in orgs:
            province, canton = where[org.ref]
            group = {"PROV": province, "CANT": canton, "V20": org.activity}[key]
            if group is not None:
                entry = out.setdefault(group, {"responses": 0})
                entry["organisations"] = entry.get("organisations", 0) + 1
        return out

    groups: dict[str, object] = {}
    for level, key in (("province", "PROV"), ("canton", "CANT"), ("sector", "V20")):
        sizes = members(key)
        groups[level] = {
            g: {**sizes[g], "indicators": territory[level][g]} for g in sorted(territory[level])
        }

    return {
        "format": FORMAT,
        "version": VERSION,
        "synthetic": True,
        "parameters": {
            "seed": seed,
            "organisations": count,
            "n_min": n_min,
            "n_min_territory": n_min_territory,
            "min_orgs_territory": min_orgs_territory,
            "z": z,
            "strength": strength,
            "dpa_sha256": DPA_SHA256 if cantons is not None else None,
            "method": "RANKING-METHODOLOGY-PROPOSAL §3–§5 (037)",
        },
        "indicators": [
            {"code": i.code, "label": i.label, "variable": i.variable} for i in INDICATORS
        ],
        "activities": list(ACTIVITIES),
        "references": references,
        "responses": len(rows),
        "organisations": [
            {
                "ref": o.ref,
                "name": o.name,
                "province": where[o.ref][0],
                "canton": where[o.ref][1],
                "activity": o.activity,
                "responses": per_org_rows.get(o.ref, 0),
                "modality": modality_mix(rng, per_org_rows.get(o.ref, 0)),
                "indicators": org_cells[o.ref],
            }
            for o in orgs
        ],
        "groups": groups,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=20261226)
    parser.add_argument("--orgs", type=int, default=180)
    parser.add_argument("--dpa", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    cantons = load_cantons(args.dpa) if args.dpa else None
    doc = build(seed=args.seed, count=args.orgs, cantons=cantons)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(doc, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    args.out.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

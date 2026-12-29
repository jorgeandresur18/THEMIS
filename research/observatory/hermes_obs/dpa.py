"""Catálogo DPA 2026 de la custodia (solo lectura, huella anclada) para asignar códigos.

Los nombres publicados por cada fuente se emparejan con el catálogo por nombre normalizado
exacto (sin tildes ni signos), dentro de la provincia. Lo que no empareja queda sin código:
nunca se infiere un territorio por parecido.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

from .parse import fold

DPA_SHA256 = "64f4b6af317e7c13c62b4970a19ee739e58748e3a7b69da0e6b433192d358a9c"

# Nombres publicados que difieren del catálogo solo en la forma (comprobados contra cdpa2026).
PROVINCE_ALIASES = {
    "santo domingo": "santo domingo de los tsachilas",
    "sto domingo de los tsachilas": "santo domingo de los tsachilas",
    "galapagos": "galapagos",
}


@dataclass(frozen=True)
class Dpa:
    provinces: dict[str, str]  # código → nombre
    cantons: dict[str, tuple[str, str]]  # código → (nombre, provincia)
    by_province_name: dict[str, str]
    by_canton_name: dict[tuple[str, str], str]

    def province_code(self, name: str) -> str | None:
        key = fold(name)
        return self.by_province_name.get(PROVINCE_ALIASES.get(key, key))

    def canton_code(self, province: str | None, name: str) -> str | None:
        if province is None:
            return None
        key = compact(name)
        key = CANTON_ALIASES.get((province, key), key)
        return self.by_canton_name.get((province, key))


def compact(name: str) -> str:
    """Nombre sin tildes, signos, espacios ni aclaraciones entre paréntesis.

    «ALFREDO BAQUERIZO MORENO (JUJÁN)» y «ALFREDO BAQUERIZO MORENO» comparten clave, igual que
    «RIOVERDE» y «RIO VERDE». No hay coincidencias aproximadas.
    """
    return fold(re.sub(r"\([^)]*\)", " ", name)).replace(" ", "")


# Formas abreviadas usadas por fuentes oficiales, cada una comprobada contra cdpa2026 dentro de
# su provincia. Un nombre que no esté aquí ni coincida exactamente queda sin código.
CANTON_ALIASES: dict[tuple[str, str], str] = {
    ("17", "quito"): "distritometropolitanodequito",
    ("22", "orellana"): "franciscodeorellana",
    ("09", "yaguachi"): "sanjacintodeyaguachi",
    ("09", "generalvillamil"): "playas",
    ("09", "generalvillamilplayas"): "playas",
}


def load(path: Path) -> Dpa:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DPA_SHA256:
        raise ValueError("El catálogo DPA no tiene la huella anclada.")
    doc = json.loads(data)
    if doc.get("format") != "THEMIS-DPA v1":
        raise ValueError("Formato DPA inesperado.")
    provinces: dict[str, str] = {}
    cantons: dict[str, tuple[str, str]] = {}
    for u in doc["units"]:
        if u["level"] == "province":
            provinces[u["code"]] = u["name"]
        elif u["level"] == "canton":
            cantons[u["code"]] = (u["name"], u["parent"])
    return Dpa(
        provinces=provinces,
        cantons=cantons,
        by_province_name={fold(n): c for c, n in provinces.items()},
        by_canton_name={(p, compact(n)): c for c, (n, p) in cantons.items()},
    )

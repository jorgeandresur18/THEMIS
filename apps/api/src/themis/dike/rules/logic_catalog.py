"""Packaged rule logic catalog (ADR-0005, SAD §5.1); hashes are computed here, never supplied.

Layout: ``catalog/<code slug>/v<major>_<minor>_<patch>.py``. Metadata is read with ``ast`` as
literals, so registering or verifying a version never imports or executes its code. A version's
digest covers its logic module and every declared dependency module.
"""

import ast
import json
import re
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from pathlib import Path
from typing import Any

from themis.dike.rules.manifests import (
    LogicReference,
    PolicyReference,
    RuleManifest,
)

REF = re.compile(r"[a-z0-9_]{1,40}\.v(0|[1-9][0-9]*)_(0|[1-9][0-9]*)_(0|[1-9][0-9]*)")
FIELDS = {
    "CODE",
    "VERSION",
    "DIMENSION",
    "VALID_FROM",
    "VALID_TO",
    "POLICY",
    "DEPENDENCIES",
    "REFERENCES",
}


class CatalogError(ValueError):
    """The packaged catalog does not contain a consistent, unaltered version."""


def slug(code: str) -> str:
    return code.lower().replace("-", "_")


def ref_for(code: str, version: str) -> str:
    return f"{slug(code)}.v{version.replace('.', '_')}"


@dataclass(frozen=True)
class Entry:
    ref: str
    metadata: dict[str, Any]

    @property
    def code(self) -> str:
        return str(self.metadata["CODE"])

    @property
    def version(self) -> str:
        return str(self.metadata["VERSION"])


class Catalog:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def path(self, ref: str) -> Path:
        if not REF.fullmatch(ref):
            raise CatalogError("Invalid logic reference")
        folder, module = ref.split(".")
        path = (self.root / folder / f"{module}.py").resolve()
        if path.parent.parent != self.root or not path.is_file():
            raise CatalogError("Logic not packaged")
        return path

    def source(self, ref: str) -> bytes:
        # Normalize checkout line endings so Windows and Linux produce the same digest.
        return self.path(ref).read_bytes().replace(b"\r\n", b"\n")

    def digest(self, ref: str) -> str:
        return sha256(self.source(ref)).hexdigest()

    def entry(self, code: str, version: str) -> Entry:
        ref = ref_for(code, version)
        tree = ast.parse(self.source(ref))
        metadata: dict[str, Any] = {}
        for node in tree.body:
            if (
                isinstance(node, ast.Assign)
                and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id in FIELDS
            ):
                metadata[node.targets[0].id] = ast.literal_eval(node.value)
        if set(metadata) != FIELDS or (metadata["CODE"], metadata["VERSION"]) != (code, version):
            raise CatalogError("Incomplete or mismatched catalog metadata")
        if not all(isinstance(dep, str) and REF.fullmatch(dep) for dep in metadata["DEPENDENCIES"]):
            raise CatalogError("Invalid dependency reference")
        return Entry(ref, metadata)

    def entries(self) -> list[Entry]:
        found = []
        for path in sorted(self.root.glob("*/v*_*_*.py")):
            if path.parent.name.startswith("_"):
                continue  # shared dependency modules (e.g. _shared/v1_0_0.py), not rules
            code = path.parent.name.upper().replace("_", "-")
            version = path.stem[1:].replace("_", ".")
            found.append(self.entry(code, version))
        return found

    def manifest(self, entry: Entry, policy_sha256: str) -> RuleManifest:
        meta = entry.metadata
        policy_code, policy_version = meta["POLICY"]
        return RuleManifest(
            code=entry.code,
            version=entry.version,
            dimension=meta["DIMENSION"],
            valid_from=date.fromisoformat(meta["VALID_FROM"]),
            valid_to=date.fromisoformat(meta["VALID_TO"]) if meta["VALID_TO"] else None,
            policy=PolicyReference(code=policy_code, version=policy_version, sha256=policy_sha256),
            logic=LogicReference(ref=entry.ref, sha256=self.digest(entry.ref)),
            dependencies={dep: self.digest(dep) for dep in meta["DEPENDENCIES"]},
            references=meta["REFERENCES"],
        )

    def matches(self, rule: RuleManifest) -> bool:
        """True only if the packaged code still has exactly the registered content."""
        try:
            entry = self.entry(rule.code, rule.version)
            if rule.logic is None or rule.logic.ref != entry.ref:
                return False
            expected = {entry.ref: rule.logic.sha256, **rule.dependencies}
            declared = {entry.ref, *entry.metadata["DEPENDENCIES"]}
            return set(expected) == declared and all(
                self.digest(ref) == digest for ref, digest in expected.items()
            )
        except (CatalogError, OSError, SyntaxError, ValueError):
            return False

    def lock(self) -> dict[str, str]:
        """Composite digest per published version, comparable with the committed LOCK.json."""
        locked = {}
        for entry in self.entries():
            parts = {ref: self.digest(ref) for ref in (entry.ref, *entry.metadata["DEPENDENCIES"])}
            payload = json.dumps(parts, sort_keys=True, separators=(",", ":")).encode()
            locked[f"{entry.code}@{entry.version}"] = sha256(payload).hexdigest()
        return locked

    def verify_lock(self) -> None:
        stored = json.loads((self.root / "LOCK.json").read_text(encoding="utf-8"))
        if stored != self.lock():
            raise CatalogError("Packaged rule logic differs from LOCK.json")


PACKAGED = Catalog(Path(__file__).parent / "catalog")

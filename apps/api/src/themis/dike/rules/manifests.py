"""Closed manifests describe trusted local artifacts; they never load code."""

import json
from datetime import date
from hashlib import sha256
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, TypeAdapter, model_validator

HexDigest = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
Version = Annotated[str, StringConstraints(pattern=r"^(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){2}$")]
RuleCode = Annotated[str, StringConstraints(pattern=r"^(AFF-001|SYN-[A-Z0-9-]{1,32})$")]
ArtifactRef = Annotated[str, StringConstraints(pattern=r"^[a-zA-Z0-9._/-]{1,128}$")]


class ClosedModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Versioned(ClosedModel):
    format: Literal[1] = 1
    version: Version
    scope: Literal["synthetic"] = "synthetic"
    valid_from: date
    valid_to: date | None

    @model_validator(mode="after")
    def check_period(self) -> Self:
        if self.valid_to is not None and self.valid_to <= self.valid_from:
            raise ValueError("Empty or reversed validity")
        return self


class PolicyParameters(ClosedModel):
    retrospective: Literal["deny_later", "explicit_source"]
    allow_unknown_declaration: bool


class PolicyManifest(Versioned):
    kind: Literal["policy"] = "policy"
    code: Literal["SYN-AFFILIATION"] = "SYN-AFFILIATION"
    catalog: dict[Literal["SYN-REL-A", "SYN-REL-B", "SYN-REL-C"], HexDigest]
    procedures: tuple[Literal["SYN-MANIFEST"]]
    purposes: tuple[Literal["affiliation_support"]]
    parameters: PolicyParameters

    @property
    def check_key(self) -> str:
        return f"{self.code}-{self.version}"


class PolicyReference(ClosedModel):
    code: Literal["SYN-AFFILIATION"]
    version: Version
    sha256: HexDigest


class LogicReference(ClosedModel):
    ref: ArtifactRef
    sha256: HexDigest


class RuleManifest(Versioned):
    kind: Literal["rule"] = "rule"
    code: RuleCode
    dimension: Literal["D1", "D2", "D3", "D4"]
    engine: Literal["dike-rules/1"] = "dike-rules/1"
    jurisdiction: Literal["EC"] = "EC"
    maturity: Literal["experimental"] = "experimental"
    policy: PolicyReference
    logic: LogicReference | None
    dependencies: dict[ArtifactRef, HexDigest]
    references: dict[
        Literal["acceptance:R2", "approval:OBS-01+OBS-02", "controls:R2", "spec:R2"], HexDigest
    ]


Manifest = Annotated[RuleManifest | PolicyManifest, Field(discriminator="kind")]
MANIFEST = TypeAdapter(Manifest)


def canonical(manifest: RuleManifest | PolicyManifest) -> bytes:
    return json.dumps(
        manifest.model_dump(mode="json"),
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def verified(payload: bytes, digest: bytes) -> RuleManifest | PolicyManifest:
    if sha256(payload).digest() != digest:
        raise ValueError("Manifest digest mismatch")
    manifest = MANIFEST.validate_json(payload)
    if canonical(manifest) != payload:
        raise ValueError("Noncanonical manifest")
    return manifest

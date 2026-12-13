from __future__ import annotations

import importlib
import json
import os
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from typing import Literal
from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationError

Kind = Literal["case", "user"]
Phase = Literal["open", "backup", "restore"]
GENESIS = "0" * 64


class Unavailable(Exception):
    """The lifecycle checkpoint cannot be trusted."""


class Busy(Unavailable):
    """Another operation holds the lifecycle gate."""


class Marker(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    sequence: int
    kind: Kind
    target: UUID
    requested_at: AwareDatetime
    previous: str
    digest: str


class Journal(BaseModel):
    model_config = ConfigDict(extra="forbid")
    profile: Literal["dev", "demo"]
    identity: UUID
    epoch: UUID
    phase: Phase = "open"
    restore: Backup | None = None
    entries: list[Marker] = Field(default_factory=list)

    @property
    def head(self) -> str:
        return self.entries[-1].digest if self.entries else GENESIS

    def prefix(self, sequence: int, digest: str) -> bool:
        return 0 <= sequence <= len(self.entries) and digest == (
            self.entries[sequence - 1].digest if sequence else GENESIS
        )


class Backup(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    profile: Literal["dev", "demo"]
    identity: UUID
    epoch: UUID
    sequence: int = Field(ge=0)
    digest: str = Field(pattern=r"^[0-9a-f]{64}$")
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    created_at: AwareDatetime


def digest_json(value: object) -> str:
    data = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("ascii")
    return sha256(data).hexdigest()


class Store:
    def __init__(self, directory: Path, profile: Literal["dev", "demo"]) -> None:
        self.directory = directory
        self.profile = profile
        self.file = directory / "journal.json"

    @contextmanager
    def lock(self, *, exclusive: bool, blocking: bool = True) -> Iterator[None]:
        # The deployed filesystem is a Linux Docker volume; native tests can still import the app.
        flock = importlib.import_module("fcntl")
        try:
            descriptor = os.open(
                self.directory / "gate.lock",
                os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0),
                0o600,
            )
        except OSError as error:
            raise Unavailable from error
        try:
            flags = flock.LOCK_EX if exclusive else flock.LOCK_SH
            try:
                flock.flock(descriptor, flags if blocking else flags | flock.LOCK_NB)
            except BlockingIOError as error:
                raise Busy from error
            except OSError as error:
                raise Unavailable from error
            yield
        finally:
            os.close(descriptor)

    def read(self) -> Journal:
        try:
            envelope = json.loads(self.file.read_bytes())
            payload = envelope["journal"]
            if envelope["sha256"] != digest_json(payload):
                raise Unavailable
            journal = Journal.model_validate(payload)
        except (OSError, ValueError, TypeError, KeyError, ValidationError) as error:
            raise Unavailable from error
        if journal.profile != self.profile:
            raise Unavailable
        previous = GENESIS
        seen: set[tuple[Kind, UUID]] = set()
        for index, entry in enumerate(journal.entries, start=1):
            key = (entry.kind, entry.target)
            expected = digest_json(entry.model_dump(mode="json", exclude={"digest"}))
            if (
                entry.sequence != index
                or entry.previous != previous
                or entry.digest != expected
                or key in seen
            ):
                raise Unavailable
            seen.add(key)
            previous = entry.digest
        return journal

    def write(self, journal: Journal) -> None:
        payload = journal.model_dump(mode="json")
        envelope = {"journal": payload, "sha256": digest_json(payload)}
        temporary: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.directory, delete=False) as file:
                temporary = Path(file.name)
                file.write(json.dumps(envelope, sort_keys=True).encode("ascii"))
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, self.file)
            temporary = None
            descriptor = os.open(self.directory, getattr(os, "O_DIRECTORY", 0))
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
        except OSError as error:
            raise Unavailable from error
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def initialize(self) -> Journal:
        journal = Journal(profile=self.profile, identity=uuid4(), epoch=uuid4())
        self.write(journal)
        return journal

    def append(self, journal: Journal, kind: Kind, target: UUID, at: datetime) -> Marker:
        if journal.phase != "open":
            raise Unavailable
        for entry in journal.entries:
            if (entry.kind, entry.target) == (kind, target):
                return entry
        entry = Marker(
            sequence=len(journal.entries) + 1,
            kind=kind,
            target=target,
            requested_at=at,
            previous=journal.head,
            digest="",
        )
        entry = entry.model_copy(
            update={"digest": digest_json(entry.model_dump(mode="json", exclude={"digest"}))}
        )
        journal.entries.append(entry)
        self.write(journal)
        return entry

"""Server health and backup state for the private panel (053). Standard library only.

Reads metadata, never content: names, sizes and dates of the encrypted backups; the number of
entries of the withdrawal journal and how many intents are still open; disk, memory, load and
uptime of the host as the container sees them; whether the API answers its health check.
"""

from __future__ import annotations

import json
import os
import shutil
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

# A daily backup older than this is flagged.
BACKUP_STALE_HOURS = 26


@dataclass(frozen=True)
class Backup:
    name: str
    size: int
    modified: datetime


@dataclass(frozen=True)
class JournalState:
    present: bool
    entries: int
    open_intents: int


@dataclass(frozen=True)
class Host:
    disk_used: int | None
    disk_total: int | None
    memory_total: int | None
    memory_available: int | None
    load: tuple[float, float, float] | None
    uptime_hours: float | None


def backups(folder: Path, limit: int = 10) -> list[Backup]:
    """Encrypted files of the backups folder, newest first (``*.gpg`` only)."""
    try:
        found = [
            Backup(p.name, p.stat().st_size, datetime.fromtimestamp(p.stat().st_mtime, UTC))
            for p in folder.glob("*.gpg")
            if p.is_file()
        ]
    except OSError:
        return []
    return sorted(found, key=lambda b: b.modified, reverse=True)[:limit]


def stale(found: list[Backup], now: datetime) -> bool:
    dumps = [b for b in found if ".dump." in b.name or b.name.endswith(".dump.gpg")]
    latest = max((b.modified for b in dumps or found), default=None)
    return latest is None or (now - latest).total_seconds() > BACKUP_STALE_HOURS * 3600


def journal(path: Path) -> JournalState:
    """Counts of the withdrawal journal (ADR-0026): entries and intents without ``applied``."""
    try:
        lines = path.read_bytes().splitlines()
    except OSError:
        return JournalState(False, 0, 0)
    intents: set[object] = set()
    applied: set[object] = set()
    entries = 0
    for line in lines:
        if not line.strip():
            continue
        entries += 1
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            target = applied if row.get("state") == "applied" else intents
            target.add(row.get("response_digest"))
    return JournalState(True, entries, len(intents - applied))


def host(folder: Path) -> Host:
    used: int | None = None
    total: int | None = None
    try:
        usage = shutil.disk_usage(folder)
        used, total = usage.used, usage.total
    except OSError:
        pass
    memory: dict[str, int] = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            key, _, value = line.partition(":")
            if key in ("MemTotal", "MemAvailable"):
                memory[key] = int(value.split()[0]) * 1024
    except (OSError, ValueError, IndexError):
        pass
    try:
        load: tuple[float, float, float] | None = os.getloadavg()
    except OSError:
        load = None
    try:
        uptime: float | None = float(Path("/proc/uptime").read_text().split()[0]) / 3600
    except (OSError, ValueError, IndexError):
        uptime = None
    return Host(used, total, memory.get("MemTotal"), memory.get("MemAvailable"), load, uptime)


@dataclass(frozen=True)
class BackupEvidence:
    """What the folder proves about one backup (058): never more than the files show."""

    digest: bool  # ``<file>.sha256`` written by ``backup.sh`` when it was generated
    restore_checked: datetime | None  # ``<file>.restore-check`` left by a successful check
    restored_responses: int | None


def evidence(folder: Path, name: str) -> BackupEvidence:
    """Reads the two small side files of a backup; the encrypted file itself is never opened."""
    if "/" in name or "\\" in name or name.startswith("."):
        return BackupEvidence(False, None, None)
    digest = (folder / f"{name}.sha256").is_file()
    checked: datetime | None = None
    responses: int | None = None
    try:
        raw = (folder / f"{name}.restore-check").read_text(encoding="utf-8")[:512]
        row = json.loads(raw)
        if isinstance(row, dict):
            checked = datetime.fromisoformat(str(row["checked_at"]).replace("Z", "+00:00"))
            if checked.tzinfo is None:
                checked = checked.replace(tzinfo=UTC)
            value = row.get("responses")
            responses = value if isinstance(value, int) and value >= 0 else None
    except (OSError, ValueError, KeyError, TypeError):
        checked, responses = None, None
    return BackupEvidence(digest, checked, responses)


def last_start(state: Path) -> datetime | None:
    """Time of the last ``up.sh start`` (the file ``last-start`` that it leaves in the state)."""
    try:
        raw = (state / "last-start").read_text(encoding="utf-8").strip()[:64]
        when = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except (OSError, ValueError):
        return None
    return when if when.tzinfo else when.replace(tzinfo=UTC)


def booted(found: Host, now: datetime) -> datetime | None:
    if found.uptime_hours is None:
        return None
    return now - timedelta(hours=found.uptime_hours)


def api_healthy(url: str) -> bool:
    try:
        with urlopen(Request(url, headers={"Host": "api"}), timeout=2) as response:  # noqa: S310
            return bool(response.status == 200)
    except (URLError, OSError, ValueError):
        return False

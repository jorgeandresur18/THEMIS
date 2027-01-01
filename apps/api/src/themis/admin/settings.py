"""Configuration of the private research panel (053, ADR-0035, Proposed).

The panel is a process of its own (``python -m themis.admin``), never the shared API process:
- domain A, only for the existing accounts, sessions and audit (role ``research_admin``);
- the scientific cluster, read only, with ``research_monitor`` (aggregate functions only, r0011
  and r0012);
- read-only folders: encrypted backups (names, sizes and dates only), the withdrawal journal
  (counts only) and, optionally, the DPA 2026 and CIUO 08 custody files (names);
- 056: one writable public folder, where it leaves the daily follow-up of R1 (rounded counts).

Its port is published only on 127.0.0.1 of the server (compose.admin.yaml): it is reached through
an SSH tunnel, never through Caddy, which answers 404 to /admin.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from themis.core.config import Settings
from themis.research.domain.profile import DatasetProfile, profile_for_mode

READ_CREDENTIAL = "RESEARCH_DB_MONITOR_PASSWORD"
ROLE = "research_admin"


@dataclass(frozen=True)
class AdminSettings:
    domain_a: Settings
    profile: DatasetProfile
    research_password: str = field(repr=False)
    port: int
    backups: Path
    journal: Path
    state: Path
    names: Path | None
    api_health: str = "http://api:8000/v1/health"
    # 056: optional CIUO 08 custody file (names of the occupation groups) and the public folder
    # where the panel leaves the daily follow-up of R1 that the public web reads.
    occupations: Path | None = None
    public: Path | None = None

    @property
    def origins(self) -> frozenset[str]:
        return frozenset({f"http://127.0.0.1:{self.port}", f"http://localhost:{self.port}"})

    @classmethod
    def load(cls, environ: Mapping[str, str] = os.environ) -> AdminSettings:
        profile = profile_for_mode(environ.get("RESEARCH_ADMIN_MODE"))
        password = environ.get(READ_CREDENTIAL, "")
        port = int(environ.get("THEMIS_ADMIN_PORT", "13270"))
        if profile is None or not password or not 1024 <= port <= 65535:
            raise ValueError("Configuración del panel incompleta")
        names = environ.get("THEMIS_ADMIN_NAMES", "")
        occupations = environ.get("THEMIS_ADMIN_OCCUPATIONS", "")
        public = environ.get("THEMIS_ADMIN_PUBLIC", "")
        return cls(
            occupations=Path(occupations) if occupations else None,
            public=Path(public) if public else None,
            domain_a=Settings.load("themis_app", environ),
            profile=profile,
            research_password=password,
            port=port,
            backups=Path(environ.get("THEMIS_ADMIN_BACKUPS", "/backups")),
            journal=Path(environ.get("THEMIS_ADMIN_JOURNAL", "/journal/journal.jsonl")),
            state=Path(environ.get("THEMIS_ADMIN_STATE", "/state")),
            names=Path(names) if names else None,
        )

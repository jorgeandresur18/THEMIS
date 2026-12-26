"""Configure and open the synthetic campaign served by the HER-06 form (channel A).

Runs in a disposable scientific project through the ``form`` profile. Uses the operational
roles only (operator requests and applies, approver approves; ADR-0021 §7.2). The campaign
code comes from RESEARCH_FORM_CAMPAIGN and must be synthetic. Synthetic data only.

HER-10b: with RESEARCH_FORM_INSTRUMENT set to the synthetic S1 version, the campaign uses that
version and, while still a draft, registers the selector snapshot named by
RESEARCH_FORM_SELECTOR (its code, its declared format and the SHA-256 of its bytes; never its
content). ADR-0030 (028): an H11 code is accepted only with RESEARCH_FORM_H11_ACT; the file
comes from /research/selector-h11 (custody folder, read-only). The database refuses a format it
does not know, so the campaign does not open (AC28-40). The file is read as bytes only: this
script does not import HERMES (AC28-26).
"""

from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path
from typing import Any

import psycopg

from themis.research.domain.instrument import INSTRUMENT_VERSION, S1_INSTRUMENTS

SELECTORS = Path("/research/selector")
# ADR-0030 (028): the H11 snapshot of real organisations, mounted read-only from the custody
# folder outside the repository; only with the act that authorises it.
SELECTORS_H11 = Path("/research/selector-h11")
ACT = re.compile(r"[A-Z0-9][A-Z0-9.-]{1,31}")
FORMAT = re.compile(rb'"format":"([^"]{1,32})"')

REASON = "SYN-REASON-her06-form"


def sql(role: str, statement: str, *args: object) -> list[tuple[Any, ...]]:
    with (
        psycopg.connect(
            host="research-db",
            dbname="themis_research_test",
            user=f"research_{role}",
            password=os.environ[f"RESEARCH_DB_{role.upper()}_PASSWORD"],
        ) as connection,
        connection.cursor() as cursor,
    ):
        cursor.execute(statement, args)
        return cursor.fetchall() if cursor.description else []


def fingerprint_and_format(path: Path) -> tuple[str, str]:
    """SHA-256 of the bytes, streamed, and the declared format read from the end of the file:
    the keys are sorted, so ``format`` follows ``entries`` (145 MB for H11) and is never
    parsed with the whole document. The database refuses a format it does not know."""
    digest = hashlib.sha256()
    tail = b""
    with path.open("rb") as handle:
        while chunk := handle.read(1 << 20):
            digest.update(chunk)
            tail = (tail + chunk)[-65536:]
    found = FORMAT.findall(tail)
    return digest.hexdigest(), found[-1].decode() if found else ""


def main() -> int:
    campaign = os.environ.get("RESEARCH_FORM_CAMPAIGN", "")
    if os.environ.get("RESEARCH_INTEGRATION_MODE") != "synthetic_test" or not re.fullmatch(
        r"SYN-CAMP-[A-Za-z0-9][A-Za-z0-9._-]{0,63}", campaign
    ):
        print("synthetic campaign and mode required", file=sys.stderr)
        return 2
    instrument = os.environ.get("RESEARCH_FORM_INSTRUMENT", INSTRUMENT_VERSION)
    selector = os.environ.get("RESEARCH_FORM_SELECTOR", "")
    # 029: S1 v0.2 (DPA 2026 catalogue) pins a snapshot exactly like S1 v0.1.
    if instrument not in (INSTRUMENT_VERSION, *S1_INSTRUMENTS) or (
        (instrument in S1_INSTRUMENTS) != bool(selector)
    ):
        print("S1 requires exactly one selector snapshot", file=sys.stderr)
        return 2
    day = sql("operator", "SELECT (clock_timestamp() AT TIME ZONE 'America/Guayaquil')::date")
    sql(
        "operator",
        "SELECT admission.configure_campaign(%s,%s,%s::instrument.synthetic_code[])",
        campaign,
        day[0][0],
        [instrument],
    )
    if selector:
        h11 = re.fullmatch(r"H11-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+", selector)
        if h11 and not ACT.fullmatch(os.environ.get("RESEARCH_FORM_H11_ACT", "")):
            print("an H11 selector requires the act of ADR-0030", file=sys.stderr)
            return 2
        if not h11 and not re.fullmatch(r"SYN-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+", selector):
            print("synthetic or H11 selector code required", file=sys.stderr)
            return 2
        folder = SELECTORS_H11 if h11 else SELECTORS
        digest, declared = fingerprint_and_format(folder / f"{selector}.json")
        sql(
            "operator",
            "SELECT admission.register_selector(%s,%s,%s,%s)",
            campaign,
            selector,
            declared,
            digest,
        )
    sql("operator", "SELECT admission.request_transition(%s,%s,%s)", campaign, "opening", REASON)
    sql("approver", "SELECT admission.approve_transition(%s,%s,%s)", campaign, "opening", REASON)
    sql("operator", "SELECT admission.apply_transition(%s,%s,%s)", campaign, "opening", REASON)
    print("campaign opened")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

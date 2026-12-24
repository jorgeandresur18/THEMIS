"""Configure and open the synthetic campaign served by the HER-06 form (channel A).

Runs in a disposable scientific project through the ``form`` profile. Uses the operational
roles only (operator requests and applies, approver approves; ADR-0021 §7.2). The campaign
code comes from RESEARCH_FORM_CAMPAIGN and must be synthetic. Synthetic data only.

HER-10b: with RESEARCH_FORM_INSTRUMENT set to the synthetic S1 version, the campaign uses that
version and, while still a draft, registers the selector snapshot named by
RESEARCH_FORM_SELECTOR (its code, its declared format and the SHA-256 of its bytes; never its
content). The database refuses a format it does not know, so the campaign does not open
(AC28-40). The file is read as bytes only: this script does not import HERMES (AC28-26).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import psycopg

from themis.research.domain.instrument import INSTRUMENT_VERSION, S1_INSTRUMENT_VERSION

SELECTORS = Path("/research/selector")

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


def main() -> int:
    campaign = os.environ.get("RESEARCH_FORM_CAMPAIGN", "")
    if os.environ.get("RESEARCH_INTEGRATION_MODE") != "synthetic_test" or not re.fullmatch(
        r"SYN-CAMP-[A-Za-z0-9][A-Za-z0-9._-]{0,63}", campaign
    ):
        print("synthetic campaign and mode required", file=sys.stderr)
        return 2
    instrument = os.environ.get("RESEARCH_FORM_INSTRUMENT", INSTRUMENT_VERSION)
    selector = os.environ.get("RESEARCH_FORM_SELECTOR", "")
    if instrument not in (INSTRUMENT_VERSION, S1_INSTRUMENT_VERSION) or (
        (instrument == S1_INSTRUMENT_VERSION) != bool(selector)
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
        if not re.fullmatch(r"SYN-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+", selector):
            print("synthetic selector code required", file=sys.stderr)
            return 2
        content = (SELECTORS / f"{selector}.json").read_bytes()
        declared = json.loads(content).get("format")
        sql(
            "operator",
            "SELECT admission.register_selector(%s,%s,%s,%s)",
            campaign,
            selector,
            declared if isinstance(declared, str) else "",
            hashlib.sha256(content).hexdigest(),
        )
    sql("operator", "SELECT admission.request_transition(%s,%s,%s)", campaign, "opening", REASON)
    sql("approver", "SELECT admission.approve_transition(%s,%s,%s)", campaign, "opening", REASON)
    sql("operator", "SELECT admission.apply_transition(%s,%s,%s)", campaign, "opening", REASON)
    print("campaign opened")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

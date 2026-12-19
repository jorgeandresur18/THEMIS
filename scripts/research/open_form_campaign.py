"""Configure and open the synthetic campaign served by the HER-06 form (channel A).

Runs in a disposable scientific project through the ``form`` profile. Uses the operational
roles only (operator requests and applies, approver approves; ADR-0021 §7.2). The campaign
code comes from RESEARCH_FORM_CAMPAIGN and must be synthetic. Synthetic data only.
"""

from __future__ import annotations

import os
import re
import sys
from typing import Any

import psycopg

from themis.research.domain.instrument import INSTRUMENT_VERSION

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
    day = sql("operator", "SELECT (clock_timestamp() AT TIME ZONE 'America/Guayaquil')::date")
    sql(
        "operator",
        "SELECT admission.configure_campaign(%s,%s,%s::instrument.synthetic_code[])",
        campaign,
        day[0][0],
        [INSTRUMENT_VERSION],
    )
    sql("operator", "SELECT admission.request_transition(%s,%s,%s)", campaign, "opening", REASON)
    sql("approver", "SELECT admission.approve_transition(%s,%s,%s)", campaign, "opening", REASON)
    sql("operator", "SELECT admission.apply_transition(%s,%s,%s)", campaign, "opening", REASON)
    print("campaign opened")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

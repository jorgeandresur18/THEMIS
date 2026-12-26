"""Campaign of a REAL dataset profile (ADR-0033, Proposed): one step and one role per call.

Runs in the one-shot service ``research-real-campaign`` (scripts/research/compose.real.yaml),
only with RESEARCH_CAMPAIGN_MODE ``real_check`` (disposable verification, fabricated answers) or
``real_r1`` (real cluster). Each step connects with the single role it needs, whose password is
RESEARCH_CAMPAIGN_PASSWORD; no step holds two roles, so the separation of duties of ADR-0021
§7.2 holds between people:

    configure        research_operator  draft campaign with its version and the H11 snapshot
    authorize        research_approver  records the R1 authorisation act of the owner
    request-opening  research_operator
    approve-opening  research_approver
    apply-opening    research_operator  the database refuses it without the authorisation

The snapshot is read as bytes only (SHA-256 and declared format; never its content). Prints the
outcome of the step only: never answers, codes, keys or digests. Exit status: 0 done; 1 refused;
2 misuse.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys
from pathlib import Path
from typing import Any

import psycopg

from themis.research.domain.profile import profile_for_mode

SELECTORS_H11 = Path("/research/selector-h11")
H11 = re.compile(r"H11-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+", re.ASCII)
ACT = re.compile(r"[A-Z0-9][A-Z0-9.-]{2,63}", re.ASCII)
FORMAT = re.compile(rb'"format":"([^"]{1,32})"')
ROLES = {
    "configure": "operator",
    "authorize": "approver",
    "request-opening": "operator",
    "approve-opening": "approver",
    "apply-opening": "operator",
}


def fingerprint_and_format(path: Path) -> tuple[str, str]:
    """SHA-256 of the bytes, streamed, and the declared format read from the end of the file."""
    digest = hashlib.sha256()
    tail = b""
    with path.open("rb") as handle:
        while chunk := handle.read(1 << 20):
            digest.update(chunk)
            tail = (tail + chunk)[-65536:]
    found = FORMAT.findall(tail)
    return digest.hexdigest(), found[-1].decode() if found else ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=tuple(ROLES))
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--instrument")
    parser.add_argument("--selector")
    parser.add_argument("--act")
    args = parser.parse_args()
    profile = profile_for_mode(os.environ.get("RESEARCH_CAMPAIGN_MODE"))
    if profile is None or not profile.real:
        print("real profile required (real_check or real_r1)", file=sys.stderr)
        return 2
    if not profile.campaign.fullmatch(args.campaign):
        print(f"campaign code must start with {profile.code_prefix}CAMP-", file=sys.stderr)
        return 2
    reason = f"{profile.code_prefix}REASON-r1-opening"
    password = os.environ.get("RESEARCH_CAMPAIGN_PASSWORD", "")
    if not password:
        print("password of the role of this step required", file=sys.stderr)
        return 2

    def sql(statement: str, *values: object) -> list[tuple[Any, ...]]:
        with (
            psycopg.connect(
                host="research-db",
                dbname=profile.database,
                user=f"research_{ROLES[args.step]}",
                password=password,
            ) as connection,
            connection.cursor() as cursor,
        ):
            cursor.execute(
                "SELECT kind, purpose, database FROM instrument.dataset_profile()"
            )
            if cursor.fetchone() != (profile.kind, profile.purpose, profile.database):
                raise RuntimeError("dataset profile of the cluster does not match")
            cursor.execute(statement, values)
            return cursor.fetchall() if cursor.description else []

    try:
        if args.step == "configure":
            instrument, selector = args.instrument or "", args.selector or ""
            if not profile.is_code(instrument) or not H11.fullmatch(selector):
                print("a version of this profile and an H11 snapshot are required", file=sys.stderr)
                return 2
            if not ACT.fullmatch(os.environ.get("RESEARCH_FORM_H11_ACT", "")):
                print("an H11 snapshot requires the act of ADR-0030", file=sys.stderr)
                return 2
            digest, declared = fingerprint_and_format(SELECTORS_H11 / f"{selector}.json")
            day = sql("SELECT (clock_timestamp() AT TIME ZONE 'America/Guayaquil')::date")[0][0]
            sql(
                "SELECT admission.configure_campaign(%s,%s,%s::instrument.synthetic_code[])",
                args.campaign,
                day,
                [instrument],
            )
            sql(
                "SELECT admission.register_selector(%s,%s,%s,%s)",
                args.campaign,
                selector,
                declared,
                digest,
            )
            print("campaign configured as draft")
        elif args.step == "authorize":
            if not ACT.fullmatch(args.act or ""):
                print("the code of the owner's R1 authorisation act is required", file=sys.stderr)
                return 2
            sql("SELECT admission.authorize_real_campaign(%s,%s)", args.campaign, args.act)
            print("R1 authorisation recorded")
        else:
            function = {
                "request-opening": "request_transition",
                "approve-opening": "approve_transition",
                "apply-opening": "apply_transition",
            }[args.step]
            sql(f"SELECT admission.{function}(%s,%s,%s)", args.campaign, "opening", reason)
            print({"request-opening": "opening requested", "approve-opening": "opening approved",
                   "apply-opening": "campaign opened"}[args.step])
    except (psycopg.Error, RuntimeError, OSError) as error:
        # Only the class and the first line of the server message: never parameters or rows.
        first = str(error).splitlines()[0] if str(error) else ""
        print(f"refused: {type(error).__name__}: {first}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

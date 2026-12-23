"""HTTP checks of the HER-06 channel A through the web proxy (browser path), on PostgreSQL 17.

Usage (from the repository root, with the disposable stacks of check_form.ps1 running):
    python -B scripts/research/check_form_http.py main --port 13250
    python -B scripts/research/check_form_http.py outage --port 13250 --key-file <file>
    python -B scripts/research/check_form_http.py retry --port 13250 --key-file <file>

Prints only statuses and result codes, never keys or answers. Synthetic data only.
"""

from __future__ import annotations

import argparse
import json
import re
import secrets
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "apps" / "api" / "src"))

from themis.research.domain.instrument import (  # noqa: E402
    CONSENT_VERSION,
    INSTRUMENT_VERSION,
    ITEM_BY_VAR,
)
from themis.research.domain.withdrawal_codes import new_code  # noqa: E402

FAILURES: list[str] = []
CODE = re.compile(r"SYN-RET(-[0-9a-f]{4}){9}")


def check(name: str, ok: bool) -> None:
    print(f"{name}: {'OK' if ok else 'FAIL'}")
    if not ok:
        FAILURES.append(name)


def request(
    port: int,
    path: str,
    body: object | None = None,
    *,
    method: str = "POST",
    origin: str | None = None,
) -> tuple[int, dict[str, str], Any]:
    base = f"http://127.0.0.1:{port}"
    data = (
        None if body is None else (body if isinstance(body, bytes) else json.dumps(body).encode())
    )
    headers = {"Origin": origin or base}
    if data is not None:
        headers["Content-Type"] = "application/json"
    call = urllib.request.Request(
        f"{base}/api/v1/research/s0/{path}", data=data, method=method, headers=headers
    )
    try:
        with urllib.request.urlopen(call, timeout=20) as response:
            status, raw, info = response.status, response.read(), response.headers
    except urllib.error.HTTPError as error:
        status, raw, info = error.code, error.read(), error.headers
    try:
        payload = json.loads(raw) if raw else None
    except ValueError:
        payload = None
    return status, {k.lower(): v for k, v in info.items()}, payload


def answers() -> dict[str, object]:
    row: dict[str, object] = dict.fromkeys(ITEM_BY_VAR, "AB")
    row.update(V16="SE", V06b="SE", V06c="SE")
    return row


def new_key() -> str:
    return f"SYN-K02-{secrets.token_hex(16)}"


def submission(key: str, **changes: object) -> dict[str, object]:
    return {
        "submission_key": key,
        "consent_affirmed": True,
        "consent_version": CONSENT_VERSION,
        "instrument_version": INSTRUMENT_VERSION,
        "answers": answers(),
        **changes,
    }


def result(port: int, body: object) -> tuple[int, object]:
    status, _, payload = request(port, "submissions", body)
    return status, payload.get("result") if isinstance(payload, dict) else None


def main_checks(port: int) -> None:
    status, headers, payload = request(port, "opening", {})
    check("opening open", status == 200 and payload["status"] == "open")
    check(
        "served versions",
        payload.get("instrument_version") == INSTRUMENT_VERSION
        and payload.get("consent_version") == CONSENT_VERSION,
    )
    check(
        "no-store and no cookie",
        headers.get("cache-control") == "no-store" and "set-cookie" not in headers,
    )
    for event in ("consent_accepted", "consent_declined", "ended_by_f1", "ended_by_f2"):
        status, _, payload = request(port, "events", {"event": event})
        check(f"event {event}", status == 200 and payload == {"recorded": True})
    check("unknown event refused", request(port, "events", {"event": "other"})[0] == 422)

    key = new_key()
    status, _, payload = request(port, "submissions", submission(key))
    code = payload.get("withdrawal_code") if isinstance(payload, dict) else None
    check("admitted", status == 200 and payload.get("result") == "admitted")
    # MNE-11 (ADR-0026 D11-02): the withdrawal code is shown once, only with ``admitted``.
    check(
        "admitted carries a SYN-RET code",
        isinstance(code, str) and CODE.fullmatch(code) is not None,
    )
    status, _, payload = request(port, "submissions", submission(key))
    # ADR-0027 D27-03 (Proposed, 024-F.1 E2): the retry gets the same code back (AC27-07).
    check(
        "same key retry is duplicate, with the same code",
        status == 200 and payload == {"result": "duplicate", "withdrawal_code": code},
    )
    # ADR-0027 D27-04: the status of an earlier submission (AC27-11).
    status, _, payload = request(port, "submissions/status", {"submission_key": key})
    check(
        "status of the stored submission",
        status == 200 and payload == {"result": "stored", "withdrawal_code": code},
    )
    status, _, payload = request(port, "submissions/status", {"submission_key": new_key()})
    check(
        "status of an unknown key",
        status == 200 and payload == {"result": "not_stored", "withdrawal_code": None},
    )
    check(
        "malformed status key refused before storage",
        request(port, "submissions/status", {"submission_key": "SYN-K02-short"})[0] == 422,
    )
    withdrawal_checks(port, code if isinstance(code, str) else "")
    check(
        "invalid answer code",
        result(port, submission(new_key(), answers={**answers(), "V01": "SYN-X"}))
        == (200, "invalid"),
    )
    check(
        "missing variable",
        result(port, submission(new_key(), answers={"V01": "AB"})) == (200, "invalid"),
    )
    check(
        "consent not affirmed",
        result(port, submission(new_key(), consent_affirmed=False)) == (200, "consent_missing"),
    )
    check(
        "unknown version",
        result(port, submission(new_key(), instrument_version="SYN-INSTR-S0-v9.9"))
        in {(200, "invalid")},
    )
    check(
        "malformed key refused before storage",
        result(port, submission("SYN-K02-short"))[0] == 422,
    )
    check(
        "foreign origin refused",
        request(port, "opening", {}, origin="http://evil.invalid")[0] == 403,
    )
    check("GET not routed", request(port, "opening", method="GET")[0] == 404)
    check(
        "oversize refused",
        request(port, "submissions", b"{" + b" " * (17 * 1024) + b"}")[0] == 413,
    )
    check("other research path not routed", request(port, "admin", {})[0] == 404)


def withdrawal(port: int, body: object, origin: str | None = None) -> tuple[int, object]:
    status, headers, payload = request(port, "withdrawals", body, origin=origin)
    if "set-cookie" in headers or headers.get("cache-control") != "no-store":
        return -1, None
    return status, payload.get("result") if isinstance(payload, dict) else None


def withdrawal_checks(port: int, code: str) -> None:
    """MNE-11: uniform answers whether the code exists, was requested or is unknown; local
    refusal of a mistyped code; same-origin only. Codes are never printed."""
    check(
        "withdrawal of the issued code is received",
        withdrawal(port, {"code": code}) == (200, "received"),
    )
    check(
        "repeated request is received",
        withdrawal(port, {"code": code}) == (200, "received"),
    )
    loose = code.lower().replace("-", " ")
    check(
        "lower case, spaces, no prefix accepted",
        withdrawal(port, {"code": loose[8:]})[1] == "received",
    )
    unknown = new_code()
    check(
        "unknown well-formed code is received too",
        withdrawal(port, {"code": unknown}) == (200, "received"),
    )
    typo = code[:-1] + ("0" if code[-1] != "0" else "1")
    check(
        "wrong check group is malformed",
        withdrawal(port, {"code": typo}) == (200, "malformed"),
    )
    check("extra field refused", withdrawal(port, {"code": code, "x": 1})[0] == 422)
    check(
        "foreign origin refused",
        withdrawal(port, {"code": code}, origin="http://evil.invalid")[0] == 403,
    )


def outage(port: int, key_file: Path) -> None:
    key = new_key()
    key_file.write_text(key, encoding="ascii")
    status, payload = result(port, submission(key))
    check("outage is uncertain (503, no result)", status == 503 and payload is None)


def retry(port: int, key_file: Path) -> None:
    key = key_file.read_text(encoding="ascii").strip()
    check(
        "retry with the same key after outage",
        result(port, submission(key)) == (200, "admitted"),
    )
    check("second retry is duplicate", result(port, submission(key)) == (200, "duplicate"))


def run() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["main", "outage", "retry", "closed"])
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--key-file", type=Path)
    args = parser.parse_args()
    if args.phase == "main":
        main_checks(args.port)
    elif args.phase == "closed":
        status, _, payload = request(args.port, "opening", {})
        check(
            "paused campaign is unavailable",
            status == 200
            and payload
            == {
                "status": "unavailable",
                "instrument_version": None,
                "consent_version": None,
            },
        )
        check(
            "paused campaign refuses",
            result(args.port, submission(new_key())) == (200, "paused"),
        )
    elif args.key_file is None:
        parser.error("--key-file required")
    elif args.phase == "outage":
        outage(args.port, args.key_file)
    else:
        retry(args.port, args.key_file)
    print(json.dumps({"phase": args.phase, "failures": len(FAILURES)}))
    return 1 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(run())

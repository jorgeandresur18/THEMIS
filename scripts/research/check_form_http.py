"""HTTP checks of the HER-06 channel A through the web proxy (browser path), on PostgreSQL 17.

Usage (from the repository root, with the disposable stacks of check_form.ps1 running):
    python -B scripts/research/check_form_http.py main --port 13250
    python -B scripts/research/check_form_http.py outage --port 13250 --key-file <file>
    python -B scripts/research/check_form_http.py retry --port 13250 --key-file <file>
    python -B scripts/research/check_form_http.py s1 --port 13250 --instrument SYN-INSTR-S1-v0.1

``--instrument`` selects the served version (S0 v0.2 by default). The ``s1`` phase checks the
HER-10b selector contract: the pinned snapshot, its static path and the admission of V18, P18,
V20 and PAR only in coherent combinations. Prints only statuses and result codes, never keys,
answers, names or identifiers. Synthetic data only.
"""

from __future__ import annotations

import argparse
import hashlib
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
    REFERENCE_INSTRUMENTS,
    S1_INSTRUMENTS,
    S1_V03_INSTRUMENT_VERSION,
    S1_V03_ITEMS,
    S1_V04_INSTRUMENT_VERSION,
    V03_SECTIONS,
)
from themis.research.domain.inventory import (  # noqa: E402
    REAL_CHECK_CONSENTS,
    REAL_CHECK_TWINS,
)
from themis.research.domain.withdrawal_codes import new_code  # noqa: E402

FAILURES: list[str] = []
# ADR-0033 (041): a THM-CHECK- twin is checked exactly as the synthetic version it reproduces
# ("base"), with its own consent and withdrawal namespace, on the real_check profile.
SERVED = {
    "instrument": INSTRUMENT_VERSION,
    "base": INSTRUMENT_VERSION,
    "consent": CONSENT_VERSION,
    "namespace": "SYN",
}
# HER-10b: the synthetic snapshot; ADR-0030 (028): --selector-dir with an H11 code uses the H11
# snapshot of real organisations, served by /research-selector-h11/ to a loopback Host only.
PIN: dict[str, Any] = {
    "code": "SYN-UED-SEL-1.0.0",
    "file": ROOT / "apps" / "web" / "public" / "research-selector" / "SYN-UED-SEL-1.0.0.json",
}
GROUP = {section: group for group, sections in V03_SECTIONS.items() for section in sections}
CODE = {ns: re.compile(rf"{ns}-RET(-[0-9a-f]{{4}}){{9}}") for ns in ("SYN", "THM")}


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
    # 035: S1 v0.4 has the same variables as S1 v0.3 (one more V04 code).
    v03 = SERVED["base"] in (S1_V03_INSTRUMENT_VERSION, S1_V04_INSTRUMENT_VERSION)
    variables = [i.variable for i in S1_V03_ITEMS] if v03 else list(ITEM_BY_VAR)
    row: dict[str, object] = dict.fromkeys(variables, "AB")
    row.update(V16="SE", V06b="SE", V06c="SE")
    if v03:  # 030: V05 unreached, so V06a is asked (declared)
        row.update(V06a_P="declared")
    if SERVED["base"] in S1_INSTRUMENTS:
        row.update(V18="AB", P18="unknown", V20="AB", PAR="unknown")
    return row


def new_key() -> str:
    return f"SYN-K02-{secrets.token_hex(16)}"


def submission(key: str, **changes: object) -> dict[str, object]:
    return {
        "submission_key": key,
        "consent_affirmed": True,
        "consent_version": SERVED["consent"],
        "instrument_version": SERVED["instrument"],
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
        payload.get("instrument_version") == SERVED["instrument"]
        and payload.get("consent_version") == SERVED["consent"],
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
        f"admitted carries a {SERVED['namespace']}-RET code",
        isinstance(code, str) and CODE[SERVED["namespace"]].fullmatch(code) is not None,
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
    if SERVED["namespace"] != "SYN":
        # ADR-0033: nothing synthetic crosses into a real profile.
        check(
            "real profile refuses the synthetic version",
            result(port, submission(new_key(), instrument_version=SERVED["base"]))
            == (200, "invalid"),
        )
        check(
            "real profile refuses the synthetic consent",
            result(port, submission(new_key(), consent_version=CONSENT_VERSION))[1]
            not in {"admitted", "duplicate"},
        )
        check(
            "real profile does not accept a SYN-RET code",
            withdrawal(port, {"code": new_code()}) == (200, "malformed"),
        )


def s1_checks(port: int) -> None:
    """HER-10b: AC28-14, AC28-18, AC28-23 and AC28-24 through the web proxy."""
    code, h11 = PIN["code"], str(PIN["code"]).startswith("H11-")
    pin = request(port, "opening", {})[2].get("selector")
    expected = hashlib.sha256(Path(PIN["file"]).read_bytes()).hexdigest()
    check("S1 opening pins one snapshot", pin == {"code": code, "fingerprint": expected})
    path = f"/research-selector{'-h11' if h11 else ''}/{code}.json"
    static = urllib.request.Request(f"http://127.0.0.1:{port}{path}")
    with urllib.request.urlopen(static, timeout=120) as response:
        body, headers = response.read(), {k.lower(): v for k, v in response.headers.items()}
    check(
        "snapshot served with the pinned bytes and no cookie",
        hashlib.sha256(body).hexdigest() == expected and "set-cookie" not in headers,
    )
    if h11:
        check(
            "H11 snapshot not cached and not indexed",
            headers.get("cache-control") == "no-store"
            and headers.get("x-robots-tag") == "noindex, nofollow",
        )
        foreign = urllib.request.Request(
            f"http://127.0.0.1:{port}{path}", headers={"Host": "pilot.example:443"}
        )
        try:
            with urllib.request.urlopen(foreign, timeout=20):
                denied = False
        except urllib.error.HTTPError as error:
            denied = error.code in (403, 404)
        check("H11 snapshot refused to a non-loopback Host", denied)
    entries = json.loads(body)["entries"]
    # 029 (ADR-0031): S1 v0.2 with H11 carries the RUC of the selected organisation; it must be
    # a company RUC of the pinned list. Identifiers are used, never printed.
    org = h11 and SERVED["base"] in REFERENCE_INSTRUMENTS
    entry = next(e for e in entries if e["v20"] is not None and (not org or e["id"][2] in "69"))
    group = GROUP[entry["v20"].removeprefix("SYN-V20-")]
    routes = {
        "selected": {"V18": entry["v18"], "P18": "derived", "V20": group, "PAR": "derived"},
        "particular": {"V18": "SYN-V18-PNAT", "P18": "declared", "V20": "NS", "PAR": "unknown"},
        "not found, declared": {
            "V18": "SYN-V18-INT",
            "P18": "declared",
            "V20": "NS",
            "PAR": "unknown",
        },
        # R10B-09: organisation not found and its declared type left blank (an omission).
        "not found, type omitted": {"V18": "OM", "P18": "unknown", "V20": "NS", "PAR": "unknown"},
        "do not know": {"V18": "NS", "P18": "unknown", "V20": "NS", "PAR": "unknown"},
        "refused": {"V18": "PNR", "P18": "unknown", "V20": "PNR", "PAR": "unknown"},
        "blank": {"V18": "OM", "P18": "unknown", "V20": "OM", "PAR": "unknown"},
    }

    def for_route(values: dict[str, object], **extra: object) -> dict[str, object]:
        if org and values.get("P18") == "derived" and "organisation" not in extra:
            extra["organisation"] = entry["id"]
        return submission(new_key(), answers={**answers(), **values}, **extra)

    for name, values in routes.items():
        check(f"S1 route {name} admitted", result(port, for_route(values)) == (200, "admitted"))
    selected = routes["selected"]
    refused = {
        "natural person derived": {**selected, "V18": "SYN-V18-PNAT"},
        "activity derived without a group": {**selected, "V20": "NS"},
        "activity declared": {**routes["particular"], "V20": group, "PAR": "declared"},
        "derived activity with declared type": {
            **routes["particular"],
            "V20": group,
            "PAR": "derived",
        },
        "unreached type with an activity state": {**routes["blank"], "V18": "AB", "V20": "NS"},
        "blank activity with a declared state": {**routes["blank"], "V18": "NS"},
        "identifier instead of a type": {**selected, "V18": entry["id"]},
        "name instead of a type": {**selected, "V18": entry["name"][:64]},
        # Modalidad 2 does not exist: no field may carry the identifier (AC28-24).
        "identifier field": {**selected, "EMPLOYER_ID": entry["id"]},
    }
    for name, values in refused.items():
        check(f"S1 {name} refused", result(port, for_route(values)) == (200, "invalid"))
    if SERVED["base"] in (S1_V03_INSTRUMENT_VERSION, S1_V04_INSTRUMENT_VERSION):
        rc1_checks(port, for_route, routes["blank"])
    if SERVED["base"] in REFERENCE_INSTRUMENTS:
        # 029: the official DPA 2026 codes, as text (spec §9.6); the 90 units are never stored.
        fixed = {**routes["blank"], "V17": "fixed_site"}
        territory = {
            "DPA province and its canton admitted": (
                {**fixed, "V02": "17", "V16": "1701"},
                "admitted",
            ),
            "synthetic province refused under DPA": (
                {**fixed, "V02": "SYN-P01", "V16": "SE"},
                "invalid",
            ),
            "canton of another province refused": (
                {**fixed, "V02": "17", "V16": "0101"},
                "invalid",
            ),
            "special unit 90 refused": ({**fixed, "V02": "90", "V16": "SE"}, "invalid"),
        }
        for name, (values, expected) in territory.items():
            check(f"S1 DPA {name}", result(port, for_route(values)) == (200, expected))
    if org:
        ids = {e["id"] for e in entries}
        outside = next(f"179{n:010d}" for n in range(10**6) if f"179{n:010d}" not in ids)
        person = next((e["id"] for e in entries if e["id"][2] not in "69"), None)
        organisation_refused = {
            "selected without its organisation": for_route(selected, organisation=None),
            "organisation outside the pinned list": for_route(selected, organisation=outside),
            "organisation with another route": for_route(
                routes["not found, declared"], organisation=entry["id"]
            ),
        }
        if person is not None:  # a member that is not a company RUC (third digit 0-5)
            organisation_refused["member that is not a company RUC"] = for_route(
                selected, organisation=person
            )
        for name, payload in organisation_refused.items():
            check(f"S1 {name} refused", result(port, payload) == (200, "invalid"))
        check(
            "malformed organisation refused before storage",
            result(port, for_route(selected, organisation=entry["id"][:12]))[0] == 422,
        )


def rc1_checks(port: int, for_route: Any, blank: dict[str, object]) -> None:
    """030 (S1 v0.3): V06a derived only from V05 = yes; occupation and benefits by code."""
    derived = {"V05": "yes", "V06a": "yes", "V06a_P": "derived", "V06b": "from_start", "V06c": "no"}
    cases = {
        "V06a derived from V05 = yes admitted": (derived, "admitted"),
        "V06a asked after V05 = no admitted": (
            {"V05": "no", "V06a": "yes", "V06a_P": "declared", "V06b": "after_start", "V06c": "NS"},
            "admitted",
        ),
        "occupation group and benefits admitted": (
            {"V21": "ciuo_25", "V14_02": "received", "V14_03": "not_due_yet", "V14_04": "NA"},
            "admitted",
        ),
        "derived V06a marked declared refused": ({**derived, "V06a_P": "declared"}, "invalid"),
        "derived V06a without V05 = yes refused": (
            {"V05": "no", "V06a": "yes", "V06a_P": "derived", "V06b": "NS", "V06c": "NS"},
            "invalid",
        ),
        "occupation unit group refused": ({"V21": "2512"}, "invalid"),
        "benefit skipped refused": ({"V14_04": "SE"}, "invalid"),
    }
    # 035: services without an agreed invoice exist only in S1 v0.4, with any V10 and V11.
    v04 = SERVED["base"] == S1_V04_INSTRUMENT_VERSION
    cases["services without agreed invoice, invoices and fixed schedule"] = (
        {"V04": "uninvoiced_services", "V10": "yes", "V11": "yes", "V05": "no", "V06a": "no",
         "V06a_P": "declared", "V06b": "SE", "V06c": "SE"},
        "admitted" if v04 else "invalid",
    )
    for name, (values, expected) in cases.items():
        check(f"S1 RC1 {name}", result(port, for_route({**blank, **values})) == (200, expected))
    # The CIUO 08 catalogue and the pixel map: custody bytes only, nothing else from that route.
    folder = Path(PIN["file"]).parent
    for file in ("SYN-CAT-CIUO08.json", "SYN-MAP-DPA2026.json", "H11-UED-SEL-1.0.0.json"):
        call = urllib.request.Request(f"http://127.0.0.1:{port}/research-catalog/{file}")
        try:
            with urllib.request.urlopen(call, timeout=60) as response:
                served = response.read()
        except urllib.error.HTTPError as error:
            served = error.code
        if file.startswith("H11-"):
            check("S1 v0.3 catalogue route refuses other custody files", served == 404)
        else:
            local = (folder / file).read_bytes()
            check(f"S1 v0.3 {file} served with the custody bytes", served == local)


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
    unknown = new_code(SERVED["namespace"])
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
    parser.add_argument("phase", choices=["main", "outage", "retry", "closed", "s1"])
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--key-file", type=Path)
    parser.add_argument(
        "--instrument",
        choices=[INSTRUMENT_VERSION, *S1_INSTRUMENTS, *REAL_CHECK_TWINS],
        default=INSTRUMENT_VERSION,
    )
    parser.add_argument("--selector", default=PIN["code"])
    parser.add_argument("--selector-dir", type=Path)
    args = parser.parse_args()
    SERVED["instrument"] = args.instrument
    SERVED["base"] = REAL_CHECK_TWINS.get(args.instrument, args.instrument)
    if args.instrument in REAL_CHECK_TWINS:
        SERVED.update(consent=REAL_CHECK_CONSENTS[args.instrument], namespace="THM")
    if args.selector_dir is not None:
        PIN.update(code=args.selector, file=args.selector_dir / f"{args.selector}.json")
    if args.phase == "main":
        main_checks(args.port)
    elif args.phase == "s1":
        s1_checks(args.port)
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
                "selector": None,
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

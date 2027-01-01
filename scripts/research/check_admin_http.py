"""HTTP check of the private research panel (053, ADR-0035, Proposed). Standard library only.

Run by scripts/research/check_real_profile.ps1 against a disposable stack, with fabricated
answers. Reads the account from stdin as the JSON printed by ``themis.admin.cli account`` (never
from the command line). Prints one line per check and never a password, cookie or token.
Exit status: 0 every check passed; 1 otherwise.
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import re
import sys
from http.cookies import SimpleCookie
from urllib.parse import urlencode

failures = 0


def check(name: str, ok: bool, detail: str = "") -> None:
    global failures
    failures += 0 if ok else 1
    print(f"{name}: {'OK' if ok else 'FAIL'} {detail}".rstrip())


class Client:
    def __init__(self, port: int) -> None:
        self.port = port
        self.cookies: dict[str, str] = {}

    def request(
        self, method: str, path: str, form: dict[str, str] | None = None, origin: bool = True
    ) -> tuple[int, dict[str, str], bytes]:
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        headers = {"Host": f"127.0.0.1:{self.port}"}
        if origin:
            headers["Origin"] = f"http://127.0.0.1:{self.port}"
        if self.cookies:
            headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in self.cookies.items())
        body = None
        if form is not None:
            body = urlencode(form).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        payload = response.read()
        for value in response.headers.get_all("Set-Cookie") or []:
            jar: SimpleCookie = SimpleCookie()
            jar.load(value)
            for key, morsel in jar.items():
                if morsel["max-age"] == "0" or not morsel.value or morsel.value == '""':
                    self.cookies.pop(key, None)
                else:
                    self.cookies[key] = morsel.value
        result = {k.lower(): v for k, v in response.headers.items()}
        connection.close()
        return response.status, result, payload


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=13270)
    parser.add_argument("--stored", type=int, required=True, help="rows in corpus.responses")
    parser.add_argument("--public-port", type=int, required=True, help="port of the public web")
    args = parser.parse_args()
    account = json.loads(sys.stdin.read())
    client = Client(args.port)

    status, headers, _ = client.request("GET", "/admin", origin=False)
    check("panel without session redirects to sign-in", status == 303, str(status))
    status, headers, page = client.request("GET", "/admin/acceso", origin=False)
    check("sign-in page", status == 200 and b"<script" not in page, str(status))
    check("strict CSP", "default-src 'none'" in headers.get("content-security-policy", ""))
    status, _, _ = client.request(
        "POST", "/admin/acceso", {"email": account["email"], "password": "x" * 20}
    )
    check("wrong password refused", status == 401, str(status))
    status, _, _ = client.request(
        "POST", "/admin/acceso", {"email": account["email"], "password": account["password"]}, False
    )
    check("sign-in without Origin refused", status == 403, str(status))
    status, _, _ = client.request(
        "POST", "/admin/acceso", {"email": account["email"], "password": account["password"]}
    )
    check("sign-in", status == 303 and "themis_admin_session" in client.cookies, str(status))

    status, _, page = client.request("GET", "/admin", origin=False)
    html = page.decode("utf-8", "replace")
    check("dashboard", status == 200, str(status))
    check("verification profile shown", "Verificación del perfil real" in html)
    check("campaign open", "Abierta" in html and "THM-CHECK-CAMP-" in html)
    check("valid responses shown", f'<div class="v">{args.stored}</div>' in html)
    check("no response, reference or code in the page", "ORG-" not in html and "K02" not in html)
    # 056: every closed question, the funnel and the exploratory evidence components.
    check(
        "panel sections",
        all(f'id="{key}"' in html for key in ("general", "embudo", "resultados", "evidencia"))
        and 'id="q-V14_04"' in html
        and "CD-4" in html,
    )

    csrf = client.cookies.get("themis_admin_csrf", "")
    status, _, _ = client.request("POST", "/admin/exportar", {"csrf": "x" * 43})
    check("export without the CSRF token refused", status == 403, str(status))
    status, headers, csv = client.request("POST", "/admin/exportar", {"csrf": csrf})
    check("export", status == 200 and headers.get("content-type", "").startswith("text/csv"))
    check("export digest", headers.get("x-sha256") == hashlib.sha256(csv).hexdigest())
    text = csv.decode("utf-8")
    # 056: the export names its instrument version, never the campaign code.
    check(
        "export holds aggregates only",
        "ORG-" not in text and "THM-CHECK-CAMP" not in text and "K02" not in text,
    )
    check("export names the instrument", "instrumento,THM-CHECK-INSTR-S1-v1.0" in text)
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("tabla,")) + 1
    cells = [line.rsplit(",", 1)[-1] for line in lines[start:] if line.count(",") >= 2]
    check(
        "export suppresses small cells",
        all(c in ("<10", "0") or (c.isdigit() and int(c) >= 10) for c in cells),
    )

    # 057 (ADR-0036): the listed account sees each response with a pseudonym and nothing else.
    check("microdata link for the listed account", 'href="/admin/microdatos"' in html)
    status, _, page = client.request("GET", "/admin/microdatos", origin=False)
    listing = page.decode("utf-8", "replace")
    pseudonyms = sorted(set(re.findall(r'href="/admin/microdatos/([0-9a-f]{16})"', listing)))
    check("microdata list", status == 200 and len(pseudonyms) == args.stored, str(status))
    check(
        "microdata list holds no identifier",
        "ORG-" not in listing and "THM-CHECK-CAMP" not in listing and "THM-CHECK-RESP" not in listing,
    )
    if pseudonyms:
        status, headers, page = client.request("GET", f"/admin/microdatos/{pseudonyms[0]}", origin=False)
        one = page.decode("utf-8", "replace")
        check("one questionnaire", status == 200 and pseudonyms[0] in one and "Cuestionario" in one, str(status))
        check(
            "questionnaire holds no identifier",
            "ORG-" not in one and "THM-CHECK-CAMP" not in one and "<script" not in one,
        )
        check("questionnaire under the strict CSP", "default-src 'none'" in headers.get(
            "content-security-policy", ""
        ))
    status, _, _ = client.request("GET", "/admin/microdatos/ffffffffffffffff", origin=False)
    check("unknown pseudonym is 404", status == 404, str(status))

    status, _, _ = client.request("POST", "/admin/salir", {"csrf": csrf})
    check("sign-out", status == 303, str(status))
    status, _, _ = client.request("GET", "/admin", origin=False)
    check("session closed", status == 303, str(status))

    public = http.client.HTTPConnection("127.0.0.1", args.public_port, timeout=10)
    for path in ("/admin", "/admin/acceso", "/admin/microdatos"):
        public.request("GET", path, headers={"Host": f"127.0.0.1:{args.public_port}"})
        response = public.getresponse()
        response.read()
        check(f"public web does not serve {path}", response.status == 404, str(response.status))
    public.close()
    print(f"admin_failures={failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

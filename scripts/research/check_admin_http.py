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


SCRIPT = '<script src="/admin/static/panel.js">'
SECTIONS = (
    "/admin",
    "/admin/participacion",
    "/admin/resultados?dimension=beneficios",
    "/admin/resultados?dimension=afiliacion&vista=tabla",
    "/admin/laboratorio",
    "/admin/calidad",
    "/admin/territorio",
    "/admin/organizaciones",
    "/admin/exportaciones",
    "/admin/informe",
    "/admin/retiros",
    "/admin/respaldos",
    "/admin/infraestructura",
    "/admin/auditoria",
)


def inline_free(html: str) -> bool:
    """058: the only script is the panel's own file; no inline script, style or handler."""
    return (
        re.findall(r"<script[^>]*>", html) == [SCRIPT]
        and "style=" not in html
        and not re.search(r"\son[a-z]+=", html)
    )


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
    check(
        "sign-in page", status == 200 and inline_free(page.decode("utf-8", "replace")), str(status)
    )
    policy = headers.get("content-security-policy", "")
    # 058 (ADR-0037): the panel's own script and fonts only; nothing inline, nothing external.
    check(
        "strict CSP",
        "default-src 'none'" in policy
        and "script-src 'self'" in policy
        and "unsafe-inline" not in policy
        and "http" not in policy,
    )
    check("referrer policy same-origin", headers.get("referrer-policy") == "same-origin")
    status, headers, script = client.request("GET", "/admin/static/panel.js", origin=False)
    check("panel script", status == 200 and b"fetch(" not in script, str(status))
    status, _, _ = client.request("GET", "/admin/static/app.py", origin=False)
    check("static files are a closed list", status == 404, str(status))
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
    check("valid responses shown", f'<p class="kpi-value">{args.stored}</p>' in html)
    check("no response, reference or code in the page", "ORG-" not in html and "K02" not in html)
    # 058: one page per section, each behind the session, with no inline script or reference.
    pages = {}
    for path in SECTIONS:
        status, headers, page = client.request("GET", path, origin=False)
        pages[path] = page.decode("utf-8", "replace")
        check(
            f"section {path}",
            status == 200
            and inline_free(pages[path])
            and "ORG-" not in pages[path]
            and "THM-CHECK-RESP" not in pages[path]
            and headers.get("cache-control") == "no-store",
            str(status),
        )
    check("funnel", "eventos registrados" in pages["/admin/participacion"])
    check("results", 'id="q-V14_04"' in pages["/admin/resultados?dimension=beneficios"])
    check("evidence components", "CD-4" in pages["/admin/laboratorio"])
    # 059: linkage in aggregate only; a RUC has 13 digits and never appears.
    organisations = pages["/admin/organizaciones"]
    check(
        "linked organisations in aggregate only",
        "Organizaciones distintas" in organisations
        and "Bloqueado" in organisations
        and not re.search(r"\b\d{13}\b", organisations)
        and "/directorio" not in organisations,
    )
    check("audit lists the sign-in", "Inicio de sesión" in pages["/admin/auditoria"])
    status, headers, dictionary = client.request(
        "GET", "/admin/exportaciones/diccionario.csv", origin=False
    )
    check(
        "dictionary",
        status == 200 and headers.get("x-sha256") == hashlib.sha256(dictionary).hexdigest(),
        str(status),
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
    # 058: the list is paginated (25 per page), ordered by pseudonym.
    found: list[str] = []
    listing = ""
    for number in range(1, 100):
        status, _, page = client.request("GET", f"/admin/microdatos?pagina={number}", origin=False)
        text_ = page.decode("utf-8", "replace")
        listing += text_
        found += re.findall(r'href="/admin/microdatos/([0-9a-f]{16})"', text_)
        if status != 200 or f"pagina={number + 1}" not in text_:
            break
    pseudonyms = sorted(set(found))
    check("microdata list", status == 200 and len(pseudonyms) == args.stored, str(status))
    check("microdata list ordered by pseudonym", found == sorted(found))
    check(
        "microdata list holds no identifier",
        "ORG-" not in listing
        and "THM-CHECK-CAMP" not in listing
        and "THM-CHECK-RESP" not in listing,
    )
    if pseudonyms:
        status, headers, page = client.request(
            "GET", f"/admin/microdatos/{pseudonyms[0]}", origin=False
        )
        one = page.decode("utf-8", "replace")
        check(
            "one questionnaire",
            status == 200 and pseudonyms[0] in one and "Cuestionario" in one,
            str(status),
        )
        check(
            "questionnaire holds no identifier",
            "ORG-" not in one and "THM-CHECK-CAMP" not in one and inline_free(one),
        )
        check(
            "questionnaire shows its linked organisation without name or RUC",
            "Organización vinculada" in one and not re.search(r"\b\d{13}\b", one),
        )
        check(
            "questionnaire under the strict CSP",
            "default-src 'none'" in headers.get("content-security-policy", ""),
        )
    status, _, _ = client.request("GET", "/admin/microdatos/ffffffffffffffff", origin=False)
    check("unknown pseudonym is 404", status == 404, str(status))

    status, _, _ = client.request("POST", "/admin/salir", {"csrf": csrf})
    check("sign-out", status == 303, str(status))
    status, _, _ = client.request("GET", "/admin", origin=False)
    check("session closed", status == 303, str(status))

    public = http.client.HTTPConnection("127.0.0.1", args.public_port, timeout=10)
    for path in ("/admin", "/admin/acceso", "/admin/microdatos", "/admin/static/panel.js"):
        public.request("GET", path, headers={"Host": f"127.0.0.1:{args.public_port}"})
        response = public.getresponse()
        response.read()
        check(f"public web does not serve {path}", response.status == 404, str(response.status))
    public.close()
    print(f"admin_failures={failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

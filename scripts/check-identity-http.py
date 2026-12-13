"""Exercise the actual same-origin web proxy and SSR with disposable dev and demo projects."""

import argparse
import json
import subprocess
from http.cookiejar import CookieJar
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None


def issue(mode: str, project: str) -> dict[str, str]:
    result = subprocess.run(
        [
            "docker",
            "compose",
            "--env-file",
            f".env.{mode}",
            "--project-name",
            project,
            "run",
            "--rm",
            "--no-deps",
            "migrate",
            "python",
            "-m",
            "themis.dike.identity.cli",
            "invite",
            "--number",
            "999",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(f"No se pudo emitir la invitación sintética en {mode}")
    return json.loads(result.stdout)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for mode in ("dev", "demo"):
        parser.add_argument(f"--{mode}-project", required=True)
        parser.add_argument(f"--{mode}-port", required=True, type=int)
    args = parser.parse_args()
    jar = CookieJar()
    opener = build_opener(NoRedirect(), HTTPCookieProcessor(jar))

    def request(
        base: str,
        route: str,
        method: str = "GET",
        payload: dict[str, str] | None = None,
        extra: dict[str, str] | None = None,
    ) -> tuple[int, str, Any]:
        headers = {"Origin": base, **(extra or {})}
        body = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            body = json.dumps(payload).encode()
        req = Request(base + route, data=body, method=method, headers=headers)
        try:
            with opener.open(req, timeout=10) as response:
                return response.status, response.read().decode(), response.headers
        except HTTPError as error:
            return error.code, error.read().decode(), error.headers

    bases = {
        "dev": f"http://127.0.0.1:{args.dev_port}",
        "demo": f"http://127.0.0.1:{args.demo_port}",
    }
    tokens: dict[str, str] = {}
    for mode, base in bases.items():
        status, _, headers = request(base, "/workspace")
        assert status in (303, 307) and headers["Location"] == "/access"
        data = issue(mode, getattr(args, f"{mode}_project"))
        assert (
            request(base, "/api/v1/auth/invitations/accept", "POST", {"token": data["token"]})[0]
            == 201
        )
        status, _, headers = request(
            base,
            "/api/v1/auth/login",
            "POST",
            {
                "email": data["email"],
                "password": data["password"],
            },
        )
        assert status == 204 and len(headers.get_all("Set-Cookie", [])) == 2
        assert headers["X-Request-ID"] and headers["Cache-Control"] == "no-store"
        status, html, headers = request(base, "/workspace")
        assert status == 200 and data["email"] in html and "no-store" in headers["Cache-Control"]
        assert request(base, "/api/v1/admin/audit-events")[0] == 403
        session_cookie = f"themis_{mode}_session"
        tokens[mode] = next(cookie.value for cookie in jar if cookie.name == session_cookie)

    # The same loopback host shares a cookie jar across ports. Cookie names and stores isolate it.
    for mode, base in bases.items():
        assert request(base, "/api/v1/auth/me")[0] == 200
        other = "demo" if mode == "dev" else "dev"
        assert (
            request(
                base, "/api/v1/auth/me", extra={"Cookie": f"themis_{mode}_session={tokens[other]}"}
            )[0]
            == 401
        )
    for mode, base in bases.items():
        csrf = next(cookie.value for cookie in jar if cookie.name == f"themis_{mode}_csrf")
        assert request(base, "/api/v1/auth/logout", "POST", extra={"X-CSRF-Token": csrf})[0] == 204
        assert request(base, "/api/v1/auth/me")[0] == 401
    print("Identidad HTTP/SSR verificada; cookies, sesiones y cierre aislados entre dev/demo.")


if __name__ == "__main__":
    main()

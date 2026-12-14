"""Smoke-test both running ATLAS profiles, without external requests."""

import json
import subprocess
from hashlib import sha256
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
HISTORICAL = {
    "v0.4": "cae5a9a73214ff340d01521343d5d98e924920a9fa88b8db73706c16af325d87",
    "v0.5": "e32435fcbfe0b3c4473a7895f2a0738d848d437a22099781e2e69b58a8df7e44",
}


def check_repository() -> None:
    for revision, expected in HISTORICAL.items():
        specification = ROOT / "docs" / f"THEMIS-ERS-{revision}.md"
        assert sha256(specification.read_bytes()).hexdigest() == expected
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT, text=True)
    for path in tracked.split("\0"):
        name = Path(path).name
        assert not name.startswith(".env") or name.endswith(".example")
    print("ERS históricas intactas; archivos de credenciales sin versionar.")


def docker(*args: str) -> str:
    result = subprocess.run(
        ["docker", *args], cwd=ROOT, check=False, text=True, capture_output=True
    )
    if result.returncode:
        raise RuntimeError(f"Docker failed: {args[0]}/{args[-1]}")
    return result.stdout.strip()


def check_profile(mode: str) -> tuple[str, str, int, set[str]]:
    compose = ("compose", "--env-file", f".env.{mode}")
    config = json.loads(docker(*compose, "config", "--format", "json"))
    services = config["services"]
    for service in ("api", "db", "migrate"):
        assert not services[service].get("ports"), f"{mode}: unexpected {service} port"
    assert config["networks"]["backend"]["internal"]
    passwords = {
        services["db"]["environment"]["POSTGRES_PASSWORD"],
        services["migrate"]["environment"]["DB_PASSWORD"],
        services["api"]["environment"]["DB_PASSWORD"],
    }
    assert len(passwords) == 3, f"{mode}: credentials reused between roles"
    [binding] = services["web"]["ports"]
    assert binding["host_ip"] == "127.0.0.1" and binding["target"] == 3000
    port = int(binding["published"])

    api_id = docker(*compose, "ps", "-q", "api")
    db_id = docker(*compose, "ps", "-q", "db")
    web_id = docker(*compose, "ps", "-q", "web")
    for container in (api_id, db_id):
        assert docker("inspect", "--format", "{{len .HostConfig.PortBindings}}", container) == "0"
    assert docker("port", web_id, "3000/tcp") == f"127.0.0.1:{port}"

    url = f"http://127.0.0.1:{port}"
    with urlopen(f"{url}/", timeout=6) as response:
        page = response.read().decode()
        assert "THEMIS" in page and "Solo datos sintéticos." in page
        assert response.headers["X-Content-Type-Options"] == "nosniff"
    fixture = json.loads(
        (ROOT / "apps/api/tests/fixtures/atlas-smoke.json").read_text(encoding="utf-8")
    )
    with urlopen(f"{url}/api/v1/health", timeout=6) as response:
        assert json.load(response) == fixture["health"]
        assert response.headers["Cache-Control"] == "no-store"
    with urlopen(f"{url}/api/v1/companies?page_size=50", timeout=6) as response:
        catalog = json.load(response)
        assert catalog["total"] == len(catalog["items"]) == 36
        assert all(item["is_synthetic"] for item in catalog["items"])
    for headers in ({"Host": "invalid.test"}, {"Origin": "http://invalid.test"}):
        try:
            urlopen(Request(f"{url}/api/v1/health", headers=headers), timeout=6).close()
        except HTTPError as error:
            assert error.code == 403
        else:
            raise AssertionError("Foreign host/origin was accepted")

    sql = (
        "SELECT current_database(), current_user, "
        "has_database_privilege(current_user,current_database(),'CREATE'), "
        "has_table_privilege(current_user,'atlas.alembic_version','SELECT'), "
        "has_schema_privilege(current_user,'public','CREATE')"
    )
    # The bootstrap owner verifies the migration; app grants exclude Alembic metadata.
    database = f"themis_{mode}"
    version = docker(
        *compose,
        "exec",
        "-T",
        "db",
        "psql",
        "-U",
        "postgres",
        "-d",
        database,
        "-Atc",
        "SELECT version_num FROM atlas.alembic_version",
    )
    assert version == "0009_affiliation_evidence"
    row_security = docker(
        *compose,
        "exec",
        "-T",
        "db",
        "psql",
        "-U",
        "postgres",
        "-d",
        database,
        "-Atc",
        "SELECT count(*)=6 AND NOT bool_or(relrowsecurity) FROM pg_class WHERE oid IN ("
        "'atlas.casework_cases'::regclass,'atlas.casework_obligations'::regclass,"
        "'atlas.casework_payments'::regclass,'atlas.casework_allocations'::regclass,"
        "'atlas.casework_work_periods'::regclass,'atlas.casework_affiliation_periods'::regclass)",
    )
    assert row_security == "t", f"{mode}: unexpected RLS mode for synthetic casework"
    code = (
        "import json; from sqlalchemy import create_engine, text; "
        "from themis.core.config import Settings; "
        "c=create_engine(Settings.load('themis_app').database_url).connect(); "
        f"print(json.dumps(tuple(c.execute(text({sql!r})).one()))); c.close()"
    )
    assert json.loads(docker(*compose, "exec", "-T", "api", "python", "-c", code)) == [
        database,
        "themis_app",
        False,
        False,
        False,
    ]
    volume = docker(
        "inspect",
        "--format",
        '{{range .Mounts}}{{if eq .Destination "/var/lib/postgresql/data"}}{{.Name}}{{end}}{{end}}',
        db_id,
    )
    assert volume
    ledger_mount = (
        '{{range .Mounts}}{{if eq .Destination "/var/lib/themis-lifecycle"}}{{.Name}}{{end}}{{end}}'
    )
    ledger = docker("inspect", "--format", ledger_mount, api_id)
    assert ledger and ledger != volume
    for container in (db_id, web_id):
        mounts = docker("inspect", "--format", "{{range .Mounts}}{{.Name}} {{end}}", container)
        assert ledger not in mounts.split()
    print(f"{mode}: HTTP, origen, puertos, roles, migración y registro verificados")
    return volume, ledger, port, passwords


if __name__ == "__main__":
    check_repository()
    dev_volume, dev_ledger, dev_port, dev_passwords = check_profile("dev")
    demo_volume, demo_ledger, demo_port, demo_passwords = check_profile("demo")
    assert dev_volume != demo_volume and dev_port != demo_port
    assert len({dev_volume, demo_volume, dev_ledger, demo_ledger}) == 4
    assert dev_passwords.isdisjoint(demo_passwords), "Credentials reused across profiles"
    print("Aislamiento dev/demo verificado.")

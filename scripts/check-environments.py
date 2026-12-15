"""A-04 regression on one disposable project (docs/ATLAS-ENVIRONMENTS.md).

Simulates a habitual environment at 0008 with the 0008 image and synthetic data, then checks
that a newer image never migrates it implicitly, that undeclared revisions stop at schema-gate,
that Alembic refuses unauthorized changes, and that the authorized upgrade (verified backup) and
recovery (authorized downgrade) preserve the data. Never touches themis-dev or themis-demo.

    python -B scripts/check-environments.py [--image-tag test] [--habitual-tag prompt013]
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
from lifecycle import Local  # noqa: E402

HABITUAL_REVISION = "0008_case_periods"


def repository_head() -> str:
    revisions, parents = set(), set()
    for path in (ROOT / "apps/api/migrations/versions").glob("*.py"):
        source = path.read_text(encoding="utf-8")
        revisions |= set(re.findall(r'^revision = "([^"]+)"', source, re.M))
        parents |= set(re.findall(r'^down_revision = "([^"]+)"', source, re.M))
    [head] = revisions - parents
    return head


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image-tag", default="test")
    parser.add_argument("--habitual-tag", default="prompt013")
    options = parser.parse_args()
    head = repository_head()
    project = "themis-dike-test-" + uuid.uuid4().hex[:8]
    env_rel = f".verify/{project}.env"
    env_path = ROOT / env_rel
    secrets = {
        name: uuid.uuid4().hex
        for name in ("DB_ADMIN_PASSWORD", "DB_APP_PASSWORD", "DB_MIGRATION_PASSWORD")
    }
    results: list[tuple[str, bool]] = []

    def declare(tag: str, revision: str) -> None:
        lines = [
            "THEMIS_MODE=dev",
            "THEMIS_WEB_PORT=13250",
            f"THEMIS_IMAGE_TAG={tag}",
            f"THEMIS_SCHEMA_REVISION={revision}",
            *(f"{key}={value}" for key, value in secrets.items()),
        ]
        env_path.write_text("\n".join(lines) + "\n", encoding="ascii")

    def compose(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["docker", "compose", "--env-file", env_rel, "-p", project, *args],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )

    def psql(sql: str) -> str:
        return compose(
            "exec", "-T", "db", "psql", "-U", "postgres", "-d", "themis_dev", "-XAtc", sql
        ).stdout.strip()

    def fingerprint(tables: list[str]) -> dict[str, str]:
        return {
            t: psql(
                f"SELECT md5(coalesce(string_agg(x::text, ',' ORDER BY x::text),'')) "
                f'FROM atlas."{t}" x'
            )
            for t in tables
        }

    def record(name: str, ok: bool, detail: str = "") -> None:
        results.append((name, ok))
        print(
            ("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail and not ok else ""),
            flush=True,
        )

    def revision() -> str:
        return psql("SELECT version_num FROM atlas.alembic_version")

    def running() -> set[str]:
        return set(compose("ps", "--status", "running", "--services").stdout.split())

    try:
        env_path.parent.mkdir(exist_ok=True)
        declare(options.habitual_tag, HABITUAL_REVISION)
        up = compose("up", "-d", "--wait", "--wait-timeout", "180")
        record("entorno habitual simulado en 0008 con su imagen", up.returncode == 0, up.stderr)
        invite = compose(
            "run",
            "--rm",
            "--no-deps",
            "-T",
            "migrate",
            "python",
            "-m",
            "themis.dike.identity.cli",
            "invite",
            "--role",
            "worker",
            "--number",
            "1",
        )
        record("datos sintéticos sembrados", invite.returncode == 0)
        tables = psql(
            "SELECT string_agg(relname, ',' ORDER BY relname) FROM pg_class c "
            "JOIN pg_namespace n ON n.oid=c.relnamespace "
            "WHERE n.nspname='atlas' AND relkind='r'"
        ).split(",")
        baseline = fingerprint(tables)
        compose("stop", "api", "web")

        declare(options.image_tag, HABITUAL_REVISION)
        up = compose("up", "-d", "--wait", "--wait-timeout", "120")
        record(
            "imagen nueva con declaración 0008: falla controlada, sin migrar",
            up.returncode != 0 and revision() == HABITUAL_REVISION and "api" not in running(),
        )
        record("datos intactos tras el intento", fingerprint(tables) == baseline)

        declare(options.image_tag, head)
        up = compose("up", "-d", "--wait", "--wait-timeout", "120")
        gate = compose("logs", "schema-gate").stdout
        record(
            "revisión declarada sin migrar: schema-gate detiene el inicio",
            up.returncode != 0 and "inicio detenido" in gate and revision() == HABITUAL_REVISION,
        )
        direct = compose("run", "--rm", "--no-deps", "-T", "migrate", "alembic", "upgrade", "head")
        down = compose("run", "--rm", "--no-deps", "-T", "migrate", "alembic", "downgrade", "-1")
        wrong = compose(
            "run",
            "--rm",
            "--no-deps",
            "-T",
            "-e",
            "THEMIS_AUTHORIZED_MIGRATION=upgrade:head",
            "migrate",
            "alembic",
            "upgrade",
            head,
        )
        record(
            "Alembic rechaza upgrade, downgrade y autorización distinta",
            bool(direct.returncode and down.returncode and wrong.returncode)
            and "no autorizada" in direct.stderr
            and revision() == HABITUAL_REVISION,
        )
        compose("stop", "api", "web", "migrate")

        declare(options.habitual_tag, HABITUAL_REVISION)
        compose("up", "-d", "--wait", "--wait-timeout", "180")
        local = Local("dev", project, env_rel)
        try:
            local.upgrade(head, options.image_tag)
            refused = False
        except RuntimeError as error:
            refused = "Detén" in str(error)
        record("actualización rechazada con servicios activos", refused)
        compose("stop", "api", "web")
        backup = local.upgrade(head, options.image_tag)
        manifest = json.loads((local.backup_path(backup) / "manifest.json").read_text())
        record(
            "respaldo verificado y migración autorizada a la cabeza",
            revision() == head and len(manifest["sha256"]) == 64,
        )
        changed = {t for t, v in fingerprint(tables).items() if v != baseline[t]}
        record(
            "datos previos conservados",
            changed <= {"alembic_version", "lifecycle_checkpoint"},
            str(sorted(changed)),
        )
        declare(options.image_tag, head)
        up = compose("up", "-d", "--wait", "--wait-timeout", "180")
        status = (
            compose(
                "run",
                "--rm",
                "--no-deps",
                "-T",
                "migrate",
                "python",
                "-m",
                "themis.dike.lifecycle.operator",
                "status",
            )
            .stdout.strip()
            .splitlines()
        )
        record(
            "entorno actualizado sano y estado coherente",
            up.returncode == 0 and bool(status) and json.loads(status[-1])["compatible"],
        )
        compose("stop", "api", "web")
        rollback = compose(
            "run",
            "--rm",
            "--no-deps",
            "-T",
            "-e",
            f"THEMIS_AUTHORIZED_MIGRATION=downgrade:{HABITUAL_REVISION}",
            "migrate",
            "alembic",
            "downgrade",
            HABITUAL_REVISION,
        )
        declare(options.habitual_tag, HABITUAL_REVISION)
        up = compose("up", "-d", "--wait", "--wait-timeout", "180")
        after = {
            t: v
            for t, v in fingerprint(tables).items()
            if t not in ("alembic_version", "lifecycle_checkpoint")
        }
        record(
            "recuperación: degradación autorizada y regreso a la imagen 0008",
            rollback.returncode == 0
            and up.returncode == 0
            and revision() == HABITUAL_REVISION
            and after == {t: v for t, v in baseline.items() if t in after},
            rollback.stderr,
        )
    finally:
        compose("down", "--volumes")
        env_path.unlink(missing_ok=True)
        shutil.rmtree(ROOT / ".recovery" / project, ignore_errors=True)
    failed = [name for name, ok in results if not ok]
    print(
        json.dumps(
            {"head": head, "passed": len(results) - len(failed), "failed": failed},
            ensure_ascii=False,
        )
    )
    return 1 if failed else 0


if __name__ == "__main__":
    os.chdir(ROOT)
    raise SystemExit(main())

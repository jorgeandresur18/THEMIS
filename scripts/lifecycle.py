"""Operate local backups without mounting the independent journal in PostgreSQL."""

import argparse
import json
import os
import re
import subprocess
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from typing import Any
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
BACKUPS = ROOT / ".recovery"
RETENTION = timedelta(days=30)
NAME = re.compile(r"SYN-BACKUP-[0-9a-f]{32}")


REVISION = re.compile(r"[0-9]{4}_[a-z0-9_]+")
TAG = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")


@dataclass(frozen=True)
class Local:
    mode: str
    project: str
    env_file: str = ""

    @property
    def environment(self) -> str:
        return self.env_file or f".env.{self.mode}"

    @property
    def storage(self) -> Path:
        path = BACKUPS / self.project
        if path.resolve() != path:
            raise RuntimeError("Ruta de respaldo no autorizada.")
        return path

    def setting(self, name: str) -> str:
        for line in (ROOT / self.environment).read_text(encoding="ascii").splitlines():
            key, _, value = line.partition("=")
            if key == name:
                return value.strip()
        raise RuntimeError(f"{name} no está declarado en {self.environment}.")

    def compose(
        self, *args: str, data: bytes | None = None, overrides: dict[str, str] | None = None
    ) -> bytes:
        # Shell variables take precedence over the env file; used only to select the new image.
        environment = {**os.environ, **(overrides or {})}
        result = subprocess.run(
            ["docker", "compose", "--env-file", self.environment, "-p", self.project, *args],
            cwd=ROOT,
            input=data,
            capture_output=True,
            check=False,
            env=environment,
        )
        if result.returncode:
            raise RuntimeError("Operación Compose fallida; verifica el estado antes de reabrir.")
        return result.stdout

    def revision(self) -> str:
        return (
            self.pg("psql", "-XAtc", "SELECT version_num FROM atlas.alembic_version")
            .decode()
            .strip()
        )

    def verify_backup(self, name: str) -> None:
        source = self.backup_path(name)
        metadata = json.loads((source / "manifest.json").read_bytes())
        dump = (source / "snapshot.dump").read_bytes()
        if not dump.startswith(b"PGDMP") or sha256(dump).hexdigest() != metadata["sha256"]:
            raise RuntimeError("Respaldo no verificable; no se migra.")

    def upgrade(self, target: str, image_tag: str) -> str:
        """Authorized forward migration of one environment, after a verified backup."""
        if not REVISION.fullmatch(target) or not TAG.fullmatch(image_tag):
            raise ValueError("Revisión o etiqueta inválida.")
        running = self.compose("ps", "--status", "running", "--services").decode().split()
        if set(running) - {"db"}:
            raise RuntimeError("Detén api, web y migrate antes de migrar.")
        declared = self.setting("THEMIS_SCHEMA_REVISION")
        if image_tag == self.setting("THEMIS_IMAGE_TAG") or target == declared:
            raise RuntimeError("La actualización exige una imagen y una revisión nuevas.")
        if self.revision() != declared:
            raise RuntimeError("La base no está en la revisión declarada; no se migra.")
        heads = subprocess.run(
            [
                "docker",
                "run",
                "--rm",
                "--network",
                "none",
                f"themis-api:{image_tag}",
                "alembic",
                "heads",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if heads.returncode or heads.stdout.split()[:1] != [target]:
            raise RuntimeError("La imagen indicada no corresponde a la revisión objetivo.")
        backup = self.backup()
        self.verify_backup(backup)
        self.compose(
            "run",
            "--rm",
            "--no-deps",
            "-T",
            "-e",
            f"THEMIS_AUTHORIZED_MIGRATION=upgrade:{target}",
            "migrate",
            "alembic",
            "upgrade",
            target,
            overrides={"THEMIS_IMAGE_TAG": image_tag, "THEMIS_SCHEMA_REVISION": target},
        )
        if self.revision() != target:
            raise RuntimeError("La revisión resultante no coincide; conservar el entorno cerrado.")
        return backup

    def operator(self, *args: str) -> Any:
        output = self.compose(
            "run",
            "--rm",
            "--no-deps",
            "-T",
            "migrate",
            "python",
            "-m",
            "themis.dike.lifecycle.operator",
            *args,
        )
        return json.loads(output)

    def pg(self, *args: str, data: bytes | None = None) -> bytes:
        return self.compose(
            "exec",
            "-T",
            "db",
            args[0],
            "-U",
            "postgres",
            "-d",
            f"themis_{self.mode}",
            *args[1:],
            data=data,
        )

    def backup_path(self, name: str) -> Path:
        path = self.storage / name
        if not NAME.fullmatch(name) or path.resolve() != path:
            raise RuntimeError("Identificador de respaldo no disponible.")
        return path

    def backup(self) -> str:
        destination = self.backup_path(f"SYN-BACKUP-{uuid4().hex}")
        destination.mkdir(parents=True, mode=0o700)
        metadata = self.operator("begin-backup")
        created_at = datetime.now(UTC).isoformat()
        dump = self.pg("pg_dump", "--format=custom", "--no-password")
        if not dump.startswith(b"PGDMP"):
            raise RuntimeError("Formato de respaldo inesperado; el entorno queda cerrado.")
        metadata.update(created_at=created_at, sha256=sha256(dump).hexdigest())
        for name, data in (
            ("snapshot.dump", dump),
            ("manifest.json", json.dumps(metadata, sort_keys=True).encode("ascii")),
        ):
            with (destination / name).open("xb") as out:
                out.write(data)
                out.flush()
                os.fsync(out.fileno())
        self.operator("finish-backup")
        return destination.name

    def restore(self, name: str) -> None:
        source = self.backup_path(name)
        manifest = source / "manifest.json"
        snapshot = source / "snapshot.dump"
        if manifest.resolve() != manifest or snapshot.resolve() != snapshot:
            raise RuntimeError("Archivos de respaldo no autorizados.")
        metadata = json.loads(manifest.read_bytes())
        self.operator("begin-restore", "--manifest", json.dumps(metadata))
        dump = snapshot.read_bytes()
        if not dump.startswith(b"PGDMP") or sha256(dump).hexdigest() != metadata["sha256"]:
            raise RuntimeError("Respaldo no íntegro; el entorno queda cerrado.")
        self.pg(
            "pg_restore",
            "--clean",
            "--if-exists",
            "--exit-on-error",
            "--single-transaction",
            "--no-password",
            data=dump,
        )
        self.operator("finish-restore")

    def expire(self) -> int:
        if not self.storage.exists():
            return 0
        count = 0
        cutoff = datetime.now(UTC) - RETENTION
        for path in self.storage.iterdir():
            if not NAME.fullmatch(path.name) or path.resolve() != path or not path.is_dir():
                continue
            manifest = path / "manifest.json"
            snapshot = path / "snapshot.dump"
            if {item.name for item in path.iterdir()} != {"manifest.json", "snapshot.dump"}:
                continue
            if manifest.resolve() != manifest or snapshot.resolve() != snapshot:
                continue
            metadata = json.loads(manifest.read_bytes())
            if (
                metadata["profile"] == self.mode
                and datetime.fromisoformat(metadata["created_at"]) <= cutoff
            ):
                snapshot.unlink()
                manifest.unlink()
                path.rmdir()
                count += 1
        return count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("dev", "demo"))
    parser.add_argument(
        "command", choices=("backup", "restore", "recover", "purge", "expire", "upgrade")
    )
    parser.add_argument("--project")
    parser.add_argument("--env-file", default="")
    parser.add_argument("--backup")
    parser.add_argument("--confirm-restore", action="store_true")
    parser.add_argument("--target")
    parser.add_argument("--image-tag")
    parser.add_argument("--confirm-upgrade", action="store_true")
    args = parser.parse_args()
    project = args.project or f"themis-{args.mode}"
    disposable = re.fullmatch(r"themis-dike-test-[0-9a-f]{8}", project)
    if project != f"themis-{args.mode}" and not disposable:
        parser.error("Proyecto local no autorizado")
    # Habitual projects keep their own env file; disposable ones use isolated files in .verify/.
    isolated = r"\.verify/themis-dike-test-[0-9a-f]{8}\.env"
    if args.env_file and (not disposable or not re.fullmatch(isolated, args.env_file)):
        parser.error("Archivo de entorno no autorizado")
    local = Local(args.mode, project, args.env_file)
    try:
        if args.command == "upgrade":
            if not args.confirm_upgrade or not args.target or not args.image_tag:
                parser.error("La actualización exige --target, --image-tag y --confirm-upgrade")
            backup = local.upgrade(args.target, args.image_tag)
            print(
                f"Migrado a {args.target}; respaldo verificado {backup}. Declarar en "
                f"{local.environment}: THEMIS_SCHEMA_REVISION={args.target} y "
                f"THEMIS_IMAGE_TAG={args.image_tag} antes de iniciar."
            )
        elif args.command == "backup":
            print(local.backup())
        elif args.command == "restore":
            if not args.confirm_restore or not args.backup:
                parser.error("La restauración requiere --backup y --confirm-restore")
            local.restore(args.backup)
            print("Restauración verificada.")
        elif args.command == "expire":
            print(local.expire())
        else:
            print(json.dumps(local.operator(args.command)))
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        parser.exit(
            1, f"Operación no completada: {type(error).__name__}. Comprueba el estado local.\n"
        )


if __name__ == "__main__":
    main()

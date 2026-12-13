"""Provision an isolated, offline Compose project and save the raw benchmark evidence."""

import argparse
import json
import os
import platform
import subprocess
from hashlib import sha256
from pathlib import Path
from secrets import token_hex
from threading import Event, Thread
from time import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = Path(__file__).resolve().parent
OUTPUT = ROOT / "docs" / "performance"


def command(*args: str, env: dict[str, str] | None = None) -> str:
    result = subprocess.run(
        args,
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode:
        raise RuntimeError(f"{' '.join(args[:2])} failed ({result.returncode}):\n{result.stderr}")
    return result.stdout.strip()


def docker(*args: str, env: dict[str, str] | None = None) -> str:
    return command("docker", *args, env=env)


def canonical_catalogs() -> dict[str, dict[str, object]]:
    result = {}
    for mode, port in (("dev", 3000), ("demo", 3010)):
        with urlopen(f"http://127.0.0.1:{port}/api/v1/companies?page_size=50", timeout=10) as reply:
            data = json.load(reply)
        assert data["total"] == len(data["items"]) == 36
        assert len({row["tax_id"] for row in data["items"]}) == 36
        assert all(
            row["tax_id"] == f"SYN{index:010d}" and row["is_synthetic"]
            for index, row in enumerate(data["items"], start=1)
        )
        canonical = json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8")
        result[mode] = {"rows": 36, "sha256_canonical_json": sha256(canonical).hexdigest()}
    return result


def sample_resources(
    stop: Event,
    samples: list[dict[str, object]],
    ids: dict[str, str],
) -> None:
    services = {container[:12]: service for service, container in ids.items()}
    while not stop.is_set():
        started = time()
        try:
            result = docker("stats", "--no-stream", "--format", "{{json .}}", *ids.values())
            measured = time()
            for line in result.splitlines():
                stat = json.loads(line)
                samples.append(
                    {
                        "start": started,
                        "end": measured,
                        "service": services[stat["ID"][:12]],
                        "cpu_percent": float(stat["CPUPerc"].rstrip("%")),
                        "memory_usage": stat["MemUsage"],
                        "memory_percent": stat["MemPerc"],
                    }
                )
        except (RuntimeError, ValueError, KeyError) as error:
            samples.append({"start": started, "end": time(), "error": type(error).__name__})
        stop.wait(0.25)


def windows_hardware() -> dict[str, object]:
    return json.loads(
        command(
            "powershell",
            "-NoProfile",
            "-Command",
            """
        $cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
        $machine = Get-CimInstance Win32_ComputerSystem
        @{cpu=$cpu.Name; physical_cores=$cpu.NumberOfCores;
          logical_cores=$cpu.NumberOfLogicalProcessors;
          ram_bytes=$machine.TotalPhysicalMemory} | ConvertTo-Json -Compress
        """,
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("filename", help="Nombre nuevo .json dentro de docs/performance")
    args = parser.parse_args()
    if Path(args.filename).name != args.filename or not args.filename.endswith(".json"):
        parser.error("Se requiere un nombre simple .json")
    target = OUTPUT / args.filename
    if target.exists():
        parser.error("La evidencia ya existe; elige otro nombre")

    before = canonical_catalogs()
    project = "themis-performance-" + token_hex(6)
    env = dict(
        os.environ,
        THEMIS_MODE="dev",
        THEMIS_WEB_PORT="13242",
        THEMIS_PERFORMANCE_RUN=project,
        DB_ADMIN_PASSWORD=token_hex(24),
        DB_MIGRATION_PASSWORD=token_hex(24),
        DB_APP_PASSWORD=token_hex(24),
    )
    env["PERFORMANCE_APP_PASSWORD"] = env["DB_APP_PASSWORD"]
    compose = (
        "compose",
        "-p",
        project,
        "-f",
        "compose.yaml",
        "-f",
        "scripts/performance/compose.yaml",
    )
    system = {
        "host_os": platform.platform(),
        "hardware": windows_hardware(),
        "docker_engine": json.loads(
            docker(
                "info",
                "--format",
                '{"version":{{json .ServerVersion}},"cpus":{{.NCPU}},"ram_bytes":{{.MemTotal}},'
                '"os":{{json .OperatingSystem}},"cgroup_version":{{json .CgroupVersion}}}',
            )
        ),
        "compose": docker("compose", "version", "--short"),
        "harness_commit": command("git", "rev-parse", "HEAD"),
    }
    print(f"Proyecto desechable: {project}", flush=True)
    stop = Event()
    samples: list[dict[str, object]] = []
    sampler = None
    try:
        docker(
            *compose,
            "up",
            "-d",
            "--no-build",
            "--pull",
            "never",
            "--wait",
            "--wait-timeout",
            "120",
            "api",
            env=env,
        )
        ids = {service: docker(*compose, "ps", "-q", service, env=env) for service in ("db", "api")}
        system["image_ids"] = {
            service: docker("inspect", "--format", "{{.Image}}", cid)
            for service, cid in ids.items()
        }
        system["container_limits"] = {
            service: json.loads(
                docker(
                    "inspect",
                    "--format",
                    '{"memory":{{.HostConfig.Memory}},"nano_cpus":{{.HostConfig.NanoCpus}}}',
                    cid,
                )
            )
            for service, cid in ids.items()
        }
        sampler = Thread(target=sample_resources, args=(stop, samples, ids))
        sampler.start()
        raw = docker(
            *compose,
            "run",
            "--rm",
            "--no-deps",
            "--pull",
            "never",
            "-T",
            "-e",
            "THEMIS_PERFORMANCE_RUN",
            "-e",
            "PERFORMANCE_APP_PASSWORD",
            "-v",
            f"{SCRIPTS}:/benchmark:ro",
            "--entrypoint",
            "python",
            "migrate",
            "-B",
            "/benchmark/measure.py",
            env=env,
        )
        result = json.loads(raw)
    finally:
        stop.set()
        if sampler is not None:
            sampler.join()
        docker(*compose, "down", "--volumes", env=env)
    after = canonical_catalogs()
    assert before == after
    assert {sample.get("service") for sample in samples} >= {"db", "api"}
    result.update(
        {
            "system": system,
            "resource_samples": samples,
            "disposable_project": project,
            "canonical_before": before,
            "canonical_after": after,
        }
    )
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with target.open("x", encoding="utf-8", newline="\n") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print(target.relative_to(ROOT))


if __name__ == "__main__":
    main()

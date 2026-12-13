"""Run the same directory statements directly and through the real internal HTTP API."""

import json
import os
import platform
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import dataclass, field
from http.client import HTTPConnection
from math import ceil
from threading import Barrier
from time import perf_counter, time
from typing import Any
from urllib.parse import urlencode
from uuid import UUID

import fastapi
import psycopg
import sqlalchemy
from fixture import REFERENCE_DATE, SIZE, SOURCE, VERSION, company, prepare
from sqlalchemy import create_engine, event
from starlette.requests import Request
from themis.core.config import Settings
from themis.core.main import create_app
from themis.dike.directory import companies, normalize_name
from themis.dike.directory import company as detail


@dataclass(frozen=True)
class Case:
    name: str
    params: dict[str, Any] = field(default_factory=dict)
    number: int | None = None

    @property
    def path(self) -> str:
        base = "/v1/companies"
        return (
            f"{base}/{company(self.number)[1]}"
            if self.number
            else f"{base}?{urlencode(self.params)}"
        )


CASES = (
    Case("exact_id", {"tax_id": "SYN0000060421"}),
    Case("partial_common", {"q": "  SINTÉTICA  "}),
    Case("partial_selective", {"q": "00000999"}),
    Case("partial_absent", {"q": "zzz-inexistente"}),
    Case(
        "combined_filters",
        {
            "q": "sintética",
            "sector_code": "services",
            "province": "Pichincha",
            "tax_status": "unknown",
        },
    ),
    Case("deep_page", {"q": "sintética", "page": 4000, "page_size": 20}),
    Case("detail", number=100_000),
)

SETTINGS = (
    "shared_buffers",
    "work_mem",
    "effective_cache_size",
    "random_page_cost",
    "max_parallel_workers_per_gather",
    "jit",
    "max_connections",
    "track_io_timing",
    "server_encoding",
    "lc_collate",
)
REPEATS = 3


def connection(role: str) -> str:
    environment = dict(os.environ)
    if role == "themis_app":
        environment["DB_PASSWORD"] = environment["PERFORMANCE_APP_PASSWORD"]
        url = Settings.load("themis_app", environment).database_url
    else:
        url = Settings.load("themis_migrator", environment).database_url
    return url.set(drivername="postgresql").render_as_string(hide_password=False)


def capture_queries() -> dict[str, list[tuple[str, Any]]]:
    environment = dict(os.environ, DB_PASSWORD=os.environ["PERFORMANCE_APP_PASSWORD"])
    config = Settings.load("themis_app", environment)
    app = create_app(config)
    engine = create_engine(config.database_url, hide_parameters=True)
    app.state.engine = engine
    statements: list[tuple[str, Any]] = []

    @event.listens_for(engine, "before_cursor_execute")
    def capture(
        _conn: Any, _cursor: Any, statement: str, params: Any, _context: Any, _many: Any
    ) -> None:
        if "atlas.directory_current" in statement:
            statements.append((statement, params))

    captured = {}
    try:
        request = Request({"type": "http", "app": app})
        for case in CASES:
            statements.clear()
            if case.number:
                detail(UUID(company(case.number)[1]), request)
            else:
                companies(request, **case.params)
            assert len(statements) == (1 if case.number else 2)
            captured[case.name] = statements.copy()
    finally:
        engine.dispose()
    return captured


def http_call(conn: HTTPConnection, case: Case) -> dict[str, Any]:
    conn.request("GET", case.path)
    response = conn.getresponse()
    payload = response.read()
    assert response.status == 200
    return dict(json.loads(payload))


def sql_call(cur: Any, statements: list[tuple[str, Any]]) -> list[list[Any]]:
    rows = []
    for statement, parameters in statements:
        cur.execute(statement, parameters)
        rows.append(cur.fetchall())
    return rows


def expected(case: Case) -> tuple[int, list[tuple[Any, ...]]]:
    if case.number:
        return 1, [company(case.number)]
    parameters = case.params
    term = normalize_name(parameters.get("q", ""))
    rows = []
    for number in range(1, SIZE + 1):
        row = company(number)
        if (
            term in row[4]
            and parameters.get("tax_id", row[2]) == row[2]
            and parameters.get("sector_code", row[5]) == row[5]
            and parameters.get("province", row[6]) == row[6]
            and parameters.get("tax_status", row[7] or "unknown") == (row[7] or "unknown")
        ):
            rows.append(row)
    size = parameters.get("page_size", 20)
    first = (parameters.get("page", 1) - 1) * size
    return len(rows), rows[first : first + size]


def validate(queries: dict[str, list[tuple[str, Any]]]) -> dict[str, int]:
    counts = {}
    with psycopg.connect(connection("themis_app"), autocommit=True) as db:
        with closing(HTTPConnection("api", 8000, timeout=15)) as http:
            for case in CASES:
                count, rows = expected(case)
                result = http_call(http, case)
                sql = sql_call(db.cursor(), queries[case.name])
                if case.number:
                    items = [result]
                else:
                    assert result["total"] == count and sql[0] == [(count,)]
                    assert result["page"] == case.params.get("page", 1)
                    assert result["page_size"] == case.params.get("page_size", 20)
                    items = result["items"]
                assert len(items) == len(sql[-1]) == len(rows)
                for item, direct, row in zip(items, sql[-1], rows, strict=True):
                    assert (
                        item["id"],
                        item["tax_id"],
                        item["legal_name"],
                        item["sector_code"],
                        item["province"],
                        item["tax_status"],
                    ) == (
                        row[1],
                        row[2],
                        row[3],
                        row[5],
                        row[6],
                        row[7],
                    )
                    assert str(direct[0]) == row[1] and tuple(direct[1:6]) == (
                        row[2],
                        row[3],
                        row[5],
                        row[6],
                        row[7],
                    )
                    assert (direct[6], direct[7], direct[8].isoformat()) == (
                        SOURCE,
                        VERSION,
                        REFERENCE_DATE,
                    )
                    assert item["provenance"] == {
                        "source_code": SOURCE,
                        "source_version": VERSION,
                        "source_updated_at": REFERENCE_DATE,
                    }
                    assert item["tax_id_kind"] == "synthetic" and item["is_synthetic"]
                counts[case.name] = count
            http.request("GET", "/v1/companies/00000000-0000-4000-8000-000000100001")
            response = http.getresponse()
            response.read()
            assert response.status == 404
    return counts


def percentile(samples: list[float], fraction: float) -> float:
    return sorted(samples)[ceil(fraction * len(samples)) - 1]


def summary(samples: list[float]) -> dict[str, float | int]:
    return {
        "n": len(samples),
        "p50_ms": percentile(samples, 0.50),
        "p95_ms": percentile(samples, 0.95),
        "p99_ms": percentile(samples, 0.99),
    }


def run_group(
    medium: str,
    users: int,
    queries: dict[str, list[tuple[str, Any]]],
) -> dict[str, Any]:
    cycles = 5 if users == 10 else 20
    repetitions = []
    for repetition in range(REPEATS):
        barrier = Barrier(users)

        def worker(
            index: int, repetition: int = repetition, barrier: Barrier = barrier
        ) -> tuple[float, float, dict[str, list[float]]]:
            offset = (index + repetition) % len(CASES)
            order = CASES[offset:] + CASES[:offset]

            def measure(call: Callable[[Case], Any]) -> tuple[float, float, dict[str, list[float]]]:
                for case in order:
                    call(case)
                samples: dict[str, list[float]] = {case.name: [] for case in order}
                barrier.wait(timeout=30)
                start = time()
                for _ in range(cycles):
                    for case in order:
                        begun = perf_counter()
                        call(case)
                        samples[case.name].append(1000 * (perf_counter() - begun))
                return start, time(), samples

            if medium == "http":
                with closing(HTTPConnection("api", 8000, timeout=15)) as http:
                    return measure(lambda case: http_call(http, case))
            with psycopg.connect(
                connection("themis_app"),
                autocommit=True,
                prepare_threshold=None,
            ) as db:
                with db.cursor() as cursor:
                    return measure(lambda case: sql_call(cursor, queries[case.name]))

        with ThreadPoolExecutor(max_workers=users) as pool:
            workers = list(pool.map(worker, range(users)))
        began = min(start for start, _, _ in workers)
        ended = max(end for _, end, _ in workers)
        samples = {
            case.name: [
                elapsed for _, _, worker_samples in workers for elapsed in worker_samples[case.name]
            ]
            for case in CASES
        }
        repetitions.append(
            {
                "start": began,
                "end": ended,
                "samples_ms": samples,
                "ops_per_second": users * cycles * len(CASES) / (ended - began),
            }
        )
    totals = {
        case.name: [elapsed for run in repetitions for elapsed in run["samples_ms"][case.name]]
        for case in CASES
    }
    return {
        "medium": medium,
        "users": users,
        "cycles_per_worker": cycles,
        "repetitions": repetitions,
        "operations": {name: summary(samples) for name, samples in totals.items()},
        "all_operations": summary([value for samples in totals.values() for value in samples]),
        "search": summary(
            [value for case in CASES if case.number is None for value in totals[case.name]]
        ),
        "ops_per_second": users
        * cycles
        * len(CASES)
        * REPEATS
        / sum(run["end"] - run["start"] for run in repetitions),
    }


def explain(queries: dict[str, list[tuple[str, Any]]]) -> dict[str, Any]:
    plans = {}
    with psycopg.connect(connection("themis_app"), autocommit=True) as db:
        with db.cursor() as cur:
            for name, statements in queries.items():
                plans[name] = []
                for sql, params in statements:
                    cur.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + sql, params)
                    plans[name].append(
                        {
                            "sql": sql.strip(),
                            "parameters": {
                                key: str(value) if isinstance(value, UUID) else value
                                for key, value in params.items()
                            },
                            "explain": cur.fetchone()[0][0],
                        }
                    )
    return plans


def main() -> None:
    with psycopg.connect(connection("themis_migrator")) as db:
        manifest = prepare(db, os.environ["THEMIS_PERFORMANCE_RUN"])
        cur = db.cursor()
        cur.execute("SELECT version()")
        postgres = cur.fetchone()[0]
        cur.execute(
            "SELECT name, setting, unit FROM pg_settings WHERE name = ANY(%s) ORDER BY name",
            (list(SETTINGS),),
        )
        settings = cur.fetchall()
        cur.execute("""
            SELECT pg_table_size('atlas.performance_companies'),
                   pg_indexes_size('atlas.performance_companies'),
                   pg_total_relation_size('atlas.performance_companies')
        """)
        sizes = cur.fetchone()
        cur.execute("""
            SELECT indexname, pg_relation_size(('atlas.' || indexname)::regclass), indexdef
            FROM pg_indexes WHERE schemaname='atlas' AND tablename='performance_companies'
            ORDER BY indexname
        """)
        indexes = cur.fetchall()
    queries = capture_queries()
    counts = validate(queries)
    groups = [run_group(medium, users, queries) for medium in ("sql", "http") for users in (1, 10)]
    result = {
        "variant": "baseline",
        "manifest": manifest,
        "environment": {
            "postgres": postgres,
            "python": platform.python_version(),
            "fastapi": fastapi.__version__,
            "psycopg": psycopg.__version__,
            "sqlalchemy": sqlalchemy.__version__,
            "postgres_settings": settings,
        },
        "size_bytes": dict(zip(("table", "indexes", "total"), sizes, strict=True)),
        "indexes": indexes,
        "expected_counts": counts,
        "groups": groups,
        "plans": explain(queries),
    }
    print(json.dumps(result, ensure_ascii=True))


if __name__ == "__main__":
    main()

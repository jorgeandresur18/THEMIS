"""Closed HER-03 catalog. The seed permutes COPY order, not company attributes."""

import csv
import io
from hashlib import sha256
from time import perf_counter, time
from typing import Any

from psycopg import Connection

SEED = 20261213
SIZE = 100_000
SOURCE = "SYN-PERFORMANCE"
VERSION = "1.0.0"
REFERENCE_DATE = "2026-12-13"
SECTORS = ("manufacturing", "commerce", "services")
PROVINCES = ("Azuay", "Guayas", "Pichincha")
STATES = ("active", "inactive", None)
FIELDS = (
    "catalog_number",
    "id",
    "tax_id",
    "legal_name",
    "legal_name_norm",
    "sector_code",
    "province",
    "tax_status",
)


def company(number: int) -> tuple[Any, ...]:
    offset = number - 1
    return (
        number,
        f"00000000-0000-4000-8000-{number:012d}",
        f"SYN{number:010d}",
        f"EMPRESA SINTÉTICA {number:010d} S.A.",
        f"empresa sintetica {number:010d} s.a.",
        SECTORS[offset % 3],
        PROVINCES[offset // 3 % 3],
        STATES[offset // 9 % 3],
    )


def artifact() -> bytes:
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(company((offset * 65537 + SEED) % SIZE + 1) for offset in range(SIZE))
    return buffer.getvalue().encode("utf-8")


def prepare(db: Connection, run_id: str) -> dict[str, Any]:
    cur = db.cursor()
    cur.execute("""
        SELECT current_setting('themis.performance_run', true),
               (SELECT count(*) FROM atlas.directory_companies),
               (SELECT count(*) FROM atlas.hermes_imports)
    """)
    assert cur.fetchone() == (run_id, 36, 0) and run_id.startswith("themis-performance-")
    generated_at = perf_counter()
    data = artifact()
    generation_seconds = perf_counter() - generated_at
    digest = sha256(data).hexdigest()
    assert sha256(artifact()).hexdigest() == digest
    cur.execute("""
        CREATE TABLE atlas.performance_companies (
            LIKE atlas.directory_companies INCLUDING GENERATED INCLUDING INDEXES,
            CHECK (catalog_number BETWEEN 1 AND 100000)
        );
        CREATE TABLE atlas.performance_input AS
            SELECT * FROM atlas.performance_companies WITH NO DATA;
        ALTER TABLE atlas.performance_input ADD PRIMARY KEY (catalog_number);
        GRANT SELECT ON atlas.performance_companies TO themis_app;
    """)
    db.commit()
    loads = []
    for _ in range(3):
        cur.execute("TRUNCATE atlas.performance_input, atlas.performance_companies")
        db.commit()
        start = time()
        with cur.copy("COPY atlas.performance_input FROM STDIN WITH (FORMAT csv, HEADER)") as copy:
            copy.write(data)
        copied = time()
        cur.execute("""
            INSERT INTO atlas.performance_companies (catalog_number)
            SELECT catalog_number FROM atlas.performance_input ORDER BY ctid
        """)
        db.commit()
        end = time()
        loads.append(
            {
                "start": start,
                "end": end,
                "copy_s": copied - start,
                "insert_commit_s": end - copied,
                "total_s": end - start,
            }
        )
    cur.execute("""
        SELECT count(*), count(DISTINCT tax_id), count(DISTINCT id),
               min(catalog_number), max(catalog_number)
        FROM atlas.performance_companies
    """)
    assert cur.fetchone() == (SIZE, SIZE, SIZE, 1, SIZE)
    cur.execute("""
        SELECT count(*) FROM atlas.performance_input i
        JOIN atlas.performance_companies p USING (catalog_number)
        WHERE ROW(i.*) IS DISTINCT FROM ROW(p.*)
    """)
    assert cur.fetchone() == (0,)
    cur.execute("""
        SELECT sector_code, province, coalesce(tax_status, 'unknown'), count(*)
        FROM atlas.performance_companies GROUP BY 1,2,3 ORDER BY 1,2,3
    """)
    distribution = cur.fetchall()
    assert len(distribution) == 27 and sum(row[3] for row in distribution) == SIZE
    assert all(3703 <= row[3] <= 3704 for row in distribution)
    cur.execute("DROP TABLE atlas.performance_input")
    cur.execute("SELECT pg_get_viewdef('atlas.directory_current'::regclass, true)")
    view = cur.fetchone()
    assert view is not None and view[0].count("atlas.directory_companies") == 1
    definition = view[0].replace("atlas.directory_companies", "atlas.performance_companies")
    assert definition.count("SYN-DIRECTORY") == 1
    cur.execute(
        "CREATE OR REPLACE VIEW atlas.directory_current AS "
        + definition.replace("SYN-DIRECTORY", SOURCE)
    )
    cur.execute("ANALYZE atlas.performance_companies")
    db.commit()
    return {
        "source": SOURCE,
        "version": VERSION,
        "reference_date": REFERENCE_DATE,
        "seed": SEED,
        "generation_seconds": generation_seconds,
        "rows": SIZE,
        "sha256": digest,
        "bytes": len(data),
        "fields": FIELDS,
        "distribution": distribution,
        "integrity": {"unique_uuid": SIZE, "unique_tax_id": SIZE, "mismatched_rows": 0},
        "loads": loads,
    }

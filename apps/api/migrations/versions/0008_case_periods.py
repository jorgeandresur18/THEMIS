"""Versioned synthetic work and affiliation periods."""

from alembic import op

revision = "0008_case_periods"
down_revision = "0007_case_finance"
branch_labels = None
depends_on = None

TABLES = ("casework_work_periods", "casework_affiliation_periods")


def upgrade() -> None:
    for table in TABLES:
        origin = (
            "declared_origin text CHECK (declared_origin='SYN-SELF-REPORT'),"
            if table == "casework_affiliation_periods"
            else ""
        )
        visible = f"""EXISTS (
            SELECT 1 FROM atlas.casework_cases c WHERE c.id={table}.case_id
              AND c.owner_id::text=current_setting('app.user_id', true)
              AND c.deleted_at IS NULL
        )"""
        op.execute(f"""
            CREATE TABLE atlas.{table} (
                case_id uuid NOT NULL REFERENCES atlas.casework_cases ON DELETE CASCADE,
                id uuid NOT NULL,
                revision integer NOT NULL CHECK (revision > 0),
                start_date date,
                end_date date,
                {origin}
                verification_level text NOT NULL DEFAULT 'declared'
                    CHECK (verification_level='declared'),
                catalog_version text NOT NULL DEFAULT '1.0.0' CHECK (catalog_version='1.0.0'),
                recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
                removed boolean NOT NULL DEFAULT false,
                PRIMARY KEY (case_id,id,revision),
                CHECK (start_date IS NULL OR end_date IS NULL OR start_date <= end_date),
                CHECK (start_date IN (
                    '2024-01-01','2024-04-01','2024-07-01','2024-10-01',
                    '2025-01-01','2025-04-01','2025-07-01','2025-10-01'
                )),
                CHECK (end_date IN (
                    '2024-01-01','2024-04-01','2024-07-01','2024-10-01',
                    '2025-01-01','2025-04-01','2025-07-01','2025-10-01'
                ))
            );
            CREATE POLICY period_owner ON atlas.{table} TO themis_app
                USING ({visible}) WITH CHECK ({visible});
            CREATE POLICY period_operator ON atlas.{table} TO themis_migrator
                USING (true) WITH CHECK (true);
            GRANT SELECT, INSERT (case_id,id,revision,start_date,end_date,removed
                {",declared_origin" if origin else ""}) ON atlas.{table} TO themis_app;
        """)


def downgrade() -> None:
    for table in reversed(TABLES):
        op.execute(f"DROP TABLE atlas.{table}")

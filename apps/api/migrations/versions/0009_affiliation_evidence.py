"""Internal synthetic affiliation evidence; no HTTP surface."""

from pathlib import Path

from alembic import op

revision = "0009_affiliation_evidence"
down_revision = "0008_case_periods"
branch_labels = None
depends_on = None

TABLES = (
    "evidence_scopes",
    "evidence_work_links",
    "evidence_sources",
    "evidence_assertions",
    "evidence_checks",
    "evidence_check_edges",
    "evidence_approvals",
)


def upgrade() -> None:
    op.execute(Path(__file__).with_suffix(".sql").read_text(encoding="utf-8"))
    for table in TABLES:
        visible = f"""EXISTS (SELECT 1 FROM atlas.casework_cases c
            WHERE c.id={table}.case_id AND c.deleted_at IS NULL
            AND c.owner_id::text=current_setting('app.user_id', true))"""
        op.execute(f"""
            CREATE POLICY evidence_owner ON atlas.{table} TO themis_app
                USING ({visible}) WITH CHECK ({visible});
            CREATE POLICY evidence_maintenance ON atlas.{table} TO themis_migrator
                USING (true) WITH CHECK (true);
        """)


def downgrade() -> None:
    op.execute("""
        DROP FUNCTION atlas.evidence_execute(uuid,uuid,uuid,integer,text);
        DROP FUNCTION atlas.evidence_revoke(uuid,uuid,uuid,integer,text);
        DROP FUNCTION atlas.evidence_approve(uuid,jsonb,timestamptz,uuid,uuid,integer,text);
        DROP FUNCTION atlas.evidence_declare(uuid,jsonb,uuid,uuid,integer,text);
        DROP FUNCTION atlas.evidence_checkpoint(uuid,uuid,integer,text);
        DROP FUNCTION atlas.evidence_scope(uuid,text);
        DROP FUNCTION atlas.evidence_check_state(uuid,text,uuid,integer,date,timestamptz);
        DROP FUNCTION atlas.evidence_heads(uuid,text,uuid,integer,date,timestamptz);
        DROP TABLE atlas.evidence_approvals, atlas.evidence_check_edges, atlas.evidence_checks,
                   atlas.evidence_assertions, atlas.evidence_sources, atlas.evidence_work_links,
                   atlas.evidence_scopes, atlas.evidence_catalog;
        DROP DOMAIN atlas.evidence_date;
    """)

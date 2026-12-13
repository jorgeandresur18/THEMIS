"""Create owner-scoped synthetic cases and prepare the ADR-0017 policy."""

from alembic import op

revision = "0005_synthetic_cases"
down_revision = "0004_hermes_imports"
branch_labels = None
depends_on = None

BASE_ACTIONS = """
'auth.invitation_issue','auth.invitation_accept','auth.login','auth.logout',
'auth.credential_reissue','user.role_grant','user.role_revoke','audit.read',
'source.create','import.dry_run','import.commit','import.reject'
"""
BASE_TARGETS = "'user','invitation','session','audit','source','import'"


def audit_constraints(actions: str, targets: str, suffix: str = "") -> None:
    for column, values in (("action", actions), ("target_type", targets)):
        op.execute(f"ALTER TABLE atlas.audit_events DROP CONSTRAINT audit_events_{column}_check")
        op.execute(
            f"ALTER TABLE atlas.audit_events ADD CONSTRAINT audit_events_{column}_check "
            f"CHECK ({column} IN ({values})) {suffix}"
        )


def upgrade() -> None:
    audit_constraints(
        BASE_ACTIONS + ",'case.create','case.read','case.update'", BASE_TARGETS + ",'case'"
    )
    op.execute("""
        CREATE TABLE atlas.casework_cases (
            id uuid PRIMARY KEY,
            owner_id uuid NOT NULL REFERENCES atlas.identity_users,
            company_id uuid REFERENCES atlas.directory_companies (id),
            declared_modality text NOT NULL DEFAULT 'unknown' CHECK (declared_modality IN (
                'employment_contract','professional_services_invoice','verbal_agreement',
                'other','unknown'
            )),
            start_date date,
            end_date date,
            dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind='synthetic'),
            created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            deleted_at timestamptz,
            CHECK (end_date IS NULL OR start_date IS NULL OR end_date >= start_date),
            CHECK (start_date IS NULL OR (
                start_date BETWEEN DATE '2024-01-01' AND DATE '2025-10-01'
                AND extract(day FROM start_date)=1
                AND extract(month FROM start_date) IN (1,4,7,10)
            )),
            CHECK (end_date IS NULL OR (
                end_date BETWEEN DATE '2024-01-01' AND DATE '2025-10-01'
                AND extract(day FROM end_date)=1
                AND extract(month FROM end_date) IN (1,4,7,10)
            ))
        );
        CREATE INDEX casework_owner_created ON atlas.casework_cases
            (owner_id, created_at DESC, id) WHERE deleted_at IS NULL;
        CREATE POLICY casework_owner ON atlas.casework_cases TO themis_app
            USING (owner_id::text = current_setting('app.user_id', true) AND deleted_at IS NULL)
            WITH CHECK (
                owner_id::text = current_setting('app.user_id', true) AND deleted_at IS NULL
            );
        GRANT SELECT ON atlas.casework_cases TO themis_app;
        GRANT INSERT (id, owner_id, company_id, declared_modality, start_date, end_date)
            ON atlas.casework_cases TO themis_app;
        GRANT UPDATE (company_id, declared_modality, start_date, end_date, updated_at)
            ON atlas.casework_cases TO themis_app;
    """)
    # ADR-0017: deliberately leave RLS disabled in the synthetic profiles.


def downgrade() -> None:
    op.execute("DROP TABLE atlas.casework_cases")
    audit_constraints(BASE_ACTIONS, BASE_TARGETS, "NOT VALID")

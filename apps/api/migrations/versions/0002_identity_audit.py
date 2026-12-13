"""Create DIKE identity and append-only audit storage."""

from alembic import op

revision = "0002_identity_audit"
down_revision = "0001_atlas"
branch_labels = None
depends_on = None

EMAIL = (
    r"^(worker|data_admin|legal_reviewer|rules_admin|auditor)"
    r"-(00[1-9]|0[1-9][0-9]|[1-9][0-9]{2})@example[.]test$"
)
ROLES = "'worker','data_admin','legal_reviewer','rules_admin','auditor'"


def upgrade() -> None:
    op.execute(f"""
        CREATE TABLE atlas.identity_users (
            id uuid PRIMARY KEY,
            email text NOT NULL UNIQUE CHECK (email ~ '{EMAIL}'),
            password_hash text NOT NULL CHECK (password_hash LIKE '$argon2id$%'),
            status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','disabled','deleted')),
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            deleted_at timestamptz
        )
    """)
    op.execute(f"""
        CREATE TABLE atlas.identity_user_roles (
            user_id uuid REFERENCES atlas.identity_users ON DELETE CASCADE,
            role text CHECK (role IN ({ROLES})),
            granted_by uuid REFERENCES atlas.identity_users ON DELETE SET NULL,
            granted_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (user_id, role)
        )
    """)
    op.execute(f"""
        CREATE TABLE atlas.identity_invitations (
            id uuid PRIMARY KEY,
            token_hash bytea NOT NULL UNIQUE CHECK (length(token_hash) = 32),
            intended_identity text NOT NULL CHECK (intended_identity ~ '{EMAIL}'),
            intended_role text NOT NULL CHECK (intended_role IN ({ROLES})),
            intended_password_hash text CHECK (intended_password_hash LIKE '$argon2id$%'),
            created_by uuid REFERENCES atlas.identity_users ON DELETE SET NULL,
            expires_at timestamptz NOT NULL,
            consumed_at timestamptz,
            consumed_by uuid REFERENCES atlas.identity_users ON DELETE SET NULL,
            CHECK ((consumed_at IS NULL) = (intended_password_hash IS NOT NULL)),
            CHECK (intended_role = split_part(intended_identity, '-', 1))
        )
    """)
    op.execute("""
        CREATE UNIQUE INDEX identity_pending_invitation ON atlas.identity_invitations
            (intended_identity) WHERE consumed_at IS NULL
    """)
    op.execute("""
        CREATE TABLE atlas.identity_sessions (
            id uuid PRIMARY KEY,
            user_id uuid NOT NULL REFERENCES atlas.identity_users ON DELETE CASCADE,
            token_hash bytea NOT NULL UNIQUE CHECK (length(token_hash) = 32),
            csrf_hash bytea NOT NULL CHECK (length(csrf_hash) = 32),
            created_at timestamptz NOT NULL,
            last_seen_at timestamptz NOT NULL,
            expires_at timestamptz NOT NULL,
            revoked_at timestamptz,
            CHECK (last_seen_at >= created_at AND expires_at > created_at)
        )
    """)
    op.execute("CREATE INDEX identity_session_user ON atlas.identity_sessions (user_id)")
    op.execute(f"""
        CREATE TABLE atlas.identity_login_attempts (
            bucket_key text CHECK (bucket_key IN ('global','unknown') OR bucket_key ~ '{EMAIL}'),
            window_start timestamptz,
            count integer NOT NULL CHECK (count >= 0),
            PRIMARY KEY (bucket_key, window_start)
        )
    """)
    op.execute("""
        CREATE INDEX identity_login_attempts_window ON atlas.identity_login_attempts (window_start)
    """)
    op.execute("""
        CREATE TABLE atlas.audit_events (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            occurred_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            actor_id uuid,
            actor_role text,
            action text NOT NULL CHECK (action IN (
                'auth.invitation_issue', 'auth.invitation_accept', 'auth.login', 'auth.logout',
                'auth.credential_reissue', 'user.role_grant', 'user.role_revoke', 'audit.read'
            )),
            target_type text CHECK (target_type IN ('user','invitation','session','audit')),
            target_id uuid,
            outcome text NOT NULL CHECK (outcome IN ('success','denied','failure')),
            request_id uuid NOT NULL,
            metadata jsonb NOT NULL DEFAULT '{}' CHECK (
                metadata = '{}'::jsonb OR (
                    action IN ('auth.invitation_issue', 'user.role_grant', 'user.role_revoke')
                    AND jsonb_typeof(metadata) = 'object' AND metadata ? 'role'
                    AND metadata - 'role' = '{}'::jsonb
                    AND COALESCE(metadata->>'role', '') IN
                        ('worker','data_admin','legal_reviewer','rules_admin','auditor')
                )
            )
        )
    """)
    op.execute("CREATE INDEX audit_request ON atlas.audit_events (request_id)")
    op.execute("""
        CREATE FUNCTION atlas.reject_audit_mutation() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'Audit events are append-only';
        END;
        $$
    """)
    op.execute("""
        CREATE TRIGGER audit_append_only BEFORE UPDATE OR DELETE OR TRUNCATE ON atlas.audit_events
            FOR EACH STATEMENT EXECUTE FUNCTION atlas.reject_audit_mutation()
    """)
    op.execute("GRANT USAGE ON SCHEMA atlas TO themis_app")
    op.execute(
        "GRANT SELECT, INSERT ON atlas.identity_users, atlas.identity_user_roles TO themis_app"
    )
    op.execute("""
        GRANT SELECT, UPDATE (consumed_at, consumed_by, intended_password_hash)
            ON atlas.identity_invitations TO themis_app
    """)
    op.execute("""
        GRANT SELECT, INSERT, UPDATE (last_seen_at, revoked_at)
            ON atlas.identity_sessions TO themis_app
    """)
    op.execute(
        "GRANT SELECT, INSERT, UPDATE, DELETE ON atlas.identity_login_attempts TO themis_app"
    )
    op.execute("GRANT SELECT, INSERT ON atlas.audit_events TO themis_app")


def downgrade() -> None:
    op.execute("REVOKE USAGE ON SCHEMA atlas FROM themis_app")
    for table in (
        "audit_events",
        "identity_login_attempts",
        "identity_sessions",
        "identity_invitations",
        "identity_user_roles",
        "identity_users",
    ):
        op.execute(f"DROP TABLE atlas.{table}")
    op.execute("DROP FUNCTION atlas.reject_audit_mutation()")

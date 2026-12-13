"""Store the PostgreSQL checkpoint and grant narrow logical deletion privileges."""

from alembic import op

revision = "0006_deletion_recovery"
down_revision = "0005_synthetic_cases"
branch_labels = None
depends_on = None

ACTIONS = """
'auth.invitation_issue','auth.invitation_accept','auth.login','auth.logout',
'auth.credential_reissue','user.role_grant','user.role_revoke','audit.read',
'source.create','import.dry_run','import.commit','import.reject',
'case.create','case.read','case.update'
"""
TARGETS = "'user','invitation','session','audit','source','import','case'"


def audit_constraints(actions: str, targets: str, suffix: str = "") -> None:
    for column, values in (("action", actions), ("target_type", targets)):
        op.execute(f"ALTER TABLE atlas.audit_events DROP CONSTRAINT audit_events_{column}_check")
        op.execute(
            f"ALTER TABLE atlas.audit_events ADD CONSTRAINT audit_events_{column}_check "
            f"CHECK ({column} IN ({values})) {suffix}"
        )


def upgrade() -> None:
    audit_constraints(
        ACTIONS + ",'case.delete','user.delete','case.purge','account.purge',"
        "'backup.restore','tombstones.reapply'",
        TARGETS + ",'backup'",
    )
    op.execute("""
        CREATE TABLE atlas.lifecycle_checkpoint (
            singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
            identity uuid NOT NULL,
            epoch uuid NOT NULL,
            sequence bigint NOT NULL CHECK (sequence >= 0),
            digest text NOT NULL CHECK (digest ~ '^[0-9a-f]{64}$')
        );
        GRANT SELECT ON atlas.lifecycle_checkpoint TO themis_app;
        CREATE POLICY casework_lifecycle_operator ON atlas.casework_cases
            TO themis_migrator USING (true) WITH CHECK (true);
        CREATE FUNCTION atlas.apply_tombstone(
            object_kind text, object_id uuid, requested_at timestamptz,
            next_sequence bigint, next_digest text
        ) RETURNS void LANGUAGE plpgsql SET search_path TO pg_catalog AS $$
        BEGIN
            UPDATE atlas.lifecycle_checkpoint SET sequence=next_sequence, digest=next_digest
             WHERE singleton AND sequence=next_sequence-1;
            IF NOT FOUND THEN
                RAISE EXCEPTION 'Lifecycle checkpoint mismatch';
            END IF;
            IF object_kind='case' THEN
                UPDATE atlas.casework_cases SET deleted_at=requested_at WHERE id=object_id
                  AND (deleted_at IS NULL OR deleted_at > requested_at);
            ELSIF object_kind='user' THEN
                UPDATE atlas.identity_users SET status='deleted', deleted_at=requested_at,
                       updated_at=greatest(updated_at, requested_at)
                 WHERE id=object_id AND (deleted_at IS NULL OR deleted_at > requested_at);
                UPDATE atlas.casework_cases SET deleted_at=requested_at WHERE owner_id=object_id
                  AND (deleted_at IS NULL OR deleted_at > requested_at);
                UPDATE atlas.identity_sessions SET revoked_at=requested_at WHERE user_id=object_id
                  AND revoked_at IS NULL;
                UPDATE atlas.identity_invitations SET consumed_at=requested_at,
                       intended_password_hash=NULL
                 WHERE consumed_at IS NULL AND intended_identity=(
                    SELECT email FROM atlas.identity_users WHERE id=object_id
                 );
            ELSE
                RAISE EXCEPTION 'Invalid lifecycle object';
            END IF;
        END;
        $$;
        REVOKE ALL ON FUNCTION atlas.apply_tombstone(text,uuid,timestamptz,bigint,text) FROM PUBLIC;
        CREATE FUNCTION atlas.confirm_own_tombstone(
            object_kind text, object_id uuid, requested_at timestamptz,
            next_sequence bigint, next_digest text
        ) RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog AS $$
        DECLARE actor text := current_setting('app.user_id', true);
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM atlas.identity_users WHERE id::text=actor AND status='active'
            ) OR NOT (
                (object_kind='user' AND object_id::text=actor) OR
                (object_kind='case' AND EXISTS (
                    SELECT 1 FROM atlas.casework_cases c JOIN atlas.identity_user_roles r
                    ON r.user_id=c.owner_id AND r.role='worker'
                    WHERE c.id=object_id AND c.owner_id::text=actor AND c.deleted_at IS NULL
                ))
            ) THEN
                RAISE EXCEPTION 'Lifecycle object unavailable';
            END IF;
            PERFORM atlas.apply_tombstone(
                object_kind,object_id,requested_at,next_sequence,next_digest
            );
        END;
        $$;
        REVOKE ALL ON FUNCTION atlas.confirm_own_tombstone(text,uuid,timestamptz,bigint,text)
            FROM PUBLIC;
        GRANT EXECUTE ON FUNCTION atlas.confirm_own_tombstone(text,uuid,timestamptz,bigint,text)
            TO themis_app;
    """)


def downgrade() -> None:
    op.execute("""
        DROP FUNCTION atlas.confirm_own_tombstone(text,uuid,timestamptz,bigint,text);
        DROP FUNCTION atlas.apply_tombstone(text,uuid,timestamptz,bigint,text);
        DROP POLICY casework_lifecycle_operator ON atlas.casework_cases;
        DROP TABLE atlas.lifecycle_checkpoint;
    """)
    # Historical audit actions survive downgrade to 0005.
    audit_constraints(ACTIONS, TARGETS, "NOT VALID")

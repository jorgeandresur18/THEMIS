"""Role of the private research panel (053, ADR-0035, Proposed).

Adds ``research_admin`` to the identity catalogue of domain A, so the researcher in charge signs
in to the private panel (``themis.admin``) with the existing accounts, sessions, lockout and
audit. The role grants nothing in domain A: no route of the shared API checks it. Two audit
actions record the panel's reads and its controlled aggregate exports; their target is the
research campaign, never a response. The downgrade refuses while the role or its events exist.
"""

from alembic import op

revision = "0013_research_admin"
down_revision = "0012_ued_directory"
branch_labels = None
depends_on = None

OLD_ROLES = "'worker','data_admin','legal_reviewer','rules_admin','auditor'"
NEW_ROLES = OLD_ROLES + ",'research_admin'"
NUMBER = r"-(00[1-9]|0[1-9][0-9]|[1-9][0-9]{2})@example[.]test$"
OLD_EMAIL = r"^(worker|data_admin|legal_reviewer|rules_admin|auditor)" + NUMBER
NEW_EMAIL = r"^(worker|data_admin|legal_reviewer|rules_admin|auditor|research_admin)" + NUMBER
# The action and target lists of 0010_versioned_rules (BASE + rule actions), unchanged here.
OLD_ACTIONS = """'auth.invitation_issue','auth.invitation_accept','auth.login','auth.logout',
    'auth.credential_reissue','user.role_grant','user.role_revoke','audit.read',
    'source.create','import.dry_run','import.commit','import.reject',
    'case.create','case.read','case.update','case.delete','user.delete','case.purge',
    'account.purge','backup.restore','tombstones.reapply',
    'obligation.create','obligation.read','obligation.update','obligation.delete',
    'payment.create','payment.read','payment.update','payment.void','allocation.replace',
    'rule.register','rule.review','rule.activate','rule.retire'"""
NEW_ACTIONS = OLD_ACTIONS + ",'research.panel_read','research.export'"
OLD_TARGETS = (
    "'user','invitation','session','audit','source','import','case','backup','obligation',"
    "'payment','rule','policy'"
)
NEW_TARGETS = OLD_TARGETS + ",'research'"


def _metadata(roles: str) -> str:
    return f"""
        metadata = '{{}}'::jsonb OR (
            action IN ('auth.invitation_issue', 'user.role_grant', 'user.role_revoke')
            AND jsonb_typeof(metadata) = 'object' AND metadata ? 'role'
            AND metadata - 'role' = '{{}}'::jsonb
            AND COALESCE(metadata->>'role', '') IN ({roles})
        )"""


def _constraints(roles: str, email: str, actions: str, targets: str) -> None:
    for table, name, check in (
        ("identity_users", "identity_users_email_check", f"email ~ '{email}'"),
        ("identity_user_roles", "identity_user_roles_role_check", f"role IN ({roles})"),
        (
            "identity_invitations",
            "identity_invitations_intended_identity_check",
            f"intended_identity ~ '{email}'",
        ),
        (
            "identity_invitations",
            "identity_invitations_intended_role_check",
            f"intended_role IN ({roles})",
        ),
        (
            "identity_login_attempts",
            "identity_login_attempts_bucket_key_check",
            f"bucket_key IN ('global','unknown') OR bucket_key ~ '{email}'",
        ),
        ("audit_events", "audit_events_action_check", f"action IN ({actions})"),
        ("audit_events", "audit_events_target_type_check", f"target_type IN ({targets})"),
    ):
        op.execute(f"ALTER TABLE atlas.{table} DROP CONSTRAINT {name}")
        op.execute(f"ALTER TABLE atlas.{table} ADD CONSTRAINT {name} CHECK ({check})")
    # 0002 declared the metadata check at table level, so PostgreSQL named it after the table;
    # it is found by its definition and recreated with an explicit name.
    op.execute("""
        DO $$
        DECLARE found name;
        BEGIN
            FOR found IN SELECT conname FROM pg_constraint
                          WHERE conrelid = 'atlas.audit_events'::regclass AND contype = 'c'
                            AND pg_get_constraintdef(oid) LIKE '%jsonb_typeof(metadata)%'
            LOOP
                EXECUTE format('ALTER TABLE atlas.audit_events DROP CONSTRAINT %I', found);
            END LOOP;
        END
        $$
    """)
    op.execute(
        f"ALTER TABLE atlas.audit_events ADD CONSTRAINT audit_events_metadata_check "
        f"CHECK ({_metadata(roles)})"
    )


def upgrade() -> None:
    _constraints(NEW_ROLES, NEW_EMAIL, NEW_ACTIONS, NEW_TARGETS)


def downgrade() -> None:
    op.execute("""
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM atlas.identity_user_roles WHERE role = 'research_admin')
               OR EXISTS (SELECT 1 FROM atlas.identity_invitations
                          WHERE intended_role = 'research_admin')
               OR EXISTS (SELECT 1 FROM atlas.audit_events
                          WHERE action IN ('research.panel_read', 'research.export')
                             OR target_type = 'research'
                             OR metadata->>'role' = 'research_admin') THEN
                RAISE EXCEPTION 'research_admin is in use: downgrade refused';
            END IF;
        END
        $$
    """)
    _constraints(OLD_ROLES, OLD_EMAIL, OLD_ACTIONS, OLD_TARGETS)

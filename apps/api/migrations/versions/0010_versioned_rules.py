"""Internal experimental rule registry and versioned evidence policies."""

import re
from pathlib import Path

from alembic import op

revision = "0010_versioned_rules"
down_revision = "0009_affiliation_evidence"
branch_labels = None
depends_on = None

BASE = """'auth.invitation_issue','auth.invitation_accept','auth.login','auth.logout',
    'auth.credential_reissue','user.role_grant','user.role_revoke','audit.read',
    'source.create','import.dry_run','import.commit','import.reject',
    'case.create','case.read','case.update','case.delete','user.delete','case.purge',
    'account.purge','backup.restore','tombstones.reapply',
    'obligation.create','obligation.read','obligation.update','obligation.delete',
    'payment.create','payment.read','payment.update','payment.void','allocation.replace'"""
TARGETS = (
    "'user','invitation','session','audit','source','import','case','backup','obligation','payment'"
)


def audit_constraints(actions: str, targets: str, suffix: str = "") -> None:
    for column, allowed in (("action", actions), ("target_type", targets)):
        op.execute(f"ALTER TABLE atlas.audit_events DROP CONSTRAINT audit_events_{column}_check")
        op.execute(
            f"ALTER TABLE atlas.audit_events ADD CONSTRAINT audit_events_{column}_check "
            f"CHECK ({column} IN ({allowed})) {suffix}"
        )


def upgrade() -> None:
    audit_constraints(
        BASE + ",'rule.register','rule.review','rule.activate','rule.retire'",
        TARGETS + ",'rule','policy'",
    )
    sql = Path(__file__).with_suffix(".sql").read_text(encoding="utf-8")
    # SQLAlchemy otherwise treats colons inside canonical JSON literals as binds.
    op.execute(re.sub(r"(?<!:):(?=\w)", r"\\:", sql))


def downgrade() -> None:
    op.execute("""
        DROP FUNCTION atlas.rule_change(bytea,uuid,text,bytea);
        DROP FUNCTION atlas.rule_register(bytea,bytea);
        DROP FUNCTION atlas.rule_actor(bytea,text);
        ALTER TABLE atlas.evidence_checks DROP CONSTRAINT evidence_checks_policy_version;
        DROP TABLE atlas.rule_reviews, atlas.legal_rule_versions, atlas.legal_rules,
                   atlas.evidence_policy_versions, atlas.rule_registry;
    """)
    op.execute("DROP FUNCTION atlas.guard_rule_version()")
    # Keep historical audit records; the previous schema rejects new rule actions.
    audit_constraints(BASE, TARGETS, "NOT VALID")

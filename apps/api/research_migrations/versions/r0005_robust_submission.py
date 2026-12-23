"""Robust submission and withdrawal, and TRUNCATE guards (ADR-0027 Proposed, 024-F.1 E2, R0/S0)."""

from pathlib import Path

from alembic import op

revision = "r0005_robust_submission"
down_revision = "r0004_withdrawal"
branch_labels = None
depends_on = None


def upgrade() -> None:
    directory = Path(__file__).with_suffix("")
    for name in ("01_robust_submission.sql", "02_truncate_guards.sql"):
        op.get_bind().exec_driver_sql(
            (directory / name).read_text(encoding="utf-8"),
            execution_options={"no_parameters": True},
        )


def downgrade() -> None:
    # Reversal is restoring the pre-migration backup (as ADR-0026 and ADR-0023 §11).
    raise RuntimeError("No se permite degradar el almacenamiento científico")

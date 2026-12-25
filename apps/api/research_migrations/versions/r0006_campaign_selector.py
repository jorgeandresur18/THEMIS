"""The selector snapshot fixed by a synthetic S1 campaign (HER-10b, ADR-0028 D28-10).

r0006 since the reconciliation with E2 (024-F.28): it follows r0005_robust_submission."""

from pathlib import Path

from alembic import op

revision = "r0006_campaign_selector"
down_revision = "r0005_robust_submission"
branch_labels = None
depends_on = None


def upgrade() -> None:
    sql = (Path(__file__).with_suffix("") / "01_selector.sql").read_text(encoding="utf-8")
    op.get_bind().exec_driver_sql(sql, execution_options={"no_parameters": True})


def downgrade() -> None:
    # Reversal is restoring the pre-migration backup (ADR-0026, as ADR-0023 §11).
    raise RuntimeError("No se permite degradar el almacenamiento científico")

"""The operator's time-based purges (027): R-E2-2 and the end of a campaign's withdrawal term."""

from pathlib import Path

from alembic import op

revision = "r0007_operator_purge"
down_revision = "r0006_campaign_selector"
branch_labels = None
depends_on = None


def upgrade() -> None:
    sql = (Path(__file__).with_suffix("") / "01_purge.sql").read_text(encoding="utf-8")
    op.get_bind().exec_driver_sql(sql, execution_options={"no_parameters": True})


def downgrade() -> None:
    # Reversal is restoring the pre-migration backup (ADR-0026, as ADR-0023 §11).
    raise RuntimeError("No se permite degradar el almacenamiento científico")

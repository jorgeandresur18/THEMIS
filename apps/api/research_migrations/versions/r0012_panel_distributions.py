"""Every closed question of S1 and CD-3 to CD-5 in the private panel, aggregates only (056)."""

from pathlib import Path

from alembic import op

revision = "r0012_panel_distributions"
down_revision = "r0011_panel_monitor"
branch_labels = None
depends_on = None


def upgrade() -> None:
    sql = (Path(__file__).with_suffix("") / "01_panel_distributions.sql").read_text(
        encoding="utf-8"
    )
    op.get_bind().exec_driver_sql(sql, execution_options={"no_parameters": True})


def downgrade() -> None:
    # Reversal is restoring the pre-migration backup (ADR-0026, as ADR-0023 §11).
    raise RuntimeError("No se permite degradar el almacenamiento científico")

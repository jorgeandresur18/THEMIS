"""Aggregate functions of the private panel for research_monitor (053, ADR-0035, RR-053-1)."""

from pathlib import Path

from alembic import op

revision = "r0011_panel_monitor"
down_revision = "r0010_dataset_profile"
branch_labels = None
depends_on = None


def upgrade() -> None:
    sql = (Path(__file__).with_suffix("") / "01_panel_monitor.sql").read_text(encoding="utf-8")
    op.get_bind().exec_driver_sql(sql, execution_options={"no_parameters": True})


def downgrade() -> None:
    # Reversal is restoring the pre-migration backup (ADR-0026, as ADR-0023 §11).
    raise RuntimeError("No se permite degradar el almacenamiento científico")

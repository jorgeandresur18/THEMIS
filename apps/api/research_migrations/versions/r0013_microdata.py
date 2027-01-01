"""The responsable's view and encrypted export of each response, research_microdata (057)."""

from pathlib import Path

from alembic import op

revision = "r0013_microdata"
down_revision = "r0012_panel_distributions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    sql = (Path(__file__).with_suffix("") / "01_microdata.sql").read_text(encoding="utf-8")
    op.get_bind().exec_driver_sql(sql, execution_options={"no_parameters": True})


def downgrade() -> None:
    # Reversal is restoring the pre-migration backup (ADR-0026, as ADR-0023 §11).
    raise RuntimeError("No se permite degradar el almacenamiento científico")

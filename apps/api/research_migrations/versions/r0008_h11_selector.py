"""An S1 campaign may pin the H11 snapshot of real organisations (ADR-0030, R0/S0 pilot)."""

from pathlib import Path

from alembic import op

revision = "r0008_h11_selector"
down_revision = "r0007_operator_purge"
branch_labels = None
depends_on = None


def upgrade() -> None:
    sql = (Path(__file__).with_suffix("") / "01_h11_selector.sql").read_text(encoding="utf-8")
    op.get_bind().exec_driver_sql(sql, execution_options={"no_parameters": True})


def downgrade() -> None:
    # Reversal is restoring the pre-migration backup (ADR-0026, as ADR-0023 §11).
    raise RuntimeError("No se permite degradar el almacenamiento científico")

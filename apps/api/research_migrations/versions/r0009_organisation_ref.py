"""Stable internal organisation reference outside the answers (ADR-0031, R0/S0 pilot)."""

from pathlib import Path

from alembic import op

revision = "r0009_organisation_ref"
down_revision = "r0008_h11_selector"
branch_labels = None
depends_on = None


def upgrade() -> None:
    sql = (Path(__file__).with_suffix("") / "01_organisation_ref.sql").read_text(encoding="utf-8")
    op.get_bind().exec_driver_sql(sql, execution_options={"no_parameters": True})


def downgrade() -> None:
    # Reversal is restoring the pre-migration backup (ADR-0026, as ADR-0023 §11).
    raise RuntimeError("No se permite degradar el almacenamiento científico")

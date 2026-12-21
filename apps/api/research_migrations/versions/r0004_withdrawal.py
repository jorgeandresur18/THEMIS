"""Synthetic withdrawal with a code and the publication registry (MNE-11, ADR-0026)."""

from pathlib import Path

from alembic import op

revision = "r0004_withdrawal"
down_revision = "r0003_snapshots"
branch_labels = None
depends_on = None


def upgrade() -> None:
    directory = Path(__file__).with_suffix("")
    for name in ("01_withdrawal.sql", "02_publications.sql"):
        op.get_bind().exec_driver_sql(
            (directory / name).read_text(encoding="utf-8"),
            execution_options={"no_parameters": True},
        )


def downgrade() -> None:
    # Reversal is restoring the pre-migration backup (ADR-0026, as ADR-0023 §11).
    raise RuntimeError("No se permite degradar el almacenamiento científico")

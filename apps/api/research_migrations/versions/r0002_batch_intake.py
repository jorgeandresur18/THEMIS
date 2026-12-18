"""Atomic batch intake of the synthetic channel C (HER-05, ADR-0023, S0 v0.4)."""

from pathlib import Path

from alembic import op

revision = "r0002_batch_intake"
down_revision = "r0001_scientific_storage"
branch_labels = None
depends_on = None


def upgrade() -> None:
    directory = Path(__file__).with_suffix("")
    for name in ("01_batches.sql",):
        op.get_bind().exec_driver_sql(
            (directory / name).read_text(encoding="utf-8"),
            execution_options={"no_parameters": True},
        )


def downgrade() -> None:
    # Reversal is restoring the pre-migration backup B0 with stage E1 (ADR-0023 §11).
    raise RuntimeError("No se permite degradar el almacenamiento científico")

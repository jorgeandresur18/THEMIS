"""Initial schema for the isolated synthetic research storage."""

from pathlib import Path

from alembic import op

revision = "r0001_scientific_storage"
down_revision = None
branch_labels = ("research",)
depends_on = None


def upgrade() -> None:
    directory = Path(__file__).with_suffix("")
    for name in ("01_versions.sql", "02_admission.sql", "03_campaign_operations.sql"):
        op.get_bind().exec_driver_sql(
            (directory / name).read_text(encoding="utf-8"),
            execution_options={"no_parameters": True},
        )


def downgrade() -> None:
    raise RuntimeError("No se permite degradar el almacenamiento científico")

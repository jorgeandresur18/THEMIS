"""Track the ATLAS baseline without creating domain tables."""

revision = "0001_atlas"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Only Alembic's own version table is needed at this stage."""


def downgrade() -> None:
    """There are no domain objects to remove."""

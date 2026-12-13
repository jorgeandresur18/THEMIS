"""Provision the immutable, local DIK-03 fixture (catalog v1)."""

from alembic import op

revision = "0003_synthetic_directory"
down_revision = "0002_identity_audit"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE atlas.directory_companies (
            catalog_number integer PRIMARY KEY CHECK (catalog_number BETWEEN 1 AND 36),
            id uuid GENERATED ALWAYS AS (
                ('00000000-0000-4000-8000-' || lpad(catalog_number::text, 12, '0'))::uuid
            ) STORED UNIQUE,
            tax_id text GENERATED ALWAYS AS (
                'SYN' || lpad(catalog_number::text, 10, '0')
            ) STORED UNIQUE,
            legal_name text GENERATED ALWAYS AS (
                'EMPRESA SINTÉTICA ' || lpad(catalog_number::text, 10, '0') || ' S.A.'
            ) STORED,
            legal_name_norm text COLLATE "C" GENERATED ALWAYS AS (
                'empresa sintetica ' || lpad(catalog_number::text, 10, '0') || ' s.a.'
            ) STORED,
            sector_code text GENERATED ALWAYS AS (
                (ARRAY['manufacturing','commerce','services'])[(catalog_number - 1) % 3 + 1]
            ) STORED,
            province text GENERATED ALWAYS AS (
                (ARRAY['Azuay','Guayas','Pichincha'])[((catalog_number - 1) / 3) % 3 + 1]
            ) STORED,
            tax_status text GENERATED ALWAYS AS (
                (ARRAY['active','inactive',NULL::text])[((catalog_number - 1) / 9) % 3 + 1]
            ) STORED
        )
    """)
    op.execute("""
        INSERT INTO atlas.directory_companies (catalog_number)
        SELECT generate_series(1, 36)
    """)
    op.execute("GRANT SELECT ON atlas.directory_companies TO themis_app")


def downgrade() -> None:
    op.execute("DROP TABLE atlas.directory_companies")

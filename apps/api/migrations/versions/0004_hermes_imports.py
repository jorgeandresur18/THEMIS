"""Register synthetic sources, import evidence, and restricted publication."""

from alembic import op

revision = "0004_hermes_imports"
down_revision = "0003_synthetic_directory"
branch_labels = None
depends_on = None

BASE_ACTIONS = """
'auth.invitation_issue','auth.invitation_accept','auth.login','auth.logout',
'auth.credential_reissue','user.role_grant','user.role_revoke','audit.read'
"""
BASE_TARGETS = "'user','invitation','session','audit'"


def audit_constraints(actions: str, targets: str, suffix: str = "") -> None:
    for column, values in (("action", actions), ("target_type", targets)):
        op.execute(f"ALTER TABLE atlas.audit_events DROP CONSTRAINT audit_events_{column}_check")
        op.execute(
            f"ALTER TABLE atlas.audit_events ADD CONSTRAINT audit_events_{column}_check "
            f"CHECK ({column} IN ({values})) {suffix}"
        )


def upgrade() -> None:
    audit_constraints(
        BASE_ACTIONS + ",'source.create','import.dry_run','import.commit','import.reject'",
        BASE_TARGETS + ",'source','import'",
    )
    op.execute("""
        CREATE TABLE atlas.hermes_manifest_versions (
            version text PRIMARY KEY,
            sequence integer NOT NULL UNIQUE CHECK (sequence > 0),
            reference_date date NOT NULL,
            manifest_sha256 text NOT NULL CHECK (manifest_sha256 ~ '^[0-9a-f]{64}$')
        );
        INSERT INTO atlas.hermes_manifest_versions VALUES
            ('1.0.0', 1, '2026-12-13',
             '5576ad041a984ecd7cb8b10c78e03798024a915797a29d1f60739878937ff334'),
            ('1.0.1', 2, '2026-12-14',
             'c87c249766d2e61cb88b64cf48e97b9d801919dc9c239770b102774efbc3fb19');
        CREATE TABLE atlas.hermes_sources (
            id uuid PRIMARY KEY,
            code text NOT NULL UNIQUE CHECK (code = 'SYN-DIRECTORY'),
            registered_at timestamptz NOT NULL DEFAULT now()
        );
        CREATE TABLE atlas.hermes_imports (
            id uuid PRIMARY KEY,
            source_id uuid NOT NULL REFERENCES atlas.hermes_sources,
            source_version text NOT NULL REFERENCES atlas.hermes_manifest_versions,
            file_sha256 text NOT NULL CHECK (file_sha256 ~ '^[0-9a-f]{64}$'),
            dry_run boolean NOT NULL,
            status text NOT NULL CHECK (status IN ('previewed','rejected','committed')),
            rows_total integer NOT NULL CHECK (rows_total >= 0),
            rows_ok integer NOT NULL CHECK (rows_ok >= 0),
            rows_rejected integer NOT NULL CHECK (rows_rejected >= 0),
            imported_by uuid REFERENCES atlas.identity_users ON DELETE SET NULL,
            created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            CHECK (rows_total = rows_ok + rows_rejected),
            CHECK (status <> 'committed' OR (NOT dry_run AND rows_ok > 0)),
            CHECK (status <> 'previewed' OR dry_run)
        );
        CREATE UNIQUE INDEX hermes_committed_version ON atlas.hermes_imports
            (source_id, source_version) WHERE status='committed';
        CREATE TABLE atlas.hermes_row_errors (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            import_id uuid NOT NULL REFERENCES atlas.hermes_imports ON DELETE CASCADE,
            row_number integer NOT NULL CHECK (row_number >= 0),
            field text NOT NULL CHECK (field IN (
                'file','tax_id_kind','tax_id','legal_name','taxpayer_type','tax_status',
                'sector_code','province','source_updated_at'
            )),
            error_code text NOT NULL CHECK (error_code IN (
                'invalid_header','invalid_csv','invalid_encoding','too_many_rows','row_shape',
                'unknown_identifier','duplicate_identifier','manifest_mismatch','no_valid_rows'
            ))
        );
        CREATE INDEX hermes_errors_import ON atlas.hermes_row_errors (import_id, row_number, id);
        CREATE TABLE atlas.directory_publications (
            catalog_number integer PRIMARY KEY REFERENCES atlas.directory_companies,
            import_id uuid NOT NULL REFERENCES atlas.hermes_imports
        );
        CREATE VIEW atlas.directory_current AS
            SELECT c.*, COALESCE(s.code,'SYN-DIRECTORY') AS source_code,
                   COALESCE(m.version,'1.0.0') AS source_version,
                   COALESCE(m.reference_date, DATE '2026-12-13') AS source_updated_at,
                   i.created_at AS imported_at
              FROM atlas.directory_companies c
              LEFT JOIN atlas.directory_publications p USING (catalog_number)
              LEFT JOIN atlas.hermes_imports i ON i.id=p.import_id
              LEFT JOIN atlas.hermes_sources s ON s.id=i.source_id
              LEFT JOIN atlas.hermes_manifest_versions m ON m.version=i.source_version;
        GRANT SELECT ON atlas.hermes_manifest_versions, atlas.directory_current TO themis_app;
        GRANT SELECT, INSERT ON atlas.hermes_sources, atlas.hermes_imports,
                                atlas.hermes_row_errors TO themis_app;
    """)
    op.execute("""
        CREATE FUNCTION atlas.hermes_publish(batch uuid, numbers integer[]) RETURNS void
        LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog AS $$
        DECLARE revision integer; accepted integer; affected integer;
        BEGIN
            SELECT m.sequence, i.rows_ok INTO revision, accepted
              FROM atlas.hermes_imports i
              JOIN atlas.hermes_manifest_versions m ON m.version=i.source_version
              JOIN atlas.identity_user_roles r ON r.user_id=i.imported_by AND r.role='data_admin'
              JOIN atlas.identity_users u ON u.id=i.imported_by AND u.status='active'
             WHERE i.id=batch AND i.status='committed'
               AND i.imported_by::text=current_setting('app.user_id', true);
            IF NOT FOUND OR accepted IS DISTINCT FROM cardinality(numbers) OR EXISTS (
                SELECT 1 FROM atlas.hermes_imports i
                JOIN atlas.hermes_manifest_versions m ON m.version=i.source_version
                WHERE i.status='committed' AND m.sequence > revision
            ) THEN
                RAISE EXCEPTION 'Invalid synthetic publication';
            END IF;
            INSERT INTO atlas.directory_publications (catalog_number, import_id)
                SELECT DISTINCT n, batch FROM unnest(numbers) AS row_number(n)
                JOIN atlas.directory_companies c ON c.catalog_number=n
                ON CONFLICT (catalog_number) DO UPDATE SET import_id=EXCLUDED.import_id;
            GET DIAGNOSTICS affected = ROW_COUNT;
            IF affected <> accepted THEN
                RAISE EXCEPTION 'Invalid synthetic membership';
            END IF;
        END;
        $$;
        REVOKE ALL ON FUNCTION atlas.hermes_publish(uuid, integer[]) FROM PUBLIC;
        GRANT EXECUTE ON FUNCTION atlas.hermes_publish(uuid, integer[]) TO themis_app;
    """)


def downgrade() -> None:
    op.execute("""
        DROP VIEW atlas.directory_current;
        DROP FUNCTION atlas.hermes_publish(uuid, integer[]);
        DROP TABLE atlas.directory_publications, atlas.hermes_row_errors, atlas.hermes_imports,
                   atlas.hermes_sources, atlas.hermes_manifest_versions;
    """)
    # Preserve already appended events when reverting the feature.
    audit_constraints(BASE_ACTIONS, BASE_TARGETS, "NOT VALID")

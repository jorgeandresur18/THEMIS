"""Unified Employer Directory storage, synthetic only (HER-09; ADR-0028 D28-01, R0/S0).

Immutable source releases, rejection counts, organisations, establishments, attribute claims,
precedence sets and catalogue releases. Natural persons cannot be stored: no class column admits
them and claims of class are checked. A revoked source accepts no new release. Only the
dedicated login ``themis_ued_importer`` (infra/postgres/ued-role-grants.sql) may write; the
application role has no privilege on these tables. The downgrade refuses when data exist.
"""

from alembic import op

revision = "0012_ued_directory"
down_revision = "0011_temporal_attribution"
branch_labels = None
depends_on = None

SHA = "~ '^[0-9a-f]{64}$'"
CLASSES = "'company','public_entity','eps_organization','nonprofit','other_non_natural'"
REASONS = (
    "'natural_person','unknown_class','missing_identifier','invalid_identifier',"
    "'invalid_value','not_synthetic','malformed_row','conflicting_duplicate',"
    "'excluded_identifier','unlinked_establishment','unclassified_identifier'"
)
ATTRIBUTES = (
    "'organization_class','legal_name','trade_name','former_names','source_nature_code',"
    "'activity_code','activity_scheme','registry_status','registry_province','establishments'"
)
IMMUTABLE = (
    "ued_source_releases",
    "ued_rejection_counts",
    "ued_organizations",
    "ued_establishments",
    "ued_claims",
    "ued_precedence_sets",
    "ued_catalog_releases",
    "ued_catalog_sources",
    "ued_catalog_carried",
)
TABLES = ("ued_sources", *IMMUTABLE)


def upgrade() -> None:
    op.execute(f"""
        CREATE TABLE atlas.ued_sources (
            code text PRIMARY KEY CHECK (code ~ '^SYN-[A-Z0-9]{{2,16}}$'),
            institution text NOT NULL CHECK (length(institution) BETWEEN 1 AND 200),
            dataset text NOT NULL CHECK (length(dataset) BETWEEN 1 AND 200),
            license_status text NOT NULL CHECK (license_status IN ('synthetic','revoked')),
            terms_reference text NOT NULL CHECK (length(terms_reference) BETWEEN 1 AND 300),
            terms_verified_on date,
            revoked_at timestamptz,
            registered_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            CHECK ((license_status = 'revoked') = (revoked_at IS NOT NULL))
        );
        CREATE TABLE atlas.ued_source_releases (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            source_code text NOT NULL REFERENCES atlas.ued_sources,
            mode text NOT NULL CHECK (mode IN ('P1_file','P2_distribution','P3_service')),
            origin text CHECK (origin ~ '^http://127\\.0\\.0\\.1:[1-9][0-9]{{3,4}}/'),
            published_version text NOT NULL CHECK (published_version ~ '^[A-Za-z0-9._-]{{1,40}}$'),
            obtained_on date NOT NULL,
            input_sha256 text NOT NULL CHECK (input_sha256 {SHA}),
            contract_version text NOT NULL CHECK (length(contract_version) BETWEEN 1 AND 80),
            contract_sha256 text NOT NULL CHECK (contract_sha256 {SHA}),
            minimized boolean NOT NULL,
            records_sha256 text NOT NULL CHECK (records_sha256 {SHA}),
            rows_read integer NOT NULL CHECK (rows_read >= 0),
            rows_admitted integer NOT NULL CHECK (rows_admitted BETWEEN 0 AND rows_read),
            recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            created_xact xid8 NOT NULL DEFAULT pg_current_xact_id(),
            CHECK ((mode = 'P1_file') = (origin IS NULL)),
            UNIQUE (source_code, input_sha256, contract_sha256, records_sha256)
        );
        CREATE TABLE atlas.ued_rejection_counts (
            source_release_id bigint NOT NULL REFERENCES atlas.ued_source_releases,
            reason text NOT NULL CHECK (reason IN ({REASONS})),
            rows integer NOT NULL CHECK (rows > 0),
            PRIMARY KEY (source_release_id, reason)
        );
        CREATE TABLE atlas.ued_organizations (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            id_kind text NOT NULL CHECK (id_kind = 'synthetic'),
            identifier text NOT NULL CHECK (identifier ~ '^SYN[0-9]{{10}}$'),
            UNIQUE (id_kind, identifier)
        );
        CREATE TABLE atlas.ued_establishments (
            organization_id bigint NOT NULL REFERENCES atlas.ued_organizations,
            code text NOT NULL CHECK (code ~ '^[0-9]{{3}}$'),
            PRIMARY KEY (organization_id, code)
        );
        CREATE TABLE atlas.ued_claims (
            source_release_id bigint NOT NULL REFERENCES atlas.ued_source_releases,
            organization_id bigint NOT NULL REFERENCES atlas.ued_organizations,
            attribute text NOT NULL CHECK (attribute IN ({ATTRIBUTES})),
            value jsonb NOT NULL,
            value_norm jsonb,
            PRIMARY KEY (source_release_id, organization_id, attribute),
            CHECK (attribute <> 'organization_class' OR value #>> '{{}}' IN ({CLASSES})),
            CHECK ((value_norm IS NOT NULL)
                   = (attribute IN ('legal_name','trade_name','former_names')))
        );
        CREATE INDEX ued_claims_organization ON atlas.ued_claims (organization_id);
        CREATE TABLE atlas.ued_precedence_sets (
            version text PRIMARY KEY CHECK (version ~ '^SYN-PREC-[0-9]+\\.[0-9]+$'),
            rule jsonb NOT NULL CHECK (jsonb_typeof(rule) = 'object')
        );
        CREATE TABLE atlas.ued_catalog_releases (
            code text PRIMARY KEY CHECK (code ~ '^SYN-UED-[0-9]+\\.[0-9]+\\.[0-9]+$'),
            fingerprint text NOT NULL UNIQUE CHECK (fingerprint {SHA}),
            manifest bytea NOT NULL,
            precedence_version text NOT NULL REFERENCES atlas.ued_precedence_sets,
            previous_code text REFERENCES atlas.ued_catalog_releases,
            organizations integer NOT NULL CHECK (organizations > 0),
            claims integer NOT NULL CHECK (claims > 0),
            recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            created_xact xid8 NOT NULL DEFAULT pg_current_xact_id(),
            CHECK (encode(sha256(manifest), 'hex') = fingerprint),
            CHECK (previous_code IS DISTINCT FROM code)
        );
        CREATE TABLE atlas.ued_catalog_sources (
            catalog_code text NOT NULL REFERENCES atlas.ued_catalog_releases,
            source_release_id bigint NOT NULL REFERENCES atlas.ued_source_releases,
            PRIMARY KEY (catalog_code, source_release_id)
        );
        CREATE TABLE atlas.ued_catalog_carried (
            catalog_code text NOT NULL REFERENCES atlas.ued_catalog_releases,
            organization_id bigint NOT NULL REFERENCES atlas.ued_organizations,
            PRIMARY KEY (catalog_code, organization_id)
        );

        CREATE FUNCTION atlas.ued_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'ued_immutable' USING ERRCODE = 'integrity_constraint_violation';
        END $$;
        CREATE FUNCTION atlas.ued_source_change() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            -- Only a revocation, once: synthetic -> revoked. Nothing else changes or disappears.
            IF TG_OP <> 'UPDATE' OR OLD.license_status <> 'synthetic'
               OR NEW.license_status <> 'revoked'
               OR (NEW.code, NEW.institution, NEW.dataset, NEW.terms_reference,
                   NEW.terms_verified_on, NEW.registered_at)
                  IS DISTINCT FROM (OLD.code, OLD.institution, OLD.dataset,
                   OLD.terms_reference, OLD.terms_verified_on, OLD.registered_at) THEN
                RAISE EXCEPTION 'ued_immutable' USING ERRCODE = 'integrity_constraint_violation';
            END IF;
            RETURN NEW;
        END $$;
        CREATE FUNCTION atlas.ued_licensed() RETURNS trigger LANGUAGE plpgsql AS $$
        DECLARE source text;
        BEGIN
            IF TG_TABLE_NAME = 'ued_source_releases' THEN
                source := NEW.source_code;
            ELSE
                SELECT r.source_code INTO source FROM atlas.ued_source_releases r
                WHERE r.id = NEW.source_release_id;
            END IF;
            -- A revoked licence admits no new import nor any new catalogue release (AC28-41).
            IF NOT EXISTS (SELECT 1 FROM atlas.ued_sources s
                           WHERE s.code = source AND s.license_status = 'synthetic') THEN
                RAISE EXCEPTION 'ued_source_revoked' USING ERRCODE = 'check_violation';
            END IF;
            RETURN NEW;
        END $$;
        -- A release is sealed when the transaction that registered it ends: its claims, counts
        -- and composition can only be added in that same transaction (V-05). The stamp is set
        -- here, never taken from the caller.
        CREATE FUNCTION atlas.ued_stamp() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            NEW.created_xact := pg_current_xact_id();
            RETURN NEW;
        END $$;
        CREATE FUNCTION atlas.ued_sealed() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF TG_TABLE_NAME IN ('ued_claims', 'ued_rejection_counts') THEN
                PERFORM 1 FROM atlas.ued_source_releases r
                WHERE r.id = NEW.source_release_id AND r.created_xact = pg_current_xact_id();
            ELSE
                PERFORM 1 FROM atlas.ued_catalog_releases c
                WHERE c.code = NEW.catalog_code AND c.created_xact = pg_current_xact_id();
            END IF;
            IF NOT FOUND THEN
                RAISE EXCEPTION 'ued_sealed' USING ERRCODE = 'integrity_constraint_violation';
            END IF;
            RETURN NEW;
        END $$;
        CREATE TRIGGER ued_source_releases_stamp BEFORE INSERT ON atlas.ued_source_releases
            FOR EACH ROW EXECUTE FUNCTION atlas.ued_stamp();
        CREATE TRIGGER ued_catalog_releases_stamp BEFORE INSERT ON atlas.ued_catalog_releases
            FOR EACH ROW EXECUTE FUNCTION atlas.ued_stamp();
        CREATE TRIGGER ued_claims_sealed BEFORE INSERT ON atlas.ued_claims
            FOR EACH ROW EXECUTE FUNCTION atlas.ued_sealed();
        CREATE TRIGGER ued_rejection_counts_sealed BEFORE INSERT ON atlas.ued_rejection_counts
            FOR EACH ROW EXECUTE FUNCTION atlas.ued_sealed();
        CREATE TRIGGER ued_catalog_sources_sealed BEFORE INSERT ON atlas.ued_catalog_sources
            FOR EACH ROW EXECUTE FUNCTION atlas.ued_sealed();
        CREATE TRIGGER ued_catalog_carried_sealed BEFORE INSERT ON atlas.ued_catalog_carried
            FOR EACH ROW EXECUTE FUNCTION atlas.ued_sealed();
        CREATE TRIGGER ued_sources_guard BEFORE UPDATE OR DELETE ON atlas.ued_sources
            FOR EACH ROW EXECUTE FUNCTION atlas.ued_source_change();
        CREATE TRIGGER ued_source_releases_licensed BEFORE INSERT ON atlas.ued_source_releases
            FOR EACH ROW EXECUTE FUNCTION atlas.ued_licensed();
        CREATE TRIGGER ued_catalog_sources_licensed BEFORE INSERT ON atlas.ued_catalog_sources
            FOR EACH ROW EXECUTE FUNCTION atlas.ued_licensed();
    """)
    for table in IMMUTABLE:
        op.execute(f"""
            CREATE TRIGGER {table}_immutable BEFORE UPDATE OR DELETE ON atlas.{table}
                FOR EACH ROW EXECUTE FUNCTION atlas.ued_immutable();
            CREATE TRIGGER {table}_no_truncate BEFORE TRUNCATE ON atlas.{table}
                FOR EACH STATEMENT EXECUTE FUNCTION atlas.ued_immutable();
        """)
    op.execute("""
        CREATE TRIGGER ued_sources_no_truncate BEFORE TRUNCATE ON atlas.ued_sources
            FOR EACH STATEMENT EXECUTE FUNCTION atlas.ued_immutable();
        REVOKE ALL ON atlas.ued_sources, atlas.ued_source_releases, atlas.ued_rejection_counts,
            atlas.ued_organizations, atlas.ued_establishments, atlas.ued_claims,
            atlas.ued_precedence_sets, atlas.ued_catalog_releases, atlas.ued_catalog_sources,
            atlas.ued_catalog_carried FROM PUBLIC;
    """)


def downgrade() -> None:
    # Conservative: a directory with data is never dropped by a schema rollback.
    op.execute("""
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM atlas.ued_sources) THEN
                RAISE EXCEPTION 'ued_downgrade_refused: the directory holds data';
            END IF;
        END $$;
    """)
    for table in reversed(TABLES):
        op.execute(f"DROP TABLE atlas.{table}")
    op.execute("""
        DROP FUNCTION atlas.ued_sealed();
        DROP FUNCTION atlas.ued_stamp();
        DROP FUNCTION atlas.ued_licensed();
        DROP FUNCTION atlas.ued_source_change();
        DROP FUNCTION atlas.ued_immutable();
    """)

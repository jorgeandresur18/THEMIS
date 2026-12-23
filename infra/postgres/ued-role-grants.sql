-- Opt in as the local database administrator after 0012, only in a disposable profile (HER-09).
-- The login themis_ued_importer must be provisioned separately: dedicated, unprivileged, no
-- memberships. It runs the local UED commands only: it reads and appends to the directory
-- tables and can revoke a source licence. It has no access to identity, case or other tables,
-- and the application role keeps no privilege on the directory.
\set ON_ERROR_STOP on
BEGIN;
DO $$
BEGIN
    IF current_database() NOT IN ('themis_dev','themis_demo') OR NOT EXISTS (
        SELECT 1 FROM pg_roles r WHERE r.rolname='themis_ued_importer' AND r.rolcanlogin
          AND NOT (r.rolsuper OR r.rolbypassrls OR r.rolcreaterole OR r.rolcreatedb
                   OR r.rolreplication)
          AND NOT EXISTS (SELECT 1 FROM pg_auth_members m WHERE m.member=r.oid))
    THEN
        RAISE EXCEPTION 'Dedicated UED importer role required';
    END IF;
END $$;
SELECT current_database() AS database_name \gset
GRANT CONNECT ON DATABASE :"database_name" TO themis_ued_importer;
GRANT USAGE ON SCHEMA atlas TO themis_ued_importer;
GRANT SELECT, INSERT ON atlas.ued_sources, atlas.ued_source_releases, atlas.ued_rejection_counts,
    atlas.ued_organizations, atlas.ued_establishments, atlas.ued_claims,
    atlas.ued_precedence_sets, atlas.ued_catalog_releases, atlas.ued_catalog_sources,
    atlas.ued_catalog_carried TO themis_ued_importer;
GRANT UPDATE (license_status, revoked_at) ON atlas.ued_sources TO themis_ued_importer;
COMMIT;

-- Opt in as the local database administrator after 0011. The login themis_rules must be
-- provisioned separately: dedicated, unprivileged, no memberships. It can call the registry
-- functions (which also demand a live human session) and read registry metadata only: no
-- identity, session or case tables.
\set ON_ERROR_STOP on
BEGIN;
DO $$
BEGIN
    IF current_database() NOT IN ('themis_dev','themis_demo') OR NOT EXISTS (
        SELECT 1 FROM pg_roles r WHERE r.rolname='themis_rules' AND r.rolcanlogin
          AND NOT (r.rolsuper OR r.rolbypassrls OR r.rolcreaterole OR r.rolcreatedb
                   OR r.rolreplication)
          AND NOT EXISTS (SELECT 1 FROM pg_auth_members m WHERE m.member=r.oid))
    THEN
        RAISE EXCEPTION 'Dedicated rules role required';
    END IF;
END $$;
SELECT current_database() AS database_name \gset
GRANT CONNECT ON DATABASE :"database_name" TO themis_rules;
GRANT USAGE ON SCHEMA atlas TO themis_rules;
GRANT EXECUTE ON FUNCTION atlas.rule_register(bytea,bytea),
    atlas.rule_change(bytea,uuid,text,bytea) TO themis_rules;
GRANT SELECT ON atlas.legal_rules, atlas.legal_rule_versions, atlas.evidence_policy_versions,
    atlas.rule_registry, atlas.evidence_catalog, atlas.lifecycle_checkpoint TO themis_rules;
COMMIT;

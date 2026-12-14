-- Opt in as the local database administrator after 0009. Roles must be
-- provisioned separately as dedicated, unprivileged logins with no memberships.
\set ON_ERROR_STOP on
BEGIN;
DO $$
BEGIN
    IF current_database() NOT IN ('themis_dev','themis_demo') OR
       (SELECT count(*) FROM pg_roles r
        WHERE r.rolname IN ('themis_evidence_approver','themis_evidence_operator')
          AND r.rolcanlogin AND NOT (r.rolsuper OR r.rolbypassrls OR r.rolcreaterole
              OR r.rolcreatedb OR r.rolreplication)
          AND NOT EXISTS (SELECT 1 FROM pg_auth_members m WHERE m.member=r.oid)
       )<>2 THEN
        RAISE EXCEPTION 'Dedicated synthetic evidence roles required';
    END IF;
END $$;
SELECT current_database() AS database_name \gset
GRANT CONNECT ON DATABASE :"database_name" TO themis_evidence_approver, themis_evidence_operator;
GRANT USAGE ON SCHEMA atlas TO themis_evidence_approver, themis_evidence_operator;
GRANT EXECUTE ON FUNCTION
    atlas.evidence_approve(uuid,jsonb,timestamptz,uuid,uuid,integer,text),
    atlas.evidence_revoke(uuid,uuid,uuid,integer,text)
    TO themis_evidence_approver;
GRANT EXECUTE ON FUNCTION atlas.evidence_execute(uuid,uuid,uuid,integer,text)
    TO themis_evidence_operator;
COMMIT;

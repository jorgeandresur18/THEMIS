-- MNE-09 (ADR-0024): give research_analyst the session defaults of new clusters in an EXISTING
-- disposable cluster (created before MNE-09), before or after migrating it to r0003. New
-- clusters get them from infra/postgres/init-research.sh. Privileges come from r0003; these
-- defaults are only defense in depth. Run once as the bootstrap superuser research_admin:
--   docker exec -i <project>-research-db-1 psql -XAtq -v ON_ERROR_STOP=1 \
--     -U research_admin -d themis_research_test < scripts/research/add_analyst_defaults.sql
-- Synthetic data only. Never run against DEV, DEMO or any domain A database.
BEGIN;
DO $$
BEGIN
    IF current_database() <> 'themis_research_test' OR session_user <> 'research_admin'
        OR NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'research_analyst')
        OR EXISTS (
            SELECT 1 FROM pg_db_role_setting AS s JOIN pg_roles AS r ON r.oid = s.setrole
            WHERE r.rolname = 'research_analyst'
        ) THEN
        RAISE EXCEPTION 'Clúster científico no apto para fijar los valores del rol de análisis';
    END IF;
END
$$;
ALTER ROLE research_analyst SET default_transaction_read_only = on;
ALTER ROLE research_analyst SET statement_timeout = '60s';
ALTER ROLE research_analyst SET idle_in_transaction_session_timeout = '30s';
COMMIT;

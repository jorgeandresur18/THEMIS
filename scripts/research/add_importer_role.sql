-- HER-05 (ADR-0023 §11): create research_importer in an EXISTING r0001 disposable cluster
-- before migrating it to r0002. New clusters get the role from infra/postgres/init-research.sh.
-- Run once as the bootstrap superuser research_admin, inside the scientific cluster only:
--   docker exec -i <project>-research-db-1 psql -XAtq -v ON_ERROR_STOP=1 \
--     -v importer_password=<disposable secret> -U research_admin -d themis_research_test \
--     < scripts/research/add_importer_role.sql
-- Synthetic data only. Never run against DEV, DEMO or any domain A database.
\if :{?importer_password}
\else
DO $$ BEGIN RAISE EXCEPTION 'Falta importer_password'; END $$;
\endif
BEGIN;
DO $$
BEGIN
    IF current_database() <> 'themis_research_test' OR session_user <> 'research_admin'
        OR NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'research_owner')
        OR EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'research_importer') THEN
        RAISE EXCEPTION 'Clúster científico no apto para crear el rol importador';
    END IF;
END
$$;
CREATE ROLE research_importer LOGIN NOINHERIT PASSWORD :'importer_password';
ALTER ROLE research_importer SET lock_timeout = '5s';
ALTER ROLE research_importer SET statement_timeout = '30s';
ALTER ROLE research_importer SET idle_in_transaction_session_timeout = '30s';
ALTER ROLE research_importer SET transaction_timeout = '120s';
GRANT CONNECT ON DATABASE themis_research_test TO research_importer;
COMMIT;

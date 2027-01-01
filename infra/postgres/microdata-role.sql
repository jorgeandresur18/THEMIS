-- 057 (ADR-0036): research_microdata for a cluster created before it existed (init-research.sh
-- runs only on a new volume), or a new password for it. Run by the bootstrap superuser before the
-- migration r0013 grants it the functions of schema microdata. Idempotent; the same attributes as
-- init-research.sh. Variables: MICRODATA_PASSWORD (environment) and database (psql -v).
\getenv microdata_password MICRODATA_PASSWORD
SELECT NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'research_microdata') AS missing \gset
\if :missing
CREATE ROLE research_microdata NOINHERIT;
ALTER ROLE research_microdata SET statement_timeout = '30s';
ALTER ROLE research_microdata SET idle_in_transaction_session_timeout = '10s';
GRANT CONNECT ON DATABASE :"database" TO research_microdata;
\endif
ALTER ROLE research_microdata LOGIN PASSWORD :'microdata_password';

#!/bin/sh
set -eu

# initdb executes this only for the disposable scientific cluster.
[ "$POSTGRES_USER" = research_admin ]
case "$POSTGRES_DB" in
    themis_research_test) allow_app=true ;;
    # ADR-0033 (Proposed): the real profiles, each in its own cluster (verification and R1).
    themis_research_realcheck | themis_research_real) allow_app=true ;;
    themis_research_restore) allow_app=false ;;
    *) exit 1 ;;
esac
# HER-05: the importer secret is mandatory, so a cluster can never start without its role.
[ -n "${RESEARCH_DB_IMPORTER_PASSWORD:-}" ]

# 053 (ADR-0035): the panel's role logs in only when its secret is declared.
monitor_login=false; [ -z "${RESEARCH_DB_MONITOR_PASSWORD:-}" ] || monitor_login=true
# 057: the same for the microdata role of the panel (the responsable's view of each response).
microdata_login=false; [ -z "${RESEARCH_DB_MICRODATA_PASSWORD:-}" ] || microdata_login=true

psql --no-psqlrc --set ON_ERROR_STOP=1 --set "allow_app=$allow_app" --set "monitor_login=$monitor_login" \
    --set "microdata_login=$microdata_login" \
    --set "database=$POSTGRES_DB" --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
\getenv migrator_password RESEARCH_DB_MIGRATOR_PASSWORD
\getenv app_password RESEARCH_DB_APP_PASSWORD
\getenv operator_password RESEARCH_DB_OPERATOR_PASSWORD
\getenv approver_password RESEARCH_DB_APPROVER_PASSWORD
\getenv analyst_password RESEARCH_DB_ANALYST_PASSWORD
\getenv backup_password RESEARCH_DB_BACKUP_PASSWORD
\getenv importer_password RESEARCH_DB_IMPORTER_PASSWORD
\getenv monitor_password RESEARCH_DB_MONITOR_PASSWORD
\getenv microdata_password RESEARCH_DB_MICRODATA_PASSWORD

BEGIN;
CREATE ROLE research_owner NOLOGIN;
CREATE ROLE research_migrator LOGIN PASSWORD :'migrator_password';
CREATE ROLE research_app LOGIN PASSWORD :'app_password';
CREATE ROLE research_operator LOGIN PASSWORD :'operator_password';
CREATE ROLE research_approver LOGIN PASSWORD :'approver_password';
CREATE ROLE research_analyst LOGIN PASSWORD :'analyst_password';
CREATE ROLE research_backup LOGIN PASSWORD :'backup_password';
-- HER-05 (ADR-0023 §7): local batch importer, minimal privileges, resource limits.
CREATE ROLE research_importer LOGIN NOINHERIT PASSWORD :'importer_password';
ALTER ROLE research_importer SET lock_timeout = '5s';
ALTER ROLE research_importer SET statement_timeout = '30s';
ALTER ROLE research_importer SET idle_in_transaction_session_timeout = '30s';
ALTER ROLE research_importer SET transaction_timeout = '120s';

-- 053 (ADR-0035, RR-053-1): private panel, aggregate functions of schema monitor only (r0011).
\if :monitor_login
CREATE ROLE research_monitor LOGIN NOINHERIT PASSWORD :'monitor_password';
\else
CREATE ROLE research_monitor NOLOGIN NOINHERIT;
\endif
ALTER ROLE research_monitor SET default_transaction_read_only = on;
ALTER ROLE research_monitor SET statement_timeout = '10s';
ALTER ROLE research_monitor SET idle_in_transaction_session_timeout = '10s';

-- 057 (ADR-0036): microdata of the panel, only the functions of schema microdata (r0013), which
-- leave no organisation reference, key, time or order and record every read in their access log
-- (so it is not read-only by default; it has no table privilege at all).
\if :microdata_login
CREATE ROLE research_microdata LOGIN NOINHERIT PASSWORD :'microdata_password';
\else
CREATE ROLE research_microdata NOLOGIN NOINHERIT;
\endif
ALTER ROLE research_microdata SET statement_timeout = '30s';
ALTER ROLE research_microdata SET idle_in_transaction_session_timeout = '10s';

-- MNE-09 (ADR-0024): the analyst reads frozen snapshots only, read-only by default.
ALTER ROLE research_analyst SET default_transaction_read_only = on;
ALTER ROLE research_analyst SET statement_timeout = '60s';
ALTER ROLE research_analyst SET idle_in_transaction_session_timeout = '30s';

GRANT research_owner TO research_migrator;
GRANT pg_read_all_data TO research_backup;
ALTER DATABASE :"database" OWNER TO research_owner;

REVOKE ALL ON DATABASE :"database" FROM PUBLIC;
REVOKE ALL ON DATABASE postgres FROM PUBLIC;
REVOKE ALL ON DATABASE template1 FROM PUBLIC;
REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT CONNECT ON DATABASE :"database" TO research_migrator, research_backup, research_monitor;
\if :allow_app
GRANT CONNECT ON DATABASE :"database" TO research_app, research_operator,
    research_approver, research_analyst, research_importer, research_microdata;
\endif
ALTER DEFAULT PRIVILEGES FOR ROLE research_owner REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
ALTER DEFAULT PRIVILEGES FOR ROLE research_migrator REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
COMMIT;
SQL

#!/bin/sh
set -eu

# initdb executes this only for the disposable scientific cluster.
[ "$POSTGRES_USER" = research_admin ]
case "$POSTGRES_DB" in
    themis_research_test) allow_app=true ;;
    themis_research_restore) allow_app=false ;;
    *) exit 1 ;;
esac

psql --no-psqlrc --set ON_ERROR_STOP=1 --set "allow_app=$allow_app" \
    --set "database=$POSTGRES_DB" --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
\getenv migrator_password RESEARCH_DB_MIGRATOR_PASSWORD
\getenv app_password RESEARCH_DB_APP_PASSWORD
\getenv operator_password RESEARCH_DB_OPERATOR_PASSWORD
\getenv approver_password RESEARCH_DB_APPROVER_PASSWORD
\getenv analyst_password RESEARCH_DB_ANALYST_PASSWORD
\getenv backup_password RESEARCH_DB_BACKUP_PASSWORD

BEGIN;
CREATE ROLE research_owner NOLOGIN;
CREATE ROLE research_migrator LOGIN PASSWORD :'migrator_password';
CREATE ROLE research_app LOGIN PASSWORD :'app_password';
CREATE ROLE research_operator LOGIN PASSWORD :'operator_password';
CREATE ROLE research_approver LOGIN PASSWORD :'approver_password';
CREATE ROLE research_analyst LOGIN PASSWORD :'analyst_password';
CREATE ROLE research_backup LOGIN PASSWORD :'backup_password';

GRANT research_owner TO research_migrator;
GRANT pg_read_all_data TO research_backup;
ALTER DATABASE :"database" OWNER TO research_owner;

REVOKE ALL ON DATABASE :"database" FROM PUBLIC;
REVOKE ALL ON DATABASE postgres FROM PUBLIC;
REVOKE ALL ON DATABASE template1 FROM PUBLIC;
REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT CONNECT ON DATABASE :"database" TO research_migrator, research_backup;
\if :allow_app
GRANT CONNECT ON DATABASE :"database" TO research_app, research_operator,
    research_approver, research_analyst;
\endif
ALTER DEFAULT PRIVILEGES FOR ROLE research_owner REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
ALTER DEFAULT PRIVILEGES FOR ROLE research_migrator REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
COMMIT;
SQL

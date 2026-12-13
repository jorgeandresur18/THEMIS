#!/bin/sh
set -eu

if [ "$POSTGRES_PASSWORD" = "$THEMIS_APP_PASSWORD" ] ||
   [ "$POSTGRES_PASSWORD" = "$THEMIS_MIGRATION_PASSWORD" ] ||
   [ "$THEMIS_APP_PASSWORD" = "$THEMIS_MIGRATION_PASSWORD" ]; then
    echo 'Database roles require distinct passwords' >&2
    exit 1
fi

psql --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
    --set ON_ERROR_STOP=1 --set dbname="$POSTGRES_DB" <<'SQL'
\getenv app_password THEMIS_APP_PASSWORD
\getenv migration_password THEMIS_MIGRATION_PASSWORD
CREATE ROLE themis_app LOGIN PASSWORD :'app_password';
CREATE ROLE themis_migrator LOGIN PASSWORD :'migration_password';
REVOKE ALL ON DATABASE :"dbname" FROM PUBLIC;
REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT CONNECT ON DATABASE :"dbname" TO themis_app, themis_migrator;
CREATE SCHEMA atlas AUTHORIZATION themis_migrator;
SQL

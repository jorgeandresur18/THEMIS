"""Separate online migration environment for the scientific databases.

The mode states the dataset profile (ADR-0033): ``synthetic_test`` for the disposable R0/S0
cluster, ``real_check`` for the disposable verification of the real profile and ``real_r1`` for
the real cluster. Each profile has its own database; any other value refuses to migrate.
"""

import os

from alembic import context
from sqlalchemy import URL, create_engine, text
from sqlalchemy.pool import NullPool

if context.is_offline_mode():
    raise RuntimeError("La migración científica requiere comprobar la identidad de la base")

# The migration environment does not import the application package (only the migrations are
# mounted); this table repeats themis.research.domain.profile, and a test keeps both equal.
DATABASES = {
    "synthetic_test": "themis_research_test",
    "real_check": "themis_research_realcheck",
    "real_r1": "themis_research_real",
}
database = DATABASES.get(os.environ.get("RESEARCH_MIGRATION_MODE", ""))
if database is None:
    raise RuntimeError("Falta la autorización local del perfil científico")

engine = create_engine(
    URL.create(
        "postgresql+psycopg",
        username="research_migrator",
        password=os.environ["RESEARCH_DB_MIGRATOR_PASSWORD"],
        host="research-db",
        database=database,
    ),
    hide_parameters=True,
    poolclass=NullPool,
)
with engine.begin() as connection:
    identity = connection.execute(
        text("""
            SELECT current_database(), session_user,
                   current_setting('server_version_num')::integer / 10000,
                   pg_get_userbyid(datdba)
              FROM pg_database WHERE datname = current_database()
        """)
    ).one()
    if tuple(identity) != (database, "research_migrator", 17, "research_owner"):
        raise RuntimeError("Identidad del clúster científico incompatible")
    connection.exec_driver_sql("SET LOCAL ROLE research_owner")
    connection.exec_driver_sql("CREATE SCHEMA IF NOT EXISTS ops AUTHORIZATION research_owner")
    context.configure(connection=connection, version_table_schema="ops")
    with context.begin_transaction():
        context.run_migrations()

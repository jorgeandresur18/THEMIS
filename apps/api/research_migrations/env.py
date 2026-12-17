"""Separate online migration environment for the disposable research database."""

import os

from alembic import context
from sqlalchemy import URL, create_engine, text
from sqlalchemy.pool import NullPool

if context.is_offline_mode():
    raise RuntimeError("La migración científica requiere comprobar la identidad de la base")

if os.environ.get("RESEARCH_MIGRATION_MODE") != "synthetic_test":
    raise RuntimeError("Falta la autorización local del perfil científico desechable")

engine = create_engine(
    URL.create(
        "postgresql+psycopg",
        username="research_migrator",
        password=os.environ["RESEARCH_DB_MIGRATOR_PASSWORD"],
        host="research-db",
        database="themis_research_test",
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
    if tuple(identity) != ("themis_research_test", "research_migrator", 17, "research_owner"):
        raise RuntimeError("Identidad del clúster científico incompatible")
    connection.exec_driver_sql("SET LOCAL ROLE research_owner")
    connection.exec_driver_sql("CREATE SCHEMA IF NOT EXISTS ops AUTHORIZATION research_owner")
    context.configure(connection=connection, version_table_schema="ops")
    with context.begin_transaction():
        context.run_migrations()

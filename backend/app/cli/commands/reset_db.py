from __future__ import annotations

import typer
from alembic import command
from alembic.config import Config


def reset_db_command() -> None:
    """Reset the development database to a clean migrated state."""
    confirmed = typer.confirm(
        "This will reset the development database. Continue?"
    )
    if not confirmed:
        typer.echo("Database reset cancelled.")
        raise typer.Exit(code=0)

    config = Config("alembic.ini")
    command.downgrade(config, "base")
    command.upgrade(config, "head")

    typer.echo("Database reset completed.")

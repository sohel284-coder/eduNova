from __future__ import annotations

import typer

from app.cli.commands.create_superuser import create_superuser_command
from app.cli.commands.reset_db import reset_db_command

app = typer.Typer(
    name="edunova",
    help="EduNova developer CLI.",
    add_completion=False,
)

app.command("create-superuser")(create_superuser_command)
app.command("reset-db")(reset_db_command)


def main() -> None:
    app()


if __name__ == "__main__":
    main()

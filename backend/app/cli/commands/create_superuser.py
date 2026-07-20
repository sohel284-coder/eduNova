from __future__ import annotations

import asyncio

import typer
from sqlalchemy import select

from app.db.session import SessionLocal
from app.modules.auth.bootstrap import seed_authorization
from app.modules.auth.models import Role, RoleName, User
from app.modules.auth.security import hash_password


async def _create_superuser() -> None:
    """Create a super user account interactively."""
    email = typer.prompt("Email")
    password = typer.prompt("Password", hide_input=True)
    first_name = typer.prompt("First Name")
    last_name = typer.prompt("Last Name")
    phone = typer.prompt("Phone", default="")

    async with SessionLocal() as session:
        await seed_authorization(session)
        existing = await session.scalar(select(User).where(User.email == email.lower()))
        if existing is not None:
            typer.echo("A user with that email already exists.", err=True)
            raise typer.Exit(code=1)

        role = await session.scalar(select(Role).where(Role.name == RoleName.SUPER_ADMIN))
        if role is None:
            raise RuntimeError("Super admin role bootstrap failed")

        user = User(
            email=email.lower(),
            password_hash=hash_password(password),
            first_name=first_name,
            last_name=last_name,
            phone=phone or None,
            roles=[role],
            is_active=True,
            is_verified=True,
        )
        session.add(user)
        await session.commit()

    typer.echo(f"Created superuser: {email}")


def create_superuser_command() -> None:
    """Create the manually bootstrapped platform super admin."""
    asyncio.run(_create_superuser())

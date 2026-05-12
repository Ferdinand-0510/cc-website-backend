"""Flask CLI 自訂指令。"""
from __future__ import annotations

import click
from flask import Flask
from flask.cli import with_appcontext

from app import db
from app.models import AdminUser


@click.command("create-admin")
@click.argument("email")
@click.argument("password")
@click.option("--name", default=None, help="顯示名稱(選填)")
@click.option(
    "--role",
    default="admin",
    type=click.Choice(["admin", "editor"]),
    help="角色:admin 全權 / editor 不能 delete",
)
@with_appcontext
def create_admin(email: str, password: str, name: str | None, role: str) -> None:
    """建立後台管理者帳號:flask create-admin <email> <password>"""
    email = email.strip().lower()
    if AdminUser.query.filter_by(email=email).first():
        click.echo(f"✗ 帳號 {email} 已存在,請改用其他 email 或先刪除舊帳號。")
        raise click.Abort()

    user = AdminUser(email=email, name=name, role=role, is_active=True)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    click.echo(f"✓ 已建立 {role} 帳號 {email} (id={user.id})")


def register_commands(app: Flask) -> None:
    app.cli.add_command(create_admin)

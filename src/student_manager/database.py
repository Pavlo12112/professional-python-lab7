"""Налаштування підключення до бази даних SQLite та фабрики сесій."""

from __future__ import annotations

import os
from typing import Any

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

DEFAULT_DATABASE_URL = "sqlite:///students.db"
DATABASE_URL_ENV = "STUDENT_MANAGER_DB_URL"


def get_database_url() -> str:
    """Повертає URL бази даних (змінна середовища має пріоритет)."""
    return os.getenv(DATABASE_URL_ENV, DEFAULT_DATABASE_URL)


def _enable_sqlite_foreign_keys(
    dbapi_connection: Any,
    connection_record: Any,
) -> None:
    """У SQLite зовнішні ключі за замовчуванням вимкнені, вмикаємо їх."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def create_db_engine(
    url: str | None = None,
    echo: bool = False,
) -> Engine:
    """Створює engine; для SQLite вмикає перевірку FOREIGN KEY."""
    engine = create_engine(url or get_database_url(), echo=echo)
    if engine.dialect.name == "sqlite":
        event.listen(engine, "connect", _enable_sqlite_foreign_keys)
    return engine


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Створює фабрику сесій для заданого engine."""
    return sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )


engine = create_db_engine()
SessionLocal = create_session_factory(engine)

"""Fixtures для integration tests: окрема тестова БД SQLite."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import pytest
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from student_manager.database import create_db_engine, create_session_factory
from student_manager.models import Base, Group, Student
from student_manager.repositories import GroupRepository, StudentRepository


@dataclass
class Seed:
    """Початкові дані: дві групи та три студенти."""

    pi21: Group
    pi22: Group
    anna: Student
    oleh: Student
    iryna: Student


def seed_data(session: Session) -> Seed:
    groups = GroupRepository(session)
    students = StudentRepository(session)
    pi21 = groups.add("PI-21")
    pi22 = groups.add("PI-22")
    anna = students.add(
        Student(
            first_name="Anna",
            last_name="Koval",
            average_grade=91.5,
            group_id=pi21.id,
        )
    )
    oleh = students.add(
        Student(
            first_name="Oleh",
            last_name="Melnyk",
            average_grade=84.0,
            group_id=pi21.id,
        )
    )
    iryna = students.add(
        Student(
            first_name="Iryna",
            last_name="Bondar",
            average_grade=95.2,
            group_id=pi22.id,
        )
    )
    return Seed(pi21, pi22, anna, oleh, iryna)


@pytest.fixture
def engine() -> Iterator[Engine]:
    """Тестова БД у пам'яті (створюється й видаляється для кожного тесту)."""
    test_engine = create_db_engine("sqlite:///:memory:")
    Base.metadata.create_all(test_engine)
    yield test_engine
    Base.metadata.drop_all(test_engine)
    test_engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    factory = create_session_factory(engine)
    with factory() as db_session:
        yield db_session


@pytest.fixture
def seed(session: Session) -> Seed:
    return seed_data(session)


@dataclass
class FileDb:
    """Тестова БД у файлі (потрібна для DB-API та міграцій)."""

    path: Path
    engine: Engine
    seed: Seed

    @property
    def url(self) -> str:
        return f"sqlite:///{self.path.as_posix()}"


@pytest.fixture
def file_db(tmp_path: Path) -> Iterator[FileDb]:
    path = tmp_path / "test_students.db"
    file_engine = create_db_engine(f"sqlite:///{path.as_posix()}")
    Base.metadata.create_all(file_engine)
    factory = create_session_factory(file_engine)
    with factory() as db_session:
        data = seed_data(db_session)
    yield FileDb(path=path, engine=file_engine, seed=data)
    file_engine.dispose()

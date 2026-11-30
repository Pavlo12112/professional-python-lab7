# Student Manager

Лабораторна робота №7 «Робота з базами даних у Python» (варіант 1 — система обліку студентів).
Проєкт продовжує Lab_01 та додає persistence layer: SQLite, SQLAlchemy ORM, Repository Pattern,
Python DB-API, транзакції, міграції Alembic та integration tests.

## Архітектура

```
main.py → Service Layer → Repository → SQLAlchemy ORM / DB-API → SQLite
```

## Структура

```
student_manager/
├── pyproject.toml
├── alembic.ini
├── migrations/              # Alembic (0001 — схема, 0002 — email)
├── src/student_manager/
│   ├── database.py          # engine, SessionLocal, PRAGMA foreign_keys
│   ├── models.py            # Group, Student (ORM)
│   ├── repositories.py      # GroupRepository, StudentRepository
│   ├── services.py          # StudentService, transfer_students (транзакція)
│   ├── db_api.py            # sqlite3 DB-API: параметризований пошук, транзакція
│   └── main.py              # консольний застосунок
└── tests/                   # integration tests (окрема тестова БД)
```

## Встановлення (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
```

## Підготовка бази даних (міграції)

```powershell
alembic upgrade head      # створює таблиці groups і students (+ email)
alembic current           # поточна версія міграції
alembic downgrade 0001    # відкат міграції email
```

## Запуск

```powershell
student-manager demo                      # повний демонстраційний сценарій
student-manager list
student-manager add Anna Koval PI-21 91.5 --email anna@example.com
student-manager find-name Koval
student-manager find-group PI-21
student-manager find-group-dbapi PI-21    # пошук через DB-API (параметризований запит)
student-manager average PI-21
student-manager best
student-manager report                    # AVG + GROUP BY
student-manager set-grade 1 95
student-manager transfer PI-22 1 2        # транзакція: commit/rollback
student-manager delete 3
```

Інший файл БД: змінна середовища `STUDENT_MANAGER_DB_URL`
(наприклад `$env:STUDENT_MANAGER_DB_URL="sqlite:///other.db"`).

## Тести

```powershell
pytest -v
```

Тести використовують окремі тестові БД (SQLite у пам'яті та файл у `tmp_path`),
робоча `students.db` не зачіпається.

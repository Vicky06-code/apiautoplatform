from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.db.base import Base
from app.services.permission_service import init_default_rbac


def init_db(engine: Engine) -> None:
    Base.metadata.create_all(bind=engine)
    ensure_project_columns(engine)
    ensure_api_endpoint_columns(engine)
    ensure_test_case_columns(engine)
    ensure_environment_columns(engine)
    ensure_collection_columns(engine)
    ensure_report_columns(engine)
    with Session(engine) as db:
        init_default_rbac(db)


def ensure_project_columns(engine: Engine) -> None:
    inspector = inspect(engine)
    if "projects" not in inspector.get_table_names():
        return

    column_names = {column["name"] for column in inspector.get_columns("projects")}
    statements: list[str] = []

    if "owner" not in column_names:
        statements.append("ALTER TABLE projects ADD COLUMN owner VARCHAR(100) NULL")

    if "status" not in column_names:
        statements.append("ALTER TABLE projects ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'active'")

    if not statements:
        return

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))

        if "is_active" in column_names and "status" not in column_names:
            connection.execute(
                text(
                    "UPDATE projects "
                    "SET status = CASE WHEN is_active = 1 THEN 'active' ELSE 'archived' END"
                )
            )


def ensure_test_case_columns(engine: Engine) -> None:
    inspector = inspect(engine)
    if "test_cases" not in inspector.get_table_names():
        return

    column_names = {column["name"] for column in inspector.get_columns("test_cases")}
    statements: list[str] = []

    if "endpoint_id" not in column_names:
        statements.append("ALTER TABLE test_cases ADD COLUMN endpoint_id INT NULL")

    if "headers" not in column_names:
        statements.append("ALTER TABLE test_cases ADD COLUMN headers JSON NULL")

    if "query_params" not in column_names:
        statements.append("ALTER TABLE test_cases ADD COLUMN query_params JSON NULL")

    if "body" not in column_names:
        statements.append("ALTER TABLE test_cases ADD COLUMN body JSON NULL")

    if "enabled" not in column_names:
        statements.append("ALTER TABLE test_cases ADD COLUMN enabled BOOL NOT NULL DEFAULT TRUE")

    if not statements:
        return

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))

        if "api_endpoint_id" in column_names and "endpoint_id" not in column_names:
            connection.execute(text("UPDATE test_cases SET endpoint_id = api_endpoint_id WHERE endpoint_id IS NULL"))


def ensure_environment_columns(engine: Engine) -> None:
    inspector = inspect(engine)
    if "environments" not in inspector.get_table_names():
        return

    column_names = {column["name"] for column in inspector.get_columns("environments")}
    statements: list[str] = []

    if "description" not in column_names:
        statements.append("ALTER TABLE environments ADD COLUMN description TEXT NULL")

    if "enabled" not in column_names:
        statements.append("ALTER TABLE environments ADD COLUMN enabled BOOL NOT NULL DEFAULT TRUE")

    if not statements:
        return

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))


def ensure_collection_columns(engine: Engine) -> None:
    inspector = inspect(engine)
    if "collections" not in inspector.get_table_names():
        return

    column_names = {column["name"] for column in inspector.get_columns("collections")}
    statements: list[str] = []

    if "enabled" not in column_names:
        statements.append("ALTER TABLE collections ADD COLUMN enabled BOOL NOT NULL DEFAULT TRUE")

    if not statements:
        return

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))


def ensure_api_endpoint_columns(engine: Engine) -> None:
    inspector = inspect(engine)
    if "api_endpoints" not in inspector.get_table_names():
        return

    column_names = {column["name"] for column in inspector.get_columns("api_endpoints")}
    statements: list[str] = []

    if "module" not in column_names:
        statements.append("ALTER TABLE api_endpoints ADD COLUMN module VARCHAR(100) NULL")

    if "url" not in column_names:
        statements.append("ALTER TABLE api_endpoints ADD COLUMN url VARCHAR(500) NULL")

    if "content_type" not in column_names:
        statements.append(
            "ALTER TABLE api_endpoints "
            "ADD COLUMN content_type VARCHAR(100) NOT NULL DEFAULT 'application/json'"
        )

    if not statements:
        return

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))


def ensure_report_columns(engine: Engine) -> None:
    inspector = inspect(engine)
    if "test_reports" not in inspector.get_table_names():
        return

    column_names = {column["name"] for column in inspector.get_columns("test_reports")}
    statements: list[str] = []

    if "environment_id" not in column_names:
        statements.append("ALTER TABLE test_reports ADD COLUMN environment_id INT NULL")
    if "total_cases" not in column_names:
        statements.append("ALTER TABLE test_reports ADD COLUMN total_cases INT NOT NULL DEFAULT 0")
    if "passed_cases" not in column_names:
        statements.append("ALTER TABLE test_reports ADD COLUMN passed_cases INT NOT NULL DEFAULT 0")
    if "failed_cases" not in column_names:
        statements.append("ALTER TABLE test_reports ADD COLUMN failed_cases INT NOT NULL DEFAULT 0")
    if "skipped_cases" not in column_names:
        statements.append("ALTER TABLE test_reports ADD COLUMN skipped_cases INT NOT NULL DEFAULT 0")
    if "pass_rate" not in column_names:
        statements.append("ALTER TABLE test_reports ADD COLUMN pass_rate FLOAT NOT NULL DEFAULT 0")
    if "duration" not in column_names:
        statements.append("ALTER TABLE test_reports ADD COLUMN duration FLOAT NOT NULL DEFAULT 0")

    if not statements:
        return

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))
        if "total_count" in column_names and "total_cases" not in column_names:
            connection.execute(text("UPDATE test_reports SET total_cases = total_count"))
        if "passed_count" in column_names and "passed_cases" not in column_names:
            connection.execute(text("UPDATE test_reports SET passed_cases = passed_count"))
        if "failed_count" in column_names and "failed_cases" not in column_names:
            connection.execute(text("UPDATE test_reports SET failed_cases = failed_count"))
        if "duration_ms" in column_names and "duration" not in column_names:
            connection.execute(text("UPDATE test_reports SET duration = duration_ms"))

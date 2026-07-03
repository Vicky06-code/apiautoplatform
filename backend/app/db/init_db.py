from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

from app.db.base import Base


def init_db(engine: Engine) -> None:
    Base.metadata.create_all(bind=engine)
    ensure_project_columns(engine)
    ensure_api_endpoint_columns(engine)
    ensure_test_case_columns(engine)
    ensure_environment_columns(engine)
    ensure_collection_columns(engine)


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

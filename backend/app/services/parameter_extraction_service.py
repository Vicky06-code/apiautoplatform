from typing import Any

from sqlalchemy.orm import Session

from app.repositories import environment_repository, test_case_repository
from app.utils.json_path import MISSING, get_json_path_value


def extract_and_store(
    db: Session,
    *,
    case_id: int,
    environment_id: int | None,
    response_body: Any,
) -> dict[str, Any]:
    if environment_id is None:
        return {}

    extractions = test_case_repository.list_extractions(db, case_id, enabled_only=True)
    extracted: dict[str, Any] = {}

    for extraction in extractions:
        value = get_json_path_value(response_body, extraction.json_path)
        if value is MISSING:
            extracted[extraction.variable_name] = None
            continue

        text_value = value if isinstance(value, str) else str(value)
        environment_repository.upsert_variable(db, environment_id, extraction.variable_name, text_value)
        extracted[extraction.variable_name] = value

    return extracted

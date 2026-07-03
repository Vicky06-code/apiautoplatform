from typing import Any


MISSING = object()


def get_json_path_value(data: Any, expression: str | None) -> Any:
    if not expression:
        return MISSING

    expression = expression.strip()
    if expression == "$":
        return data

    if not expression.startswith("$."):
        return MISSING

    current = data
    for token in expression[2:].split("."):
        if not token:
            return MISSING

        current = _resolve_token(current, token)
        if current is MISSING:
            return MISSING

    return current


def _resolve_token(current: Any, token: str) -> Any:
    name, indexes = _split_indexes(token)

    if name:
        if not isinstance(current, dict) or name not in current:
            return MISSING
        current = current[name]

    for index in indexes:
        if not isinstance(current, list) or index >= len(current):
            return MISSING
        current = current[index]

    return current


def _split_indexes(token: str) -> tuple[str, list[int]]:
    name = token.split("[", 1)[0]
    indexes: list[int] = []
    rest = token[len(name) :]

    while rest:
        if not rest.startswith("[") or "]" not in rest:
            return token, []
        index_text, rest = rest[1:].split("]", 1)
        if not index_text.isdigit():
            return token, []
        indexes.append(int(index_text))

    return name, indexes

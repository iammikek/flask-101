"""Laravel-style validation helpers."""

from __future__ import annotations

import re
from typing import Any

from app.exceptions import ValidationError

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def first_error(data: dict[str, Any], rules: dict[str, list[str]]) -> str | None:
    for field, field_rules in rules.items():
        value = data.get(field)
        skip_field = False
        for rule in field_rules:
            if rule == "nullable" and (value is None or value == ""):
                skip_field = True
                break
            if skip_field:
                break
            error = _check_rule(field, value, rule)
            if error is not None:
                return error
    return None


def validate_or_raise(data: dict[str, Any], rules: dict[str, list[str]]) -> None:
    error = first_error(data, rules)
    if error:
        raise ValidationError(error)


def _label(field: str) -> str:
    return field.replace("_", " ")


def _check_rule(field: str, value: Any, rule: str) -> str | None:
    label = _label(field)

    if rule == "required":
        if value is None or value == "":
            return f"The {label} field is required."
        return None

    if rule.startswith("min:"):
        minimum = int(rule[4:])
        if isinstance(value, str) and len(value) < minimum:
            return f"The {label} field must be at least {minimum} characters."
        if isinstance(value, (int, float)) and not isinstance(value, bool) and value < minimum:
            return f"The {label} field must be at least {minimum}."
        # query params often arrive as strings that represent numbers
        if isinstance(value, str) and value.isdigit() and int(value) < minimum and field in {
            "skip",
            "limit",
            "category_id",
        }:
            return f"The {label} field must be at least {minimum}."
        return None

    if rule.startswith("max:"):
        maximum = int(rule[4:])
        if isinstance(value, str) and len(value) > maximum:
            return f"The {label} field must not be greater than {maximum} characters."
        if isinstance(value, (int, float)) and not isinstance(value, bool) and value > maximum:
            return f"The {label} field must not be greater than {maximum}."
        if isinstance(value, str) and value.isdigit() and field == "limit" and int(value) > maximum:
            return f"The {label} field must not be greater than {maximum}."
        return None

    if rule == "email":
        if not isinstance(value, str) or not EMAIL_RE.match(value):
            return f"The {label} field must be a valid email address."
        return None

    if rule == "string":
        if value is not None and not isinstance(value, str):
            return f"The {label} field must be a string."
        return None

    if rule == "integer":
        if value is None or value == "":
            return None
        try:
            if float(value) != int(float(value)):
                return f"The {label} field must be an integer."
            int(value)
        except (TypeError, ValueError):
            return f"The {label} field must be an integer."
        return None

    if rule == "numeric":
        if value is None or value == "":
            return None
        try:
            float(value)
        except (TypeError, ValueError):
            return f"The {label} field must be a number."
        return None

    if rule == "gt:0":
        if value is None or value == "":
            return None
        try:
            if float(value) <= 0:
                return f"The {label} field must be greater than 0."
        except (TypeError, ValueError):
            return f"The {label} field must be a number."
        return None

    return None

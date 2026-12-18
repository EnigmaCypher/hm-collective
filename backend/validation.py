"""Helpers that read and validate fields from a JSON request body."""
import re

from .router import ApiError

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def text(data: dict, key: str, label: str, *, required=True, min_len=1, max_len=200) -> str:
    value = data.get(key)
    if value is None or (isinstance(value, str) and not value.strip()):
        if required:
            raise ApiError(400, f"{label} is required.")
        return ""
    if not isinstance(value, str):
        raise ApiError(400, f"{label} must be text.")
    value = value.strip()
    if len(value) < min_len:
        raise ApiError(400, f"{label} must be at least {min_len} characters.")
    if len(value) > max_len:
        raise ApiError(400, f"{label} must be at most {max_len} characters.")
    return value


def email(data: dict, key: str = "email") -> str:
    value = text(data, key, "Email", max_len=254).lower()
    if not EMAIL_RE.match(value):
        raise ApiError(400, "Please enter a valid email address.")
    return value


def integer(data: dict, key: str, label: str, *, required=True, minimum=None, maximum=None, default=None):
    value = data.get(key)
    if value is None or value == "":
        if required:
            raise ApiError(400, f"{label} is required.")
        return default
    if isinstance(value, bool) or not isinstance(value, (int, float)) or int(value) != value:
        raise ApiError(400, f"{label} must be a whole number.")
    value = int(value)
    if minimum is not None and value < minimum:
        raise ApiError(400, f"{label} must be at least {minimum}.")
    if maximum is not None and value > maximum:
        raise ApiError(400, f"{label} must be at most {maximum}.")
    return value

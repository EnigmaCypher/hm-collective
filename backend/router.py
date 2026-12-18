"""A tiny URL router for the JSON API.

Handlers are registered with the @route decorator:

    @route("GET", "/api/books/<id>")
    def get_book(req, id):
        return {...}                # 200 OK with JSON body
        return 201, {...}           # or (status, body)
        return FileResponse(...)    # or a file download

`auth` can be None (public), "user" (must be signed in) or "admin".
"""
import re
from dataclasses import dataclass
from typing import Callable, Optional


class ApiError(Exception):
    """Raise from a handler to send an error response: {"error": message}."""

    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


@dataclass
class FileResponse:
    """Return from a handler to send a file download instead of JSON."""

    data: bytes
    filename: str
    content_type: str = "application/octet-stream"


@dataclass
class Route:
    method: str
    regex: re.Pattern
    handler: Callable
    auth: Optional[str]


ROUTES: list[Route] = []


def route(method: str, pattern: str, *, auth: Optional[str] = None):
    # "<id>" placeholders match positive integers and are passed as int keyword arguments.
    regex = re.compile("^" + re.sub(r"<(\w+)>", r"(?P<\1>\\d+)", pattern) + "/?$")

    def decorator(fn):
        ROUTES.append(Route(method, regex, fn, auth))
        return fn

    return decorator


def resolve(method: str, path: str):
    """Return (route, params) for a match, or (None, path_exists) when nothing matches."""
    path_exists = False
    for r in ROUTES:
        m = r.regex.match(path)
        if not m:
            continue
        if r.method == method:
            return r, {k: int(v) for k, v in m.groupdict().items()}
        path_exists = True
    return None, path_exists


@dataclass
class Request:
    method: str
    path: str
    query: dict
    body: dict
    conn: object
    user: Optional[dict]
    session_token: Optional[str]
    # Filled in by handlers that need to set or clear the session cookie.
    set_session: Optional[str] = None
    clear_session: bool = False

    def arg(self, name: str, default: str = "") -> str:
        values = self.query.get(name)
        return values[0].strip() if values else default

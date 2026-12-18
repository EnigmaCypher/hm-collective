"""Sign up, sign in, sign out and the current user."""
import sqlite3

from .. import auth, validation
from ..router import ApiError, route


@route("POST", "/api/auth/register")
def register(req):
    name = validation.text(req.body, "name", "Name", max_len=80)
    email = validation.email(req.body)
    password = validation.text(req.body, "password", "Password", min_len=8, max_len=128)

    try:
        cur = req.conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name, email, auth.hash_password(password)),
        )
    except sqlite3.IntegrityError:
        raise ApiError(409, "An account with that email already exists.")

    user = {"id": cur.lastrowid, "name": name, "email": email, "is_admin": 0}
    req.set_session = auth.create_session(req.conn, user["id"])
    return 201, {"user": auth.public_user(user)}


@route("POST", "/api/auth/login")
def login(req):
    email = validation.email(req.body)
    password = validation.text(req.body, "password", "Password", max_len=128)

    user = req.conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if user is None:
        auth.burn_password_check(password)
        raise ApiError(401, "Incorrect email or password.")
    if not auth.verify_password(password, user["password_hash"]):
        raise ApiError(401, "Incorrect email or password.")

    req.set_session = auth.create_session(req.conn, user["id"])
    return {"user": auth.public_user(user)}


@route("POST", "/api/auth/logout")
def logout(req):
    auth.delete_session(req.conn, req.session_token)
    req.clear_session = True
    return {"ok": True}


@route("GET", "/api/auth/me")
def me(req):
    return {"user": auth.public_user(req.user) if req.user else None}

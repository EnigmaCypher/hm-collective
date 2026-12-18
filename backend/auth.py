"""Password hashing and session management."""
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

from . import config

PBKDF2_ITERATIONS = 240_000
_TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def _now():
    return datetime.now(timezone.utc)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algorithm, iterations, salt_hex, digest_hex = stored.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations)
        )
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(digest.hex(), digest_hex)


# Used to keep login timing the same whether or not the email exists.
_DUMMY_HASH = hash_password(secrets.token_hex(8))


def burn_password_check(password: str) -> None:
    verify_password(password, _DUMMY_HASH)


def _token_hash(token: str) -> str:
    # Only a hash of the token is stored, so a leaked database can't be used to log in.
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_session(conn, user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    expires = (_now() + timedelta(days=config.SESSION_DAYS)).strftime(_TIME_FORMAT)
    conn.execute("DELETE FROM sessions WHERE expires_at < ?", (_now().strftime(_TIME_FORMAT),))
    conn.execute(
        "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
        (_token_hash(token), user_id, expires),
    )
    return token


def user_for_token(conn, token):
    if not token:
        return None
    row = conn.execute(
        """
        SELECT u.id, u.name, u.email, u.is_admin
        FROM sessions s JOIN users u ON u.id = s.user_id
        WHERE s.token_hash = ? AND s.expires_at > ?
        """,
        (_token_hash(token), _now().strftime(_TIME_FORMAT)),
    ).fetchone()
    return dict(row) if row else None


def delete_session(conn, token) -> None:
    if token:
        conn.execute("DELETE FROM sessions WHERE token_hash = ?", (_token_hash(token),))


def public_user(user) -> dict:
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "isAdmin": bool(user["is_admin"]),
    }

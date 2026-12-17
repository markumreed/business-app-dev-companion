"""Sign-in (v1.6): who is using the application (fictional case).

A password is stored only as an scrypt hash, with its own random salt and its cost, so
the cost can be raised later without locking anyone out. A session is a random token
that the browser keeps; the database keeps only the token's SHA-256 hash. Every failed
sign-in gets the same answer after the same work, whether or not the employee ID has an
account, and a new password ends every session the account had.
"""

import hashlib
import hmac
import secrets
import sqlite3
from datetime import datetime, timedelta

from .domain import Employee
from .storage import get_employee

COST = 2**17  # scrypt's N: OWASP's minimum when Argon2id isn't available
SESSION = timedelta(hours=12)


def _scrypt(password: str, salt: bytes, cost: int) -> bytes:
    # Memory-hard: about 128 MiB at the default cost, so maxmem must allow it
    return hashlib.scrypt(
        password.encode(), salt=salt, n=cost, r=8, p=1, maxmem=2**28, dklen=32
    )


def hash_password(password: str, cost: int = COST) -> str:
    salt = secrets.token_bytes(16)
    return f"scrypt${cost}${salt.hex()}${_scrypt(password, salt, cost).hex()}"


def password_matches(password: str, stored: str) -> bool:
    _, cost, salt, expected = stored.split("$")
    actual = _scrypt(password, bytes.fromhex(salt), int(cost))
    return hmac.compare_digest(actual, bytes.fromhex(expected))


# Checked when an employee ID has no account, so refusing it takes as long as refusing
# a wrong password: no one can learn who has an account by timing the answer.
STAND_IN = hash_password(secrets.token_urlsafe(16))


def _digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def set_password(con: sqlite3.Connection, employee_id: str, password: str) -> None:
    """Store a new password and end the account's sessions: after a suspected
    compromise, ending them is the reason for changing it."""
    with con:
        con.execute(
            "INSERT OR REPLACE INTO accounts VALUES (?, ?)",
            (employee_id, hash_password(password)),
        )
        con.execute("DELETE FROM sessions WHERE employee_id = ?", (employee_id,))


def sign_in(
    con: sqlite3.Connection, employee_id: str, password: str, now: datetime
) -> str | None:
    """A new session token, or None for any failure: the caller can't tell which."""
    row = con.execute(
        "SELECT password_hash FROM accounts WHERE employee_id = ?", (employee_id,)
    ).fetchone()
    matched = password_matches(password, row[0] if row else STAND_IN)
    if row is None or not matched:
        return None
    token = secrets.token_urlsafe(32)
    with con:
        con.execute(
            "INSERT INTO sessions VALUES (?, ?, ?)",
            (_digest(token), employee_id, (now + SESSION).isoformat()),
        )
    return token


def signed_in(con: sqlite3.Connection, token: str, now: datetime) -> Employee | None:
    """The employee a token belongs to, if the session exists and hasn't expired."""
    row = con.execute(
        "SELECT employee_id, expires_at FROM sessions WHERE token_hash = ?",
        (_digest(token),),
    ).fetchone()
    if row is None or datetime.fromisoformat(row[1]) <= now:
        return None
    return get_employee(con, row[0])


def sign_out(con: sqlite3.Connection, token: str) -> None:
    with con:
        con.execute("DELETE FROM sessions WHERE token_hash = ?", (_digest(token),))

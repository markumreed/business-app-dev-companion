"""Sign-in (v1.6): what the database holds, and what every failure looks like
(fictional case).

Oracles: OWASP's password storage guidance (a salted, slow hash; scrypt with N = 2**17,
r = 8, p = 1 when Argon2id isn't available) and its authentication guidance (the same
answer for every failure; sessions that end); and Kofi Asante's review of June 24, which
found that a missing account was refused faster than a wrong password, and that a new
password left old sessions open. Most tests store hashes at a low cost to run quickly:
the cost is kept with each hash, so the code that checks it is the same.
"""

from datetime import datetime, timedelta

from expense_app import accounts
from expense_app.accounts import (
    SESSION,
    hash_password,
    password_matches,
    set_password,
    sign_in,
    sign_out,
    signed_in,
)

NOW = datetime(2027, 6, 21, 9, 0)
FAST = 2**10  # test cost only


def add_account(con, employee_id: str, password: str) -> None:
    with con:
        con.execute(
            "INSERT INTO accounts VALUES (?, ?)",
            (employee_id, hash_password(password, cost=FAST)),
        )


def test_the_database_holds_a_slow_salted_hash_not_the_password(con):
    set_password(con, "E-117", "lantern-moss-harbor")
    (stored,) = con.execute("SELECT password_hash FROM accounts").fetchone()
    assert stored.startswith("scrypt$131072$")
    assert "lantern-moss-harbor" not in stored
    assert hash_password("same", cost=FAST) != hash_password("same", cost=FAST)


def test_only_the_right_password_signs_in_and_every_failure_looks_the_same(con):
    add_account(con, "E-117", "lantern-moss-harbor")
    assert isinstance(sign_in(con, "E-117", "lantern-moss-harbor", NOW), str)
    wrong_password = sign_in(con, "E-117", "lantern-moss-harbour", NOW)
    no_account = sign_in(con, "E-114", "lantern-moss-harbor", NOW)
    no_employee = sign_in(con, "E-999", "anything", NOW)
    assert wrong_password is no_account is no_employee is None


def test_the_database_holds_a_hash_of_each_session_token_not_the_token(con):
    add_account(con, "E-117", "lantern-moss-harbor")
    token = sign_in(con, "E-117", "lantern-moss-harbor", NOW)
    stored = con.execute("SELECT token_hash FROM sessions").fetchall()
    assert len(stored) == 1 and token not in stored[0][0]
    assert signed_in(con, token, NOW).name == "Mei Chen"
    assert signed_in(con, stored[0][0], NOW) is None  # a copied hash is no token


def test_a_session_ends_when_it_expires_or_the_employee_signs_out(con):
    add_account(con, "E-117", "lantern-moss-harbor")
    token = sign_in(con, "E-117", "lantern-moss-harbor", NOW)
    assert signed_in(con, token, NOW + SESSION - timedelta(seconds=1)) is not None
    assert signed_in(con, token, NOW + SESSION) is None
    sign_out(con, token)
    assert signed_in(con, token, NOW) is None


def test_a_hash_made_at_another_cost_still_checks(con):
    """The cost travels with the hash, so raising COST later locks no one out."""
    old = hash_password("lantern-moss-harbor", cost=2**12)
    assert password_matches("lantern-moss-harbor", old)
    assert not password_matches("lantern-moss-harbour", old)


def test_a_missing_account_takes_the_same_work_as_a_wrong_password(con, monkeypatch):
    add_account(con, "E-117", "lantern-moss-harbor")
    runs = []
    real = accounts._scrypt
    monkeypatch.setattr(accounts, "_scrypt", lambda *a: runs.append(a) or real(*a))
    sign_in(con, "E-117", "lantern-moss-harbour", NOW)
    sign_in(con, "E-999", "lantern-moss-harbor", NOW)
    assert len(runs) == 2  # one hash each, whether or not the account exists


def test_a_new_password_ends_every_session(con):
    add_account(con, "E-117", "lantern-moss-harbor")
    token = sign_in(con, "E-117", "lantern-moss-harbor", NOW)
    set_password(con, "E-117", "quarry-fern-lantern")
    assert signed_in(con, token, NOW) is None

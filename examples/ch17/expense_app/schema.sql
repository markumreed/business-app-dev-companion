-- Kestrel Ridge Outfitters (fictional): expense records, application v1.0.
-- Money is stored as whole cents (INTEGER), so no amount is ever turned into a floating-point number.
-- STRICT tables refuse values of the wrong type instead of converting them.

CREATE TABLE IF NOT EXISTS employees (
    employee_id TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    role        TEXT NOT NULL CHECK (role IN ('employee', 'manager', 'regional_director',
                                              'ap_specialist', 'auditor')),
    manager_id  TEXT REFERENCES employees (employee_id),
    region      TEXT NOT NULL
) STRICT;

CREATE TABLE IF NOT EXISTS expenses (
    expense_id       TEXT PRIMARY KEY,
    employee_id      TEXT NOT NULL REFERENCES employees (employee_id),
    expense_date     TEXT NOT NULL CHECK (date(expense_date) IS expense_date),
    category         TEXT NOT NULL CHECK (category IN ('lodging', 'meals', 'airfare',
                                         'ground_transport', 'supplies', 'client_entertainment')),
    amount_cents     INTEGER NOT NULL CHECK (amount_cents >= 0),
    tax_cents        INTEGER NOT NULL DEFAULT 0 CHECK (tax_cents >= 0),
    tip_cents        INTEGER NOT NULL DEFAULT 0 CHECK (tip_cents >= 0),
    currency         TEXT NOT NULL CHECK (length(currency) = 3 AND currency = upper(currency)),
    description      TEXT NOT NULL DEFAULT '',
    receipt_attached INTEGER NOT NULL CHECK (receipt_attached IN (0, 1)),
    attendees        INTEGER NOT NULL DEFAULT 1 CHECK (attendees >= 1),
    submitted_date   TEXT CHECK (submitted_date IS NULL OR submitted_date >= expense_date)
) STRICT;

CREATE TABLE IF NOT EXISTS approval_requests (
    request_id     TEXT PRIMARY KEY,
    expense_id     TEXT NOT NULL UNIQUE REFERENCES expenses (expense_id),
    approver_id    TEXT NOT NULL REFERENCES employees (employee_id),
    policy_version TEXT NOT NULL,
    status         TEXT NOT NULL DEFAULT 'pending'
                   CHECK (status IN ('pending', 'approved', 'rejected')),
    decided_at     TEXT,
    note           TEXT NOT NULL DEFAULT ''
) STRICT;

CREATE TABLE IF NOT EXISTS audit_log (
    entry_id    INTEGER PRIMARY KEY,
    recorded_at TEXT NOT NULL,
    actor_id    TEXT NOT NULL REFERENCES employees (employee_id),
    action      TEXT NOT NULL,
    request_id  TEXT NOT NULL REFERENCES approval_requests (request_id)
) STRICT;

-- v1.0, rule 7.7: how each foreign-currency line was converted. The rate is kept as text, exactly
-- as the bank published it, so the conversion can be checked later.
CREATE TABLE IF NOT EXISTS conversions (
    expense_id      TEXT PRIMARY KEY REFERENCES expenses (expense_id),
    usd_per_unit    TEXT NOT NULL,
    rate_date       TEXT NOT NULL CHECK (date(rate_date) IS rate_date),
    usd_total_cents INTEGER NOT NULL CHECK (usd_total_cents >= 0)
) STRICT;

-- v1.6: sign-in. A password is stored only as its scrypt hash (with its salt and cost),
-- and a session only as the SHA-256 hash of its token, so a copy of this database
-- can't be used to sign in as anyone.
CREATE TABLE IF NOT EXISTS accounts (
    employee_id   TEXT PRIMARY KEY REFERENCES employees (employee_id),
    password_hash TEXT NOT NULL
) STRICT;

CREATE TABLE IF NOT EXISTS sessions (
    token_hash  TEXT PRIMARY KEY,
    employee_id TEXT NOT NULL REFERENCES employees (employee_id),
    expires_at  TEXT NOT NULL
) STRICT;

-- An assistant's proposed schema (a constructed teaching example). Do not use.
CREATE TABLE employees (
    employee_id TEXT PRIMARY KEY,
    name        TEXT,
    manager     TEXT
);

CREATE TABLE expenses (
    expense_id    TEXT PRIMARY KEY,
    employee_id   TEXT,
    employee_name TEXT,
    expense_date  TEXT,
    category      TEXT,
    amount        REAL,
    tax           REAL,
    tip           REAL,
    currency      TEXT,
    receipt       INTEGER
);

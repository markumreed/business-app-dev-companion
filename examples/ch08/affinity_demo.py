"""What SQLite does with money, depending on how the column is declared."""

import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE loose (amount DECIMAL(10, 2))")
con.execute("CREATE TABLE cents (amount_cents INTEGER) STRICT")

con.execute("INSERT INTO loose VALUES ('462.13')")
print(
    "DECIMAL(10, 2) column:",
    con.execute("SELECT amount, typeof(amount) FROM loose").fetchone(),
)

con.execute("INSERT INTO cents VALUES (46213)")
print(
    "INTEGER cents column: ",
    con.execute("SELECT amount_cents, typeof(amount_cents) FROM cents").fetchone(),
)
try:
    con.execute("INSERT INTO cents VALUES ('462.13')")
except sqlite3.Error as error:
    print("STRICT refuses '462.13':", error)

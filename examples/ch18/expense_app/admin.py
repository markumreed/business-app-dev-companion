"""v1.7: the operator's commands for setting up the pilot (fictional case).

    python -m expense_app.admin load-employees - < employees.csv
    python -m expense_app.admin set-password E-117

EXPENSE_DB comes from the environment. A password is typed at a prompt, or read from
standard input when there is no terminal, never given as an argument: arguments are
kept in shell history and shown in the server's list of processes.
"""

import csv
import getpass
import os
import sys
from collections.abc import Mapping
from contextlib import closing

from .accounts import set_password
from .csv_io import parse_employee
from .storage import add_employee, connect, get_employee


def main(argv: list[str], env: Mapping[str, str] = os.environ) -> int:
    if len(argv) != 2 or argv[0] not in ("load-employees", "set-password"):
        print(__doc__, file=sys.stderr)
        return 2
    with closing(connect(env["EXPENSE_DB"])) as con:
        if argv[0] == "load-employees":
            rows = list(csv.DictReader(sys.stdin))  # the HR system's export
            with con:
                for row in rows:
                    add_employee(con, parse_employee(row))
            print(f"loaded {len(rows)} employees")
            return 0
        if get_employee(con, argv[1]) is None:
            print(f"no employee {argv[1]}", file=sys.stderr)
            return 1
        typed = sys.stdin.isatty()
        password = getpass.getpass() if typed else sys.stdin.readline().rstrip("\n")
        if len(password) < 12:
            print("not set: a password needs at least 12 characters", file=sys.stderr)
            return 1
        set_password(con, argv[1], password)
        print(f"password set for {argv[1]}; any sessions it had are ended")
        return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

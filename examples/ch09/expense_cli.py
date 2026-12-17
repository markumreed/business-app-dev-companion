"""Kestrel Ridge Outfitters (fictional): submit and list expense
lines. Application v0.6.

Usage:
    python expense_cli.py submit --employee E-114 --date 2027-04-12 \\
        --category lodging --amount 462.13 --tax 37.87 --receipt
    python expense_cli.py list --employee E-114 --since 2027-04-01

v0.6 accepts U.S. dollar lines only; other currencies arrive with rule 7.7.
"""

import argparse
import sys
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from csv_io import money
from expense_db import (
    add_expense,
    add_request,
    connect,
    get_employee,
    lines_for,
    next_expense_id,
    next_request_id,
)
from expense_model import CATEGORIES, Expense, open_request
from policy_source import PolicyUnavailable, load_policy

HERE = Path(__file__).parent
EXIT_INVALID = 2  # the same code argparse uses for bad arguments
EXIT_NO_POLICY = 3


def amount(text: str) -> Decimal:
    try:
        return money(text)
    except (InvalidOperation, ValueError):
        raise argparse.ArgumentTypeError(
            f"not a plain amount with cents: {text!r}"
        ) from None


def iso_date(text: str) -> date:
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"not a date in YYYY-MM-DD form: {text!r}"
        ) from None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="expense", description="Submit and list expense lines."
    )
    parser.add_argument("--db", type=Path, default=HERE / "expenses.db")
    parser.add_argument("--policy", type=Path, default=HERE / "policy.json")
    commands = parser.add_subparsers(dest="command", required=True)

    submit = commands.add_parser("submit", help="submit one expense line (USD)")
    submit.add_argument("--employee", required=True)
    submit.add_argument("--date", required=True, type=iso_date)
    submit.add_argument(
        "--category",
        required=True,
        choices=sorted(CATEGORIES),
        metavar="CATEGORY",
        help="one of: " + ", ".join(sorted(CATEGORIES)),
    )
    submit.add_argument("--amount", required=True, type=amount)
    submit.add_argument("--tax", type=amount, default=Decimal("0.00"))
    submit.add_argument("--tip", type=amount, default=Decimal("0.00"))
    submit.add_argument("--attendees", type=int, default=1)
    submit.add_argument("--description", default="")
    submit.add_argument("--receipt", action="store_true", help="a receipt is attached")
    submit.add_argument("--submitted", type=iso_date, default=date.today())

    listing = commands.add_parser("list", help="list one employee's lines")
    listing.add_argument("--employee", required=True)
    listing.add_argument(
        "--since", type=iso_date, help="only lines on or after this date"
    )
    return parser


def submit(args: argparse.Namespace) -> int:
    try:
        # no policy, no decision: refuse rather than guess
        policy = load_policy(args.policy)
    except PolicyUnavailable as error:
        print(
            f"Not saved: {error}. Nothing was stored; try again later.", file=sys.stderr
        )
        return EXIT_NO_POLICY
    con = connect(args.db)
    employee = get_employee(con, args.employee)
    if employee is None:
        print(f"Not saved: unknown employee {args.employee}.", file=sys.stderr)
        return EXIT_INVALID
    try:
        expense = Expense(
            next_expense_id(con),
            employee.employee_id,
            args.date,
            args.category,
            args.amount,
            args.tax,
            args.tip,
            "USD",
            args.description,
            args.receipt,
            args.attendees,
            args.submitted,
        )
        request = open_request(expense, employee, policy, next_request_id(con))
    except ValueError as error:
        print(f"Not saved: {error}.", file=sys.stderr)
        return EXIT_INVALID
    with con:  # the line and its approval request are stored together
        add_expense(con, expense)
        if request:
            add_request(con, request)
    con.close()

    print(
        f"Saved {expense.expense_id} for {employee.name}: {expense.category}, "
        f"{expense.expense_date}, total {expense.total_paid} USD"
    )
    if request:
        approver = get_employee(connect(args.db), request.approver_id)
        print(
            f"  Approval: required (rule 7.2), request {request.request_id} "
            f"sent to {approver.name}"
        )
    else:
        print("  Approval: not required")
    if policy.requires_receipt(expense):
        print(
            "  Receipt:  required (rule 7.3), "
            f"{'attached' if args.receipt else 'NOT ATTACHED'}"
        )
    else:
        print("  Receipt:  not required")
    print(f"  Policy: {policy.version}")
    return 0


def list_lines(args: argparse.Namespace) -> int:
    con = connect(args.db)
    employee = get_employee(con, args.employee)
    if employee is None:
        print(f"Unknown employee {args.employee}.", file=sys.stderr)
        return EXIT_INVALID
    print(f"Lines for {employee.name} ({employee.employee_id}):")
    for line, status in lines_for(con, employee.employee_id):
        if args.since and line.expense_date < args.since:
            continue
        print(
            f"  {line.expense_id}  {line.expense_date}  {line.category:<20}"
            f"{line.total_paid:>8}  approval request: {status or 'none'}"
        )
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return submit(args) if args.command == "submit" else list_lines(args)


if __name__ == "__main__":
    sys.exit(main())

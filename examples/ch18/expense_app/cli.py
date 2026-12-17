"""Presentation: the command line. Turns arguments into one service call
and prints the result.

Usage (settings come from the environment; see config.py):
    python -m expense_app.cli --employee E-117 --date 2027-04-15 --category lodging \\
        --amount 642.20 --tax 57.80 --currency CAD --receipt
"""

import argparse
import os
import sys
from collections.abc import Mapping
from datetime import date
from decimal import Decimal, InvalidOperation

from .config import ConfigError, load_settings
from .csv_io import money
from .domain import CATEGORIES, company_today
from .policy_source import PolicyUnavailable, load_policies
from .rates import BankRateClient, RateUnavailable
from .services import Rejected, submit_expense
from .storage import connect, get_employee

EXIT_INVALID, EXIT_UNAVAILABLE = 2, 3


def amount(text: str) -> Decimal:
    try:
        return money(text)
    except (InvalidOperation, ValueError):  # InvalidOperation is not a ValueError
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
        prog="expense", description="Submit one expense line."
    )
    parser.add_argument("--employee", required=True)
    parser.add_argument("--date", required=True, type=iso_date)
    parser.add_argument("--category", required=True, choices=sorted(CATEGORIES))
    parser.add_argument("--amount", required=True, type=amount)
    parser.add_argument("--tax", type=amount, default=Decimal("0.00"))
    parser.add_argument("--tip", type=amount, default=Decimal("0.00"))
    parser.add_argument("--currency", default="USD")
    parser.add_argument("--description", default="")
    parser.add_argument("--receipt", action="store_true", help="a receipt is attached")
    parser.add_argument("--submitted", type=iso_date, default=company_today())
    return parser


def main(argv: list[str] | None = None, env: Mapping[str, str] = os.environ) -> int:
    args = build_parser().parse_args(argv)
    try:
        settings = load_settings(env)
        policies = load_policies(settings.policy_file)  # a folder of revisions
    except (ConfigError, PolicyUnavailable) as error:
        print(f"Not saved: {error}.", file=sys.stderr)
        return EXIT_UNAVAILABLE
    rates = BankRateClient(
        settings.rates_url, settings.rates_api_key, settings.rates_timeout
    )
    con = connect(settings.database)
    try:
        result = submit_expense(
            con,
            policies,
            rates,
            args.employee,
            args.date,
            args.category,
            args.amount,
            args.tax,
            args.tip,
            args.currency,
            args.description,
            args.receipt,
            submitted=args.submitted,
        )
    except Rejected as error:
        print(f"Not saved: {error}.", file=sys.stderr)
        return EXIT_INVALID
    except RateUnavailable as error:
        print(
            f"Not saved: {error}. Nothing was stored; try again later.", file=sys.stderr
        )
        return EXIT_UNAVAILABLE

    x = result.expense
    print(
        f"Saved {x.expense_id} for {result.employee.name}: "
        f"{x.category}, {x.expense_date}, "
        f"total {x.total_paid} {x.currency}"
    )
    if result.rate:
        print(
            f"  Converted: {result.rate.usd_per_unit} USD per {x.currency} "
            f"({result.rate.on}) = {result.total_usd} USD"
        )
    if result.request:
        approver = get_employee(con, result.request.approver_id)
        print(
            f"  Approval: required (rule 7.2), request {result.request.request_id} "
            f"sent to {approver.name}"
        )
    else:
        print("  Approval: not required")
    con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())

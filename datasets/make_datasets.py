"""Generate the book's synthetic datasets for Kestrel Ridge Outfitters (fictional).

Every name and record is invented. The generator is seeded, so it writes the same
files every time. Deliberate boundary lines: totals of 499.99, 500.00, 500.01,
75.00, and 75.01, and claims submitted 59, 60, and 61 days after the expense date.
Run: python make_datasets.py
"""

import csv
import random
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).parent
CENT = Decimal("0.01")
EMPLOYEE_FIELDS = ["employee_id", "name", "role", "manager_id", "region"]
EXPENSE_FIELDS = [
    "expense_id",
    "employee_id",
    "expense_date",
    "category",
    "amount",
    "tax",
    "tip",
    "currency",
    "description",
    "receipt_attached",
    "attendees",
    "submitted_date",
]

LEADERS = [
    ("E-101", "Renée Okafor", "manager", "", "HQ"),
    ("E-102", "Lucia Ferreira", "regional_director", "", "Sales"),
    ("E-103", "Aisha Rahman", "manager", "E-102", "West"),
    ("E-104", "Rafael Domínguez", "manager", "E-102", "Central"),
    ("E-105", "Priya Natarajan", "manager", "E-102", "East"),
    ("E-106", "Marcus Lindqvist", "ap_specialist", "E-101", "HQ"),
    ("E-107", "Elena Vargas", "auditor", "", "HQ"),
    ("E-108", "Hollis Grant", "manager", "", "HQ"),
    ("E-109", "Sam Whitfield", "employee", "E-108", "HQ"),
    ("E-110", "Theo Brandt", "employee", "E-102", "HQ"),
]
FIELD_STAFF = [
    "Mateo Alvarez",
    "Hannah Brooks",
    "Kwame Mensah",
    "Jun Park",
    "Sofia Rossi",
    "Liam O'Connor",
    "Mei Chen",
    "Daniel Kowalski",
    "Fatima Haddad",
    "Owen Fletcher",
    "Ingrid Solberg",
    "Nikos Andreou",
    "Zara Quinn",
    "Ethan Nakamura",
    "Leila Farah",
    "Noah Bennett",
    "Ava Lindgren",
    "Samuel Osei",
    "Chloe Martin",
    "Ravi Iyer",
]
REGIONS = [("West", "E-103"), ("Central", "E-104"), ("East", "E-105")]
DESCRIPTIONS = {
    "lodging": [
        "Hotel, customer visits",
        "Hotel, regional trade show",
        "Hotel, store opening",
    ],
    "meals": [
        "Dinner while traveling",
        "Lunch between store visits",
        "Breakfast, early flight",
    ],
    "airfare": ["Flight to regional sales meeting", "Flight, customer visit"],
    "ground_transport": [
        "Taxi from airport",
        "Rental car fuel",
        "Parking at customer site",
    ],
    "supplies": ["Display materials", "Sample shipping boxes", "Printed catalogs"],
    "client_entertainment": [
        "Dinner with outdoor-program buyers",
        "Lunch with school district buyer",
    ],
}
RANGES = {
    "lodging": (120, 480),
    "meals": (12, 58),
    "airfare": (180, 690),
    "ground_transport": (9, 85),
    "supplies": (15, 260),
    "client_entertainment": (80, 620),
}
WEIGHTS = {
    "lodging": 22,
    "meals": 34,
    "airfare": 10,
    "ground_transport": 18,
    "supplies": 9,
    "client_entertainment": 7,
}


def money(rng: random.Random, low: int, high: int) -> Decimal:
    return Decimal(rng.randint(low * 100, high * 100)) * CENT


def employees() -> list[dict[str, str]]:
    rows = [dict(zip(EMPLOYEE_FIELDS, leader, strict=True)) for leader in LEADERS]
    for number, name in enumerate(FIELD_STAFF, start=111):
        region, manager = REGIONS[(number - 111) % 3]
        rows.append(
            dict(
                zip(
                    EMPLOYEE_FIELDS,
                    (f"E-{number}", name, "employee", manager, region),
                    strict=True,
                )
            )
        )
    return rows


def expense(rng: random.Random, number: int, staff: list[str]) -> dict[str, str]:
    category = rng.choices(list(WEIGHTS), weights=list(WEIGHTS.values()))[0]
    amount = money(rng, *RANGES[category])
    tax = tip = Decimal("0.00")
    attendees = 1
    if category in ("lodging", "meals", "client_entertainment", "supplies"):
        tax = (
            amount * Decimal(rng.choice(["0.06", "0.07", "0.08", "0.095"]))
        ).quantize(CENT)
    if category in ("meals", "client_entertainment"):
        tip = (amount * Decimal(rng.choice(["0.15", "0.18", "0.20"]))).quantize(CENT)
    if category == "client_entertainment":
        attendees = rng.randint(2, 5)
    spent = date(2027, 1, 4) + timedelta(days=rng.randint(0, 80))
    total = amount + tax + tip
    return {
        "expense_id": f"X-{number}",
        "employee_id": rng.choice(staff),
        "expense_date": spent.isoformat(),
        "category": category,
        "amount": str(amount),
        "tax": str(tax),
        "tip": str(tip),
        "currency": rng.choices(["USD", "CAD", "EUR"], weights=[94, 4, 2])[0],
        "description": rng.choice(DESCRIPTIONS[category]),
        "receipt_attached": str(
            total > 75 and rng.random() < 0.93 or rng.random() < 0.4
        ).lower(),
        "attendees": str(attendees),
        "submitted_date": (spent + timedelta(days=rng.randint(1, 28))).isoformat(),
    }


def boundary_lines(rows: list[dict[str, str]]) -> None:
    """Overwrite chosen lines with the boundary values every later chapter tests."""
    fixed = {
        "X-1017": ("supplies", "499.99", "0.00", "0.00"),
        "X-1042": ("lodging", "462.13", "37.87", "0.00"),
        "X-1063": ("airfare", "500.01", "0.00", "0.00"),
        "X-1088": ("ground_transport", "75.00", "0.00", "0.00"),
        "X-1101": ("supplies", "75.01", "0.00", "0.00"),
    }
    for row in rows:
        if row["expense_id"] in fixed:
            category, amount, tax, tip = fixed[row["expense_id"]]
            row.update(
                category=category,
                amount=amount,
                tax=tax,
                tip=tip,
                currency="USD",
                description=DESCRIPTIONS[category][0],
                attendees="1",
            )
        late = {"X-1005": 59, "X-1006": 60, "X-1007": 61}
        if row["expense_id"] in late:
            row.update(
                expense_date="2027-01-06",
                currency="USD",
                submitted_date=(
                    date(2027, 1, 6) + timedelta(days=late[row["expense_id"]])
                ).isoformat(),
            )


def write(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    rng = random.Random(2027)
    people = employees()
    staff = [
        p["employee_id"]
        for p in people
        if p["role"] == "employee" and p["region"] != "HQ"
    ]
    lines = [expense(rng, number, staff) for number in range(1001, 1201)]
    boundary_lines(lines)
    write(HERE / "employees.csv", EMPLOYEE_FIELDS, people)
    write(HERE / "expenses.csv", EXPENSE_FIELDS, lines)
    print(f"Wrote {len(people)} employees and {len(lines)} expense lines.")

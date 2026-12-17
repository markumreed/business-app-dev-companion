"""One week of expense lines for Jun Park (Kestrel Ridge Outfitters, fictional data)."""

from decimal import Decimal

JUN_WEEK = [
    {
        "id": "X-0101",
        "date": "2027-03-01",
        "category": "lodging",
        "amount": Decimal("189.00"),
    },
    {
        "id": "X-0102",
        "date": "2027-03-01",
        "category": "meals",
        "amount": Decimal("58.00"),
    },
    {
        "id": "X-0103",
        "date": "2027-03-02",
        "category": "supplies",
        "amount": Decimal("500.00"),
    },
    {
        "id": "X-0104",
        "date": "2027-03-03",
        "category": "airfare",
        "amount": Decimal("512.40"),
    },
    {
        "id": "X-0105",
        "date": "2027-03-04",
        "category": "ground_transport",
        "amount": Decimal("75.00"),
    },
]

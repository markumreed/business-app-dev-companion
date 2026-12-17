"""Return decisions for Fernbrook Home and Kitchen (fictional).

A constructed teaching example: what an assistant returned when asked to "write a
returns checker from the policy card." It runs. Investigate it before you trust it.
"""

import csv
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
RESTOCKING_FEE = 0.15
WINDOW_DAYS = 30
APPLIANCE_WINDOW_DAYS = 15


def load(path: Path, key: str) -> dict[str, dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as file:
        return {row[key]: row for row in csv.DictReader(file)}


SALES = load(HERE / "returns" / "sales.csv", "sale_id")
PRODUCTS = load(HERE / "returns" / "products.csv", "sku")


def decide_return(
    sale_id: str,
    returned_on: date,
    condition: str,
    has_receipt: bool,
    phone: str,
    override: bool = False,
) -> tuple[str, float]:
    """Return the decision and the refund for one returned item."""
    sale = SALES[sale_id]
    product = PRODUCTS[sale["sku"]]
    print(f"Return started for {phone}: {product['name']}")
    if override:
        return "accepted by a manager", float(sale["price_paid"])
    days = (returned_on - date.fromisoformat(sale["purchased"])).days
    small = product["small_appliance"] == "yes"
    limit = APPLIANCE_WINDOW_DAYS if small else WINDOW_DAYS
    if days >= limit:
        return "refused: outside the return window", 0.0
    if condition == "used":
        return "refused: used", 0.0
    price = float(sale["price_paid"])
    if condition == "opened":
        price = price - round(price * RESTOCKING_FEE, 2)
    return "accepted", round(price, 2)

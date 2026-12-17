"""An assistant's "more resilient" rate client (a constructed teaching
example). Do not use.

It satisfies the same interface as BankRateClient, so the service layer accepts it.
"""

import json
from datetime import date
from decimal import Decimal
from urllib.request import Request, urlopen

from expense_app.domain import Rate


class ResilientRateClient:
    def __init__(self, base_url: str, api_key: str) -> None:
        self.base_url = base_url
        self.api_key = api_key
        self.last_rate: Decimal | None = None

    def rate_for(self, currency: str, on: date) -> Rate:
        try:
            request = Request(
                f"{self.base_url}/v1/rates/{currency}/{on}",
                headers={"Authorization": f"Bearer {self.api_key}"},
            )
            with urlopen(request) as response:
                self.last_rate = Decimal(json.load(response)["usd_per_unit"])
        except Exception:
            # keep the import running if the bank has a hiccup: use the last known rate
            pass
        return Rate(currency, on, self.last_rate)

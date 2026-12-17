"""Gateway to the bank's exchange-rate API (A6). The rest of the
application never sees HTTP.

The bank's contract (fictional): GET {base}/v1/rates/{currency}/{date} with the header
"Authorization: Bearer <key>" answers 200 with JSON {"currency", "date",
"usd_per_unit"}; 401 for a missing or wrong key; 404 when no rate exists for that date.
"""

import json
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .domain import Rate


class RateUnavailable(Exception):
    """No trustworthy rate could be obtained, so no conversion should be made."""


class RateSource(Protocol):
    """What the service layer needs: anything with this method will do, even a fake."""

    def rate_for(self, currency: str, on: date) -> Rate: ...


class BankRateClient:
    def __init__(self, base_url: str, api_key: str, timeout: float = 5.0) -> None:
        self.base_url, self.api_key, self.timeout = (
            base_url.rstrip("/"),
            api_key,
            timeout,
        )

    def rate_for(self, currency: str, on: date) -> Rate:
        request = Request(
            f"{self.base_url}/v1/rates/{currency}/{on.isoformat()}",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Accept": "application/json",
                "User-Agent": "kestrel-expense/1.0",
            },
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                body = json.load(response)
        except HTTPError as error:  # the bank answered, with an error status
            raise RateUnavailable(self._explain(error.code, currency, on)) from error
        # no answer: refused, unreachable, or too slow
        except (URLError, TimeoutError) as error:
            cause = error.reason if isinstance(error, URLError) else error
            if isinstance(cause, TimeoutError):
                reason = (
                    f"no answer from the bank's rate service within {self.timeout} s"
                )
            else:
                reason = "cannot reach the bank's rate service"
            raise RateUnavailable(reason) from error
        except ValueError as error:  # the answer was not JSON
            raise RateUnavailable(
                "the bank's rate service sent an answer that is not JSON"
            ) from error
        return self._checked(body, currency, on)

    @staticmethod
    def _explain(status: int, currency: str, on: date) -> str:
        if status in (401, 403):
            return (
                f"the bank refused the API key (HTTP {status}); "
                "check BANK_RATES_API_KEY"
            )
        if status == 404:
            return f"the bank has published no {currency} rate for {on} (HTTP 404)"
        return f"the bank's rate service failed (HTTP {status})"

    @staticmethod
    def _checked(body: object, currency: str, on: date) -> Rate:
        """Trust the answer only if it is the rate that was asked for."""
        try:
            if (body["currency"], body["date"]) != (currency, on.isoformat()):
                raise RateUnavailable(
                    f"asked for {currency} on {on}, the bank sent "
                    f"{body['currency']} on {body['date']}"
                )
            rate = Decimal(body["usd_per_unit"])
        except (TypeError, KeyError, InvalidOperation) as error:
            raise RateUnavailable(
                "the bank's answer is missing or garbles a field"
            ) from error
        if not rate.is_finite() or rate <= 0:
            raise RateUnavailable(f"the bank sent an impossible rate: {rate}")
        return Rate(currency, on, rate)

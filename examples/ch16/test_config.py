"""Settings: missing ones stop the app at startup; the API key is never displayed."""

import pytest
from expense_app.config import ConfigError, load_settings

COMPLETE = {
    "EXPENSE_DB": "x.db",
    "EXPENSE_POLICY": "policy.json",
    "BANK_RATES_URL": "https://rates.bank.example",
    "BANK_RATES_API_KEY": "k-secret",
}


def test_every_missing_setting_is_named() -> None:
    with pytest.raises(ConfigError, match="BANK_RATES_URL, BANK_RATES_API_KEY"):
        load_settings({"EXPENSE_DB": "x.db", "EXPENSE_POLICY": "policy.json"})


def test_the_key_is_not_in_the_printed_settings() -> None:
    settings = load_settings(COMPLETE)
    assert settings.rates_api_key == "k-secret" and "k-secret" not in repr(settings)


def test_timeout_defaults_to_five_seconds_and_must_be_a_number() -> None:
    assert load_settings(COMPLETE).rates_timeout == 5.0
    with pytest.raises(ConfigError, match="number of seconds"):
        load_settings({**COMPLETE, "BANK_RATES_TIMEOUT_SECONDS": "five"})

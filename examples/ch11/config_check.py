"""Settings come from the environment, are checked at startup, and hide the API key."""

from expense_app.config import ConfigError, load_settings

try:
    load_settings({"EXPENSE_DB": "expenses.db", "EXPENSE_POLICY": "policy.json"})
except ConfigError as error:
    print(f"Refused to start: {error}")

settings = load_settings(
    {
        "EXPENSE_DB": "expenses.db",
        "EXPENSE_POLICY": "policy.json",
        "BANK_RATES_URL": "https://rates.bank.example",
        "BANK_RATES_API_KEY": "k-29f7c1",
        "BANK_RATES_TIMEOUT_SECONDS": "3",
    }
)
print(f"Started with a {settings.rates_timeout} s timeout for {settings.rates_url}")
print("API key visible when the settings are printed:", "k-29f7c1" in repr(settings))

"""Settings that differ between deployments (development, test, production) come from
the environment, never from the code or the repository.

v1.7: the web server's settings. The code never asks which environment it is in: the
environments differ only in these values.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

REQUIRED = ("EXPENSE_DB", "EXPENSE_POLICY", "BANK_RATES_URL", "BANK_RATES_API_KEY")


class ConfigError(Exception):
    """The application cannot start safely with the settings it was given."""


@dataclass(frozen=True)
class Settings:
    database: Path
    policy_file: Path  # v1.1: the folder of EP-7 revisions
    rates_url: str
    # a secret: never shown when settings are printed
    rates_api_key: str = field(repr=False)
    rates_timeout: float = 5.0


def load_settings(env: Mapping[str, str] = os.environ) -> Settings:
    missing = [name for name in REQUIRED if not env.get(name)]
    if missing:
        raise ConfigError(f"missing settings: {', '.join(missing)}")
    try:
        timeout = float(env.get("BANK_RATES_TIMEOUT_SECONDS", "5"))
    except ValueError:
        raise ConfigError(
            "BANK_RATES_TIMEOUT_SECONDS must be a number of seconds"
        ) from None
    return Settings(
        Path(env["EXPENSE_DB"]),
        Path(env["EXPENSE_POLICY"]),
        env["BANK_RATES_URL"],
        env["BANK_RATES_API_KEY"],
        timeout,
    )


def load_public_url(env: Mapping[str, str] = os.environ) -> str:
    """EXPENSE_PUBLIC_URL, the address people use. Forms are accepted only from it,
    and the session cookie is sent only over HTTPS, so all but a local test is https."""
    url = env.get("EXPENSE_PUBLIC_URL", "").rstrip("/")
    if not (url.startswith("https://") or url.startswith("http://localhost:")):
        raise ConfigError("EXPENSE_PUBLIC_URL must be the https:// address people use")
    return url

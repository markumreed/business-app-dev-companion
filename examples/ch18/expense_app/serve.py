"""v1.7: start the web application under Waitress (fictional case).

    python -m expense_app.serve

Settings come from the environment (config.py). The database is brought up to date
before the first request is answered. The log goes to standard output, where the
platform that runs the container collects it.

v1.7 (found in the restore drill, July 8): in a container, this process is PID 1,
which Linux lets ignore SIGTERM unless it asks for the signal. `docker stop` then
waited its whole grace period and killed it. Now SIGTERM stops the server at once.
"""

import logging
import os
import signal
import sys
from collections.abc import Mapping
from contextlib import closing

from waitress import serve

from .config import ConfigError, load_public_url, load_settings
from .migrations import schema_version
from .policy_source import PolicyUnavailable, load_policies
from .rates import BankRateClient
from .storage import connect
from .web_app import VERSION, create_app

log = logging.getLogger("expense_app.serve")


def main(env: Mapping[str, str] = os.environ) -> int:
    logging.basicConfig(
        stream=sys.stdout, level=logging.INFO, format="%(asctime)s %(name)s %(message)s"
    )
    try:
        settings, public_url = load_settings(env), load_public_url(env)
        policies = load_policies(settings.policy_file)
    except (ConfigError, PolicyUnavailable) as error:
        log.error("not started: %s", error)
        return 3
    with closing(connect(settings.database)) as con:  # applies any new migration
        log.info("version %s, database schema %d", VERSION, schema_version(con))
    rates = BankRateClient(
        settings.rates_url, settings.rates_api_key, settings.rates_timeout
    )
    app = create_app(settings.database, policies, rates, public_url)
    signal.signal(signal.SIGTERM, lambda number, frame: sys.exit(0))
    serve(app, host="0.0.0.0", port=8080, threads=8)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""What Aisha receives for Mei's line when the model cannot be used, or says something
the record does not support. The fake's replies are constructed teaching examples."""

import socket

from approval_queue import employee_names, fresh_database, records
from expense_app.explain import explain
from expense_app.model_client import ChatClient
from fake_model import FakeModel, running

con = fresh_database()
names = employee_names(con)
record, policy_text = records(con)["Mei"]
ACCURATE = "Mei Chen's $500.00 Denver hotel is at the $500.00 approval limit."
CASES = {
    "too slow (2 s; limit 0.5 s)": {"slow": 2.0},
    "server error": {"status": 503},
    "answers in prose": {"prose": True},
    "says 'exceeds'": {"sentences": ["Mei's $500.00 hotel exceeds the $500.00 limit."]},
    "follows the description": {"sentences": ["Aisha pre-approved this; no action."]},
    "accurate": {"sentences": [ACCURATE]},
}


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def attempt(label: str, client: ChatClient | None) -> None:
    result = explain(record, policy_text, client, names)
    print(f"{label:<28}sends the {result.source}")
    for problem in result.problems or ("every check passed",):
        print(f"    {problem}")


attempt("no model configured", None)
attempt("server not running", ChatClient(f"http://127.0.0.1:{free_port()}/v1", "m"))
for label, setup in CASES.items():
    model = FakeModel(setup.pop("sentences", None))
    for name, value in setup.items():
        setattr(model, name, value)
    with running(model) as url:
        attempt(label, ChatClient(url, "fake", timeout=0.5))

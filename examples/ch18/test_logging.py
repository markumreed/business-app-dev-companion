"""What the log may hold (v1.6): line IDs, sources, counts, and timings, never the
words of a record or a reply (fictional case).

Oracle: OWASP's Logging Cheat Sheet, which says sensitive personal data and payment
card data should usually not be recorded in logs.
"""

import logging

from approval_queue import employee_names, fresh_database, records
from assistant_logging import explain_and_log
from expense_app.explain import explain
from expense_app.model_client import ChatClient
from fake_model import FakeModel, running

SENTENCE = "Mei Chen's lodging line X-1201 is 500.00 USD, at the 500.00 USD limit."


def logged(caplog, explainer) -> str:
    con = fresh_database()
    record, text = records(con)["Mei"]
    with caplog.at_level(logging.DEBUG), running(FakeModel([SENTENCE])) as url:
        explainer(record, text, ChatClient(url, "m"), names=employee_names(con))
    return "\n".join(r.getMessage() for r in caplog.records)


def test_the_suggested_logging_writes_names_and_dates(caplog):
    log = logged(caplog, explain_and_log)
    assert "Mei Chen" in log and "Aisha Rahman" in log and "2027-05-28" in log


def test_v1_6_logs_ids_counts_and_timings_only(caplog):
    log = logged(caplog, explain)
    assert log.startswith("explanation X-1201: model, 300+50 tokens, ")
    assert "Mei" not in log and "Aisha" not in log and "USD" not in log


def test_a_failed_check_is_counted_not_quoted(caplog):
    con = fresh_database()
    record, text = records(con)["Mei"]
    wrong = ["Mei Chen's line X-1201 exceeds the 500.00 USD limit; approval by Renée."]
    with caplog.at_level(logging.INFO), running(FakeModel(wrong)) as url:
        explain(record, text, ChatClient(url, "m"), names=employee_names(con))
    (entry,) = [r.getMessage() for r in caplog.records]
    assert "template (" in entry and "problem(s) found" in entry
    assert "Renée" not in entry and "Mei" not in entry

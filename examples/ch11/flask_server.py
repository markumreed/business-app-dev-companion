"""The same web form served with Flask (fictional case).

Flask routes each URL and method to a function, parses the form, and serves the
page. The handler underneath is unchanged.
"""

from pathlib import Path

from expense_app.domain import ExpensePolicy
from expense_app.rates import RateSource
from expense_app.storage import connect
from expense_app.web_form import handle_submission
from flask import Flask, request, send_from_directory

WEB = Path(__file__).with_name("web")


def create_app(database: Path, policy: ExpensePolicy, rates: RateSource) -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def form() -> object:
        return send_from_directory(WEB, "expense_form.html")

    @app.post("/submit")
    def submit() -> tuple[str, int, dict[str, str]]:
        con = connect(database)
        try:
            status, message = handle_submission(request.form, con, policy, rates)
        finally:
            con.close()
        return message, status, {"Content-Type": "text/plain; charset=utf-8"}

    return app

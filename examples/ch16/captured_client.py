"""Replay the captured model replies (captured/runs.json) through ChatClient's
interface, so explain() runs on real replies without a model server."""

import json
from pathlib import Path

from expense_app.model_client import ModelUnavailable, Reply

HERE = Path(__file__).parent
CAPTURED = json.loads((HERE / "captured" / "runs.json").read_text(encoding="utf-8"))


def runs(**match: object) -> list[dict]:
    """The captured runs whose fields equal every given value."""
    return [r for r in CAPTURED["runs"] if all(r[k] == v for k, v in match.items())]


class CapturedClient:
    """Answers with one captured run's reply, whatever it is asked."""

    def __init__(self, run: dict) -> None:
        self.run = run

    def complete(self, messages, schema, temperature=0.0, seed=None) -> Reply:
        r = self.run
        if "error" in r:  # the live server failed, or its reply was not the JSON
            raise ModelUnavailable(r["error"])
        text = json.dumps({"sentences": r["sentences"]})
        return Reply(text, r["prompt_tokens"], r["completion_tokens"], r["seconds"])

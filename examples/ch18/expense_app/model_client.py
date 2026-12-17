"""v1.5: a client for a language model served over HTTP.

It sends the Chat Completions request format, which many model servers accept, local
and hosted. Which server, which model, and the key come from the environment, never
from the code: MODEL_URL, MODEL_NAME, MODEL_API_KEY (if the server needs one), and
MODEL_TIMEOUT_SECONDS. With no MODEL_URL, nothing is generated.
"""

import json
import time
import urllib.error
import urllib.request
from collections.abc import Mapping
from dataclasses import dataclass, field

from .config import ConfigError


class ModelUnavailable(RuntimeError):
    """No usable reply: the server was not reached, took too long, or refused."""


@dataclass(frozen=True)
class Reply:
    text: str
    prompt_tokens: int
    completion_tokens: int
    seconds: float  # measured here, from request to complete reply


@dataclass(frozen=True)
class ChatClient:
    url: str  # the server's base URL, such as http://127.0.0.1:11434/v1
    model: str
    api_key: str = field(default="", repr=False)  # a secret: never printed
    timeout: float = 10.0

    def complete(
        self,
        messages: list[dict[str, str]],
        schema: dict,
        temperature: float = 0.0,
        seed: int | None = None,
    ) -> Reply:
        """Ask for one reply that follows the JSON schema."""
        body = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": "reply", "schema": schema},
            },
        }
        if seed is not None:
            body["seed"] = seed
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        request = urllib.request.Request(
            self.url.rstrip("/") + "/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers=headers,
        )
        start = time.perf_counter()
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.load(response)
        except urllib.error.HTTPError as error:
            raise ModelUnavailable(f"the model server answered {error.code}") from None
        except (urllib.error.URLError, OSError) as error:
            why = f"the model server was not reached ({_reason(error)})"
            raise ModelUnavailable(why) from None
        seconds = time.perf_counter() - start
        try:
            text = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise ModelUnavailable("the model server's reply had no message") from None
        usage = data.get("usage") or {}
        return Reply(
            text,
            usage.get("prompt_tokens", 0),
            usage.get("completion_tokens", 0),
            seconds,
        )


def _reason(error: OSError) -> str:
    """The same words on every operating system, whose own messages differ."""
    reason = getattr(error, "reason", error)
    if isinstance(reason, TimeoutError):
        return "timed out"
    if isinstance(reason, ConnectionRefusedError):
        return "connection refused"
    return type(reason).__name__


def client_from_env(env: Mapping[str, str]) -> ChatClient | None:
    """The configured model, or None when no model is configured."""
    if not env.get("MODEL_URL"):
        return None
    if not env.get("MODEL_NAME"):
        raise ConfigError("MODEL_URL is set but MODEL_NAME is missing")
    try:
        timeout = float(env.get("MODEL_TIMEOUT_SECONDS") or "10")
    except ValueError:
        raise ConfigError("MODEL_TIMEOUT_SECONDS must be a number of seconds") from None
    return ChatClient(
        env["MODEL_URL"], env["MODEL_NAME"], env.get("MODEL_API_KEY", ""), timeout
    )

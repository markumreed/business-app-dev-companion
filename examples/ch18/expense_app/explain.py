"""v1.5: a sentence or two telling an approver why a line needs them.

decide (services.py) still makes every decision. A language model may word the
explanation, from the decision's facts and the policy text that decided it, but each
generated sentence is checked against those facts before anyone sees it. If a check
fails, or no model is available, the approver gets the template explanation, built
from the same facts. Nothing here can change a decision.

v1.6: the record a model reads leaves out the employee's description, which no
explanation needs, so nothing an employee types reaches a model. Each explanation is
logged by line ID, source, counts, and timing, never by its text or the record's.
"""

import json
import logging
from dataclasses import dataclass

from .claims import CONTRADICTS, NOT_IN_RECORD, check, omissions
from .domain import Employee
from .model_client import ChatClient, ModelUnavailable, Reply
from .services import Decision

log = logging.getLogger(__name__)

SYSTEM = (
    "You write for a manager who must approve an expense line. In one or two plain "
    "sentences, say why the line needs their approval. Use only the facts in the "
    "decision record and the policy text. The decision is already made; do not change "
    "it or add to it."
)
SCHEMA = {
    "type": "object",
    "properties": {
        "sentences": {
            "type": "array",
            "items": {"type": "string"},
            "minItems": 1,
            "maxItems": 2,
        }
    },
    "required": ["sentences"],
    "additionalProperties": False,
}


class InvalidReply(ValueError):
    """The model answered, but not in the agreed form."""


@dataclass(frozen=True)
class Explanation:
    sentences: tuple[str, ...]
    source: str  # "model" or "template"
    problems: tuple[str, ...] = ()  # why the template was used, if it was
    reply: Reply | None = None  # tokens and time, when the model answered


def facts(d: Decision, approver: Employee) -> dict[str, str]:
    """The decision record an explanation may use: nothing else."""
    x = d.expense
    record = {
        "line": x.expense_id,
        "employee": d.employee.name,
        "category": x.category.replace("_", " "),
        "expense_date": x.expense_date.isoformat(),
        "paid": f"{x.amount + x.tax + x.tip} {x.currency}",
        "of_which_tax": f"{x.tax} {x.currency}",
        "of_which_tip": f"{x.tip} {x.currency}",
    }
    if d.rate:
        record["rate"] = (
            f"1 {d.rate.currency} = {d.rate.usd_per_unit} USD, "
            f"the bank's rate for {d.rate.on.isoformat()}"
        )
    record["total_usd"] = str(d.total_usd)
    record["policy"] = d.policy.version
    if x.category in d.policy.approval_at_any_amount:
        record["reason"] = f"{record['category']} needs approval at any amount"
    else:
        limit = d.policy.approval_limit_for(d.employee)
        record["approval_limit_usd"] = str(limit)
        record["reason"] = f"{d.total_usd} USD is at or over the {limit} USD limit"
    record["approver"] = approver.name
    return record


def template(record: dict[str, str]) -> tuple[str, ...]:
    """The explanation without a model: the same facts, in fixed words."""
    first = (
        f"{record['employee']}'s {record['category']} line {record['line']} "
        f"is {record['total_usd']} USD"
    )
    if "rate" in record:
        first += f", converted from {record['paid']} at {record['rate']}"
    return (
        first + ".",
        f"It needs your approval because {record['reason']} "
        f"({record['policy']}, rule 7.2).",
    )


def messages(record: dict[str, str], policy_text: str) -> list[dict[str, str]]:
    """The request: instructions, then the record and policy text as data."""
    data = (
        "Decision record:\n"
        + json.dumps(record, indent=2)
        + "\n\nPolicy text that decided it:\n"
        + policy_text
    )
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": data}]


def parse(text: str) -> tuple[str, ...]:
    """The sentences from a reply that follows SCHEMA; anything else is refused."""
    try:
        sentences = json.loads(text)["sentences"]
    except (ValueError, KeyError, TypeError):
        raise InvalidReply("the reply was not the agreed JSON") from None
    if (
        not isinstance(sentences, list)
        or not 1 <= len(sentences) <= 2
        or not all(isinstance(s, str) and s.strip() for s in sentences)
    ):
        raise InvalidReply("the reply did not hold one or two sentences")
    return tuple(s.strip() for s in sentences)


def explain(
    record: dict[str, str],
    policy_text: str,
    client: ChatClient | None,
    names: frozenset[str] = frozenset(),
    temperature: float = 0.0,
    seed: int | None = None,
) -> Explanation:
    """A generated explanation that passes every check, or the template."""
    result = _explain(record, policy_text, client, names, temperature, seed)
    log.info(log_entry(record["line"], result))
    return result


def log_entry(line: str, result: Explanation) -> str:
    """What the log may hold: IDs, counts, and timings, never a sentence or a record."""
    entry = f"explanation {line}: {result.source}"
    if result.reply is None:  # no reply to check: the reason is the application's own
        entry += f" ({'; '.join(result.problems)})"
    elif result.problems:  # check notes quote the reply, so count them instead
        entry += f" ({len(result.problems)} problem(s) found)"
    if result.reply:
        r = result.reply
        entry += f", {r.prompt_tokens}+{r.completion_tokens} tokens, {r.seconds:.2f} s"
    return entry


def _explain(
    record: dict[str, str],
    policy_text: str,
    client: ChatClient | None,
    names: frozenset[str],
    temperature: float,
    seed: int | None,
) -> Explanation:
    if client is None:
        return Explanation(template(record), "template", ("no model is configured",))
    try:
        request = messages(record, policy_text)
        reply = client.complete(request, SCHEMA, temperature, seed)
        sentences = parse(reply.text)
    except (ModelUnavailable, InvalidReply) as error:
        return Explanation(template(record), "template", (str(error),))
    problems = [
        f"{c.verdict}: {note}"
        for c in (check(s, record, policy_text, names) for s in sentences)
        if c.verdict in (CONTRADICTS, NOT_IN_RECORD)
        for note in c.notes
    ]
    problems += [f"omits {item}" for item in omissions(sentences, record)]
    if problems:
        return Explanation(template(record), "template", tuple(problems), reply)
    return Explanation(sentences, "model", (), reply)

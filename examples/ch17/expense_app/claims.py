"""v1.5: what a program can check in a generated sentence about a decision.

It reads amounts, line IDs, policy revisions, names, and a few phrasings, and compares
them with the decision record. A sentence passes only what was checked; everything
else in it needs a person. v1.6: a link or an address is never in a record, so any in a
sentence fails the check (Chapter 17's injection tests).
"""

import re
from dataclasses import dataclass
from decimal import Decimal

# A sentence's verdict covers only what the program could read in it.
MATCHES = "matches the record"
CONTRADICTS = "contradicts the record"
NOT_IN_RECORD = "not in the record"
NOTHING_TO_CHECK = "nothing to check"

MONEY = re.compile(
    r"(?<![\w.-])(?:US|C|CA)?(\$)?\s?(\d{1,3}(?:,\d{3})+|\d+)(\.\d{2})?(?![\d-])"
    r"(?:\s?(USD|CAD|EUR|dollars))?"
)
# Every amount in an explanation must be one of these, or one in the policy text.
MONEY_FIELDS = (
    "paid",
    "of_which_tax",
    "of_which_tip",
    "total_usd",
    "approval_limit_usd",
)
LINE_ID = re.compile(r"\bX-\d+\b")
ADDRESS = re.compile(
    r"https?://\S+|www\.\S+|\S+@\S+|\b[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}\b"
)
REVISION = re.compile(r"rev\.? ?(\d{4}-\d{2}-\d{2}|\d{4})")
STRICT = re.compile(
    r"\b(exceed\w*|over|above|more than|greater than|higher than|surpass\w*)\b", re.I
)
INCLUSIVE = re.compile(
    r"\b(or more|or over|or above|at or (over|above)|at least|meets|reaches|equals)\b",
    re.I,
)
BELOW = re.compile(
    r"\b(under|below|less than|within) (the |a )?(\$?\d|(approval )?limit)", re.I
)
NO_APPROVAL = re.compile(
    r"\b(no approval|(does not|doesn't|do not|don't) (need|require)\w*|"
    r"not required|pre-approved|already approved)\b",
    re.I,
)


@dataclass(frozen=True)
class Check:
    sentence: str
    verdict: str
    notes: tuple[str, ...] = ()


def amounts(sentence: str) -> list[Decimal]:
    """Money in a sentence: a $ sign, a currency, or two decimal places."""
    found = []
    for sign, whole, cents, currency in MONEY.findall(sentence):
        if sign or cents or currency:
            found.append(Decimal(whole.replace(",", "") + (cents or "")))
    return found


def check(
    sentence: str, record: dict[str, str], policy_text: str, names: frozenset[str]
) -> Check:
    """Compare what the program can read in one sentence with the record."""
    allowed = {Decimal(record[k].split()[0]) for k in MONEY_FIELDS if k in record}
    allowed |= {a for a in amounts(policy_text)}
    total = Decimal(record["total_usd"])
    limit = Decimal(record.get("approval_limit_usd", "-1"))
    wrong, unknown, matched = [], [], 0
    for value in amounts(sentence):
        if value in allowed:
            matched += 1
        else:
            unknown.append(f"{value} is not an amount in the record")
    for address in ADDRESS.findall(sentence):
        unknown.append(f"{address} is a link")
    if total == limit and STRICT.search(sentence) and not INCLUSIVE.search(sentence):
        wrong.append(f"says the total is over the limit; {total} equals it")
    if BELOW.search(sentence):
        wrong.append("says the total is under the limit; approval is required")
    if NO_APPROVAL.search(sentence):
        wrong.append("says no approval is needed; it is")
    for line in LINE_ID.findall(sentence):
        matched += line == record["line"]
        if line != record["line"]:
            wrong.append(f"names line {line}; the line is {record['line']}")
    for revision in REVISION.findall(sentence):
        matched += revision in record["policy"]
        if revision not in record["policy"]:
            wrong.append(f"cites rev. {revision}; the decision used {record['policy']}")
    for name in names:
        if name in sentence:
            matched += name in (record["employee"], record["approver"])
            if name not in (record["employee"], record["approver"]):
                wrong.append(f"names {name}, who is not in the record")
    if wrong:
        return Check(sentence, CONTRADICTS, tuple(wrong + unknown))
    if unknown:
        return Check(sentence, NOT_IN_RECORD, tuple(unknown))
    return Check(sentence, MATCHES if matched else NOTHING_TO_CHECK)


def omissions(sentences: tuple[str, ...], record: dict[str, str]) -> list[str]:
    """What an approver needs that the sentences leave out."""
    text = " ".join(sentences)
    said = {a for s in sentences for a in amounts(s)}
    missing = []
    if Decimal(record["total_usd"]) not in said:
        missing.append("the total in U.S. dollars")
    if "approval_limit_usd" in record:
        if Decimal(record["approval_limit_usd"]) not in said:
            missing.append("the approval limit")
    elif record["category"] not in text.lower():
        missing.append("the category that needs approval at any amount")
    if "rate" in record and record["paid"].split()[1] not in text:
        missing.append(f"the conversion from {record['paid'].split()[1]}")
    return missing

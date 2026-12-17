"""Check each sentence of an assistant's summary against the session
records (fictional case).

The summary in ai_summary.md is a constructed teaching example. Each claim
gets a question the records can answer; the answers come from sessions.csv and
from replaying attempts.csv.
"""

import csv
from pathlib import Path

from observations import load, seen_in
from replay import response, verdict
from session_copy import session_copy

HERE = Path(__file__).parent
RECORDS = load()


def words(*terms: str) -> str:
    """Participants' own words that contain any of the terms."""
    hits = [
        rid
        for rid, r in RECORDS.items()
        if r["kind"] == "said" and any(t in r["text"].lower() for t in terms)
    ]
    return f"participants' words with {' or '.join(terms)}: {' '.join(hits) or 'none'}"


def outcomes() -> str:
    """Round 1 tasks without the right result, and whether anyone was timed."""
    with (HERE / "attempts.csv").open(newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["round"] == "1"]
    last = {}
    with session_copy() as (con, policies, rates):
        for row in rows:
            said = response(row, con, policies, rates)
            last[row["participant"], row["task"]] = (
                "" if verdict(row, said) == "right" else said
            )
    missed = [f"\n     {p} {t}: {said}" for (p, t), said in last.items() if said]
    timed = "minutes" in RECORDS["1-01"]
    return f"times recorded: {'yes' if timed else 'none'}; not right:{''.join(missed)}"


def left_out(topic: str) -> str:
    """Round 1 findings whose text does not mention the topic, and how many
    participants each rests on."""
    others = [f"{rid} ({len(seen_in(RECORDS, rid))} of 5)" for rid, r in RECORDS.items()
              if r["round"] == "1" and r["kind"] == "interpretation"
              and topic not in r["text"].lower()]  # fmt: skip
    return f"findings that do not mention {topic}:\n     {', '.join(others)}"


def resting_on(*terms: str) -> str:
    """Interpretations or recommendations that mention any of the terms."""
    hits = [
        rid
        for rid, r in RECORDS.items()
        if r["kind"] in ("interpretation", "recommendation")
        and any(t in r["text"].lower() for t in terms)
    ]
    return f"team records with {' or '.join(terms)}: {' '.join(hits) or 'none'}"


CLAIMS = [
    ("Users loved the new expense form.", lambda: words("love", "like")),
    ("All five participants completed both tasks quickly", outcomes),
    ("most said they would use it every day", lambda: words("every day", "daily")),
    (
        "The only real issue was some confusion about expense categories",
        lambda: left_out("category"),
    ),
    ("a short training video can fix", lambda: resting_on("training", "video")),
    (
        "We recommend rolling the form out to all field staff now.",
        lambda: resting_on("roll"),
    ),
]

if __name__ == "__main__":
    for number, (claim, question) in enumerate(CLAIMS, 1):
        print(f'{number}. "{claim}"')
        print(f"   {question()}")

"""Usability session records, sorted into four kinds, and checked
before anyone uses them.

observed        what a participant did, as the note-taker saw it
said            a participant's own words, in quotation marks
interpretation  what the team thinks the records mean; names the records it rests on
recommendation  what to change; names the interpretation it rests on

The records are simulated for the textbook (fictional case).
Participants appear as codes.
"""

import csv
import textwrap
from pathlib import Path

HERE = Path(__file__).parent
EVIDENCE = {"observed", "said"}
ROUNDS = {"1": ["P1", "P2", "P3", "P4", "P5"], "2": ["P6", "P7", "P8"]}


def load(path: Path = HERE / "sessions.csv") -> dict[str, dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return {row["id"]: row for row in csv.DictReader(f)}


def problems(records: dict[str, dict[str, str]]) -> list[str]:
    """Every rule above the records break. An empty list means they can be used."""
    found = []
    for rid, r in records.items():
        basis = r["rests_on"].split()
        kinds = {records[b]["kind"] for b in basis if b in records}
        if r["kind"] not in EVIDENCE | {"interpretation", "recommendation"}:
            found.append(f"{rid}: unknown kind {r['kind']!r}")
        elif r["kind"] in EVIDENCE and basis:
            found.append(f"{rid}: a record of what happened rests on nothing")
        elif r["kind"] == "said" and not r["text"].startswith('"'):
            found.append(f"{rid}: a participant's words must be quoted")
        elif r["kind"] == "interpretation" and (not basis or not kinds <= EVIDENCE):
            found.append(
                f"{rid}: an interpretation must rest on observed or said records"
            )
        elif r["kind"] == "recommendation" and (
            not basis or kinds != {"interpretation"}
        ):
            found.append(f"{rid}: a recommendation must rest on an interpretation")
        found += [
            f"{rid}: rests on a missing record {b}" for b in basis if b not in records
        ]
        found += [
            f"{rid}: rests on coached {b}" for b in basis if records[b]["coached"]
        ]
    return found


def seen_in(records: dict[str, dict[str, str]], rid: str) -> set[str]:
    """The participants whose own records an interpretation rests on."""
    return {
        p
        for b in records[rid]["rests_on"].split()
        for p in records[b]["participant"].split()
        if not records[b]["coached"]
    }


def show(prefix: str, text: str) -> None:
    """Print text after prefix, wrapped to 88 columns under its own first word."""
    indent = " " * len(prefix)
    print(textwrap.fill(text, 88, initial_indent=prefix, subsequent_indent=indent))


def summary(records: dict[str, dict[str, str]]) -> None:
    for number, people in ROUNDS.items():
        print(f"Round {number}: {len(people)} participants")
        for rid, r in records.items():
            if r["round"] == number and r["kind"] == "interpretation":
                seen = f"{len(seen_in(records, rid))} of {len(people)}"
                show(f"  {rid}  {seen}  ", r["text"])
        for rid, r in records.items():
            if r["round"] == number and r["kind"] == "recommendation":
                show(f"  {rid}  from {r['rests_on']}  ", r["text"])
    used = {b for r in records.values() for b in r["rests_on"].split()}
    unused = [
        rid for rid, r in records.items() if r["kind"] in EVIDENCE and rid not in used
    ]
    print("Records no interpretation rests on:", " ".join(unused))


if __name__ == "__main__":
    records = load()
    found = problems(records)
    print(f"{len(records)} records; {len(found)} problems")
    for problem in found:
        print(" ", problem)
    summary(records)

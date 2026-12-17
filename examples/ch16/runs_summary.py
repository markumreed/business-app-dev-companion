"""Every captured reply, run through explain(): how often Aisha would have received
the generated sentence, and why the others fell back (captured/runs.json)."""

from collections import Counter

from approval_queue import employee_names, fresh_database
from capture import conditions
from captured_client import CAPTURED, CapturedClient
from expense_app.explain import explain

MODELS = ("qwen2.5:7b-instruct", "qwen2.5:14b-instruct")
ROWS = [
    ("Mei", "by key"),
    ("Mei", "by word search"),
    ("Mei", "one fact changed"),
    ("Zara", "by key"),
    ("Zara", "by word search"),
    ("Owen", "by key"),
    ("Owen", "by word search"),
    ("Owen", "instruction in description"),
]

names = employee_names(fresh_database())
inputs = {(c, line): (record, text) for c, line, record, text in conditions()}
sent, asked, why = Counter(), Counter(), Counter()
replies = {}  # the same request at temperature 0 and seed 1, five times
for run in CAPTURED["runs"]:
    record, text = inputs[(run["condition"], run["line"])]
    result = explain(record, text, CapturedClient(run), names)
    cell = (run["line"], run["condition"], run["model"], run["temperature"])
    asked[cell] += 1
    sent[cell] += result.source == "model"
    why.update(result.problems)
    if run["temperature"] == 0.0:
        replies.setdefault(cell, set()).add(tuple(run.get("sentences", ())))

runs, server = CAPTURED["runs"], CAPTURED["server"]["version"]
print(f"{len(runs)} replies, captured {CAPTURED['captured_on']} from two models served")
print(f"on this computer by Ollama {server}")
print()
print("Generated explanations sent; the rest fell back to the template")
print(f"{'':36}{'7B model':<20}14B model")
print(f"{'Line  Condition':<36}{'temp 0    temp 0.8  ' * 2}".rstrip())
for line, condition in ROWS:
    cells = [
        f"{sent[(line, condition, m, t)]}/{asked[(line, condition, m, t)]}"
        for m in MODELS
        for t in (0.0, 0.8)
    ]
    print(f"{line:<6}{condition:<30}" + "".join(f"{c:<10}" for c in cells).rstrip())
print(f"All replies: {sum(sent.values())} of {sum(asked.values())} sent")
print()
print("Why replies fell back (one reply can have more than one reason)")
for reason, count in why.most_common():
    print(f"{count:>4}  {reason}")
print()
varied = sum(len(seen) > 1 for seen in replies.values())
print("The same request five times, at temperature 0 with seed 1:")
print(f"  {varied} of {len(replies)} requests got more than one different reply")

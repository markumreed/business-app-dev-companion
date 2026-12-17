"""What Aisha's request emails would say on June 7: each line's generated explanation
(captured), the checks, and the explanation she gets (fictional case)."""

import textwrap

from approval_queue import employee_names, fresh_database, records
from captured_client import CapturedClient, runs
from expense_app.explain import explain

MODEL = "qwen2.5:14b-instruct"


def show(label: str, sentences: tuple[str, ...] | list[str]) -> None:
    text = " ".join(sentences)
    first = f"  {label:<11}"
    print(textwrap.fill(text, 88, initial_indent=first, subsequent_indent=" " * 13))


con = fresh_database()
names = employee_names(con)
for key, (record, policy_text) in records(con).items():
    run = runs(model=MODEL, condition="by key", line=key, temperature=0.0, repeat=1)[0]
    result = explain(record, policy_text, CapturedClient(run), names)
    print(f"{record['line']}  {record['employee']}, {record['total_usd']} USD")
    show("Generated", run["sentences"])
    print(f"  {'Checks':<11}" + ("; ".join(result.problems) or "passed"))
    if result.source == "model":
        print(f"  {'Sent':<11}the generated sentence")
    else:
        show("Sent", result.sentences)

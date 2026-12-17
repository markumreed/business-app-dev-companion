"""Two ways to choose the policy text for an explanation (fictional case).

The first draft (June 8) searched every revision's rules for the passage sharing the
most words with a question. It never asked which revision was in force. v1.5 looks
the passage up by key: the revision decide used, and the rule that decided.
"""

import re
from pathlib import Path

from expense_app.policy_text import Passage, load_passages, passages_in

HERE = Path(__file__).parent
QUESTION = "expense over limit requires manager approval"


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", text.lower()))


def search(passages: list[Passage], question: str) -> list[tuple[int, Passage]]:
    """Passages by the number of words they share with the question, most first.

    Ties keep file order, so the oldest revision wins a tie."""
    scored = [(len(words(p.text) & words(question)), p) for p in passages]
    return sorted(scored, key=lambda pair: -pair[0])


if __name__ == "__main__":
    passages = load_passages(HERE / "policy_text")
    print(f"Search: {QUESTION!r}")
    for score, p in search(passages, QUESTION)[:3]:
        print(f"  {score} shared words  {p.version}, {p.rule}")
    best = search(passages, QUESTION)[0][1]
    print(f"Chosen: {best.text}")
    print("By key: the revision decide used for May 28, rule 7.2")
    print(f"Chosen: {passages_in(passages, 'EP-7 rev. 2027-03-22', ('7.2',))}")

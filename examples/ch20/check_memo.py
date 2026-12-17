"""Check that every number in a memo comes from the evidence it cites (fictional case).

A sentence that states a number cites rows of the evidence register with tags such as
[E7]. Each number written in digits must appear in a row the sentence cites. The check
can't tell whether a sentence's words are true, or whether its evidence supports it:
people check that.
"""

import csv
import re
from pathlib import Path

TAG = re.compile(r"\[(E\d+)\]")
# 17,860 and 1.7.1 are one number each; the 7 in EP-7 or v1.7 is part of a name.
NUMBER = re.compile(r"(?<![\w.-])\d+(?:,\d{3})*(?:\.\d+)*")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z\[])")
NOT_CLAIMS = ("#", "**To:**", "<!--")  # the title, the header, and comments
LABEL = re.compile(r"^(?:- )?(?:\*\*[^*]+\*\*\s*)?")  # a bullet, a bold label


def load_register(path: Path) -> dict[str, str]:
    with path.open(newline="", encoding="utf-8") as file:
        return {row["id"]: row["evidence"] for row in csv.DictReader(file)}


def numbers(text: str) -> list[str]:
    """Each number in the text once, in order, without tags or thousands commas."""
    found = [n.replace(",", "") for n in NUMBER.findall(TAG.sub("", text))]
    return list(dict.fromkeys(found))


def sentences(memo: str) -> list[str]:
    found = []
    for block in memo.split("\n\n"):
        if block.strip().startswith(NOT_CLAIMS):
            continue
        for item in re.split(r"\n(?=- )", block.strip()):  # each bullet on its own
            text = LABEL.sub("", " ".join(item.split()))
            found += SENTENCE_END.split(text)
    return found


def problems(memo: str, register: dict[str, str]) -> list[str]:
    found = []
    for sentence in sentences(memo):
        cited = TAG.findall(sentence)
        quoted = f'"{sentence}"' if len(sentence) < 48 else f'"{sentence[:44]}..."'
        for tag in cited:
            if tag not in register:
                found.append(f"{tag} is not in the register: {quoted}")
        supported = {n for tag in cited for n in numbers(register.get(tag, ""))}
        for number in numbers(sentence):
            if not cited:
                found.append(f"{number} has no evidence cited: {quoted}")
            elif number not in supported:
                found.append(f"{number} is not in {' or '.join(cited)}: {quoted}")
    return found


def main() -> None:
    register = load_register(Path("evidence.csv"))
    for name in ["memo.md", "assistant_memo.md"]:
        memo = Path(name).read_text(encoding="utf-8")
        checked = sum(1 for sentence in sentences(memo) if numbers(sentence))
        found = problems(memo, register)
        print(f"{name}: {checked} sentences with numbers, problems: {len(found)}")
        for problem in found:
            print("  " + problem)


if __name__ == "__main__":
    main()

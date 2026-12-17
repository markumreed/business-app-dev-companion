"""v1.5: the words of each EP-7 revision, one passage per rule (fictional policy).

The JSON files in policies/ hold the limits the code applies; the Markdown files in
policy_text/ hold the same revisions as people read them. A passage is found by its
revision and rule number, the way decide found the revision: by key, not by search.
"""

import re
from dataclasses import dataclass
from pathlib import Path

RULE = re.compile(r"^(7\.\d) ")
VERSION = re.compile(r"\((rev\. [\d-]+)\)")


@dataclass(frozen=True)
class Passage:
    version: str  # "EP-7 rev. 2027-03-22"
    rule: str  # "7.2"
    text: str


def load_passages(folder: Path) -> list[Passage]:
    """Every rule of every revision in the folder, in file order."""
    passages = []
    for path in sorted(folder.glob("*.md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        version = "EP-7 " + VERSION.search(lines[0]).group(1)
        rule = None
        for line in lines[1:]:
            if match := RULE.match(line):
                rule = match.group(1)
                passages.append(Passage(version, rule, line))
            elif rule and line.strip():  # a rule's text continues on the next line
                last = passages.pop()
                passages.append(Passage(version, rule, f"{last.text} {line.strip()}"))
    return passages


def passages_in(passages: list[Passage], version: str, rules: tuple[str, ...]) -> str:
    """The text of the given rules in the given revision, one rule per line."""
    found = [p.text for p in passages if p.version == version and p.rule in rules]
    if len(found) != len(rules):
        raise LookupError(f"{version} has no text for rules {', '.join(rules)}")
    return "\n".join(found)

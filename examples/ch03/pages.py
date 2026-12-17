"""A week's lines a page at a time (Chapter 3): a correct slice, and an off-by-one."""

PAGE_SIZE = 4


def page(lines: list[str], number: int, size: int = PAGE_SIZE) -> list[str]:
    """Page `number`, counted from 0: lines number * size up to the next page."""
    start = number * size
    return lines[start : start + size]


def page_off_by_one(lines: list[str], number: int, size: int = PAGE_SIZE) -> list[str]:
    """The same page, written by someone who thought a slice includes its end."""
    start = number * size
    return lines[start : start + size - 1]


def page_count(lines: list[str], size: int = PAGE_SIZE) -> int:
    """How many pages the lines need: a part-full last page still counts."""
    return (len(lines) + size - 1) // size


if __name__ == "__main__":
    week = [f"X-04{n:02}" for n in range(1, 11)]  # ten lines, X-0401 to X-0410
    for label, show in [("Correct", page), ("Off by one", page_off_by_one)]:
        pages = [show(week, n) for n in range(page_count(week))]
        print(f"{label + ':':12}", " | ".join(" ".join(p) for p in pages))
    shown = {line for n in range(page_count(week)) for line in page_off_by_one(week, n)}
    print("Never shown by the off-by-one version:", " ".join(sorted(set(week) - shown)))

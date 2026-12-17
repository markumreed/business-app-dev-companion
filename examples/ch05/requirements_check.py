"""Traceability check: every requirement must cite at least one known source."""

from requirements_list import REQUIREMENTS, SOURCES


def unsupported(requirements: list[dict], sources: set[str]) -> list[tuple[str, str]]:
    problems = []
    for req in requirements:
        cited = [s.strip() for s in req["source"].split(",") if s.strip()]
        if not cited:
            problems.append((req["id"], "no source cited"))
        for source in cited:
            if source not in sources:
                problems.append((req["id"], f"cites unknown source {source}"))
    return problems


if __name__ == "__main__":
    for req_id, problem in unsupported(REQUIREMENTS, SOURCES):
        print(f"{req_id}: {problem}")

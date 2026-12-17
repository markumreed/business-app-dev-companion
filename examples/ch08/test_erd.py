"""The entity-relationship diagram (erd.mmd) must match the database's schema."""

import re
from pathlib import Path

from expense_db import connect

ERD = (Path(__file__).with_name("erd.mmd")).read_text(encoding="utf-8")
RELATIONSHIP = re.compile(r"^\s*([A-Z_]+)\s+\S+--\S+\s+([A-Z_]+)\s*:", re.MULTILINE)


def schema_links() -> set[tuple[str, str]]:
    """(parent, child) for every foreign key in schema.sql."""
    con = connect(":memory:")
    tables = [
        r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
    ]
    return {
        (fk[2].upper(), table.upper())
        for table in tables
        for fk in con.execute(f"PRAGMA foreign_key_list({table})")
    }


def test_every_table_is_an_entity():
    con = connect(":memory:")
    found = con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
    tables = {name.upper() for (name,) in found}
    entities = set(re.findall(r"^\s*([A-Z_]+)\s*\{", ERD, re.MULTILINE))
    assert entities == tables


def test_every_foreign_key_is_a_relationship_and_nothing_else_is():
    assert set(RELATIONSHIP.findall(ERD)) == schema_links()


def test_each_entity_lists_its_primary_and_foreign_keys():
    con = connect(":memory:")
    for table in ("employees", "expenses", "approval_requests", "audit_log"):
        block = re.search(rf"{table.upper()}\s*\{{(.*?)\}}", ERD, re.DOTALL).group(1)
        keys = {line.split()[1] for line in block.strip().splitlines() if " PK" in line}
        assert keys == {
            c[1] for c in con.execute(f"PRAGMA table_info({table})") if c[5]
        }
        fks = {line.split()[1] for line in block.strip().splitlines() if " FK" in line}
        assert fks == {fk[3] for fk in con.execute(f"PRAGMA foreign_key_list({table})")}

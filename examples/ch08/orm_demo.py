"""The approval question through SQLAlchemy, an object-relational mapper (not v0.5)."""

import tempfile
import textwrap
from pathlib import Path

from expense_db import connect, from_cents, load_datasets, to_cents
from expense_model import ExpensePolicy
from sqlalchemy import ForeignKey, Select, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

DATASETS = Path(__file__).resolve().parents[2] / "datasets"
POLICY = ExpensePolicy(version="EP-7 rev. 2027-03-22")


class Base(DeclarativeBase):
    pass


class EmployeeRow(Base):  # maps the existing employees table; creates nothing
    __tablename__ = "employees"
    employee_id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str]
    manager_id: Mapped[str | None] = mapped_column(ForeignKey("employees.employee_id"))
    manager: Mapped["EmployeeRow | None"] = relationship(remote_side=[employee_id])


class ExpenseRow(Base):
    __tablename__ = "expenses"
    expense_id: Mapped[str] = mapped_column(primary_key=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.employee_id"))
    currency: Mapped[str]
    amount_cents: Mapped[int]
    tax_cents: Mapped[int]
    tip_cents: Mapped[int]
    employee: Mapped[EmployeeRow] = relationship()


line_total = ExpenseRow.amount_cents + ExpenseRow.tax_cents + ExpenseRow.tip_cents


def approval_query(policy: ExpensePolicy) -> Select:
    # The limit comes from the policy object, as in sql_queries.py; the
    # mapper writes the SQL.
    return (
        select(ExpenseRow)
        .where(
            ExpenseRow.currency == "USD", line_total >= to_cents(policy.approval_limit)
        )
        .order_by(line_total)
    )


def needing_approval(session: Session, policy: ExpensePolicy) -> list[ExpenseRow]:
    return list(session.scalars(approval_query(policy)))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "expenses.db"
        con = connect(path)
        load_datasets(con, DATASETS)
        con.close()
        with Session(create_engine(f"sqlite:///{path}")) as session:
            lines = needing_approval(session, POLICY)
            print(f"USD lines needing approval under {POLICY.version}: {len(lines)}")
            for line in lines[:2]:
                total = from_cents(line.amount_cents + line.tax_cents + line.tip_cents)
                # relationships, no joins
                who, manager = line.employee.name, line.employee.manager
                print(
                    f"  {line.expense_id}  {total}  {who:<16} approver: {manager.name}"
                )
            print("The SQL the mapper wrote:")
            for part in str(approval_query(POLICY)).splitlines():
                print(
                    textwrap.fill(
                        part, 88, initial_indent="  ", subsequent_indent="    "
                    )
                )

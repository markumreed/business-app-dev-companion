"""Filter, sort, join, and summarize (Appendix D; Kestrel Ridge Outfitters, fictional).

Totals are in cents and include tax and tip (decision A3). Only USD lines are added
up: adding amounts in different currencies would give a meaningless number.
"""

from practice import connect, dollars

con = connect()
TOTAL = "x.amount_cents + x.tax_cents + x.tip_cents"

print("1. The three largest USD lodging lines (WHERE, ORDER BY, LIMIT)")
for expense_id, employee_id, total in con.execute(f"""
        SELECT x.expense_id, x.employee_id, {TOTAL} FROM expenses AS x
        WHERE x.category = 'lodging' AND x.currency = 'USD'
        ORDER BY {TOTAL} DESC
        LIMIT 3"""):
    print(f"   {expense_id}  {employee_id}  {dollars(total):>7}")

print("2. USD lines and totals by region (JOIN, GROUP BY)")
for region, lines, total in con.execute(f"""
        SELECT e.region, COUNT(*), SUM({TOTAL})
        FROM expenses AS x
        JOIN employees AS e ON e.employee_id = x.employee_id
        WHERE x.currency = 'USD'
        GROUP BY e.region
        ORDER BY e.region"""):
    print(f"   {region:<8}{lines:>4} lines {dollars(total):>10}")

print("3. Employees with no lines at all (LEFT JOIN, COUNT of a column)")
rows = con.execute("""
        SELECT e.employee_id, COUNT(x.expense_id), COUNT(*)
        FROM employees AS e
        LEFT JOIN expenses AS x ON x.employee_id = e.employee_id
        GROUP BY e.employee_id
        HAVING COUNT(x.expense_id) = 0""").fetchall()
print(f"   {len(rows)} employees:", ", ".join(employee_id for employee_id, *_ in rows))
first, lines, everything = rows[0]
print(f"   {first}: COUNT(x.expense_id) = {lines}, COUNT(*) = {everything}")

print("4. Employees with 13 or more lines (HAVING)")
for name, lines in con.execute("""
        SELECT e.name, COUNT(*)
        FROM expenses AS x
        JOIN employees AS e ON e.employee_id = x.employee_id
        GROUP BY e.employee_id
        HAVING COUNT(*) >= 13
        ORDER BY COUNT(*) DESC, e.name"""):
    print(f"   {name:<16}{lines:>3}")

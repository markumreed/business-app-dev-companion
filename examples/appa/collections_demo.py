"""Lists, tuples, sets, and dictionaries (Appendix A; fictional data)."""

ids = ["X-0101", "X-0102", "X-0103", "X-0104", "X-0105"]
print(ids[0], ids[-1], ids[1:3])
print(ids[:2], ids[-2:], ids[::2])

flagged = ids
flagged.append("X-0106")
print(len(ids), ids is flagged)
copy = ids.copy()
copy.append("X-0107")
print(len(ids), len(copy))

line = ("X-0102", "meals", "58.00")
line_id, category, amount = line
print(category, amount, len(line))

categories = ["lodging", "meals", "meals", "airfare", "meals"]
print(sorted(set(categories)), "meals" in set(categories))

limits = {"approval": "500.00", "receipt": "75.00"}  # EP-7.2 and 7.3
print(limits["receipt"], limits.get("meals"), limits.get("meals", "no limit"))
limits["meals per day"] = "60.00"  # EP-7.4
for name, limit in limits.items():
    print(name, limit)
counts = {}
for name in categories:
    counts[name] = counts.get(name, 0) + 1
print(counts)
try:
    print(limits["lodging"])
except KeyError as error:
    print("KeyError:", error)

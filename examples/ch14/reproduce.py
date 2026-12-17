"""Steps 1 and 2: the preserved v1.2.1 reproduces both reports on the May 12 feed."""

from runs import NIGHT, feed_rows, run_night

REPORTS = {
    "C-60405": ("Jun Park, client dinner, $470.00 charged with a $40.00 gratuity",
                "came to $470, but the app says it needs approval"),
    "C-60407": ("Sofia Rossi, Lyon hotel, EUR 480.00",
                "didn't go to my manager, but it cost more than $500"),
}  # fmt: skip

results = {row["ref"]: row for row in run_night("before", NIGHT)}
print(f"v1.2.1 on the May 12 feed ({len(feed_rows())} transactions)")
for ref, (what, reported) in REPORTS.items():
    observed = results[ref]["outcome"].split(": ", 1)[1]
    print(f"\n{ref}  {what}\n  reported: {reported}\n  observed: {observed}")

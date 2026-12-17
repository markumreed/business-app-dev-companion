"""Prediction item 8 (Appendix A): two names for one list."""

approved = ["X-0101"]
pending = approved
pending += ["X-0102"]
everything = approved + ["X-0103"]
print(approved, pending)
print(everything)

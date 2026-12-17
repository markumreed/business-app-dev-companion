"""Prediction item 6 (Appendix A). EP-7.6: claims are accepted within 60 days of the
expense date. Which days does this loop check?"""

accepted = []
for day in range(1, 60):
    accepted.append(day)
print(len(accepted), accepted[0], accepted[-1])

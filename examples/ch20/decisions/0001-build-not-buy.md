# 1. Build, not buy, for the pilot

## Status

Accepted July 21, 2027 (Renée Okafor and Sam Whitfield). Kestrel Ridge Outfitters and
Product P are fictional.

## Context

Renée asked in March whether the company should buy a product instead. Product P, the
lower of two quotes, costs $8.50 per user a month and $12,000 to put in place. At its
demonstration on July 15 it converted card lines at the statement's exchange rate, not
EP-7's rate for the line's date; its approval record showed who approved and when, but
not which revision of the policy applied, which internal audit requires; and its data
would live in the vendor's cloud. Over three years it loses money in every simulated
outcome, mostly because its subscription is cash. Keeping the application, with the
export, has a median of $4,000 and loses money in 43% of outcomes.

## Decision

We keep building the application for the pilot, and we don't buy Product P.

## Consequences

- The company keeps the knowledge of the code, and the risk that only two people have
  it (R-13). The handoff is the first answer to that risk.
- Maintenance comes out of IT's hours, about 200 a year by Kofi Asante's estimate.
- We revisit buying if maintenance passes 30 hours a month for two months in a row, or
  if neither Kofi nor the reader can maintain the application.

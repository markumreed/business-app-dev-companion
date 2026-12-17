# 2. The export before rollout

## Status

Accepted July 21, 2027 (Sam Whitfield with Renée Okafor and Marcus Lindqvist).
Kestrel Ridge Outfitters is fictional.

## Context

Accounts Payable spends about 6.9 minutes on each report: 4.8 typing lines into the
accounting system and 2.1 chasing approvals and receipts. v1.7 removes most of the
chasing but none of the typing, because the accounting system accepts only CSV imports
and user story US-4, a file it can import, was never built. Without the export, keeping
the application loses money in 99% of simulated outcomes.

## Decision

US-4 is a condition for rollout. Kofi Asante builds it as v1.8 during the pilot, and
Marcus tests the import in the accounting system's test company before September 30.

## Consequences

- Accounts Payable keeps typing pilot lines until v1.8 (R-12).
- The file's layout becomes part of the application's public interface, so a change to
  it is a major version under the changelog's rules.
- If the export isn't ready and tested by September 30, the rollout waits.

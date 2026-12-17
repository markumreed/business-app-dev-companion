# Runbook: Kestrel Ridge expense application (fictional), v1.7

Owner: Hollis Grant (IT). Application: Kofi Asante and the reader.
Reviewed July 9, 2027.

## What runs where

| | Staging | Production (after a pilot decision) |
| :--- | :--- | :--- |
| Address | `https://expenses-staging.kestrelridge.example` | `https://expenses.kestrelridge.example` |
| Image | the release's tag, such as `1.7.1` | the same image, by the digest staging tested |
| Data | volume `expenses-data` at `/data` | the same, on the server's local disk |
| Backups | volume `expenses-backups` at `/backups`, another disk | the same |
| Settings | `/etc/kestrel/expenses.env`, readable by IT only | the same file, production values |
| HTTPS | the company's proxy, in front of port 8080 | the same |

The settings file holds `EXPENSE_PUBLIC_URL`, `BANK_RATES_URL`, and
`BANK_RATES_API_KEY`. It is never copied into the repository, a ticket, or a chat.

## Deploy a release

1. Read the release's CHANGELOG entry. Note any migration and any new setting.
2. Back up: `docker exec expenses python -m expense_app.backup`.
3. Pull the image and record its digest in the change record.
4. Stop the old container (`docker stop expenses`, which takes under a second) and
   start the new one with the same volumes and settings file and `--memory 1536m`:
   each sign-in briefly takes about 128 MiB, and the server answers eight at once.
5. Run `smoke.py` (staging), or open the health address (production).
6. Watch `docker logs expenses 2>&1 | python ops_report.py` for 30 minutes.

**Roll back** by starting the previous image. If the release applied a migration,
restore the backup from step 2 first: an older version reports a newer database as
unhealthy (`/health` answers 503).

## Backups and recovery

Objectives (Marcus Lindqvist and Hollis, July 8): lose at most one hour of typed lines
(RPO), and take people's lines again within one working hour (RTO).

- Hourly, from cron on the server: `docker exec expenses python -m expense_app.backup`.
  It keeps 72 backups (three days) and checks each one before keeping it.
- Restore drill, monthly, on staging: stop, restore, start, smoke test, and record
  the time.
- **Restore:** `docker stop expenses`, then
  `docker run --rm -v expenses-data:/data -v expenses-backups:/backups IMAGE
  python -m expense_app.backup restore /backups/FILE`, then `docker start expenses`.
  Lines typed since that backup are lost: tell Marcus which hours. Card
  lines are not lost: re-run the night's feed, which skips what it already imported.

## When something goes wrong

| Signal | First step | Who decides |
| :--- | :--- | :--- |
| `/health` fails, or the container restarts | `docker logs`; restore if the database is damaged | Hollis |
| 503s on `/expenses` (foreign-currency lines) | Check that the server reaches the bank | Hollis |
| Explanations all from the template | Check the model server; the template is safe to send | Kofi |
| Memory near 1.5 GiB | Many sign-ins at once: check for refused sign-ins | Hollis |
| Sign-ins refused as "too many" for many IDs | Someone is guessing passwords: tell Elena Vargas | Elena |
| A line paid that needed approval, or data exposed | S1: stop the affected entrance | Sam Whitfield |

Whoever answers first leads until they hand the incident over, and keeps a timeline.
Within a week, the team writes a blameless review: what happened, why the system
allowed it, and what changes.

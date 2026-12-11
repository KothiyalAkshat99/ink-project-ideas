# Post-mortem draft: slow order confirmations, 2026-11-04 (INC-4419)

Status: draft, not agreed. Author: on-call (lbr). Reviewers: checkout team, payments team.

## What happened
Between 18:02 and 18:31 the time from "order placed" to "confirmation e-mail" went from the usual 1-2 s to a p99 of
about 70 s (checkout-api Grafana panel `confirm_e2e_seconds`, which is a histogram from the mailer side, not per job).

## Where the time went (disputed)
- Payments: "the PSP had a 503 burst for 6 minutes, retries were working as designed; this is retry delay".
- Checkout: "the queue depth on `confirmations` peaked at 1.9k (RabbitMQ management UI), so it's queueing; retries
  would not show up as queue depth".
- Nobody could split one job's time into waiting, working and retrying across thousands of jobs: the tracing UI
  shows one trace at a time and the RabbitMQ graphs show depth, not per-message waits.

## Action items
- [ ] lbr: tool that splits every job into queued / working / retry from the collector's trace export.
- [ ] fix chrony on the worker image (wrk timestamps looked off in single traces).
- [ ] decide whether retry queue waits count as "queueing" for the SLO (open).

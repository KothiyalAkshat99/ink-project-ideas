# confirm-worker: how a message is handled (from the service README, v1.18)

- One consumer per host (wrk-01 .. wrk-08), prefetch 1, manual ack.
- `app.attempt` comes from the x-death count of the message + 1. A redelivery after a dropped connection does not
  change it; `app.redelivered` carries the AMQP redelivered flag.
- Success: capture at the PSP, publish the e-mail to `emails`, ack.
- Failure on attempt 1, 2, 3: nack into confirmations.retry.5s / .15s / .45s (dead-lettered back to
  `confirmations` when the TTL runs out, at the tail of the queue).
- Failure on attempt 4: reject into confirmations.dlq; support re-drives those by hand.
- PSP client timeout 8 s. Settle (ack / nack / reject) happens inside the process span, as its child span.

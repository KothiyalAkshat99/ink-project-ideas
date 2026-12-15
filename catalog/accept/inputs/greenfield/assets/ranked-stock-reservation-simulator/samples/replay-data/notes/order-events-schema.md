# order-events — what is on the topic (schema v3)

Team wiki copy, last edited 2026-10-02. Topic `order-events`, 3 partitions, key = orderId for order events, sku for
stock events, `hold-sweeper` for the sweeper ticks. Every message value is a JSON object with `type`, `schemaVersion`,
`eventId` (uuid, set by the producer, kept on retries of the same send) and `occurredAt` (business time, ISO-8601;
inventory-svc writes local time with +01:00/+02:00, everybody else writes Z).

The Kafka timestamp (`ts` in a kcat dump) is when the broker got the message. It is NOT business time: redelivered
or retried messages get a later ts.

| type | producer | fields |
|---|---|---|
| StockReceived | inventory-svc | sku, qty (>0), warehouse, asn |
| StockAdjusted | inventory-svc | sku, delta (≠0, negative = damaged / cycle count short), reason, warehouse |
| PriceChanged | catalog-svc | sku, priceCents, currency (not stock-relevant) |
| HoldRequested | order-svc | orderId, cartId, customerRef, lines[{sku, qty, unitPriceCents}] |
| PaymentCaptured | payments-svc | orderId, amountCents, currency, pspRef |
| Shipped | order-svc | orderId, shipmentId, carrier, lines[{sku, qty}] (can be partial) |
| OrderCancelled | order-svc | orderId, reason (customer_request, fraud_check, partial_oos) |
| HoldSweepTick | hold-sweeper | sweeper (fires every minute; after a restart it may fire twice) |

Compaction is off, but ops deleted a few keys by hand in November (tombstones: value null).

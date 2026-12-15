RTU gateway telemetry frame, version 2 (gateway firmware 4.x, from the vendor's release note)
Same length prefix. Payload (N = 26): u8 version 2, u16 site, u8 class, u16 tag, u32 sequence, i64 timestamp ms,
f64 value. The sequence starts where the gateway left off and increases by one per record. After a TCP reconnect the
gateway re-sends records the relay may already have: same sequence, same content. RTU clocks at some sites are
wrong (a GPS module fails, an operator sets local time): with v2 the sequence, not the timestamp, gives the order.
Version 1 gateways stay in service until each site's upgrade visit.

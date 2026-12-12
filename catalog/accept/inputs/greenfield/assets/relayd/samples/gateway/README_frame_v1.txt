RTU gateway telemetry frame, version 1 (from the gateway vendor's integration note, our copy)
Every record is one frame on the TCP stream: a 4-byte big-endian unsigned length N, then N payload bytes.
Payload (N = 22), all big-endian:
  u8   version          1
  u16  site id
  u8   class            0 alarm, 1 event, 2 trend (anything else is invalid)
  u16  tag id
  i64  timestamp        ms since 1970-01-01 UTC (RTU clock)
  f64  value            IEEE 754
A frame with an unknown version, an invalid class or a length that does not match its version is rejected; a frame
cut off by a closed connection is discarded. The gateway never batches: one frame per record.

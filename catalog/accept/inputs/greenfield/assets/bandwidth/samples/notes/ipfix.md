# IPFIX on the upgraded routers (Pemba, Bhadra 2082)

Twelve routers got RouterOS 7.16 with IPFIX export (version 10, RFC 7011). The others stay on NetFlow v9 for now and
must keep billing exactly as before.
- Header: u16 version 10, u16 message length, u32 export time, u32 sequence (data records sent before this message),
  u32 observation domain. Sets: 2 = templates, 3 = options templates, >= 256 = data.
- Templates belong to (exporter address, observation domain, template id).
- Fields with the enterprise bit (0x8000) carry a 4-byte enterprise number after the length (MikroTik 14988).
- Length 65535 = variable length: one byte, or 255 followed by a u16.
- End time: flowEndMilliseconds (153), absolute Unix milliseconds. Bytes: octetDeltaCount (1). Addresses 8 and 12.
- Options records (the routers send sampling/timeout options) are not flows: read past them.
- Lost records: the sequence counts data records, so a gap is sequence - (previous sequence + records in the
  previous message).

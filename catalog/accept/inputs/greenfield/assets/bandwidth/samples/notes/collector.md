# Collector notes (Pemba, July 2025)

Routers: MikroTik "Traffic Flow", NetFlow v9 to UDP 2055 on the collector (one router per village site).
Capture files (*.bwcap, written by flowcap on the collector, to replay what the routers sent):
  "BWCP", u16 version 1, u16 0, then per datagram: u64 receive time (Unix ns), u32 exporter IPv4, u16 exporter
  port, u16 payload length, payload. Big-endian.

NetFlow v9 (RFC 3954): header u16 version 9, u16 count, u32 sysUptime (ms), u32 unix_secs, u32 sequence,
u32 source id; then flowsets: id 0 = templates (template id, field count, (type, length) pairs), id >= 256 = data
records of that template, padded to 4 bytes.
- Templates belong to (exporter address, source id, template id). A newer template replaces the older one.
- Records of a template we have not seen yet cannot be read: drop the flowset and count it ("no template").
- A record's end time: unix_secs * 1000 - ((sysUptime - LAST_SWITCHED) mod 2^32) milliseconds.
- Fields we use: 8 IPV4_SRC_ADDR, 12 IPV4_DST_ADDR, 1 IN_BYTES (4 or 8 bytes), 21 LAST_SWITCHED. Skip the others by
  their length.
- Lost datagrams per exporter: a sequence number more than one above the previous one from the same (exporter,
  source id) adds the gap; a sequence that goes back or a sysUptime that goes back is a restart, not a loss.

First report: for every address in 10.0.0.0/8, the bytes of the flows where it is the source or the destination.

# AX20-TL bench unit - how it behaves on the office network (2026-09-08)

The rack unit in the office, 192.168.1.50:502, unit id 1. Talking to it with the Arvenko service tool and modpoll
all week while the new tool's client only ever saw my own simulator. Things the real box does:

- Reads of more than 64 registers come back with exception 03 (illegal data value). modpoll -c 100 fails, -c 64
  works. The Arvenko tool's log shows it reads in blocks of 60.
- It answers in roughly 0.1 s, but now and then one answer takes 2-3 s (looks like the comms board is busy
  logging). The service tool waits 1 s, then asks again. When the late answer does arrive it's for the old
  request, so anything that just takes "the next answer" gets the wrong registers.
- It drops the TCP connection on its own every dozen or so requests (the socket simply closes). The service tool
  reconnects without saying anything.
- Reading an address that isn't in the map gives exception 02. Reading across the end of the SunSpec chain does
  the same, so the read has to stop at the end marker.
- Unit id doesn't matter over TCP: it answers 1 or 247 alike.

None of this is exotic. Our cold-store and school sites will be the same or worse.

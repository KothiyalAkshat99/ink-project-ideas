# Eastgate DC - comms layout (from the installer's handover pack, checked on the walk-round 2026-11-03)

40 x AX33-TL (fw 3.4.1) on four roof blocks A-D. Each block has one Modbus TCP -> RS-485 gateway
(10.20.1.21 .. .24, port 502); the ten inverters of a block are daisy-chained behind it, unit id 1-10 =
position on the chain. Inventory: sites/eastgate-dc/inventory.csv (from the asset register).

What the gateways and inverters put up with (installer's notes + my own tries with modpoll):
- A gateway does one request at a time on its RS-485 side; it queues whatever arrives on TCP. Each gateway accepts
  at most 2 TCP connections; a third one is closed straight away.
- An AX33 ignores a request that comes less than 50 ms after the previous one to the same unit (no answer at all).
  Requests to different units on the same chain can follow each other immediately.
- When a unit on the chain doesn't answer, the gateway itself replies with exception 0x0B (gateway target device
  failed to respond) after about 0.4 s. D10 has been dead since the storm in October (ticket with Arvenko).
- C07 sometimes ignores the first couple of requests after a quiet spell and then answers normally.
- Answers come within 0.3 s when they come at all; 1 s is a safe timeout.

Scanning the whole site with the tool as it is today: about 40 s, one inverter after another, and it reports C07
as dead about half the time. I'd like the full site check done in under 10 seconds.

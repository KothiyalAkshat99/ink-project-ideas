# What I call drift (for the insurer's inventory and for us)

"Seen" = an active DHCP lease at the moment that export was taken (MANIFEST.txt `captured=`), or a
neighbour-table entry with a MAC (REACHABLE, STALE, DELAY, PROBE, PERMANENT; FAILED and INCOMPLETE are
not seen). Addresses listed as the router's own in a neighbour dump header are seen by definition
and are never reported themselves (they are the gateways).
Each site is judged at its own capture time. The ships are pulled whenever they dock.

One line per address and class, grouped by planned subnet:

| class             | meaning |
|-------------------|---------|
| undocumented      | seen, inside a planned subnet, not in the plan, and outside the subnet's DHCP range |
| outside-plan      | seen, and in no planned subnet at all |
| mac-conflict      | the plan documents the address with one MAC and it is seen with another, or the address is seen with two different MACs at once |
| stale-reservation | the plan has a Reserved row with a MAC, and that MAC is not seen anywhere at the site (any address, any source) |
| not-seen          | a Used or Reserved row that is not seen, at a site where we have neighbour data for that address family (otherwise we simply don't know) |
| declined          | DHCP itself marked the address bad: Kea state 1 (declined), dhcpd "abandoned" |
| dns-orphan        | an A/AAAA record whose address is not seen, not in the plan, and not inside a DHCP range (pool names from $GENERATE are fine) |
| ptr-mismatch      | a PTR whose target name has no A/AAAA record with that address |
| missing-ptr       | an A/AAAA record whose address falls in a reverse zone we have, with no PTR for it |

Offline and DHCP rows in the plan are never reported. Stale-reservation wins over not-seen for the
same row. I want a summary per subnet (count per class) and the detail lines, and a CSV of the detail
lines so I can filter it.

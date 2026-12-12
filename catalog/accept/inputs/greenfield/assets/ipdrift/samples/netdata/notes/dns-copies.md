# Zone files

Copied from ns1.hq (BIND 9.18) /etc/bind/zones/ on 27 Feb 2026. These are the master files as we edit
them by hand, not a zone transfer, so they have everything BIND allows: $ORIGIN switches, $INCLUDE
(terminals.inc and vessels.inc sit next to db.ykf.internal), $GENERATE for the DHCP pool names,
records that leave out the owner (same owner as the line above), TTL and class in either order or
missing, upper-case names, comments after ;.

Reverse zones are one file per /16 (db.10.20 = 20.10.in-addr.arpa, and so on). Read them the way BIND
does: a PTR target without a trailing dot gets the zone origin appended. If that produces silly names,
that is a mistake in the file and I want to see it, not have it quietly fixed.

# IPv6 pilot at HQ (from 1 March 2026)

Staff VLAN 10 = 2001:db8:4f20:10::/64, management VLAN 99 = 2001:db8:4f20:99::/64 (docs prefix in
these notes; the real one is in the firewall config). Kea DHCPv6 hands out 2001:db8:4f20:10::1000-1fff,
but SLAAC is on as well, so Linux boxes and phones also pick their own addresses (EUI-64 from the MAC,
or random "privacy" addresses). The switches use SLAAC on VLAN 99.

Things I have already been bitten by, by hand:
- the same address is written five ways: Kea writes it short and lower case, Kjetil typed the AAAA
  records any way he liked (full with leading zeros, upper case, 0:0:0 instead of ::), the Wi-Fi
  controller writes upper case, and phpIPAM has whatever was pasted
- the Wi-Fi controller shows IPv4 as ::ffff:10.20.10.x because it listens on a dual-stack socket
- link-local addresses come with a zone (%vlan10, %wlan0); they are per link and say nothing about
  the subnet, but the MAC behind them is useful
- a DHCPv6 lease has a DUID, not a MAC. DUID-LLT (type 1) and DUID-LL (type 3) carry the MAC,
  DUID-EN (type 2, Windows sometimes) does not
- the router's own addresses are in the ip6-neigh header

For drift: an IPv6 address outside the DHCPv6 range is only a problem if I cannot tie it to a device
we know (a MAC that is in the plan, or that has an IPv4 lease or neighbour entry at the site). The
pilot exports are in exports/hq-v6/.

# Where the exports come from (March 2026)

| site     | source                      | how it gets to mgmt-jump1             | time in the file |
|----------|-----------------------------|---------------------------------------|------------------|
| hq       | Kea 2.2 lease4 (+ .csv.2)   | pull-exports.sh 06:00                 | expire = epoch (UTC), cltt = expire - valid_lifetime |
| hq       | ip neigh on hq-fw1          | same                                  | header line |
| hq       | Kea lease6, ip -6 neigh, Wi-Fi controller client CSV | same (pilot) | epoch / header / "Last Seen" dd/mm/yyyy local |
| hq       | hq-core1 bridge table       | SNMP poll                             | time of the poll |
| alv      | Kea 2.2 lease4, ip neigh, two MAC table dumps | pull-exports.sh 06:00 | as hq |
| sko, nes | ISC dhcpd 4.4 dhcpd.leases  | pull-exports.sh 06:01                 | starts/ends in UTC |
| lauvoy   | dhcpd on the bridge PC      | when the ship docks with the VPN up   | UTC |
| breisund | dhcpd on the bridge PC, ip neigh on its firewall | from 9 March, after the refit | UTC / header |

More are coming: Sundbåt (Windows DHCP) once the purchase closes, Kea 2.6 at ALV, and Kjetil wants the
firewall session log too. Every source should end up in one place with its site, source and time.

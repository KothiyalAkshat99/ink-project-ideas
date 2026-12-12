# Extract: security review of IT tooling, 10 April 2026 (items for Eirik)

3. SNMP community strings are stored in plain text in config files on two laptops (ipdrift config,
   a Zabbix test). SNMP v2c read access to the core switch from a laptop is not needed for daily
   work. Remove the community from laptops by 1 May. If polling is needed later it must be SNMPv3
   from mgmt-jump1 only.
4. The switch team will export `show mac address-table` from every switch nightly to
   mgmt-jump1:/srv/exports/switches/nightly/<date>/<switch>.txt from 14 April. Tools that need MAC
   locations should read those files.

Eirik's own note: the polling also never worked from the terminals over the VPN (timeouts, half walks),
and the ships can't be polled at all. Drop it, stay file-based. The old config files still have the
[snmp] bits; they must keep working (and never print the community).

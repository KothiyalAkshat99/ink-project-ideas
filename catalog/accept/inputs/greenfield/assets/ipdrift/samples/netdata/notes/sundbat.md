# Sundbåt (bought February 2026)

Two sites, both on Windows Server DHCP, no IPAM. I typed their two subnets and the addresses Lars knew
about into our phpIPAM and exported them to ipam/sundbat/ (same format as ours).

- kaikontor (quay office): Lars ran
  Get-DhcpServerv4Scope | Get-DhcpServerv4Lease | Export-Csv DhcpServerv4Lease.csv
  in Windows PowerShell 5.1 (en-US regional settings on that server).
- verksted (workshop): only the DHCP console works there; "Export List..." from Address Leases,
  saved as Unicode text. That server is set to Norwegian.

Reservations show up in both, active or inactive. Windows marks an address it found in use by
somebody else as BAD_ADDRESS. Times are local (Oslo).

Also: alv-dhcp1 was upgraded to Kea 2.6 on 6 April. incoming/alv-kea26/ is the first lease file from
it. The import chokes on it. Kea 2.6 also logs the relay agent info (option 82) for the kiosks in
user_context; the circuit-id is "<switch>:<port>", which would be nice to see next to the lease.

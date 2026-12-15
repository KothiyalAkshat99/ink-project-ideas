# Feeding phpIPAM again

phpIPAM's import (Subnet -> Import -> CSV) takes ipam/phpipam_import_template.csv's columns; a row for an
address that exists updates it, a new address is added. It cannot delete, and neither may we.

Judge everything on the nightly history (history/), per site, using that site's exported nights only.
Only hq and alv can say "not seen" (they have neighbour tables); lauvoy only has leases.

1. New rows: an address that is undocumented and seen on at least 3 of the site's last 7 exported nights.
   Tag Used, Hostname = the DHCP hostname from the lease, lower case (empty if none),
   Description = "added by ipdrift <date of the last night>", MAC from those nights, Owner/Device/Port empty.
   Outside every planned subnet: not imported, but listed in the dry run as "needs a subnet first".
2. MAC changes: a documented address seen with the same other MAC on every one of the last 7 exported
   nights gets that MAC. Nothing else in the row changes.
3. Offline: a Used or Reserved row not seen on any of the site's last 14 exported nights gets Tag Offline.
4. A moved device: a new row whose MAC belongs to a row that goes Offline copies that row's Hostname,
   Description, Owner, Device, Port and Tag, with Note "moved from <old address>".
5. Never touch a row whose Note says "keep". Write every MAC as lower case with colons. Other columns
   of an updated row are copied as they are in the export.

Output: only the changed and new rows, in the template's column order. A dry run prints what would
change (counts per kind and the lines) and writes nothing. IPv4 only for now.

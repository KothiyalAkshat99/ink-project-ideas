# Switch ports that are not edge ports

A MAC learned on one of these is just passing through. Location = the edge port where the MAC is
learned; if a MAC is only on uplinks, location unknown.

alv-sw1 (C9200-48P)   Po1 = LACP to alv-fw1, Gi1/0/48 = trunk to alv-sw2
                      Gi1/0/47 = the hall AP (all the handhelds sit behind it: that is a fine answer)
alv-sw2 (C9200-24P)   Gi1/0/52 = uplink to alv-sw1
hq-core1 (C9300 stack of 4)   Po1 = LACP to hq-fw1
                      Gi1/0/20-23 = APs ap01-ap04 (Wi-Fi clients show up there)

The ALV dumps are `show mac address-table` from the console, saved by alv-fw1's nightly job.

## SNMP on hq-core1

HQ has no console dump job. hq-core1 answers SNMP v2c (read-only community ykf-ro-2019, ACL allows
mgmt-jump1 and the IT VLAN). Q-BRIDGE-MIB dot1qTpFdbPort gives vlan+MAC -> bridge port,
dot1dBasePortIfIndex bridge port -> ifIndex, IF-MIB ifName ifIndex -> Gi2/0/17.

To try it without the switch: tools/snmp_replay.py serves my recorded walk (snmp/hq-core1.snmprec) on
127.0.0.1, same community, same silence on a wrong community.

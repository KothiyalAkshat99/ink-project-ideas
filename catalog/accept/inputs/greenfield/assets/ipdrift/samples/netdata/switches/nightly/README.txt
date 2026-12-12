Nightly MAC tables (switch team, from 14 April 2026)
<date>/<switch>.txt = `show mac address-table` from that switch at 01:00.

Uplinks / non-edge ports:
  hq-core1   Po1 (to hq-fw1), Te1/1/1 (to hq-acc1), Te1/1/2 (to hq-acc2)
  hq-acc1    Te1/1/1 (to hq-core1)      staff floors, phones daisy-chain the PCs
  hq-acc2    Te1/1/1 (to hq-core1)      printers and AV
The core stack's old Gi2/0 to Gi4/0 edge ports were moved to hq-acc1/hq-acc2 in March.

# Kingsway Primary School - near miss, 2026-11-26 (written up for the ops meeting)

What happened: commissioning 2 x AX20-TL. I ran "apply the sheet" to bring both inverters in line in one go.
The sheet had been copied from our G99 template and still carried the template's lines 123.WMaxLimPct 100 /
123.WMaxLim_Ena DISABLED; the installer had already set both inverters correctly to 60 % / ENABLED (the school's
export limit is 24 kW). The bulk apply wrote 11 settings per inverter in one confirmation, including taking the
export limit off.

How it was caught: the school's export meter alarm went off within two minutes; I put the limit back by hand.
No breach of the connection agreement was recorded, but it was close.

Decision (ops meeting 2026-11-27): no tool of ours writes more than one setting per confirmation. The bulk apply
goes. Every write is one setting, one device, shown as serial + point + current value -> new value, and the
engineer types "yes" (a bare "y" or Enter is not enough). I still want the list of what differs, read-only, so I
can go through it one by one. The sheet is fixed (sheets/kingsway-primary.yaml).

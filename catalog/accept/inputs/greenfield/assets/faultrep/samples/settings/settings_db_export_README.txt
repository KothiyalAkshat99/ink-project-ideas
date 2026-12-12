Settings database export (protection settings team), 9 Nov 2026
===============================================================

One row per element per change order. When a change order was entered wrongly and later corrected, the
database keeps the original rows (status ISSUED) and adds the corrected rows for the same change order
(status CORRECTED, later 'entered' date). The corrected rows replace the original ones for the whole
period the change order was in force - they describe what was actually set in the relay.

This export replaces our text change orders as the source of truth from now on. It also contains
change orders that never reached the share (the settings record for HRD-F07).

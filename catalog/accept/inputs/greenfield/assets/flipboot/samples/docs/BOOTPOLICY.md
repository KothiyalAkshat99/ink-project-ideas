# Boot policy (Youssef, January 2026)

Two slots, A and B. One is active. The boot control records which, its state and, if an update is waiting,
which slot holds it.

1. Factory provisioning puts the first image in slot A, active, state `confirmed`.
2. An install writes the image into the inactive slot and marks it pending. Nothing else changes. An install
   while the active image is on trial is refused (E_BUSY): first confirm or roll back.
3. On boot, if an update is pending, the boot code swaps: the pending slot becomes active with state `trial`.
   This is that image's first trial boot.
4. The application confirms itself once it has reached the network and read its sensors (`confirm`). State
   becomes `confirmed`.
5. Every boot of an image on trial counts. If the trial image has been booted 3 times without confirming, the
   next boot rolls back: the other slot becomes active (`confirmed`) and the failed slot is cleared.
6. A unit must never be left with nothing to boot, whatever happens to its power.

Status line (the sim's `status`, exactly this shape):
`slot=A version=1.4.2 state=confirmed pending=-` or `... pending=B:1.5.0`.

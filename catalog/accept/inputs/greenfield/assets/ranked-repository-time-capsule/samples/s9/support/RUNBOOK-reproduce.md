Reproducing a customer bug on an old release (support runbook, draft)

1. Find the release the customer runs (support ticket field "SDK version").
2. Take the capsule for that tag from the support share; copy it to the support laptop (no internet on that
   network segment, no access to the old Verdaccio).
3. npmcapsule open <capsule> <dir>
4. cd <dir> && npm ci --offline && npm test
5. If step 4 fails, write down the exact error and the capsule's manifest gaps before asking platform.

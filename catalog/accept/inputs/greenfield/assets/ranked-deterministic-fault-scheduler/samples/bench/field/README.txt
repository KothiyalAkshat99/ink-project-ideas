Unit 0417 came back from the Douro site with a short log. Its event recorder gave us this trace: appends, clean
reboots and battery pulls ("cut": power lost after that many bytes of the next append were programmed). Replayed on
the firmware 1.4 store (fw-1.4/, the code as shipped) the log ends early. Events in order; after a cut the unit
powers up again and mounts the log.

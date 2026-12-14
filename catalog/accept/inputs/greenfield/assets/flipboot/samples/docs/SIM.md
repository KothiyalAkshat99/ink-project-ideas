# The host simulator (what I want to test with)

`fbsim run --flash FLASH --script SCRIPT [--trace] [--stats]` runs our real boot and update code against a 1 MiB
flash file (created if missing). Paths in a script are relative to the current folder. One step per line, `#`
starts a comment:

    provision IMAGE [board=B2]   # factory: erase everything, IMAGE into slot A, active, confirmed
    time 2026-01-19T03:40Z       # set the unit's RTC (UTC); the clock does not run by itself
    install IMAGE                # the update agent hands over an image
    reboot                       # a clean reset: the boot code runs
    crash                        # a watchdog reset: the boot code runs
    confirm                      # the running application confirms itself
    status                       # print the status line (BOOTPOLICY.md)

Every `install` prints one line, `install: OK` or `install: CODE` with the refusal code (ERRORS.md), and the
script carries on. `status` prints the status line. Nothing else goes to stdout unless asked for.
`--trace` prints one line per hardware action: `FLASH ERASE 0x20000`, `FLASH PROG 0x20100`, later the valve
lines. `--stats` prints at the end one line `write_steps=N flash_reads=M hash_bytes=K` for the whole run: erases plus
page programs, bytes read from the flash file, and image payload bytes fed to SHA-512: on the real MCU these are the numbers that cost time and solar battery.
`fbimg verify IMAGE --board B2` prints the refusal code (ERRORS.md); `fbimg info IMAGE` prints the header.

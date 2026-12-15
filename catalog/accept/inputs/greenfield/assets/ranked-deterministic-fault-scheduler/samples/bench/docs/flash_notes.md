# W25Q128JV behaviour the simulator needs (my summary, Ana, Oct 2025)

Not the datasheet: what our logger relies on, plus the timing numbers we agreed to use on the bench.

- 16 MB chip, but the simulator only needs the first 64 KB: 16 sectors of 4 KB, pages of 256 bytes.
- Erased state is 0xFF. Program can only turn 1 bits into 0: programming a byte stores (old AND new).
- Page program writes 1..256 bytes inside one page. If the data runs past the end of the page the address wraps
  to the start of the same page (it does not continue into the next page).
- Sector erase (4 KB, command 0x20) sets the whole sector to 0xFF.
- Timing we use (one virtual clock in microseconds, integer): page program of n bytes takes 100 + 2n us; sector
  erase takes 45000 us; reads take no time. An operation that is issued while the chip is busy waits until the chip
  is idle, then starts. (Datasheet: page program 0.4 ms typical / 3 ms max, sector erase 45 ms typical / 400 ms max.)
- Power loss during a page program: the bytes are programmed in order at a constant rate over the program time;
  a loss x us after CS goes high leaves floor(n * x / (100 + 2n)) bytes programmed. Erase is not interrupted in our
  tests.
- A cut point is (operation, bytes already programmed), bytes from 0 to n-1. Losing power right after an operation
  finished is the next operation's 0. Operations are counted from 0 over the program operations of a run (reads
  and the initial chip erase do not count).
- After a cut: power comes back, the firmware mounts the log (logstore_mount), the record that was being written is
  not acknowledged and the logger carries on with the next sample.

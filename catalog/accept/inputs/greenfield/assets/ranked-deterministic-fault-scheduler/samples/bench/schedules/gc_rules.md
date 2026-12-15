# Background erase on the bench clock (rules for gc_erase.json)

- One virtual clock in microseconds. The sensor task takes a sample at t = 0, 10000, 20000, ... (< duration) and puts
  it in a RAM FIFO of `fifo_slots`; if the FIFO is full the sample is dropped.
- The logger task appends one record per sample (16-byte payload: sample time, sample number, tag, length as four
  little-endian uint32) with the fixed store, oldest sample first, whenever the flash is idle. The record is
  acknowledged when its last program finishes (program times from flash_notes.md). Latency = acknowledge time -
  sample time.
- GC asks to erase a sector at `at_us`. It starts when the flash is idle and no sample is waiting (the logger goes
  first when both are ready in the same microsecond).
- Blocking mode (today's firmware): the erase holds the flash for 45000 us.
- Background mode (what we want): erase suspend. When a sample is waiting while the erase runs, the erase is
  suspended (takes `suspend_us`), the logger appends until the FIFO is empty, then the erase resumes where it was.
  The erase is done after 45000 us of erasing in total.
- Within one microsecond: sensor sample first, then GC requests, then the flash.

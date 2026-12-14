"""Chen Yu's notes and the firmware team's format documents for the flamediff card (hand-written 2026-12-14, w3)."""
NOTES = {}

NOTES["dump_format_v1.txt"] = """VPRF sample dump, version 1 -- main MCU firmware 1.x (firmware team wiki page, copied by Chen Yu)

The main MCU (Cortex-M7, Thumb-2, built with -fno-omit-frame-pointer) samples itself from a 1 kHz timer interrupt.
It records the interrupted PC, walks the frame-pointer chain of the interrupted code and stores the return
addresses it finds. Samples go to a RAM buffer, which the end-of-line station or the debug UART dumps to a file.
All integers are little-endian.

Header
  offset size
  0      4    magic "VPRF"
  4      2    version = 1
  6      2    header_len: bytes from file start to the first record
  8      20   build_id: the GNU build-id note of the firmware ELF that was running
  28     4    sample_hz
  32     8    epoch_ms: UTC wall clock in ms since 1970-01-01 at tick 0 (set by the main board at boot)
  40     1    board_rev: ASCII 'A', 'B' or 'C'
  41     1    flags: bit 0 = ring snapshot (see below)
  42     1    n_tasks
  43     1    reserved
  44     4    oldest_off  } ring snapshots only, else 0. Offsets are counted from header_len.
  48     4    next_off    }
  52     8*n  task names, NUL-padded ASCII; a record's task id is the index into this table.
              Task id 255 means the sample interrupted an interrupt handler (no task); call it "isr".

Records, back to back until end of file
  u32 tick       ms since boot
  u8  task
  u8  depth      number of return addresses that follow (at most 16)
  u32 pc         the interrupted instruction
  u32 ret[depth] return addresses found on the frame-pointer chain, innermost first. They are LR values, so bit 0
                 is the Thumb bit. A return address points AFTER the call instruction.

Ring snapshots: the buffer is a ring of (file size - header_len) bytes that the firmware writes round and round. A
record can be split across the end of the ring. oldest_off is where the oldest complete record starts, and next_off
is where the next byte would have been written. Read from oldest_off, wrapping at the end, up to next_off.
"""

NOTES["folded_and_top.txt"] = """How the perf team writes profiles (Chen Yu, after talking to the team lead)

Folded stacks -- the same text the flame graph scripts eat:
  <task>;<outermost function>;...;<innermost function> <count>
There is one line per distinct stack, and lines are sorted by byte value. <task> is the task name from the dump
("isr" for task 255). The PC gives the innermost frame; each return address gives the frame of the function that
made the call. The firmware has no symbol server, so names come from the ELF of the build that produced the dump.
An address that matches no function is written as 0x%08x.

Top table, CSV with a header:
  function,self,self_pct,total,total_pct
self is the number of samples whose innermost frame is the function. total is the number of samples where the
function is anywhere on the stack, counted once per sample. pct = 100 * count / all samples, rounded to 2
decimals. Sorted by self (highest first), then name.
"""

NOTES["build_diff.txt"] = """Comparing builds (Chen Yu)

The nav team says 1.5.0 plans paths more slowly than 1.4.2 on the same test floor. There are two nav soak dumps
from that floor, one per build (dumps/nav_soak_1.4.2.vprf, dumps/nav_soak_1.5.0.vprf). Function addresses moved
between the builds, so we compare by function name:
  function,base_self_pct,new_self_pct,delta
There is one row for every function seen in either dump. delta = new_self_pct - base_self_pct (both already
rounded to 2 decimals). Rows are sorted by delta (largest increase first), then name.

The team lead also wants the hottest source lines (top N by self samples) from the debug info in the ELF:
  line,self,self_pct      where line is <file name without directories>:<line>, e.g. nav.c:212

And one for me: the interrupt handlers make every folded file twice as long. Add an option that folds every isr
sample into the single stack "isr;[ISR]", so the diffs are about the tasks.
"""

NOTES["factory_soak.txt"] = """Factory soak dump (Chen Yu)

The end-of-line station at the Dongguan factory runs every 50th unit through an overnight soak and dumps the profile
over UART in the morning. The first one we got is soak/factory_soak_1.5.0.vprf: 10,000,000 samples. Symbolizing it
the way we do now takes hours on my laptop. I need the folded stacks and the top table for it, with the same numbers
as for any other dump.

So we can see what the symbolizer is doing, print a stats line on stderr when --stats is given, with at least
  samples=<n> dwarf_lookups=<n>
where dwarf_lookups counts every lookup that has to go to the DWARF data (line table or debug info tree) because it
cannot be answered from what we already know.
"""

NOTES["phases.txt"] = """Cleaning phases (Chen Yu)

The main board (the Linux side) logs when the robot changes phase: dumps/carpet_run_1.5.0.phases.log. Its
times are Shenzhen local time (UTC+8, no daylight saving), with milliseconds. The MCU dump header has the UTC epoch
at tick 0, so a sample's time is epoch_ms + tick. A sample belongs to the last phase that started at or before it.
Samples before the first entry are phase "boot".

Per-phase top functions, CSV:
  phase,function,self,self_pct
Each phase gets its top 5 functions by self samples (then name), with self_pct relative to that phase's samples.
Phases are listed in the order they first occur.
"""

NOTES["inlining_1.6.0.txt"] = """1.6.0 release build (Chen Yu)

From 1.6.0 the firmware team moved the small helpers (clamp_f, lowpass_f, fast_sqrt, vec2_norm, ring_push,
crc8_update) into headers as static inline. The release dump (dumps/release_1.6.0.vprf) now says pid_step and
lidar_scan_filter got much slower than in 1.5.0, but the firmware team says nothing changed in them.

Show inlined functions as frames of their own, with the call chain the debug info gives, including an inlined
function inside another inlined function. In folded stacks write them as <name>[inlined]. In the top table and in
diffs an inlined function counts under its plain name, so 1.5.0 and 1.6.0 can be compared.

I also want a per-line view of one function, as CSV line,samples. Take every sample with the function on the stack
and record the line in that function where it was: for the innermost frame, the line of the PC; for the other
frames, the line of the call (an inlined call counts as a call). Lines are in the function's own source file,
sorted by line.
"""

NOTES["field_returns.txt"] = """Field returns (after-sales, forwarded to Chen Yu)

Four units came back through the repair centre with the profile buffer saved (rma/). They are ring snapshots, not
station dumps.

Two are rev C boards. During the chip shortage rev C got the second-source MCU, which runs the firmware from its
flash alias, so every address in their samples reads 0x0000xxxx instead of 0x0800xxxx. When board_rev is 'C', add
0x08000000 to any address below 0x00100000.

One snapshot was taken while the firmware was still writing a sample. One unit was flashed in the field with an
engineering build we do not have.

What happens today: the rev C ones come out as raw hex, one crashes, and the engineering one gives nonsense instead
of saying it is the wrong ELF.
"""

NOTES["dump_format_v2.txt"] = """VPRF version 2 -- firmware 2.x (firmware team wiki page)

2.x writes a denser dump. Version 1 dumps from units in the field must still be read the same as before.

Header
  0  4   magic "VPRF"
  4  2   version = 2
  6  2   header_len
  8  20  build_id
  28 4   sample_hz
  32 8   epoch_ms
  40 1   board_rev
  41 1   flags (0)
  42 1   n_tasks
  43 1   reserved
  44 4   flash_base (0x08000000)
  48 ..  task names: n_tasks times (u8 length, bytes)

Records start with a kind byte. ULEB128 = unsigned LEB128 (7 bits per byte, low first, high bit = more).
  0x01 sample:   uleb tick_delta (ms since the previous record of any kind), u8 task, uleb pc_hw,
                 u8 reuse, u8 n_new, n_new x uleb ret_hw
                 pc = flash_base + 2*pc_hw. Return addresses are stored without the Thumb bit:
                 ret = flash_base + 2*ret_hw. The stack (innermost first) is the n_new new return addresses followed
                 by the outermost `reuse` return addresses of the previous sample of the same task.
  0x02 phase:    uleb tick_delta, u8 length, name. The firmware now marks cleaning phases itself; a phase lasts
                 until the next phase record. Samples before the first phase record are phase "boot".
  0x03 overflow: uleb tick_delta, uleb lost. The buffer overflowed and `lost` samples were dropped; the tick of the
                 next record already includes them.

When a v2 dump has phase records, the per-phase table uses them, with no log file needed. Report lost samples in
--stats as lost=<n>.
"""

NOTES["isr_folding_decision.txt"] = """ISR folding -- decision (perf team lead, to Chen Yu)

The "isr;[ISR]" option goes. The lidar DMA handler on 2.0.0 grew threefold and we missed it for two weeks, because
every profile we passed around was folded. With inlined frames and the per-task tables nobody needs it. Take the
option out. A script that still passes it should get a clear error, not a silently different profile.
"""

NOTES["weekend_soak.txt"] = """Weekend soak (Chen Yu)

The factory ran three 2.0.0 units over the weekend. The longest dump is soak/weekend_soak_2.0.0.vprf, 2 GB in the v2
format. The analysis box we share gives each job 256 MB. I need the same folded stacks and top table as for any
other dump.
"""

NOTES["symbol_store.txt"] = """Symbol store (Chen Yu)

We now have five firmware builds in the field, with more coming. The ELFs live in a folder tree on the share
(store/), named however each release engineer felt like. Twice this month someone profiled a dump against the wrong
ELF. Instead of --elf, let me point at the store and have the dump's build_id pick the ELF. Dumps whose build is
not in the store must be refused, with the build_id in the message. The field folder (field/) has dumps from four
builds, in both v1 and v2.
"""

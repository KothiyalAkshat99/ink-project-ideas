# Where an interrupt may land inside a main-loop pass

On the board an interrupt can hit between any two instructions. On the host we only switch at points the firmware
already marks, so a run stays reproducible:

- before every HAL call the main loop makes (any function from hal.h, including `hal_tick()`, `hal_flash_read()`
  and `CRIT_ENTER()` itself),
- before every `SHARED_RD` / `SHARED_WR` the main loop makes,
- right after the `CRIT_EXIT()` that leaves the outermost critical section,

but never inside a critical section and never inside an ISR. These are the yield points of a pass, numbered 1, 2, 3 ...
from the start of each `app_loop_once()` (`app_init()` has none).

A scenario event can name one: `"at_yield": 5` on an event at tick t means it happens at the 5th yield point of the
pass at tick t instead of at the start of the tick (multi-byte `uart_rx`: only the first byte; if the pass has fewer
yield points, at the end of the pass). Pending interrupts run at a yield point before the call or access goes ahead.

What counts as a race (Davide and I agreed on this): a variable that some ISR writes and that the main loop also
writes outside a critical section. A main-loop read on its own is fine (32-bit loads are atomic on the M4), and so is a
variable only the main loop writes. Report the variable, the first main-loop write outside a critical section (file:line
as the macro sees it) and the tick.

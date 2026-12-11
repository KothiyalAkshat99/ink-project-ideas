# How a host run must behave (my rules, so a host run means the same thing as the board)

1. One tick = 1 ms. `hal_tick()` returns the 32-bit tick, `hal_rtc_seconds()` = `rtc_start` + whole seconds since
   the scenario's first power-on (the RTC is on the backup domain and keeps running through a power cut).
2. Power-on: `app_init()` runs at the power-on tick, then that tick is handled like any other.
3. Every tick, in this order: (a) the scenario events due at this tick happen (sensor values change, interrupts
   become pending); a TIM2 deadline due at this tick makes TIM2 pending; (b) all pending interrupts run, one after
   the other, each to completion (an ISR does not interrupt another one); (c) one pass of `app_loop_once()`.
   The real board sleeps in WFI between passes and wakes on the next SysTick, so one pass per tick is right.
4. `hal_timer_start(p)` at tick t: TIM2 at t+p, t+2p, ... (a new call restarts it).
5. Interrupts that are pending together run in NVIC order. Without a priorities file every IRQ is at priority 0,
   so the lowest IRQ number goes first (EXTI0 6, DMA1_Channel1 11, TIM2 28, USART2 38).
6. `uart_rx` bytes: one USART2 interrupt per byte; `hal_uart_rx_read()` hands out each byte once.
7. The run ends after the pass of the last tick (power-on + duration).
8. Everything the firmware sends with `hal_uart_tx()` is kept, in order; it is how we compare with the board.

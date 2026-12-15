# TL-40 firmware modules for host builds

Snapshot of the application layer of the TL-40 cold-chain logger firmware (STM32L476RG, bare-metal superloop,
arm-none-eabi-gcc 13.2 via STM32CubeIDE 1.15). Only the hardware-independent modules are here; `hal_stm32l4.c`,
the Cube LL drivers and the startup code stay in the firmware repo.

## Files

| File | What |
|---|---|
| `hal.h` | the HAL the modules call; a host build must implement all of it (compile with `-DHOST_HARNESS`) |
| `record.c/.h` | builds a record (seq, RTC time, TMP117 temperature, flags) and queues it in storage |
| `storage.h` | storage interface; `storage_ram.c` (bench / unit tests) or `flash_ring.c` (logger) |
| `app_basic.c` | bench application: 60 s samples, spot reading on the button, battery from ADC1+DMA |
| `variants/*.list` | which sources make which build (one line, file names relative to this folder) |

More modules arrive as we need them in the harness (UART commands, the flash ring).

## Interrupts used (STM32L476 vector numbers)

| Handler | IRQn | Fires when |
|---|---|---|
| `EXTI0_IRQHandler` | 6 | spot button PA0, rising edge |
| `DMA1_Channel1_IRQHandler` | 11 | battery conversion done (ADC1 -> DMA1 ch1) |
| `TIM2_IRQHandler` | 28 | TIM2 update, period set by `hal_timer_start()` |
| `USART2_IRQHandler` | 38 | RXNE, one byte from the docking station |

SysTick is the 1 ms tick behind `hal_tick()`; the application never hooks it.

## Conventions

- Every variable an ISR and the main loop both touch is read with `SHARED_RD(x)` and written with `SHARED_WR(x, v)`.
  On target these are plain volatile accesses; on the host they call `hal_shared_rd/wr` with the name and line.
- Critical sections are `CRIT_ENTER()` / `CRIT_EXIT()` (PRIMASK, nestable). ISRs never block and never call the
  flash or UART-TX functions.
- All application state is file-static and initialised by `app_init()` / `storage_init()` / `record_init()` or by
  C zero-initialisation: after a reset the board starts with RAM cleared and `.data` reloaded from flash.
- Debug text goes out with `hal_uart_tx()` (ST-Link virtual COM port on the bench, RTT on returned units).

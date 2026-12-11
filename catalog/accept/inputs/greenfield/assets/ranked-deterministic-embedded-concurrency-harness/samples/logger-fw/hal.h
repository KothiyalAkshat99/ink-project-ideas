/*
 * hal.h - TL-40 cold-chain logger, hardware abstraction used by the application modules.
 *
 * Target build (STM32L476RG, arm-none-eabi-gcc 13.2, STM32CubeIDE 1.15): implemented in hal_stm32l4.c on top of the
 * Cube LL drivers. Host builds (-DHOST_HARNESS) must provide every function below; nothing in the application
 * modules touches a register directly.
 *
 * Rules the application code follows (see NOTES.md):
 *   - every variable shared between an ISR and the main loop is accessed through SHARED_RD / SHARED_WR;
 *   - critical sections are CRIT_ENTER() / CRIT_EXIT() (PRIMASK, nestable), never __disable_irq() directly;
 *   - ISRs never call flash or UART-TX functions.
 */
#ifndef TL40_HAL_H
#define TL40_HAL_H

#include <stdint.h>

#define TICK_HZ 1000u /* SysTick, 1 ms */

/* ---- time ---------------------------------------------------------------------------------------------------- */
uint32_t hal_tick(void);          /* ms since power-on, wraps after 2^32 ms (49.7 days)                         */
uint32_t hal_rtc_seconds(void);   /* RTC on the backup domain (keeps running through a power dip), unix seconds  */
void hal_wfi(void);               /* sleep until the next interrupt                                              */

/* ---- critical sections (PRIMASK, nestable) --------------------------------------------------------------------- */
void hal_crit_enter(void);
void hal_crit_exit(void);
#define CRIT_ENTER() hal_crit_enter()
#define CRIT_EXIT() hal_crit_exit()

/* ---- shared state annotations ----------------------------------------------------------------------------------
 * Target: plain volatile accesses. Host: the harness sees every access with its name and source line.
 * Values are at most 32 bits wide. */
#ifdef HOST_HARNESS
uint32_t hal_shared_rd(const volatile void *addr, unsigned size, const char *name, const char *file, int line);
void hal_shared_wr(volatile void *addr, uint32_t value, unsigned size, const char *name, const char *file, int line);
#define SHARED_RD(x) hal_shared_rd(&(x), sizeof(x), #x, __FILE__, __LINE__)
#define SHARED_WR(x, v) hal_shared_wr(&(x), (uint32_t)(v), sizeof(x), #x, __FILE__, __LINE__)
#else
#define SHARED_RD(x) ((uint32_t)(x))
#define SHARED_WR(x, v) ((x) = (v))
#endif

/* ---- assertions ------------------------------------------------------------------------------------------------ */
void hal_assert_failed(const char *expr, const char *file, int line); /* target: log to backup RAM + reset */
#define FW_ASSERT(e) ((e) ? (void)0 : hal_assert_failed(#e, __FILE__, __LINE__))

/* ---- TIM2 periodic timer --------------------------------------------------------------------------------------- */
void hal_timer_start(uint32_t period_ms); /* TIM2 update interrupt every period_ms, first one period_ms from now */

/* ---- sensor (TMP117 on I2C1, blocking read, 0.01 degC) ------------------------------------------------------- */
int16_t hal_temp_read_centi(void);

/* ---- battery ADC (ADC1 + DMA1 channel 1, one conversion per request) ----------------------------------------- */
void hal_adc_start(void);          /* result arrives in DMA1_Channel1_IRQHandler                                 */
uint16_t hal_adc_result_mv(void);  /* valid inside / after the DMA done interrupt                                */

/* ---- GPIO ------------------------------------------------------------------------------------------------------ */
int hal_button_level(void);        /* PA0, the "spot reading" button, EXTI0 on the rising edge                    */
void hal_led_set(int on);          /* PB13 green LED                                                              */

/* ---- internal flash (STM32L4: 2 KB pages, 64-bit double-word programming) ------------------------------------ */
#define FLASH_PAGE_SIZE 2048u
#define HAL_OK 0
#define HAL_ERR_PROG 1  /* PROGERR: double word not erased; the flash is left unchanged */
#define HAL_ERR_ADDR 2  /* outside the logger area                                     */
int hal_flash_erase_page(uint32_t page_addr);                /* page_addr aligned to FLASH_PAGE_SIZE           */
int hal_flash_program_dw(uint32_t addr, uint64_t dw);        /* addr aligned to 8; only on an erased double word */
void hal_flash_read(uint32_t addr, void *dst, uint32_t len);

/* ---- USART2 (115200 8N1 to the docking station) --------------------------------------------------------------- */
int hal_uart_rx_read(uint8_t *byte); /* inside USART2_IRQHandler: 1 if RDR held a byte                          */
void hal_uart_tx(const char *text);  /* blocking, main loop only                                                */

/* ---- reset ----------------------------------------------------------------------------------------------------- */
#define RESET_POR 1u  /* power-on / brown-out */
#define RESET_SW 2u
uint32_t hal_reset_cause(void);

/* ---- application entry points the board support calls ------------------------------------------------------- */
void app_init(void);       /* once after reset                                                                   */
void app_loop_once(void);  /* one pass of the superloop; the board calls hal_wfi() between passes                */

/* ISRs an application may define (weak defaults do nothing) */
void TIM2_IRQHandler(void);
void EXTI0_IRQHandler(void);
void DMA1_Channel1_IRQHandler(void);
void USART2_IRQHandler(void);

#endif

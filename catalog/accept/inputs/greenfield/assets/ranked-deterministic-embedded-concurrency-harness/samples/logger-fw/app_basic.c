/* app_basic.c - TL-40 bench build: samples every 60 s, spot reading on the button, battery from the ADC.
 * Debug lines go out on the UART (ST-Link VCP on the bench board). No UART commands in this build. */
#include <stdio.h>

#include "hal.h"
#include "record.h"
#include "storage.h"

#define WAKE_NONE 0u
#define WAKE_TIMER 1u
#define WAKE_BUTTON 2u
#define WAKE_ADC 3u

static const char *const wake_names[] = {"none", "timer", "button", "adc"};

static volatile uint32_t g_seconds;   /* TIM2 only                       */
static volatile uint8_t g_sample_due; /* TIM2 sets, main clears          */
static volatile uint8_t g_spot_req;   /* EXTI0 sets, main clears         */
static volatile uint8_t g_wake_src;   /* last ISR that had work for main */
static volatile uint16_t g_batt_mv;   /* DMA done writes, main reads     */
static uint32_t s_period_s = 60;

void TIM2_IRQHandler(void)
{
    uint32_t s = SHARED_RD(g_seconds) + 1u;
    SHARED_WR(g_seconds, s);
    if (s % s_period_s == 0u) {
        SHARED_WR(g_sample_due, 1);
        SHARED_WR(g_wake_src, WAKE_TIMER);
    }
}

void EXTI0_IRQHandler(void)
{
    SHARED_WR(g_spot_req, 1);
    SHARED_WR(g_wake_src, WAKE_BUTTON);
}

void DMA1_Channel1_IRQHandler(void)
{
    SHARED_WR(g_batt_mv, hal_adc_result_mv());
    SHARED_WR(g_wake_src, WAKE_ADC);
}

void app_init(void)
{
    char line[48];
    storage_init();
    record_init(storage_last_seq());
    snprintf(line, sizeof line, "BOOT %lu cause=%lu last=%lu\r\n", (unsigned long)hal_tick(),
             (unsigned long)hal_reset_cause(), (unsigned long)storage_last_seq());
    hal_uart_tx(line);
    hal_timer_start(1000);
}

void app_loop_once(void)
{
    char line[80];
    uint8_t due, spot, src;
    uint16_t batt;
    rec_t done;

    CRIT_ENTER();
    due = (uint8_t)SHARED_RD(g_sample_due);
    SHARED_WR(g_sample_due, 0);
    spot = (uint8_t)SHARED_RD(g_spot_req);
    SHARED_WR(g_spot_req, 0);
    src = (uint8_t)SHARED_RD(g_wake_src);
    SHARED_WR(g_wake_src, WAKE_NONE);
    batt = (uint16_t)SHARED_RD(g_batt_mv);
    CRIT_EXIT();

    if (src != WAKE_NONE) {
        snprintf(line, sizeof line, "WAKE %lu src=%s\r\n", (unsigned long)hal_tick(), wake_names[src]);
        hal_uart_tx(line);
    }
    if (due || spot) {
        hal_led_set(1);
        record_take(spot ? REC_FLAG_SPOT : 0u, batt);
        hal_led_set(0);
    }
    if (storage_step(&done)) {
        record_format(line, sizeof line, &done, hal_tick(), batt);
        hal_uart_tx(line);
    }
}

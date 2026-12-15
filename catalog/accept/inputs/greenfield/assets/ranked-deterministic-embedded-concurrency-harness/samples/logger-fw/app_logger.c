/* app_logger.c - TL-40 field application: app_basic.c plus the docking-station commands on USART2.
 *   GET n | GET ALL   last n records, oldest first: "R seq time temp flags", then "OK n"
 *   CLR               erase the log (the docking station sends it after a successful download)
 *   SET PERIOD s      sample period 1..3600 s
 *   STAT              "STAT seq=.. recs=.. batt=.. drop=.. ferr=.. ovr=.."
 * Storage backend chosen at link time: storage_ram.c on the bench, flash_ring.c on the logger. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "hal.h"
#include "record.h"
#include "storage.h"
#include "uart_cmd.h"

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
static volatile uint32_t s_period_s = 60; /* main writes (SET PERIOD), TIM2 reads */

void TIM2_IRQHandler(void)
{
    uint32_t s = SHARED_RD(g_seconds) + 1u;
    SHARED_WR(g_seconds, s);
    if (s % SHARED_RD(s_period_s) == 0u) {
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

static void send_records(uint32_t want)
{
    char line[64];
    rec_t r;
    uint32_t n = storage_count();
    uint32_t i, sent = 0;
    if (want > n)
        want = n;
    for (i = n - want; i < n; i++) {
        if (storage_get(i, &r) != 0)
            continue;
        snprintf(line, sizeof line, "R %lu %lu %d %02X\r\n", (unsigned long)r.seq, (unsigned long)r.time, r.temp,
                 (unsigned)r.flags);
        hal_uart_tx(line);
        sent++;
    }
    snprintf(line, sizeof line, "OK %lu\r\n", (unsigned long)sent);
    hal_uart_tx(line);
}

static void handle_line(const char *cmd, uint16_t batt)
{
    char line[96];
    if (strcmp(cmd, "GET ALL") == 0) {
        send_records(0xFFFFFFFFu);
    } else if (strncmp(cmd, "GET ", 4) == 0) {
        long n = strtol(cmd + 4, NULL, 10);
        if (n <= 0) {
            hal_uart_tx("ERR RANGE\r\n");
            return;
        }
        send_records((uint32_t)n);
    } else if (strcmp(cmd, "CLR") == 0) {
        storage_clear();
        hal_uart_tx("OK CLR\r\n");
    } else if (strncmp(cmd, "SET PERIOD ", 11) == 0) {
        long s = strtol(cmd + 11, NULL, 10);
        if (s < 1 || s > 3600) {
            hal_uart_tx("ERR RANGE\r\n");
            return;
        }
        SHARED_WR(s_period_s, (uint32_t)s);
        snprintf(line, sizeof line, "OK PERIOD %ld\r\n", s);
        hal_uart_tx(line);
    } else if (strcmp(cmd, "STAT") == 0) {
        snprintf(line, sizeof line, "STAT seq=%lu recs=%lu batt=%u drop=%lu ferr=%lu ovr=%lu\r\n",
                 (unsigned long)storage_last_seq(), (unsigned long)storage_count(), (unsigned)batt,
                 (unsigned long)record_dropped(), (unsigned long)storage_errors(),
                 (unsigned long)uart_cmd_overruns());
        hal_uart_tx(line);
    } else {
        hal_uart_tx("ERR CMD\r\n");
    }
}

void app_init(void)
{
    char line[48];
    storage_init();
    uart_cmd_init();
    record_init(storage_last_seq());
    snprintf(line, sizeof line, "BOOT %lu cause=%lu last=%lu\r\n", (unsigned long)hal_tick(),
             (unsigned long)hal_reset_cause(), (unsigned long)storage_last_seq());
    hal_uart_tx(line);
    hal_timer_start(1000);
}

void app_loop_once(void)
{
    char line[80];
    char cmd[UART_LINE_MAX];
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
    if (uart_cmd_poll(cmd, sizeof cmd))
        handle_line(cmd, batt);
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

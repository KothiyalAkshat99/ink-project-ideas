/* uart_cmd_fix.c - USART2 receive side: ISR fills a 64-byte ring, the main loop assembles lines.
 * 2025-03 (Davide): byte counter instead of comparing head and tail, simpler wrap handling.
 * 2025-06 (Davide): main-loop decrement inside a critical section (proposed fix, not yet on the field units). */
#include "hal.h"
#include "uart_cmd.h"

#define RX_BUF 64u

static uint8_t rx_buf[RX_BUF];
static volatile uint8_t g_rx_head;    /* written by the ISR only            */
static volatile uint8_t g_rx_count;   /* bytes waiting: ISR ++, main --     */
static volatile uint8_t g_rx_overrun; /* ISR only                           */
static uint8_t s_rx_tail;
static char s_line[UART_LINE_MAX];
static uint8_t s_len;
static uint32_t s_deadline;

void uart_cmd_init(void)
{
    s_rx_tail = 0;
    s_len = 0;
}

void USART2_IRQHandler(void)
{
    uint8_t b;
    while (hal_uart_rx_read(&b)) {
        if (SHARED_RD(g_rx_count) < RX_BUF) {
            uint8_t h = (uint8_t)SHARED_RD(g_rx_head);
            rx_buf[h] = b;
            SHARED_WR(g_rx_head, (h + 1u) % RX_BUF);
            SHARED_WR(g_rx_count, SHARED_RD(g_rx_count) + 1u);
        } else {
            SHARED_WR(g_rx_overrun, SHARED_RD(g_rx_overrun) + 1u);
        }
    }
}

int uart_cmd_poll(char *line, unsigned n)
{
    while (SHARED_RD(g_rx_count) > 0u) {
        uint8_t b = rx_buf[s_rx_tail];
        s_rx_tail = (uint8_t)((s_rx_tail + 1u) % RX_BUF);
        CRIT_ENTER();
        SHARED_WR(g_rx_count, SHARED_RD(g_rx_count) - 1u);
        CRIT_EXIT();
        if (b == '\r' || b == '\n') {
            if (s_len == 0u)
                continue;
            unsigned k;
            for (k = 0; k < s_len && k + 1u < n; k++)
                line[k] = s_line[k];
            line[k] = '\0';
            s_len = 0;
            return 1;
        }
        if (s_len < UART_LINE_MAX - 1u) {
            s_line[s_len++] = (char)b;
            s_deadline = hal_tick() + UART_TIMEOUT_MS;
        } else {
            s_len = 0;
            hal_uart_tx("ERR LONG\r\n");
        }
    }
    if (s_len > 0u && hal_tick() > s_deadline) {
        s_len = 0;
        hal_uart_tx("ERR TIMEOUT\r\n");
    }
    return 0;
}

uint32_t uart_cmd_overruns(void)
{
    return SHARED_RD(g_rx_overrun);
}

/* uart_cmd.h - line-based commands from the docking station on USART2 (115200 8N1, CR or LF ends a line). */
#ifndef TL40_UART_CMD_H
#define TL40_UART_CMD_H

#include <stdint.h>

#define UART_LINE_MAX 32u
#define UART_TIMEOUT_MS 50u   /* a partial line older than this is thrown away */

void uart_cmd_init(void);
/* Main loop: consume received bytes; returns 1 and copies a complete line (without CR/LF) into line. */
int uart_cmd_poll(char *line, unsigned n);
uint32_t uart_cmd_overruns(void);

#endif

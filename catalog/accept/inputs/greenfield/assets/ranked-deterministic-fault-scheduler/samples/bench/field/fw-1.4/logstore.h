/* logstore.h - append-only record log on SPI NOR (logger firmware 1.4). Format: see FORMAT.md. */
#ifndef LOGSTORE_H
#define LOGSTORE_H
#include <stdint.h>

#define LOGSTORE_BASE        0x00000000u
#define LOGSTORE_SIZE        0x00008000u   /* sectors 0..7 */
#define LOGSTORE_MAX_PAYLOAD 64u

typedef enum { LS_OK = 0, LS_FULL = -1, LS_TOO_BIG = -2, LS_IO = -3 } ls_status;

typedef void (*ls_record_cb)(uint32_t seq, const uint8_t *payload, uint16_t len, void *ctx);

/* Scan the log after power-up, hand every committed record to cb (may be NULL), set the write position. */
ls_status logstore_mount(ls_record_cb cb, void *ctx);
/* Append one record. Returns LS_OK once the record is committed on flash. */
ls_status logstore_append(const uint8_t *payload, uint16_t len);
uint32_t logstore_next_seq(void);
uint32_t logstore_write_pos(void);

#endif

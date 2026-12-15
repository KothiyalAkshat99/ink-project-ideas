/* flash_ring_v2.c - TL-40 record log in the internal flash, rework for firmware 2.4 (Matteo/Davide, draft).
 *
 * Same slot layout as flash_ring.c (16-byte slots, CRC-16/CCITT-FALSE, commit word 0xA55A in the second double word)
 * so old logs stay readable; the meta page is no longer used. Boot scans every slot: the head goes after the
 * committed record with the highest seq, skipping any slot that is not fully erased. Every flash return code is
 * checked: a slot that cannot be programmed is skipped and the record is written to the next one.
 * CLR drops a record that is still being written. */
#include <string.h>

#include "hal.h"
#include "storage.h"

#define LOG_BASE 0x0807C000u
#define LOG_PAGES 4u
#define SLOT_SIZE 16u
#define SLOTS_PER_PAGE (FLASH_PAGE_SIZE / SLOT_SIZE)
#define SLOTS (LOG_PAGES * SLOTS_PER_PAGE)
#define COMMIT_WORD 0xA55Au

enum { ST_IDLE, ST_ERASE, ST_DW0, ST_DW1 };

static uint32_t s_head;
static uint32_t s_last_seq;
static uint32_t s_errors;
static int s_state = ST_IDLE;
static rec_t s_pend;

static uint16_t crc16_ccitt(const uint8_t *p, unsigned n)
{
    uint16_t crc = 0xFFFFu;
    while (n--) {
        crc ^= (uint16_t)(*p++ << 8);
        for (int i = 0; i < 8; i++)
            crc = (crc & 0x8000u) ? (uint16_t)((crc << 1) ^ 0x1021u) : (uint16_t)(crc << 1);
    }
    return crc;
}

static uint32_t slot_addr(uint32_t slot)
{
    return LOG_BASE + slot * SLOT_SIZE;
}

static void encode(const rec_t *r, uint64_t *dw0, uint64_t *dw1)
{
    uint8_t b[16];
    uint16_t crc;
    memcpy(b, &r->seq, 4);
    memcpy(b + 4, &r->time, 4);
    memcpy(b + 8, &r->temp, 2);
    b[10] = r->flags;
    b[11] = 0;
    crc = crc16_ccitt(b, 12);
    memcpy(b + 12, &crc, 2);
    b[14] = (uint8_t)(COMMIT_WORD & 0xFFu);
    b[15] = (uint8_t)(COMMIT_WORD >> 8);
    memcpy(dw0, b, 8);
    memcpy(dw1, b + 8, 8);
}

/* 0 committed record, 1 erased slot, -1 anything else (torn or damaged) */
static int read_slot(uint32_t slot, rec_t *r)
{
    uint8_t b[16];
    uint16_t commit, crc;
    int erased = 1;
    hal_flash_read(slot_addr(slot), b, sizeof b);
    for (unsigned i = 0; i < sizeof b; i++)
        if (b[i] != 0xFFu)
            erased = 0;
    if (erased)
        return 1;
    memcpy(&commit, b + 14, 2);
    memcpy(&crc, b + 12, 2);
    if (commit != COMMIT_WORD || crc != crc16_ccitt(b, 12))
        return -1;
    memcpy(&r->seq, b, 4);
    memcpy(&r->time, b + 4, 4);
    memcpy(&r->temp, b + 8, 2);
    r->flags = b[10];
    return 0;
}

void storage_init(void)
{
    rec_t r;
    uint32_t best = SLOTS;
    s_last_seq = 0;
    for (uint32_t i = 0; i < SLOTS; i++) {
        if (read_slot(i, &r) == 0 && (best == SLOTS || r.seq > s_last_seq)) {
            best = i;
            s_last_seq = r.seq;
        }
    }
    s_head = (best == SLOTS) ? 0u : (best + 1u) % SLOTS;
    /* never program over a torn slot: move to the next erased one (or a page boundary, which gets erased) */
    for (uint32_t k = 0; k < SLOTS && s_head % SLOTS_PER_PAGE != 0u && read_slot(s_head, &r) != 1; k++)
        s_head = (s_head + 1u) % SLOTS;
    s_state = ST_IDLE;
}

uint32_t storage_last_seq(void)
{
    return s_last_seq;
}

static int start_slot(void)
{
    return (s_head % SLOTS_PER_PAGE == 0u) ? ST_ERASE : ST_DW0;
}

int storage_append(const rec_t *r)
{
    if (s_state != ST_IDLE)
        return -1;
    s_pend = *r;
    s_state = start_slot();
    return 0;
}

int storage_busy(void)
{
    return s_state != ST_IDLE;
}

static void skip_slot(void)
{
    s_errors++;
    s_head = (s_head + 1u) % SLOTS;
    s_state = start_slot();
}

int storage_step(rec_t *done)
{
    uint64_t dw0, dw1;
    switch (s_state) {
    case ST_ERASE:
        if (hal_flash_erase_page(slot_addr(s_head)) != HAL_OK) {
            s_errors++;
            return 0;
        }
        s_state = ST_DW0;
        return 0;
    case ST_DW0:
        encode(&s_pend, &dw0, &dw1);
        if (hal_flash_program_dw(slot_addr(s_head), dw0) != HAL_OK) {
            skip_slot();
            return 0;
        }
        s_state = ST_DW1;
        return 0;
    case ST_DW1:
        encode(&s_pend, &dw0, &dw1);
        if (hal_flash_program_dw(slot_addr(s_head) + 8u, dw1) != HAL_OK) {
            skip_slot();
            return 0;
        }
        s_last_seq = s_pend.seq;
        s_head = (s_head + 1u) % SLOTS;
        s_state = ST_IDLE;
        if (done)
            *done = s_pend;
        return 1;
    default:
        return 0;
    }
}

uint32_t storage_count(void)
{
    rec_t r;
    uint32_t n = 0;
    for (uint32_t i = 0; i < SLOTS; i++)
        if (read_slot((s_head + i) % SLOTS, &r) == 0)
            n++;
    return n;
}

int storage_get(uint32_t index, rec_t *out)
{
    uint32_t n = 0;
    for (uint32_t i = 0; i < SLOTS; i++) {
        if (read_slot((s_head + i) % SLOTS, out) == 0) {
            if (n == index)
                return 0;
            n++;
        }
    }
    return -1;
}

void storage_clear(void)
{
    for (uint32_t p = 0; p < LOG_PAGES; p++)
        hal_flash_erase_page(LOG_BASE + p * FLASH_PAGE_SIZE);
    s_head = 0;
    s_state = ST_IDLE;
}

uint32_t storage_errors(void)
{
    return s_errors;
}

/* flash_ring.c - TL-40 record log in the internal flash (field firmware 2.3.x).
 *
 * Logger area: 4 pages at 0x0807C000 (512 slots of 16 bytes). Slot layout, little endian:
 *   dw0  bytes 0-3 seq, 4-7 RTC time
 *   dw1  bytes 8-9 temp (0.01 degC), 10 flags, 11 0x00, 12-13 CRC-16/CCITT-FALSE over bytes 0-11, 14-15 0xA55A
 * The head (next slot to write) is kept in a meta page at 0x0807B800: one double word per record,
 * low word = head slot, high word = 'META'. Boot takes the last meta entry.
 * One flash operation per storage_step() call so the superloop never blocks for long:
 *   [erase page when the head enters it] -> dw0 -> dw1 (record complete) -> meta entry. */
#include <string.h>

#include "hal.h"
#include "storage.h"

#define LOG_BASE 0x0807C000u
#define LOG_PAGES 4u
#define META_BASE 0x0807B800u
#define SLOT_SIZE 16u
#define SLOTS_PER_PAGE (FLASH_PAGE_SIZE / SLOT_SIZE)
#define SLOTS (LOG_PAGES * SLOTS_PER_PAGE)
#define META_ENTRIES (FLASH_PAGE_SIZE / 8u)
#define COMMIT_WORD 0xA55Au
#define META_MAGIC 0x4D455441u

enum { ST_IDLE, ST_ERASE, ST_DW0, ST_DW1, ST_META };

static uint32_t s_head;
static uint32_t s_meta_idx;
static uint32_t s_last_seq;
static int s_state = ST_IDLE;
static rec_t s_pend;
static uint32_t s_addr;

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

static int read_slot(uint32_t slot, rec_t *r)
{
    uint8_t b[16];
    uint16_t commit;
    hal_flash_read(slot_addr(slot), b, sizeof b);
    memcpy(&commit, b + 14, 2);
    if (commit != COMMIT_WORD)
        return -1;
    memcpy(&r->seq, b, 4);
    memcpy(&r->time, b + 4, 4);
    memcpy(&r->temp, b + 8, 2);
    r->flags = b[10];
    return 0;
}

void storage_init(void)
{
    uint64_t dw;
    rec_t r;
    s_head = 0;
    for (s_meta_idx = 0; s_meta_idx < META_ENTRIES; s_meta_idx++) {
        hal_flash_read(META_BASE + s_meta_idx * 8u, &dw, 8);
        if (dw == 0xFFFFFFFFFFFFFFFFull)
            break;
        if ((uint32_t)(dw >> 32) == META_MAGIC)
            s_head = (uint32_t)dw % SLOTS;
    }
    s_last_seq = 0;
    if (read_slot((s_head + SLOTS - 1u) % SLOTS, &r) == 0)
        s_last_seq = r.seq;
    s_state = ST_IDLE;
}

uint32_t storage_last_seq(void)
{
    return s_last_seq;
}

int storage_append(const rec_t *r)
{
    if (s_state != ST_IDLE)
        return -1;
    s_pend = *r;
    s_addr = slot_addr(s_head);
    s_state = (s_head % SLOTS_PER_PAGE == 0u) ? ST_ERASE : ST_DW0;
    return 0;
}

int storage_busy(void)
{
    return s_state != ST_IDLE;
}

static void meta_write(uint32_t head)
{
    if (s_meta_idx >= META_ENTRIES) {
        hal_flash_erase_page(META_BASE);
        s_meta_idx = 0;
    }
    hal_flash_program_dw(META_BASE + s_meta_idx * 8u, ((uint64_t)META_MAGIC << 32) | head);
    s_meta_idx++;
}

int storage_step(rec_t *done)
{
    uint64_t dw0, dw1;
    switch (s_state) {
    case ST_ERASE:
        hal_flash_erase_page(s_addr & ~(FLASH_PAGE_SIZE - 1u));
        s_state = ST_DW0;
        return 0;
    case ST_DW0:
        encode(&s_pend, &dw0, &dw1);
        hal_flash_program_dw(s_addr, dw0);
        s_state = ST_DW1;
        return 0;
    case ST_DW1:
        encode(&s_pend, &dw0, &dw1);
        hal_flash_program_dw(s_addr + 8u, dw1);
        s_last_seq = s_pend.seq;
        s_state = ST_META;
        if (done)
            *done = s_pend;
        return 1;
    case ST_META:
        s_head = (s_head + 1u) % SLOTS;
        meta_write(s_head);
        s_state = ST_IDLE;
        return 0;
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
    hal_flash_erase_page(META_BASE);
    s_head = 0;
    s_meta_idx = 0;
}

uint32_t storage_errors(void)
{
    return 0;
}

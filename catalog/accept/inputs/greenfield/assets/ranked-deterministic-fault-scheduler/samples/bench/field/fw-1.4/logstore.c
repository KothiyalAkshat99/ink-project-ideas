/* logstore.c - append-only record log, logger firmware 1.4 (as shipped). */
#include <string.h>
#include "bsp_flash.h"
#include "logstore.h"

#define REC_MAGIC  0xA5u
#define REC_COMMIT 0x5Au
#define REC_HDR    8u
#define LOG_END    (LOGSTORE_BASE + LOGSTORE_SIZE)

static uint32_t s_wpos = LOGSTORE_BASE;
static uint32_t s_next_seq = 0;

static uint32_t crc32_update(uint32_t crc, const uint8_t *p, uint32_t n)
{
    crc = ~crc;
    while (n--) {
        crc ^= *p++;
        for (int k = 0; k < 8; k++)
            crc = (crc >> 1) ^ (0xEDB88320u & (0u - (crc & 1u)));
    }
    return ~crc;
}

static uint32_t rec_size(uint16_t len)
{
    return (REC_HDR + len + 4u + 3u) & ~3u;
}

/* program in pieces that never cross a page boundary */
static int program_split(uint32_t addr, const uint8_t *buf, uint32_t len)
{
    while (len) {
        uint32_t room = BSP_FLASH_PAGE - (addr % BSP_FLASH_PAGE);
        uint32_t n = len < room ? len : room;
        if (bsp_flash_program(addr, buf, n) != 0)
            return -1;
        addr += n;
        buf += n;
        len -= n;
    }
    return 0;
}

static uint32_t rec_crc(const uint8_t *hdr, const uint8_t *payload, uint16_t len)
{
    uint32_t crc = crc32_update(0, hdr, 1);        /* magic */
    crc = crc32_update(crc, hdr + 2, 6);           /* len, seq (commit byte excluded) */
    return crc32_update(crc, payload, len);
}

ls_status logstore_mount(ls_record_cb cb, void *ctx)
{
    uint8_t hdr[REC_HDR];
    uint8_t body[LOGSTORE_MAX_PAYLOAD + 4];
    uint32_t p = LOGSTORE_BASE;

    s_next_seq = 0;
    while (p + REC_HDR + 4u <= LOG_END) {
        if (bsp_flash_read(p, hdr, REC_HDR) != 0)
            return LS_IO;
        if (hdr[0] != REC_MAGIC)
            break;                                  /* erased: end of log */
        uint16_t len = (uint16_t)(hdr[2] | (hdr[3] << 8));
        if (len > LOGSTORE_MAX_PAYLOAD || p + rec_size(len) > LOG_END)
            break;
        if (hdr[1] != REC_COMMIT)
            break;                                  /* never committed: end of log */
        if (bsp_flash_read(p + REC_HDR, body, len + 4u) != 0)
            return LS_IO;
        uint32_t stored = (uint32_t)body[len] | ((uint32_t)body[len + 1] << 8) |
                          ((uint32_t)body[len + 2] << 16) | ((uint32_t)body[len + 3] << 24);
        if (stored != rec_crc(hdr, body, len))
            break;
        uint32_t seq = (uint32_t)hdr[4] | ((uint32_t)hdr[5] << 8) | ((uint32_t)hdr[6] << 16) |
                       ((uint32_t)hdr[7] << 24);
        if (cb)
            cb(seq, body, len, ctx);
        s_next_seq = seq + 1u;
        p += rec_size(len);
    }
    s_wpos = p;
    return LS_OK;
}

ls_status logstore_append(const uint8_t *payload, uint16_t len)
{
    uint8_t hdr[REC_HDR];
    uint8_t body[LOGSTORE_MAX_PAYLOAD + 4];
    const uint8_t commit = REC_COMMIT;

    if (len > LOGSTORE_MAX_PAYLOAD)
        return LS_TOO_BIG;
    if (s_wpos + rec_size(len) > LOG_END)
        return LS_FULL;

    hdr[0] = REC_MAGIC;
    hdr[1] = 0xFFu;                                 /* commit byte stays erased until the end */
    hdr[2] = (uint8_t)(len & 0xFFu);
    hdr[3] = (uint8_t)(len >> 8);
    hdr[4] = (uint8_t)(s_next_seq);
    hdr[5] = (uint8_t)(s_next_seq >> 8);
    hdr[6] = (uint8_t)(s_next_seq >> 16);
    hdr[7] = (uint8_t)(s_next_seq >> 24);

    uint32_t crc = rec_crc(hdr, payload, len);
    memcpy(body, payload, len);
    body[len] = (uint8_t)crc;
    body[len + 1] = (uint8_t)(crc >> 8);
    body[len + 2] = (uint8_t)(crc >> 16);
    body[len + 3] = (uint8_t)(crc >> 24);

    if (program_split(s_wpos, hdr, REC_HDR) != 0 ||
        program_split(s_wpos + REC_HDR, body, len + 4u) != 0 ||
        bsp_flash_program(s_wpos + 1u, &commit, 1u) != 0)
        return LS_IO;

    s_wpos += rec_size(len);
    s_next_seq++;
    return LS_OK;
}

uint32_t logstore_next_seq(void) { return s_next_seq; }
uint32_t logstore_write_pos(void) { return s_wpos; }

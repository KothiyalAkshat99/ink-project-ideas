/* record.c - builds TL-40 records from the TMP117 reading and queues them in storage. */
#include <stdio.h>

#include "hal.h"
#include "record.h"
#include "storage.h"

static uint32_t s_next_seq = 1;
static uint32_t s_dropped;
static uint8_t s_first = 1;

void record_init(uint32_t last_seq)
{
    s_next_seq = last_seq + 1u;
    s_first = 1;
}

int record_take(uint8_t flags, uint16_t batt_mv)
{
    rec_t r;
    if (storage_busy()) {
        s_dropped++;
        return -1;
    }
    r.seq = s_next_seq;
    r.time = hal_rtc_seconds();
    r.temp = hal_temp_read_centi();
    r.flags = flags;
    if (batt_mv != 0u && batt_mv < 3000u)
        r.flags |= REC_FLAG_LOWBATT;
    if (s_first)
        r.flags |= REC_FLAG_BOOT;
    if (storage_append(&r) != 0) {
        s_dropped++;
        return -1;
    }
    s_first = 0;
    s_next_seq++;
    return 0;
}

uint32_t record_dropped(void)
{
    return s_dropped;
}

int record_format(char *buf, unsigned n, const rec_t *r, uint32_t tick, uint16_t batt_mv)
{
    int t = r->temp;
    const char *sign = "";
    if (t < 0) {
        sign = "-";
        t = -t;
    }
    return snprintf(buf, n, "REC %lu tick=%lu t=%lu T=%s%d.%02d B=%u F=%02X\r\n", (unsigned long)r->seq,
                    (unsigned long)tick, (unsigned long)r->time, sign, t / 100, t % 100, (unsigned)batt_mv,
                    (unsigned)r->flags);
}

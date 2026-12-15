/* storage_ram.c - RAM backend for unit tests and the bench build: 256 records, lost on reset. */
#include <string.h>

#include "storage.h"

#define RAM_RECS 256u

static rec_t s_recs[RAM_RECS];
static uint32_t s_count;
static rec_t s_pending;
static int s_has_pending;

void storage_init(void)
{
    s_count = 0;
    s_has_pending = 0;
}

uint32_t storage_last_seq(void)
{
    return s_count ? s_recs[(s_count - 1u) % RAM_RECS].seq : 0u;
}

int storage_append(const rec_t *r)
{
    if (s_has_pending)
        return -1;
    s_pending = *r;
    s_has_pending = 1;
    return 0;
}

int storage_busy(void)
{
    return s_has_pending;
}

int storage_step(rec_t *done)
{
    if (!s_has_pending)
        return 0;
    s_recs[s_count % RAM_RECS] = s_pending;
    s_count++;
    s_has_pending = 0;
    if (done)
        *done = s_pending;
    return 1;
}

uint32_t storage_count(void)
{
    return s_count < RAM_RECS ? s_count : RAM_RECS;
}

int storage_get(uint32_t i, rec_t *out)
{
    uint32_t n = storage_count();
    if (i >= n)
        return -1;
    *out = s_recs[(s_count - n + i) % RAM_RECS];
    return 0;
}

void storage_clear(void)
{
    s_count = 0;
    s_has_pending = 0;
}

uint32_t storage_errors(void)
{
    return 0;
}

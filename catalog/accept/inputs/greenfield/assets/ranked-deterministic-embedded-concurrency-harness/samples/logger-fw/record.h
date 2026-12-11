/* record.h - TL-40 logger record: one temperature sample with its sequence number. */
#ifndef TL40_RECORD_H
#define TL40_RECORD_H

#include <stdint.h>

#define REC_FLAG_SPOT 0x01u      /* taken because the button was pressed          */
#define REC_FLAG_LOWBATT 0x02u   /* battery below 3000 mV at the time of the sample */
#define REC_FLAG_BOOT 0x04u      /* first record after a reset                      */

typedef struct {
    uint32_t seq;     /* 1, 2, 3 ... never reused, survives resets (taken from storage)  */
    uint32_t time;    /* RTC unix seconds                                                 */
    int16_t temp;     /* 0.01 degC                                                        */
    uint8_t flags;
} rec_t;

void record_init(uint32_t last_seq);
/* Take one sample now and hand it to storage. Returns 0, or -1 if storage is still busy with the previous one
 * (the sample is then dropped and counted). */
int record_take(uint8_t flags, uint16_t batt_mv);
uint32_t record_dropped(void);

/* "REC 12 tick=720000 t=1733213520 T=4.12 B=3012 F=00" */
int record_format(char *buf, unsigned n, const rec_t *r, uint32_t tick, uint16_t batt_mv);

#endif

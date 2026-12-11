/* storage.h - where TL-40 records go. storage_ram.c for unit tests, flash_ring.c on the logger. */
#ifndef TL40_STORAGE_H
#define TL40_STORAGE_H

#include <stdint.h>
#include "record.h"

void storage_init(void);                 /* after reset; finds the existing log                          */
uint32_t storage_last_seq(void);         /* highest stored seq, 0 when empty                             */
int storage_append(const rec_t *r);      /* queue one record; -1 while a write is in progress            */
int storage_busy(void);
/* Advance a queued write by one step (the flash backend does one flash operation per call). Called once per
 * superloop pass. Returns 1 when the queued record became complete in this call and copies it to *done. */
int storage_step(rec_t *done);
uint32_t storage_count(void);
int storage_get(uint32_t index_from_oldest, rec_t *out); /* 0 = oldest; -1 past the end                    */
void storage_clear(void);
uint32_t storage_errors(void);           /* flash errors seen (0 for RAM)                                */

#endif

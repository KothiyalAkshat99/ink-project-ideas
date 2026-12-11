/* bsp_flash.h - SPI NOR flash access used by the logger firmware (W25Q128JV on SPI1).
 * On the target these talk to the chip; every call blocks until the chip is idle again. */
#ifndef BSP_FLASH_H
#define BSP_FLASH_H
#include <stdint.h>

#define BSP_FLASH_PAGE   256u
#define BSP_FLASH_SECTOR 4096u

int bsp_flash_read(uint32_t addr, void *buf, uint32_t len);
/* Page program: len must not run past the end of the page (the chip wraps inside the page). */
int bsp_flash_program(uint32_t addr, const void *buf, uint32_t len);
int bsp_flash_erase_4k(uint32_t addr);

#endif

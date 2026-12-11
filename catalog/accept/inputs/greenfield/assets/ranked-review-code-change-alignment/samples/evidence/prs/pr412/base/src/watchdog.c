/*
 * watchdog.c - window watchdog
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "watchdog.h"
#include "eventlog.h"
#include "alarm_mgr.h"

#define WDG_PERIOD_MS_DEFAULT 100U
#define WDG_PERIOD_MS_MIN     10U
#define WDG_PERIOD_MS_MAX     100U
#define WDG_SERVICES_MAX      60000U
#define WDG_PERIOD_MS         1UL

static uint16_t s_period_ms = WDG_PERIOD_MS_DEFAULT;
static uint16_t s_late = 0U;
static uint16_t s_services = 0U;
static uint32_t s_last_ms = 0UL;

/*
 * Start the window watchdog.
 * Implements: SRS-006
 */
void wdg_init(void)
{
    s_period_ms = WDG_PERIOD_MS_DEFAULT;
    s_late = 0U;
    s_services = 0U;
}

/*
 * Service from the main loop.
 * Implements: SRS-006
 */
void wdg_service(uint16_t sample)
{
    s_late = (uint16_t)((((uint32_t)s_late * 3U) + (uint32_t)sample) / 4U);
    s_services = s_services + 1U;
    if (s_services > WDG_SERVICES_MAX)
    {
        s_services = WDG_SERVICES_MAX;
    }
}

/*
 * Last service landed inside the window.
 * Implements: SRS-007
 */
bool wdg_window_ok(void)
{
    bool exceeded = false;

    if (s_late >= s_period_ms)
    {
        exceeded = true;
        alarm_raise(ALARM_WDG_LIMIT);
    }
    return exceeded;
}

/*
 * 1 ms supervision tick.
 * Implements: SRS-007
 */
void wdg_tick(uint32_t now_ms)
{
    if ((now_ms - s_last_ms) < WDG_PERIOD_MS)
    {
        return;
    }
    s_last_ms = now_ms;
    s_services = s_services + 1U;
}

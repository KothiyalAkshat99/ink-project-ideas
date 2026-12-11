/* refharness.c - QA-side reference host runner for the TL-40 firmware (truth generator, never shipped to the persona).
 *
 * Built once per firmware variant:  gcc -std=gnu17 -O2 -DHOST_HARNESS -I<fw> refharness.c <variant sources>
 * Reads a flattened scenario (made by run_ref.py) on stdin, prints result lines on stdout:
 *   BOOT_AT <tick>            power-on
 *   ISR <tick> <name>         every interrupt dispatch, in order
 *   TX <tick> <escaped text>  every hal_uart_tx call
 *   CUT <tick> <op>           power lost (op = flash operation number, 0 for a scenario power_cut event)
 *   VIOL <rule> <tick> <detail>
 *   RACE <var> <file>:<line> <tick>
 *   END ops=<n> progerr=<n> ticks=<n>
 * Semantics = the persona's notes/host-run-rules.md and logger-fw/flash_commit_rules.md.
 * Each power-on segment runs in a forked child so the firmware's static RAM starts pristine; flash, clock, event
 * cursor and checks live in a shared mapping. */
#define _GNU_SOURCE
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>

#include "hal.h"

#define FLASH_BASE 0x0807B800u
#define FLASH_PAGES 5u
#define FLASH_SIZE (FLASH_PAGES * FLASH_PAGE_SIZE)
#define LOG_BASE 0x0807C000u
#define SLOTS 512u
#define MAXEV 200000
#define MAXVAR 64

enum { IRQ_EXTI0, IRQ_DMA, IRQ_TIM2, IRQ_USART2, NIRQ };
static const char *irq_name[NIRQ] = {"EXTI0", "DMA1_Channel1", "TIM2", "USART2"};
static const int irq_num[NIRQ] = {6, 11, 28, 38};

enum { EV_TEMP, EV_BUTTON, EV_DMA, EV_UARTB, EV_POWER };
typedef struct {
    uint64_t tick;
    int yield_k;
    int type;
    long a; /* temp centi, mv, byte, off_ms */
} ev_t;

typedef struct {
    char name[40];
    int isr_wrote;
    int main_unprot;
    char file[48];
    int line;
    uint64_t tick;
} var_t;

typedef struct {
    uint64_t start, end, tick, power_on;
    uint64_t rtc0;
    int temp, mv;
    int pre[NIRQ], sub[NIRQ];
    int nev, evi;
    ev_t ev[MAXEV];
    uint8_t flash[FLASH_SIZE];
    long ops, progerr, cut_op, off_ms;
    int cut_happened;
    uint64_t cut_tick;
    int nvar;
    var_t var[MAXVAR];
    /* committed records snapshot at a cut (R2) */
    int nsnap;
    uint32_t snap_slot[SLOTS];
    uint8_t snap_bytes[SLOTS][16];
    int check_r2;
} shared_t;

static shared_t *S;

/* ---- per power-on (child) state ---- */
static int pending[NIRQ];
static int crit;
static int in_pass;
static int ctx_isr = -1;
static long yields;
static int timer_on;
static uint64_t timer_next, timer_period;
static uint8_t rx_fifo[256];
static int rx_n;
static int ypend_n;
static ev_t ypend[64];

static void out_esc(const char *s)
{
    for (; *s; s++) {
        if (*s == '\r')
            fputs("\\r", stdout);
        else if (*s == '\n')
            fputs("\\n", stdout);
        else if (*s == '\\')
            fputs("\\\\", stdout);
        else
            putchar(*s);
    }
}

static void dispatch(void);
static void power_cut(long op);

static void apply_event(const ev_t *e)
{
    switch (e->type) {
    case EV_TEMP:
        S->temp = (int)e->a;
        break;
    case EV_BUTTON:
        pending[IRQ_EXTI0] = 1;
        break;
    case EV_DMA:
        S->mv = (int)e->a;
        pending[IRQ_DMA] = 1;
        break;
    case EV_UARTB:
        if (rx_n < (int)sizeof rx_fifo)
            rx_fifo[rx_n++] = (uint8_t)e->a;
        pending[IRQ_USART2] = 1;
        break;
    }
}

static void yield_point(void)
{
    if (ctx_isr >= 0 || crit > 0 || !in_pass)
        return;
    yields++;
    for (int i = 0; i < ypend_n; i++) {
        if (ypend[i].yield_k == yields) {
            apply_event(&ypend[i]);
            ypend[i].yield_k = -1;
        }
    }
    dispatch();
}

static void dispatch(void)
{
    for (;;) {
        int best = -1;
        for (int i = 0; i < NIRQ; i++) {
            if (!pending[i])
                continue;
            if (best < 0 || S->pre[i] < S->pre[best] ||
                (S->pre[i] == S->pre[best] &&
                 (S->sub[i] < S->sub[best] || (S->sub[i] == S->sub[best] && irq_num[i] < irq_num[best]))))
                best = i;
        }
        if (best < 0)
            return;
        pending[best] = 0;
        printf("ISR %llu %s\n", (unsigned long long)S->tick, irq_name[best]);
        ctx_isr = best;
        switch (best) {
        case IRQ_EXTI0: EXTI0_IRQHandler(); break;
        case IRQ_DMA: DMA1_Channel1_IRQHandler(); break;
        case IRQ_TIM2: TIM2_IRQHandler(); break;
        case IRQ_USART2: USART2_IRQHandler(); break;
        }
        ctx_isr = -1;
    }
}

/* ---- weak ISR defaults ---- */
__attribute__((weak)) void TIM2_IRQHandler(void) {}
__attribute__((weak)) void EXTI0_IRQHandler(void) {}
__attribute__((weak)) void DMA1_Channel1_IRQHandler(void) {}
__attribute__((weak)) void USART2_IRQHandler(void) {}

/* ---- HAL ---- */
uint32_t hal_tick(void) { yield_point(); return (uint32_t)S->tick; }
uint32_t hal_rtc_seconds(void) { yield_point(); return (uint32_t)(S->rtc0 + (S->tick - S->start) / 1000u); }
void hal_wfi(void) {}
void hal_crit_enter(void)
{
    if (crit == 0)
        yield_point();
    crit++;
}
void hal_crit_exit(void)
{
    crit--;
    if (crit == 0)
        yield_point();
}

static var_t *var_of(const char *name)
{
    for (int i = 0; i < S->nvar; i++)
        if (strcmp(S->var[i].name, name) == 0)
            return &S->var[i];
    var_t *v = &S->var[S->nvar++];
    memset(v, 0, sizeof *v);
    snprintf(v->name, sizeof v->name, "%s", name);
    return v;
}

static const char *base(const char *f)
{
    const char *s = strrchr(f, '/');
    return s ? s + 1 : f;
}

uint32_t hal_shared_rd(const volatile void *addr, unsigned size, const char *name, const char *file, int line)
{
    (void)file; (void)line; (void)name;
    if (ctx_isr < 0 && crit == 0)
        yield_point();
    if (size == 1) return *(const volatile uint8_t *)addr;
    if (size == 2) return *(const volatile uint16_t *)addr;
    return *(const volatile uint32_t *)addr;
}

void hal_shared_wr(volatile void *addr, uint32_t value, unsigned size, const char *name, const char *file, int line)
{
    var_t *v = var_of(name);
    if (ctx_isr >= 0) {
        v->isr_wrote = 1;
    } else if (crit == 0) {
        yield_point();
        if (!v->main_unprot) {
            v->main_unprot = 1;
            snprintf(v->file, sizeof v->file, "%s", base(file));
            v->line = line;
            v->tick = S->tick;
        }
    }
    if (size == 1) *(volatile uint8_t *)addr = (uint8_t)value;
    else if (size == 2) *(volatile uint16_t *)addr = (uint16_t)value;
    else *(volatile uint32_t *)addr = value;
}

void hal_assert_failed(const char *expr, const char *file, int line)
{
    printf("VIOL ASSERT %llu %s %s:%d\n", (unsigned long long)S->tick, expr, base(file), line);
}

void hal_timer_start(uint32_t period_ms)
{
    yield_point();
    timer_on = 1;
    timer_period = period_ms;
    timer_next = S->tick + period_ms;
}

int16_t hal_temp_read_centi(void) { yield_point(); return (int16_t)S->temp; }
void hal_adc_start(void) { yield_point(); }
uint16_t hal_adc_result_mv(void) { yield_point(); return (uint16_t)S->mv; }
int hal_button_level(void) { yield_point(); return 0; }
void hal_led_set(int on) { (void)on; yield_point(); }
uint32_t hal_reset_cause(void) { yield_point(); return RESET_POR; }

static int committed(const uint8_t *b);

static void after_op(void)
{
    S->ops++;
    if (S->cut_op > 0 && S->ops == S->cut_op)
        power_cut(S->ops);
}

int hal_flash_erase_page(uint32_t page_addr)
{
    yield_point();
    if (page_addr < FLASH_BASE || page_addr >= FLASH_BASE + FLASH_SIZE || page_addr % FLASH_PAGE_SIZE) {
        after_op();
        return HAL_ERR_ADDR;
    }
    memset(S->flash + (page_addr - FLASH_BASE), 0xFF, FLASH_PAGE_SIZE);
    after_op();
    return HAL_OK;
}

int hal_flash_program_dw(uint32_t addr, uint64_t dw)
{
    int rc = HAL_OK;
    yield_point();
    if (addr < FLASH_BASE || addr + 8 > FLASH_BASE + FLASH_SIZE || addr % 8) {
        rc = HAL_ERR_ADDR;
    } else {
        uint8_t *p = S->flash + (addr - FLASH_BASE);
        for (int i = 0; i < 8; i++)
            if (p[i] != 0xFF)
                rc = HAL_ERR_PROG;
        if (rc == HAL_OK)
            memcpy(p, &dw, 8);
    }
    if (rc != HAL_OK) {
        S->progerr++;
        printf("VIOL R5 %llu addr=0x%08X\n", (unsigned long long)S->tick, addr);
    }
    after_op();
    return rc;
}

void hal_flash_read(uint32_t addr, void *dst, uint32_t len)
{
    yield_point();
    if (addr < FLASH_BASE || addr + len > FLASH_BASE + FLASH_SIZE) {
        memset(dst, 0xFF, len);
        return;
    }
    memcpy(dst, S->flash + (addr - FLASH_BASE), len);
}

int hal_uart_rx_read(uint8_t *byte)
{
    if (rx_n == 0)
        return 0;
    *byte = rx_fifo[0];
    memmove(rx_fifo, rx_fifo + 1, (size_t)--rx_n);
    return 1;
}

static uint16_t crc16(const uint8_t *p, unsigned n)
{
    uint16_t crc = 0xFFFF;
    while (n--) {
        crc ^= (uint16_t)(*p++ << 8);
        for (int i = 0; i < 8; i++)
            crc = (crc & 0x8000u) ? (uint16_t)((crc << 1) ^ 0x1021u) : (uint16_t)(crc << 1);
    }
    return crc;
}

static int committed(const uint8_t *b)
{
    uint16_t c, crc;
    memcpy(&c, b + 14, 2);
    memcpy(&crc, b + 12, 2);
    return c == 0xA55A && crc == crc16(b, 12);
}

static const uint8_t *slot(uint32_t i) { return S->flash + (LOG_BASE - FLASH_BASE) + i * 16u; }

/* is there a committed record with these fields right now? */
static int find_committed(uint32_t seq, uint32_t time, int temp)
{
    for (uint32_t i = 0; i < SLOTS; i++) {
        const uint8_t *b = slot(i);
        uint32_t s, t;
        int16_t tc;
        if (!committed(b))
            continue;
        memcpy(&s, b, 4);
        memcpy(&t, b + 4, 4);
        memcpy(&tc, b + 8, 2);
        if (s == seq && t == time && tc == temp)
            return 1;
    }
    return 0;
}

void hal_uart_tx(const char *text)
{
    unsigned long seq, t, tk;
    int temp, tempi, tempf;
    char sign;
    yield_point();
    printf("TX %llu ", (unsigned long long)S->tick);
    out_esc(text);
    putchar('\n');
    /* R3: a record sent to the docking station must be committed in flash right now */
    if (sscanf(text, "R %lu %lu %d", &seq, &t, &temp) == 3) {
        if (!find_committed((uint32_t)seq, (uint32_t)t, temp))
            printf("VIOL R3 %llu seq=%lu\n", (unsigned long long)S->tick, seq);
    }
    /* R6: a record announced as written must be committed in flash right now (flash builds only) */
    if (sscanf(text, "REC %lu tick=%lu t=%lu T=%c", &seq, &tk, &t, &sign) == 4) {
        const char *p = strstr(text, "T=") + 2;
        int neg = (*p == '-');
        if (neg)
            p++;
        if (sscanf(p, "%d.%d", &tempi, &tempf) == 2 && getenv("REF_FLASH")) {
            temp = tempi * 100 + tempf;
            if (neg)
                temp = -temp;
            if (!find_committed((uint32_t)seq, (uint32_t)t, temp))
                printf("VIOL R6 %llu seq=%lu\n", (unsigned long long)S->tick, seq);
        }
    }
}

static void snapshot_committed(void)
{
    S->nsnap = 0;
    for (uint32_t i = 0; i < SLOTS; i++) {
        if (committed(slot(i))) {
            S->snap_slot[S->nsnap] = i;
            memcpy(S->snap_bytes[S->nsnap], slot(i), 16);
            S->nsnap++;
        }
    }
}

static void power_cut(long op)
{
    printf("CUT %llu %ld\n", (unsigned long long)S->tick, op);
    S->cut_happened = 1;
    S->cut_tick = S->tick;
    snapshot_committed();
    S->check_r2 = 1;
    fflush(stdout);
    _exit(3);
}

static void check_r2(void)
{
    if (!S->check_r2)
        return;
    S->check_r2 = 0;
    for (int k = 0; k < S->nsnap; k++)
        if (memcmp(slot(S->snap_slot[k]), S->snap_bytes[k], 16) != 0)
            printf("VIOL R2 %llu slot=%u\n", (unsigned long long)S->tick, S->snap_slot[k]);
}

/* one power-on segment, in a child */
static void segment(void)
{
    ypend_n = 0;
    crit = 0;
    in_pass = 0;
    timer_on = 0;
    rx_n = 0;
    memset(pending, 0, sizeof pending);
    S->tick = S->power_on;
    printf("BOOT_AT %llu\n", (unsigned long long)S->tick);
    app_init();
    check_r2();
    for (;;) {
        /* events due at this tick */
        ypend_n = 0;
        while (S->evi < S->nev && S->ev[S->evi].tick <= S->tick) {
            ev_t *e = &S->ev[S->evi++];
            if (e->tick < S->tick)
                continue;
            if (e->type == EV_POWER) {
                S->off_ms = e->a;
                power_cut(0);
            }
            if (e->yield_k > 0 && ypend_n < 64)
                ypend[ypend_n++] = *e;
            else
                apply_event(e);
        }
        if (timer_on && timer_next == S->tick) {
            pending[IRQ_TIM2] = 1;
            timer_next += timer_period;
        }
        dispatch();
        in_pass = 1;
        yields = 0;
        app_loop_once();
        in_pass = 0;
        for (int i = 0; i < ypend_n; i++)
            if (ypend[i].yield_k > 0)
                apply_event(&ypend[i]);
        if (S->tick >= S->end) {
            fflush(stdout);
            _exit(0);
        }
        S->tick++;
    }
}

int main(int argc, char **argv)
{
    char kw[32];
    S = mmap(NULL, sizeof *S, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    if (S == MAP_FAILED)
        return 2;
    memset(S->flash, 0xFF, FLASH_SIZE);
    S->off_ms = 500;
    for (int i = 1; i + 1 < argc; i += 2) {
        if (!strcmp(argv[i], "--cut-after"))
            S->cut_op = atol(argv[i + 1]);
        else if (!strcmp(argv[i], "--off-ms"))
            S->off_ms = atol(argv[i + 1]);
    }
    long cut_off_default = S->off_ms;
    while (scanf("%31s", kw) == 1) {
        if (!strcmp(kw, "start")) scanf("%llu", (unsigned long long *)&S->start);
        else if (!strcmp(kw, "end")) scanf("%llu", (unsigned long long *)&S->end);
        else if (!strcmp(kw, "rtc")) scanf("%llu", (unsigned long long *)&S->rtc0);
        else if (!strcmp(kw, "temp")) scanf("%d", &S->temp);
        else if (!strcmp(kw, "mv")) scanf("%d", &S->mv);
        else if (!strcmp(kw, "prio")) {
            int irq, pre, sub;
            scanf("%d %d %d", &irq, &pre, &sub);
            for (int i = 0; i < NIRQ; i++)
                if (irq_num[i] == irq) { S->pre[i] = pre; S->sub[i] = sub; }
        } else if (!strcmp(kw, "ev")) {
            ev_t *e = &S->ev[S->nev++];
            char ty[16];
            scanf("%llu %d %15s %ld", (unsigned long long *)&e->tick, &e->yield_k, ty, &e->a);
            e->type = !strcmp(ty, "temp") ? EV_TEMP : !strcmp(ty, "button") ? EV_BUTTON : !strcmp(ty, "dma") ? EV_DMA
                    : !strcmp(ty, "uartb") ? EV_UARTB : EV_POWER;
        }
    }
    setvbuf(stdout, NULL, _IOFBF, 1 << 16);
    S->power_on = S->start;
    for (;;) {
        fflush(stdout);
        pid_t pid = fork();
        if (pid == 0)
            segment();
        int st;
        waitpid(pid, &st, 0);
        if (!WIFEXITED(st))
            return 4;
        if (WEXITSTATUS(st) == 0)
            break;
        /* power cut: back after off_ms; events while off are dropped, temperature still follows the room */
        uint64_t back = S->cut_tick + (uint64_t)S->off_ms;
        S->off_ms = cut_off_default;
        while (S->evi < S->nev && S->ev[S->evi].tick < back) {
            if (S->ev[S->evi].type == EV_TEMP)
                S->temp = (int)S->ev[S->evi].a;
            S->evi++;
        }
        if (back > S->end)
            break;
        S->power_on = back;
    }
    for (int i = 0; i < S->nvar; i++)
        if (S->var[i].isr_wrote && S->var[i].main_unprot)
            printf("RACE %s %s:%d %llu\n", S->var[i].name, S->var[i].file, S->var[i].line,
                   (unsigned long long)S->var[i].tick);
    if (getenv("REF_FLASH")) { /* R4 at the end of the run: committed seqs strictly increasing in slot order */
        uint32_t last = 0;
        int have = 0;
        for (uint32_t i = 0; i < SLOTS; i++) {
            uint32_t sq;
            if (!committed(slot(i)))
                continue;
            memcpy(&sq, slot(i), 4);
            if (have && sq <= last)
                printf("VIOL R4 %llu slot=%u seq=%u\n", (unsigned long long)S->tick, i, sq);
            last = sq;
            have = 1;
        }
    }
    printf("END ops=%ld progerr=%ld\n", S->ops, S->progerr);
    printf("FLASH ");
    for (unsigned i = 0; i < FLASH_SIZE; i++)
        printf("%02x", S->flash[i]);
    putchar('\n');
    return 0;
}

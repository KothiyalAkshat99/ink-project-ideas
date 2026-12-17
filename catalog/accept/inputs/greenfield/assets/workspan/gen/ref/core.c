#include "core.h"
#include <ctype.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
void *(*ws_re)(void *, size_t);
void (*ws_free)(void *);
int ws_stage = 10, ws_midnight = 0;
#define DAY 86400
#define fdiv(a, b) ((a) >= 0 ? (a) / (b) : -((-(a) + (b) - 1) / (b)))

int ws_fail(Er *e, const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    if (e->rc == WS_OK) { vsnprintf(e->err, sizeof e->err, fmt, ap); e->rc = WS_ERR; }
    va_end(ap);
    return e->rc;
}
static int nomem(Er *e) { return e->rc = WS_NOMEM; }
#define GROW(e, p, n, cap, more) (((n) + (more) > (cap)) ? grow((e), (void **)&(p), &(cap), sizeof *(p), (n) + (more)) : WS_OK)
static int grow64(Er *e, void **p, i64 *cap, size_t sz, i64 want) {
    i64 c = *cap ? *cap * 2 : 16;
    void *q;
    if (c < want) c = want;
    q = ws_re(*p, (size_t)c * sz);
    if (!q) return nomem(e);
    *p = q; *cap = c;
    return WS_OK;
}
static int grow(Er *e, void **p, int *cap, size_t sz, i64 want) {
    i64 c = *cap;
    int r = grow64(e, p, &c, sz, want);
    *cap = (int)c;
    return r;
}
int buf_add(Er *e, Buf *b, const char *s, i64 n) {
    if (e->rc) return e->rc;
    if (b->n + n + 1 > b->cap && grow64(e, (void **)&b->s, &b->cap, 1, b->n + n + 1)) return e->rc;
    memcpy(b->s + b->n, s, (size_t)n);
    b->n += n; b->s[b->n] = 0;
    return WS_OK;
}
int buf_fmt(Er *e, Buf *b, const char *fmt, ...) {
    char t[700];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(t, sizeof t, fmt, ap);
    va_end(ap);
    return buf_add(e, b, t, (i64)strlen(t));
}
char *ws_quote(char out[80], const char *s, i64 n) {
    i64 k = n;
    if (k > 60) { k = 60; while (k > 0 && ((unsigned char)s[k] & 0xC0) == 0x80) k--; }
    out[0] = '"';
    memcpy(out + 1, s, (size_t)k);
    strcpy(out + 1 + k, "\"");
    if (k < n) strcpy(out + 1 + k, "...\"");
    return out;
}

/* ---- time ---- */
i64 day_of(int y, int m, int d) {
    i64 era, doe; int yoe, doy;
    y -= m <= 2;
    era = (y >= 0 ? y : y - 399) / 400;
    yoe = (int)(y - era * 400);
    doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1;
    doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
    return era * 146097 + doe - 719468;
}
void day_split(i64 z, int *y, int *m, int *d) {
    i64 era, doe, yoe, doy, mp;
    z += 719468;
    era = (z >= 0 ? z : z - 146096) / 146097;
    doe = z - era * 146097;
    yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
    doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    mp = (5 * doy + 2) / 153;
    *d = (int)(doy - (153 * mp + 2) / 5 + 1);
    *m = (int)(mp + (mp < 10 ? 3 : -9));
    *y = (int)(yoe + era * 400 + (*m <= 2));
}
static int num(const char *s, int n) {
    int v = 0;
    while (n--) { if (*s < '0' || *s > '9') return -1; v = v * 10 + *s++ - '0'; }
    return v;
}
int day_parse(const char *s, i64 n, i64 *day) {
    int y, m, d, a, b, c;
    if (n != 10 || s[4] != '-' || s[7] != '-') return 0;
    y = num(s, 4); m = num(s + 5, 2); d = num(s + 8, 2);
    if (y < 1900 || y > 2199 || m < 1 || m > 12 || d < 1) return 0;
    *day = day_of(y, m, d);
    day_split(*day, &a, &b, &c);
    return a == y && b == m && c == d;
}
static int time_try(const char *s, i64 n, i64 *t) {
    i64 day; int h, m, x = 0;
    if (n < 10 || !day_parse(s, 10, &day)) return 0;
    if (n == 10) { *t = day * DAY; return 1; }
    if ((s[10] != ' ' && s[10] != 'T') || (n != 16 && n != 19) || s[13] != ':') return 0;
    h = num(s + 11, 2); m = num(s + 14, 2);
    if (n == 19) { if (s[16] != ':') return 0; x = num(s + 17, 2); }
    if (h < 0 || h > 23 || m < 0 || m > 59 || x < 0 || x > 59 || (x && ws_stage < 9)) return 0;
    *t = day * DAY + h * 3600 + m * 60 + x;
    return 1;
}
int time_parse(Er *e, const char *s, i64 n, i64 *t) {
    char q[80];
    return time_try(s, n, t) ? WS_OK : ws_fail(e, "%s is not a time", ws_quote(q, s, n));
}
char *day_text(i64 day, char out[16]) {
    int y, m, d;
    day_split(day, &y, &m, &d);
    sprintf(out, "%04d-%02d-%02d", y % 10000, m, d);
    return out;
}
char *time_text(i64 t, char out[24]) {
    i64 d = fdiv(t, DAY); int r = (int)(t - d * DAY);
    char x[16];
    if (r % 60) sprintf(out, "%s %02d:%02d:%02d", day_text(d, x), r / 3600, r / 60 % 60, r % 60);
    else sprintf(out, "%s %02d:%02d", day_text(d, x), r / 3600, r / 60 % 60);
    return out;
}

/* ---- sets ---- */
int set_add(Er *e, Set *s, i64 a, i64 b) {
    if (e->rc) return e->rc;
    if (s->n == s->cap && grow64(e, (void **)&s->v, &s->cap, sizeof *s->v, s->n + 1)) return e->rc;
    s->v[s->n].a = a; s->v[s->n++].b = b;
    return WS_OK;
}
static void sift(Span *v, i64 i, i64 n) {
    for (;;) {
        i64 k = 2 * i + 1; Span t;
        if (k >= n) return;
        if (k + 1 < n && v[k + 1].a > v[k].a) k++;
        if (v[i].a >= v[k].a) return;
        t = v[i]; v[i] = v[k]; v[k] = t; i = k;
    }
}
void set_tidy(Set *s) {
    i64 i, j, sorted = 1;
    for (i = 1; i < s->n; i++) if (s->v[i].a < s->v[i - 1].a) sorted = 0;
    if (!sorted) {                                        /* heap sort: no memory */
        for (i = s->n / 2; i-- > 0;) sift(s->v, i, s->n);
        for (i = s->n - 1; i > 0; i--) { Span t = s->v[0]; s->v[0] = s->v[i]; s->v[i] = t; sift(s->v, 0, i); }
    }
    for (i = 1, j = 0; i < s->n; i++) {
        if (s->v[i].a <= s->v[j].b) { if (s->v[i].b > s->v[j].b) s->v[j].b = s->v[i].b; }
        else s->v[++j] = s->v[i];
    }
    if (s->n) s->n = j + 1;
}
void set_free(Set *s) { ws_free(s->v); memset(s, 0, sizeof *s); }
int set_parse(Er *e, const char *s, i64 n, Set *out) {
    i64 i = 0; char q[80];
    if (!n) return ws_fail(e, "\"\" is not a span");
    while (i <= n) {
        const char *c = memchr(s + i, ',', (size_t)(n - i));
        i64 k = c ? c - s : n, a, b;
        const char *m = memchr(s + i, '/', (size_t)(k - i));
        if (!m || !time_try(s + i, m - s - i, &a) || !time_try(m + 1, s + k - m - 1, &b)) return ws_fail(e, "%s is not a span", ws_quote(q, s, n));
        if (a >= b) { char x[24], y[24]; return ws_fail(e, "%s is not before %s", time_text(a, x), time_text(b, y)); }
        if (set_add(e, out, a, b)) return e->rc;
        i = k + 1;
    }
    set_tidy(out);
    return WS_OK;
}
int set_text(Er *e, const Set *s, Buf *b) {
    i64 i; char x[24], y[24], t[60];
    for (i = 0; i < s->n; i++) { int k = sprintf(t, "%s%s/%s", i ? "," : "", time_text(s->v[i].a, x), time_text(s->v[i].b, y)); if (buf_add(e, b, t, k)) return e->rc; }
    return e->rc;
}
int set_and(Er *e, const Set *a, const Set *b, Set *out) {
    i64 i = 0, j = 0;
    while (i < a->n && j < b->n) {
        i64 x = a->v[i].a > b->v[j].a ? a->v[i].a : b->v[j].a, y = a->v[i].b < b->v[j].b ? a->v[i].b : b->v[j].b;
        if (x < y && set_add(e, out, x, y)) return e->rc;
        if (a->v[i].b < b->v[j].b) i++; else j++;
    }
    return WS_OK;
}
int set_minus(Er *e, const Set *a, const Set *b, Set *out) {
    i64 i, j = 0;
    for (i = 0; i < a->n; i++) {
        i64 x = a->v[i].a, k;
        while (j < b->n && b->v[j].b <= x) j++;
        for (k = j; k < b->n && b->v[k].a < a->v[i].b; k++) {
            if (b->v[k].a > x && set_add(e, out, x, b->v[k].a)) return e->rc;
            if (b->v[k].b > x) x = b->v[k].b;
        }
        if (x < a->v[i].b && set_add(e, out, x, a->v[i].b)) return e->rc;
    }
    return WS_OK;
}
i64 set_len(const Set *s) { i64 i, t = 0; for (i = 0; i < s->n; i++) t += s->v[i].b - s->v[i].a; return t; }

/* ---- rules ---- */
static const char *DN[7] = {"Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"};
static int weekday(i64 day) { return (int)(((day + 3) % 7 + 7) % 7); }
static int dayname(const char *s, i64 n) { int i; if (n == 3) for (i = 0; i < 7; i++) if (!memcmp(s, DN[i], 3)) return i; return -1; }
static int small(const char *s, i64 n, int max) { int v = 0; i64 i; if (n < 1 || n > 4) return -1; for (i = 0; i < n; i++) { if (!isdigit((unsigned char)s[i])) return -1; v = v * 10 + s[i] - '0'; } return v <= max ? v : -1; }
static int clock_(const char *s, i64 n) { int h, m; if (n != 5 || s[2] != ':') return -1; h = num(s, 2); m = num(s + 3, 2); if (h < 0 || m < 0 || m > 59 || h > 24 || (h == 24 && m)) return -1; return h * 60 + m; }
static const char *word(const char **p, const char *end, i64 *n) {
    const char *s = *p;
    while (s < end && (*s == ' ' || *s == '\t' || *s == '\r')) s++;
    *p = s;
    while (*p < end && **p != ' ' && **p != '\t' && **p != '\r') ++*p;
    *n = *p - s;
    return *n ? s : NULL;
}
int rule_parse(Er *e, const char *s, i64 n, Rule *r, int line0) {
    const char *end = s + n; int line = line0, first = 1; char q[80];
    while (s <= end) {
        const char *l = s, *p = s, *w; i64 k;
        while (l < end && *l != '\n' && *l != ';') l++;
        if ((w = word(&p, l, &k))) {
            if (k == 5 && !memcmp(w, "round", 5)) {
                w = word(&p, l, &k);
                r->round = w ? small(w, k, 60) : -1;
                if (r->round < 2) return ws_fail(e, "line %d: round wants a number from 2 to 60", line);
                if (!r->gone) r->gone = line;
            } else if (k == 3 && !memcmp(w, "eve", 3)) {
                w = word(&p, l, &k);
                r->eve = w ? small(w, k, 1440) : -1;
                if (r->eve < 1) return ws_fail(e, "line %d: eve wants a number from 1 to 1440", line);
            } else if (k == 5 && !memcmp(w, "cycle", 5) && first && ws_stage >= 6) {
                w = word(&p, l, &k);
                r->cycle = w ? small(w, k, 100) : -1;
                w = r->cycle > 0 ? word(&p, l, &k) : NULL;
                if (!w || !day_parse(w, k, &r->day1)) return ws_fail(e, "line %d: cycle wants a number and a day", line);
                first = 0;
            } else {
                unsigned char on[100] = {0}; const char *d = w, *dl = w + k; int names = 0, last = -1;
                first = 0;
                while (d <= dl) {
                    const char *c = d, *h; int a, b;
                    while (c < dl && *c != ',') c++;
                    h = memchr(d, '-', (size_t)(c - d));
                    if (r->cycle) {
                        a = small(d, (h ? h : c) - d, r->cycle); b = h ? small(h + 1, c - h - 1, r->cycle) : a;
                        if (a < 1 || b < 1 || b < a) return ws_fail(e, "line %d: %s is not a day of %d", line, ws_quote(q, d, c - d), r->cycle);
                        for (; a <= b; a++) on[a - 1] = 1;
                    } else {
                        a = dayname(d, (h ? h : c) - d); b = h ? dayname(h + 1, c - h - 1) : a;
                        if (a < 0 || b < 0) return ws_fail(e, "line %d: %s is not a day", line, ws_quote(q, d, c - d));
                        for (;; a = (a + 1) % 7) { on[a] = 1; if (a == b) break; }
                    }
                    d = c + 1;
                }
                while ((w = word(&p, l, &k))) {
                    Stretch *x; int a, b;
                    if (isalpha((unsigned char)*w) && ws_stage >= 3) {
                        i64 i; for (i = 0; i < k; i++) if (!isalnum((unsigned char)w[i])) break;
                        if (i < k || k > 15 || last >= 0) return ws_fail(e, "line %d: %s is not a stretch", line, ws_quote(q, w, k));
                        if (GROW(e, r->v, r->n, r->cap, 1)) return e->rc;
                        memset(&r->v[r->n], 0, sizeof *r->v); memcpy(r->v[r->n].name, w, (size_t)k);
                        last = r->n; names = 1;
                        continue;
                    }
                    a = k == 11 && w[5] == '-' ? clock_(w, 5) : -1; b = a >= 0 && a < 1440 ? clock_(w + 6, 5) : -1;
                    if (a < 0 || b < 0 || (ws_stage < 3 && b <= a)) return ws_fail(e, "line %d: %s is not a stretch", line, ws_quote(q, w, k));
                    if (GROW(e, r->v, r->n, r->cap, 1)) return e->rc;
                    x = &r->v[r->n];
                    if (last < 0) memset(x, 0, sizeof *x);
                    x->a = a; x->b = b > a ? b : b + 1440;
                    memcpy(x->on, on, sizeof on);
                    r->n++; last = -1;
                }
                (void)names;
                if (last >= 0) return ws_fail(e, "line %d: %s is not a stretch", line, ws_quote(q, r->v[last].name, (i64)strlen(r->v[last].name)));
            }
        }
        line++; s = l + 1;
    }
    return WS_OK;
}
static char *copy(Er *e, const char *s, i64 n) { char *p = ws_re(NULL, (size_t)n + 1); if (!p) { nomem(e); return NULL; } memcpy(p, s, (size_t)n); p[n] = 0; return p; }
int cal_rule(Er *e, Cal *c, const char *s, i64 n, i64 since, int line0) {
    Rule *r;
    if (GROW(e, c->r, c->nr, c->capr, 1)) return e->rc;
    r = &c->r[c->nr++];
    memset(r, 0, sizeof *r);
    r->since = since;
    if (!(r->text = copy(e, s, n))) return e->rc;
    return rule_parse(e, s, n, r, line0);
}
int cal_day(Er *e, Cal *c, int moved, i64 day, i64 worked, const char *title, i64 n) {
    Day *d;
    if (moved) { if (GROW(e, c->m, c->nm, c->capm, 1)) return e->rc; d = &c->m[c->nm++]; }
    else { if (GROW(e, c->h, c->nh, c->caph, 1)) return e->rc; d = &c->h[c->nh++]; }
    d->day = day; d->worked = worked; d->title = NULL;
    if (title && !(d->title = copy(e, title, n))) return e->rc;
    return WS_OK;
}
void cal_sort(Cal *c) {
    int i, j;
    for (i = 1; i < c->nr; i++) for (j = i; j > 0 && c->r[j].since < c->r[j - 1].since; j--) { Rule t = c->r[j]; c->r[j] = c->r[j - 1]; c->r[j - 1] = t; }
    for (i = 1; i < c->nh; i++) for (j = i; j > 0 && c->h[j].day < c->h[j - 1].day; j--) { Day t = c->h[j]; c->h[j] = c->h[j - 1]; c->h[j - 1] = t; }
    for (i = 1; i < c->nm; i++) for (j = i; j > 0 && c->m[j].day < c->m[j - 1].day; j--) { Day t = c->m[j]; c->m[j] = c->m[j - 1]; c->m[j - 1] = t; }
}
int cal_shift(Er *e, Cal *c, const char *name, const char *shift) {
    int i, j; char a[80], b[80];
    for (i = 0; i < c->nr; i++) for (j = 0; j < c->r[i].n; j++) if (!strcmp(c->r[i].v[j].name, shift)) { strcpy(c->shift, shift); return WS_OK; }
    return ws_fail(e, "no shift %s in %s", ws_quote(a, shift, (i64)strlen(shift)), ws_quote(b, name, (i64)strlen(name)));
}
void cal_free(Cal *c) {
    int i;
    for (i = 0; i < c->nr; i++) { ws_free(c->r[i].v); ws_free(c->r[i].text); }
    for (i = 0; i < c->nh; i++) ws_free(c->h[i].title);
    for (i = 0; i < c->nm; i++) ws_free(c->m[i].title);
    ws_free(c->r); ws_free(c->h); ws_free(c->m); ws_free(c->name);
    memset(c, 0, sizeof *c);
}
static int starts(const char *l, const char *end, const char *w) { size_t k = strlen(w); return (size_t)(end - l) > k && !memcmp(l, w, k) && l[k] == ' '; }
int cal_parse(Er *e, Cal *c, const char *s, i64 n) {
    const char *end = s + n; int line = 1, rl = 0, stage = 0; i64 since = -1000000; Buf b = {0}; char q[80];
    while (s <= end) {
        const char *l = s, *p, *w; i64 k, d, d2;
        while (l < end && *l != '\n') l++;
        p = s; w = word(&p, l, &k);
        if (!w || *w == '#') { if (stage && buf_add(e, &b, "\n", 1)) goto out; }
        else if (!stage) {
            const char *t;
            if (!starts(w, l, "calendar") || !(t = word(&p, l, &k)) || memchr(t, '/', (size_t)k)) { ws_fail(e, "line %d: calendar NAME comes first", line); goto out; }
            while (l > t && (l[-1] == ' ' || l[-1] == '\r')) l--;
            if (!(c->name = copy(e, t, l - t))) goto out;
            while (l < end && *l != '\n') l++;
            stage = 1; rl = line + 1;
        } else if (starts(w, l, "since") || starts(w, l, "holiday") || starts(w, l, "moved")) {
            int kind = *w;
            w = word(&p, l, &k);
            if (!w || !day_parse(w, k, &d)) { ws_fail(e, "line %d: %s is not a day", line, ws_quote(q, w ? w : "", w ? k : 0)); goto out; }
            if (stage == 1) { if (cal_rule(e, c, b.s ? b.s : "", b.n, since, rl)) goto out; b.n = 0; stage = 2; }
            if (kind == 's') { if (c->nh || c->nm) { ws_fail(e, "line %d: since after the days", line); goto out; } since = d; stage = 1; rl = line + 1; }
            else if (kind == 'h') {
                const char *t = p, *u = l;
                while (t < u && *t == ' ') t++;
                while (u > t && (u[-1] == ' ' || u[-1] == '\r')) u--;
                if (cal_day(e, c, 0, d, 0, t, u - t)) goto out;
            } else {
                w = word(&p, l, &k);
                if (!w || !day_parse(w, k, &d2)) { ws_fail(e, "line %d: %s is not a day", line, ws_quote(q, w ? w : "", w ? k : 0)); goto out; }
                if (cal_day(e, c, 1, d, d2, NULL, 0)) goto out;
            }
        } else if (stage == 2) { ws_fail(e, "line %d: %s after the days", line, ws_quote(q, w, k)); goto out; }
        else if (buf_add(e, &b, s, l - s) || buf_add(e, &b, "\n", 1)) goto out;
        line++; s = l + 1;
    }
    if (!stage) ws_fail(e, "line 1: calendar NAME comes first");
    if (stage == 1) cal_rule(e, c, b.s ? b.s : "", b.n, since, rl);
    cal_sort(c);
out:
    ws_free(b.s);
    return e->rc;
}
static int rule_text(Er *e, const char *s, Buf *b) {
    while (*s) {
        const char *l = s, *u;
        while (*l && *l != '\n' && *l != ';') l++;
        while (s < l && isspace((unsigned char)*s)) s++;
        u = l;
        while (u > s && isspace((unsigned char)u[-1])) u--;
        if (u > s && !(ws_stage >= 8 && starts(s, u, "round")) && (buf_add(e, b, s, u - s) || buf_add(e, b, "\n", 1))) return e->rc;
        s = *l ? l + 1 : l;
    }
    return e->rc;
}
int cal_text(Er *e, const Cal *c, Buf *b) {
    int i; char x[16], y[16];
    buf_add(e, b, "calendar ", 9); buf_add(e, b, c->name, (i64)strlen(c->name)); buf_add(e, b, "\n", 1);
    for (i = 0; i < c->nr; i++) { if (c->r[i].since > -1000000) buf_fmt(e, b, "since %s\n", day_text(c->r[i].since, x)); rule_text(e, c->r[i].text, b); }
    for (i = 0; i < c->nh; i++) { buf_fmt(e, b, "holiday %s ", day_text(c->h[i].day, x)); buf_add(e, b, c->h[i].title, (i64)strlen(c->h[i].title)); buf_add(e, b, "\n", 1); }
    for (i = 0; i < c->nm; i++) buf_fmt(e, b, "moved %s %s\n", day_text(c->m[i].day, x), day_text(c->m[i].worked, y));
    return e->rc;
}

/* ---- calendars ---- */
static int isday(const Day *v, int n, i64 day) { int a = 0, b = n; while (a < b) { int m = (a + b) / 2; if (v[m].day < day) a = m + 1; else b = m; } return a < n && v[a].day == day; }
int cal_starts(const Cal *c, i64 day, Piece *out, int cap) {
    const Rule *r = NULL; int i, j, n = 0, k; i64 src = day, top = -1;
    for (i = 0; i < c->nr && c->r[i].since <= day; i++) r = &c->r[i];
    if (!r || isday(c->h, c->nh, day) || isday(c->m, c->nm, day)) return 0;
    for (i = 0; i < c->nm; i++) if (c->m[i].worked == day) { src = c->m[i].day; break; }
    k = r->cycle ? (int)(((src - r->day1) % r->cycle + r->cycle) % r->cycle) : weekday(src);
    for (i = 0; i < r->n; i++) if (r->v[i].on[k] && n < cap) {
        Piece p; memset(&p, 0, sizeof p);
        p.a = day * DAY + r->v[i].a * 60; p.b = day * DAY + r->v[i].b * 60; p.round = r->round; strcpy(p.name, r->v[i].name);
        if (p.a > top) top = p.a;
        for (j = n++; j > 0 && out[j - 1].a > p.a; j--) out[j] = out[j - 1];
        out[j] = p;
    }
    if (r->eve && isday(c->h, c->nh, day + 1)) for (i = 0; i < n;) {
        if (out[i].a == top) { out[i].b -= r->eve * 60; if (out[i].b <= out[i].a) { memmove(out + i, out + i + 1, (size_t)(n - i - 1) * sizeof *out); n--; continue; } }
        i++;
    }
    if (c->shift[0]) { for (i = j = 0; i < n; i++) if (!strcmp(out[i].name, c->shift)) out[j++] = out[i]; n = j; }
    return n;
}
void walk_start(Walk *w, const Cal *c, i64 from, i64 to) {
    w->c = c; w->from = from; w->to = to; w->day = fdiv(from, DAY) - 1; w->stopday = fdiv(to, DAY); w->n = w->i = w->have = 0;
}
int walk_next(Walk *w, Piece *p) {
    for (;;) {
        while (w->i == w->n && w->day <= w->stopday) { w->n = cal_starts(w->c, w->day++, w->q, 256); w->i = 0; }
        if (w->i < w->n) {
            Piece x = w->q[w->i++];
            if (ws_midnight && isday(w->c->h, w->c->nh, fdiv(x.b - 1, DAY)) && fdiv(x.a, DAY) < fdiv(x.b - 1, DAY)) x.b = fdiv(x.b - 1, DAY) * DAY;
            if (x.b <= w->from || x.a >= w->to) { if (x.a >= w->to) { w->i = w->n = 0; w->day = w->stopday + 1; } continue; }
            if (x.a < w->from) x.a = w->from;
            if (x.b > w->to) x.b = w->to;
            if (!w->have) { w->hold = x; w->have = 1; continue; }
            if (x.a <= w->hold.b) { if (x.b > w->hold.b) w->hold.b = x.b; continue; }
            *p = w->hold; w->hold = x;
            return 1;
        }
        if (!w->have) return 0;
        *p = w->hold; w->have = 0;
        return 1;
    }
}
i64 ws_round(i64 sec, int r) { i64 m = sec / 60, k; if (!r) return sec; k = m / r * r; if ((m % r) * 2 >= r) k += r; return k * 60; }
i64 cal_work(const Cal *c, i64 from, i64 to, int rounded) {
    Walk w; Piece p; i64 t = 0;
    walk_start(&w, c, from, to);
    while (walk_next(&w, &p)) t += rounded ? ws_round(p.b - p.a, p.round) : p.b - p.a;
    return t;
}
int cal_after(const Cal *c, i64 from, i64 sec, i64 *t) {
    Walk w; Piece p; int y, m, d; i64 end;
    if (!sec) { *t = from; return 1; }
    day_split(fdiv(from, DAY), &y, &m, &d);
    if (m == 2 && d == 29) { m = 3; d = 1; }
    end = day_of(y + 20, m, d) * DAY + (from - fdiv(from, DAY) * DAY);
    walk_start(&w, c, from, end);
    while (walk_next(&w, &p)) { if (p.b - p.a >= sec) { *t = p.a + sec; return 1; } sec -= p.b - p.a; }
    return 0;
}

/* ---- wall and telephones ---- */
int month_parse(const char *s, i64 n, int *y, int *m) { if (n != 7 || s[4] != '-') return 0; *y = num(s, 4); *m = num(s + 5, 2); return *y >= 1900 && *y <= 2199 && *m >= 1 && *m <= 12; }
static void trim(Buf *b) { while (b->n && b->s[b->n - 1] == ' ') b->n--; }
int cal_wall(Er *e, const Cal *c, int y, int m, int uz, Buf *b) {
    static const char *EN[] = {"January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"},
                      *UZ[] = {"Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun", "Iyul", "Avgust", "Sentabr", "Oktabr", "Noyabr", "Dekabr"}, *UD[] = {"Du", "Se", "Cho", "Pa", "Ju", "Sha", "Yak"};
    i64 d1 = day_of(y, m, 1), d2 = m == 12 ? day_of(y + 1, 1, 1) : day_of(y, m + 1, 1), d, w; char t[64]; int i, any = 0;
    sprintf(t, "%s %d", (uz ? UZ : EN)[m - 1], y);
    buf_fmt(e, b, "%*s%s\n", (49 - (int)strlen(t)) / 2, "", t);
    for (i = 0; i < 7; i++) buf_fmt(e, b, "%6s%s", uz ? UD[i] : DN[i], i < 6 ? " " : "\n");
    for (w = d1 - weekday(d1); w < d2; w += 7) {
        for (i = 0; i < 7; i++) {
            char mk = ' '; int k;
            d = w + i;
            if (d < d1 || d >= d2) { buf_fmt(e, b, "%7s", ""); continue; }
            for (k = 0; k < c->nm; k++) if (c->m[k].worked == d) mk = '+';
            if (isday(c->m, c->nm, d)) mk = '-';
            if (isday(c->h, c->nh, d)) mk = '*';
            buf_fmt(e, b, "%6d%c", (int)(d - d1 + 1), mk);
        }
        if (e->rc) return e->rc;
        trim(b); buf_add(e, b, "\n", 1);
        for (i = 0; i < 7; i++) {
            Piece p[256]; int n, k, u = 0; char s[8] = "";
            d = w + i;
            n = d < d1 || d >= d2 ? 0 : cal_starts(c, d, p, 256);
            {
                char all[256]; int z, a = 0;
                for (k = 0; k < n; k++) all[a++] = p[k].name[0] ? p[k].name[0] : 'x';
                for (k = 1; k < a; k++) for (z = k; z > 0 && all[z] < all[z - 1]; z--) { char q = all[z]; all[z] = all[z - 1]; all[z - 1] = q; }
                for (k = 0; k < a && u < 6; k++) if ((!k || all[k] != 'x' || all[k - 1] != 'x')) s[u++] = all[k];
                s[u] = 0;
            }
            buf_fmt(e, b, "%6s ", s);
        }
        if (e->rc) return e->rc;
        trim(b); buf_add(e, b, "\n", 1);
    }
    for (i = 0; i < c->nh; i++) if (c->h[i].day >= d1 && c->h[i].day < d2) {
        if (!any++) buf_add(e, b, "\n", 1);
        buf_fmt(e, b, "%d ", (int)(c->h[i].day - d1 + 1));
        buf_add(e, b, c->h[i].title, (i64)strlen(c->h[i].title)); buf_add(e, b, "\n", 1);
    }
    return e->rc;
}
static int ics_line(Er *e, Buf *b, const char *k, const char *v, int esc) {
    Buf t = {0}; i64 i = 0; int lim = 75;
    buf_add(e, &t, k, (i64)strlen(k));
    for (; *v; v++) {
        if (esc && (*v == ',' || *v == ';' || *v == '\\')) buf_add(e, &t, "\\", 1);
        if (esc && *v == '\n') buf_add(e, &t, "\\n", 2); else buf_add(e, &t, v, 1);
    }
    while (!e->rc && i < t.n) {
        i64 n = t.n - i;
        if (n > lim) { n = lim; while (((unsigned char)t.s[i + n] & 0xC0) == 0x80) n--; }
        buf_add(e, b, t.s + i, n); buf_add(e, b, "\r\n", 2);
        i += n; lim = 74;
        if (i < t.n) buf_add(e, b, " ", 1);
    }
    ws_free(t.s);
    return e->rc;
}
static char *stamp(i64 t, char out[24]) { int y, m, d; i64 k = fdiv(t, DAY); int r = (int)(t - k * DAY); day_split(k, &y, &m, &d); sprintf(out, "%04d%02d%02dT%02d%02d%02d", y, m, d, r / 3600, r / 60 % 60, r % 60); return out; }
int cal_ics(Er *e, const Cal *c, i64 from, i64 to, Buf *b) {
    i64 d; int i, j; char x[24], t[128]; unsigned h = 2166136261u; const char *s;
    for (s = c->name; *s; s++) h = (h ^ (unsigned char)*s) * 16777619u;
    buf_add(e, b, "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//workspan//EN\r\n", 54);
    for (d = fdiv(from, DAY); d <= fdiv(to - 1, DAY) && !e->rc; d++) {
        Piece p[256]; int n = cal_starts(c, d, p, 256);
        for (i = 0; i < c->nh; i++) if (c->h[i].day == d && d * DAY >= from) {
            stamp(d * DAY, x);
            buf_fmt(e, b, "BEGIN:VEVENT\r\nUID:%08x-%.8s-day@workspan\r\nDTSTAMP:%sZ\r\nDTSTART;VALUE=DATE:%.8s\r\n", h, x, x, x);
            ics_line(e, b, "SUMMARY:", c->h[i].title, 1);
            buf_add(e, b, "END:VEVENT\r\n", 12);
        }
        for (i = 1; i < n; i++) for (j = i; j > 0 && p[j].a == p[j - 1].a && strcmp(p[j].name, p[j - 1].name) < 0; j--) { Piece q = p[j]; p[j] = p[j - 1]; p[j - 1] = q; }
        for (i = 0; i < n; i++) if (p[i].a >= from && p[i].a < to) {
            Buf nm = {0}; char y[24];
            stamp(p[i].a, x); stamp(p[i].b, y);
            buf_fmt(e, b, "BEGIN:VEVENT\r\nUID:%08x-%s-%s%d@workspan\r\nDTSTAMP:%sZ\r\nDTSTART:%s\r\nDTEND:%s\r\n", h, x, p[i].name, i, x, x, y);
            buf_add(e, &nm, c->name, (i64)strlen(c->name));
            if (p[i].name[0]) { sprintf(t, " %s", p[i].name); buf_add(e, &nm, t, (i64)strlen(t)); }
            if (!e->rc) ics_line(e, b, "SUMMARY:", nm.s, 1);
            ws_free(nm.s);
            buf_add(e, b, "END:VEVENT\r\n", 12);
        }
    }
    buf_add(e, b, "END:VCALENDAR\r\n", 15);
    return e->rc;
}

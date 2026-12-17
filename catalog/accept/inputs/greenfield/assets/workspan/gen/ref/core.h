/* workspan reference, the part without SQLite: time, sets of spans, calendars. All times are seconds since 1970-01-01 00:00 local. */
#ifndef WS_CORE_H
#define WS_CORE_H
#include <stddef.h>
typedef long long i64;
enum { WS_OK, WS_ERR, WS_NOMEM };
typedef struct { int rc; char err[512]; } Er;
extern void *(*ws_re)(void *, size_t);
extern void (*ws_free)(void *);
extern int ws_stage, ws_midnight;
typedef struct { i64 a, b; } Span;
typedef struct { Span *v; i64 n, cap; } Set;
typedef struct { char *s; i64 n, cap; } Buf;
int ws_fail(Er *e, const char *fmt, ...);
int buf_add(Er *e, Buf *b, const char *s, i64 n);
int buf_fmt(Er *e, Buf *b, const char *fmt, ...);
char *ws_quote(char out[80], const char *s, i64 n);                 /* "text", at most 60 bytes of it */
int time_parse(Er *e, const char *s, i64 n, i64 *t);
int day_parse(const char *s, i64 n, i64 *day);
char *time_text(i64 t, char out[24]);
char *day_text(i64 day, char out[16]);
int set_add(Er *e, Set *s, i64 a, i64 b);
void set_tidy(Set *s);
void set_free(Set *s);
int set_parse(Er *e, const char *s, i64 n, Set *out);
int set_text(Er *e, const Set *s, Buf *b);
int set_and(Er *e, const Set *a, const Set *b, Set *out);
int set_minus(Er *e, const Set *a, const Set *b, Set *out);
i64 set_len(const Set *s);

typedef struct { unsigned char on[100]; char name[16]; int a, b; } Stretch;        /* minutes; b may be up to 2880 */
typedef struct { Stretch *v; int n, cap, round, eve, cycle, gone; i64 day1, since; char *text; } Rule;
typedef struct { i64 day, worked; char *title; } Day;
typedef struct { Rule *r; int nr, capr; Day *h; int nh, caph; Day *m; int nm, capm; char shift[16]; char *name; } Cal;
int rule_parse(Er *e, const char *s, i64 n, Rule *r, int line0);
int cal_rule(Er *e, Cal *c, const char *s, i64 n, i64 since, int line0);
int cal_day(Er *e, Cal *c, int moved, i64 day, i64 worked, const char *title, i64 n);
void cal_sort(Cal *c);
int cal_shift(Er *e, Cal *c, const char *name, const char *shift);
void cal_free(Cal *c);
int cal_parse(Er *e, Cal *c, const char *s, i64 n);                 /* a calendar file */
int cal_text(Er *e, const Cal *c, Buf *b);
typedef struct { i64 a, b; char name[16]; int round; } Piece;
int cal_starts(const Cal *c, i64 day, Piece *out, int cap);         /* stretches that start on that day, by start */
typedef struct { const Cal *c; i64 day, from, to, stopday; Piece q[256]; int n, i; Piece hold; int have; } Walk;
void walk_start(Walk *w, const Cal *c, i64 from, i64 to);
int walk_next(Walk *w, Piece *p);                                   /* the next stretch of work, joined and cut */
i64 ws_round(i64 sec, int round);
i64 cal_work(const Cal *c, i64 from, i64 to, int rounded);          /* seconds */
int cal_after(const Cal *c, i64 from, i64 sec, i64 *t);
int cal_wall(Er *e, const Cal *c, int year, int month, int uz, Buf *b);
int cal_ics(Er *e, const Cal *c, i64 from, i64 to, Buf *b);
int month_parse(const char *s, i64 n, int *y, int *m);
i64 day_of(int y, int m, int d);
void day_split(i64 day, int *y, int *m, int *d);
#endif

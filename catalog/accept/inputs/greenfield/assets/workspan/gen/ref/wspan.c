/* wspan FILE.cal minutes|after|spans|wall ... : the library without SQLite */
#include "core.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void *re_(void *p, size_t n) { return realloc(p, n); }
static int bad(Er *e) { fprintf(stderr, "%s\n", e->rc == WS_NOMEM ? "out of memory" : e->err); return 1; }
int main(int argc, char **v) {
    Er e = {0}; Buf b = {0}; Cal c = {0}; FILE *f = NULL; char path[4096], x[24], y[24], t[4096], *sh, q[80]; size_t n; i64 from, to; int i;
    const char *st = getenv("REF_STAGE");
    ws_re = re_; ws_free = free;
    if (st) ws_stage = atoi(st);
    if (argc < 4) { fprintf(stderr, "wspan FILE.cal minutes FROM TO | after FROM MINUTES | spans FROM TO%s\n", ws_stage >= 10 ? " | wall MONTH [uz]" : ""); return 1; }
    snprintf(path, sizeof path, "%s", v[1]);
    sh = NULL;
    if (!(f = fopen(path, "rb")) && (sh = strrchr(path, '/'))) { *sh++ = 0; f = fopen(path, "rb"); }
    if (!f) { fprintf(stderr, "%s: cannot be read\n", v[1]); return 1; }
    while ((n = fread(t, 1, sizeof t, f)) > 0) buf_add(&e, &b, t, (i64)n);
    fclose(f);
    if (e.rc || cal_parse(&e, &c, b.s ? b.s : "", b.n) || (sh && cal_shift(&e, &c, c.name, sh))) return bad(&e);
    if (!strcmp(v[2], "wall") && ws_stage >= 10) {
        int yy, m; Buf o = {0};
        if (!month_parse(v[3], (i64)strlen(v[3]), &yy, &m)) ws_fail(&e, "%s is not a month", ws_quote(q, v[3], (i64)strlen(v[3])));
        else if (argc > 4 && strcmp(v[4], "uz")) ws_fail(&e, "no language %s", ws_quote(q, v[4], (i64)strlen(v[4])));
        if (e.rc || cal_wall(&e, &c, yy, m, argc > 4, &o)) return bad(&e);
        fwrite(o.s, 1, (size_t)o.n, stdout); free(o.s);
    } else if (argc < 5 || time_parse(&e, v[3], (i64)strlen(v[3]), &from)) return argc < 5 ? 1 : bad(&e);
    else if (!strcmp(v[2], "after")) {
        double m = atof(v[4]); i64 s = (i64)(m * 60 + .5);
        if (m < 0) { ws_fail(&e, "%g minutes", m); return bad(&e); }
        puts(cal_after(&c, from, s, &to) ? time_text(to, x) : "never");
    } else {
        Walk w; Piece p;
        if (time_parse(&e, v[4], (i64)strlen(v[4]), &to)) return bad(&e);
        if (from > to) { ws_fail(&e, "%s is not before %s", time_text(from, x), time_text(to, y)); return bad(&e); }
        if (!strcmp(v[2], "minutes")) { i64 s = cal_work(&c, from, to, ws_stage < 8); if (s % 60) printf("%.15g\n", (double)s / 60); else printf("%lld\n", s / 60); }
        else if (!strcmp(v[2], "spans")) { walk_start(&w, &c, from, to); while (walk_next(&w, &p)) { printf("%s/%s ", time_text(p.a, x), time_text(p.b, y)); if ((p.b - p.a) % 60) printf("%.15g\n", (double)(p.b - p.a) / 60); else printf("%lld\n", (p.b - p.a) / 60); } }
        else { fprintf(stderr, "wspan: %s?\n", v[2]); return 1; }
    }
    for (i = 0; i < 0; i++) ;
    cal_free(&c); free(b.s);
    return 0;
}

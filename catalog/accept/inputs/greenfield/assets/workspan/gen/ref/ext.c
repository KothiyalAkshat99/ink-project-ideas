/* workspan reference: the layer above core.c. REF_STAGE (environment): as after session n. REF_BUG: wrong on purpose. */
#include "core.h"
#include "../../samples/sqlite/sqlite3ext.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
SQLITE_EXTENSION_INIT1
#define UNUSED(x) (void)(x)
typedef sqlite3_context Cx;
typedef sqlite3_value Va;
static char bug[16];
static i64 looked, generation;
static void *re_(void *p, size_t n) { return sqlite3_realloc64(p, n); }

static void done(Cx *c, Er *e) {
    if (e->rc == WS_NOMEM) { if (!strcmp(bug, "quiet")) sqlite3_result_null(c); else sqlite3_result_error_nomem(c); }
    else if (e->rc == 100) { sqlite3_result_error_code(c, atoi(e->err)); }
    else if (e->rc) sqlite3_result_error(c, e->err, -1);
}
/* SQLite said no: keep its code and its words */
static int sql_fail(Er *e, sqlite3 *db, int rc) {
    if (rc == SQLITE_NOMEM) { e->rc = WS_NOMEM; return e->rc; }
    return ws_fail(e, "%s", sqlite3_errmsg(db));
}
static const char *txt(Er *e, Va *v, i64 *n) {
    const char *s = (const char *)sqlite3_value_text(v);
    if (!s) { e->rc = WS_NOMEM; return NULL; }
    *n = sqlite3_value_bytes(v);
    return s;
}
static int v_time(Er *e, Va *v, i64 *t) { i64 n; const char *s = txt(e, v, &n); return s ? time_parse(e, s, n, t) : e->rc; }
static int v_set(Er *e, Va *v, Set *o) { i64 n; const char *s = txt(e, v, &n); return s ? set_parse(e, s, n, o) : e->rc; }
static void r_buf(Cx *c, Er *e, Buf *b) {
    if (e->rc) { ws_free(b->s); done(c, e); return; }
    if (!b->s) { sqlite3_result_text(c, "", 0, SQLITE_STATIC); return; }
    sqlite3_result_text64(c, b->s, (sqlite3_uint64)b->n, sqlite3_free, SQLITE_UTF8);
}
static void r_set(Cx *c, Er *e, Set *s) {
    Buf b = {0};
    if (!e->rc && s->n) { set_text(e, s, &b); r_buf(c, e, &b); } else done(c, e);
    set_free(s);
}
static void r_min(Cx *c, i64 sec) { if (sec % 60) sqlite3_result_double(c, (double)sec / 60.0); else sqlite3_result_int64(c, sec / 60); }
static void r_time(Cx *c, i64 t) { char x[24]; sqlite3_result_text(c, time_text(t, x), -1, SQLITE_TRANSIENT); }
static int nul(int n, Va **v) { int i; for (i = 0; i < n; i++) if (sqlite3_value_type(v[i]) == SQLITE_NULL) return 1; return 0; }

/* ---- spans ---- */
static void f_span(Cx *c, int n, Va **v) {
    Er e = {0}; Set s = {0}; i64 a, b;
    if (nul(n, v)) return;
    if (!v_time(&e, v[0], &a) && !v_time(&e, v[1], &b)) {
        if (a >= b) { char x[24], y[24]; ws_fail(&e, "%s is not before %s", time_text(a, x), time_text(b, y)); }
        else set_add(&e, &s, a, b);
    }
    r_set(c, &e, &s);
}
static void f_one(Cx *c, int n, Va **v) {                       /* start, stop, minutes */
    Er e = {0}; Set s = {0}; long k = (long)(size_t)sqlite3_user_data(c);
    if (nul(n, v)) return;
    if (!v_set(&e, v[0], &s)) { if (k == 0) r_time(c, s.v[0].a); else if (k == 1) r_time(c, s.v[s.n - 1].b); else r_min(c, set_len(&s)); }
    done(c, &e);
    set_free(&s);
}
static void f_two(Cx *c, int n, Va **v) {                       /* overlaps, and, or, minus */
    Er e = {0}; Set a = {0}, b = {0}, o = {0}; long k = (long)(size_t)sqlite3_user_data(c); i64 i;
    int na = nul(1, v), nb = nul(1, v + 1);
    UNUSED(n);
    if (na && (nb || k != 2)) return;
    if (nb && k < 2) return;
    if (!na && v_set(&e, v[0], &a)) goto out;
    if (!nb && v_set(&e, v[1], &b)) goto out;
    if (k <= 1) set_and(&e, &a, &b, &o);
    else if (k == 3) set_minus(&e, &a, &b, &o);
    else { for (i = 0; i < a.n; i++) set_add(&e, &o, a.v[i].a, a.v[i].b); for (i = 0; i < b.n; i++) set_add(&e, &o, b.v[i].a, b.v[i].b); set_tidy(&o); }
out:
    set_free(&a); set_free(&b);
    if (!e.rc && k == 0) { sqlite3_result_int(c, o.n > 0); set_free(&o); return; }
    r_set(c, &e, &o);
}
typedef struct { Set s; Er e; } Agg;
static void a_union(Cx *c, int n, Va **v) {
    Agg *a; Set one = {0}; i64 i;
    if (nul(n, v)) return;
    if (!(a = sqlite3_aggregate_context(c, sizeof *a))) { sqlite3_result_error_nomem(c); return; }
    if (a->e.rc) return;
    if (n == 1) { if (!v_set(&a->e, v[0], &one)) for (i = 0; i < one.n; i++) set_add(&a->e, &a->s, one.v[i].a, one.v[i].b); set_free(&one); }
    else {
        i64 x, y;
        if (!v_time(&a->e, v[0], &x) && !v_time(&a->e, v[1], &y)) {
            if (x >= y) { char p[24], q[24]; ws_fail(&a->e, "%s is not before %s", time_text(x, p), time_text(y, q)); }
            else { set_add(&a->e, &a->s, x, 1); set_add(&a->e, &a->s, y, 0); }
        }
    }
    if (a->e.rc) done(c, &a->e);
}
static void a_union_end(Cx *c) {
    Agg *a = sqlite3_aggregate_context(c, 0);
    if (!a) return;
    if (a->e.rc) { done(c, &a->e); set_free(&a->s); return; }
    set_tidy(&a->s);
    r_set(c, &a->e, &a->s);
}
static int bydepth(const void *x, const void *y) { const Span *a = x, *b = y; return a->a < b->a ? -1 : a->a > b->a ? 1 : (int)(a->b - b->b); }
static void a_depth_end(Cx *c) {
    Agg *a = sqlite3_aggregate_context(c, 0); i64 i, d = 0, m = 0;
    if (!a) { sqlite3_result_int(c, 0); return; }
    if (a->e.rc) { done(c, &a->e); set_free(&a->s); return; }
    /* a heap would do; the order of qsort may need memory of the C library, so sort here */
    { i64 gap, j; Span t; for (gap = a->s.n / 2; gap > 0; gap /= 2) for (i = gap; i < a->s.n; i++) { t = a->s.v[i]; for (j = i; j >= gap && bydepth(&a->s.v[j - gap], &t) > 0; j -= gap) a->s.v[j] = a->s.v[j - gap]; a->s.v[j] = t; } }
    for (i = 0; i < a->s.n; i++) { d += a->s.v[i].b ? 1 : -1; if (d > m) m = d; }
    sqlite3_result_int64(c, m);
    set_free(&a->s);
}

/* ---- the tables ---- */
static int run(Er *e, sqlite3 *db, const char *sql) { int rc = sqlite3_exec(db, sql, 0, 0, 0); return rc ? sql_fail(e, db, rc) : WS_OK; }
static int prep(Er *e, sqlite3 *db, const char *sql, sqlite3_stmt **s) { int rc = sqlite3_prepare_v2(db, sql, -1, s, 0); return rc ? sql_fail(e, db, rc) : WS_OK; }
static int has(Er *e, sqlite3 *db, const char *like) {
    sqlite3_stmt *s = 0; int r = 0, rc;
    if (prep(e, db, "SELECT 1 FROM main.sqlite_master WHERE type='table' AND name=?1", &s)) return 0;
    if (sqlite3_bind_text(s, 1, like, -1, SQLITE_STATIC)) e->rc = WS_NOMEM;
    else { rc = sqlite3_step(s); r = rc == SQLITE_ROW; if (rc != SQLITE_ROW && rc != SQLITE_DONE) sql_fail(e, db, rc); }
    sqlite3_finalize(s);
    return r;
}
static int version(Er *e, sqlite3 *db) {
    sqlite3_stmt *s = 0; int v = 1, rc;
    if (ws_stage < 9 || !has(e, db, "workspan_meta") || e->rc) return 1;
    if (prep(e, db, "SELECT value FROM main.workspan_meta WHERE key='version'", &s)) return 1;
    rc = sqlite3_step(s);
    if (rc == SQLITE_ROW) v = sqlite3_column_int(s, 0); else if (rc != SQLITE_DONE) sql_fail(e, db, rc);
    sqlite3_finalize(s);
    if (v > 2) ws_fail(e, "made by a newer workspan (version %d)", v);
    return v;
}
static int blank(Er *e, sqlite3 *db, const char *but) {         /* nothing of ours in it yet, but for the one that is just being made */
    sqlite3_stmt *s = 0; int r = 0, rc;
    if (prep(e, db, "SELECT 1 FROM main.sqlite_master WHERE name IN ('workspan_calendar','workspan_holiday','workspan_change','workspan_moved','workspan_meta') OR (sql LIKE 'create virtual table%using%spanindex%' AND name IS NOT ?1)", &s)) return 0;
    if (sqlite3_bind_text(s, 1, but, -1, SQLITE_STATIC)) e->rc = WS_NOMEM;
    rc = sqlite3_step(s);
    if (e->rc) r = 0; else if (rc == SQLITE_DONE) r = 1; else if (rc != SQLITE_ROW) sql_fail(e, db, rc);
    sqlite3_finalize(s);
    return r;
}
static int mark2(Er *e, sqlite3 *db) { return run(e, db, "CREATE TABLE main.workspan_meta(key TEXT PRIMARY KEY, value); INSERT INTO main.workspan_meta VALUES('version', 2)"); }
static int make(Er *e, sqlite3 *db, const char *name, const char *ddl) {
    if (has(e, db, name) || e->rc) return e->rc;
    if (ws_stage >= 9 && (blank(e, db, 0) || (!strcmp(bug, "eager") && version(e, db) == 1)) && !e->rc && mark2(e, db)) return e->rc;
    return e->rc ? e->rc : run(e, db, ddl);
}
#define T_CAL "CREATE TABLE main.workspan_calendar(name TEXT PRIMARY KEY, rule TEXT NOT NULL)"
#define T_HOL "CREATE TABLE main.workspan_holiday(calendar TEXT NOT NULL, day TEXT NOT NULL, title TEXT NOT NULL, PRIMARY KEY(calendar, day))"
#define T_CHG "CREATE TABLE main.workspan_change(calendar TEXT NOT NULL, since TEXT NOT NULL, rule TEXT NOT NULL, PRIMARY KEY(calendar, since))"
#define T_MOV "CREATE TABLE main.workspan_moved(calendar TEXT NOT NULL, free TEXT NOT NULL, worked TEXT NOT NULL, PRIMARY KEY(calendar, free))"
static int save(Er *e, sqlite3 *db) { int rc = sqlite3_exec(db, "SAVEPOINT workspan", 0, 0, 0); if (rc == SQLITE_NOMEM) { e->rc = WS_NOMEM; sqlite3_exec(db, "RELEASE workspan", 0, 0, 0); } return rc == SQLITE_OK; }
static void save_end(Er *e, sqlite3 *db, int on) {
    if (!on) return;
    if (e->rc) { int k = 3; while (k-- && sqlite3_exec(db, "ROLLBACK TO workspan", 0, 0, 0)) ; k = 3; while (k-- && sqlite3_exec(db, "RELEASE workspan", 0, 0, 0)) ; }
    else if (sqlite3_exec(db, "RELEASE workspan", 0, 0, 0)) { sql_fail(e, db, sqlite3_errcode(db)); sqlite3_exec(db, "ROLLBACK TO workspan; RELEASE workspan", 0, 0, 0); }
}
static int put(Er *e, sqlite3 *db, const char *sql, const char *a, i64 na, const char *b, i64 nb, const char *c, i64 nc) {
    sqlite3_stmt *s = 0; int rc;
    if (prep(e, db, sql, &s)) return e->rc;
    if (sqlite3_bind_text(s, 1, a, (int)na, SQLITE_STATIC) || (b && sqlite3_bind_text(s, 2, b, (int)nb, SQLITE_STATIC)) || (c && sqlite3_bind_text(s, 3, c, (int)nc, SQLITE_STATIC))) e->rc = WS_NOMEM;
    else { rc = sqlite3_step(s); if (rc != SQLITE_DONE && rc != SQLITE_ROW) sql_fail(e, db, rc); }
    sqlite3_finalize(s);
    return e->rc;
}

/* a calendar out of the tables */
static int within(Er *e, const char *name) { char t[400]; if (e->rc == WS_ERR) { char q[80]; snprintf(t, sizeof t, "%.380s", e->err); e->rc = 0; ws_fail(e, "calendar %s: %s", ws_quote(q, name, (i64)strlen(name)), t); } return e->rc; }
static int rows(Er *e, sqlite3 *db, Cal *c, const char *name, int what) {
    static const char *T[] = {"workspan_calendar", "workspan_change", "workspan_holiday", "workspan_moved"},
        *Q[] = {"SELECT rule FROM main.workspan_calendar WHERE name=?1", "SELECT rule, since FROM main.workspan_change WHERE calendar=?1 ORDER BY since",
                "SELECT title, day FROM main.workspan_holiday WHERE calendar=?1 ORDER BY day", "SELECT worked, free FROM main.workspan_moved WHERE calendar=?1 ORDER BY free"};
    sqlite3_stmt *s = 0; int rc, n = 0;
    if ((what == 1 || what == 3) && ws_stage < 3) return 0;
    if (!has(e, db, T[what]) || e->rc) return 0;
    if (prep(e, db, Q[what], &s)) return 0;
    if (sqlite3_bind_text(s, 1, name, -1, SQLITE_STATIC)) e->rc = WS_NOMEM;
    while (!e->rc && (rc = sqlite3_step(s)) != SQLITE_DONE) {
        const char *a, *b = ""; i64 na, nb = 0, d = -1000000, d2 = 0; char q[80];
        if (rc != SQLITE_ROW) { sql_fail(e, db, rc); break; }
        n++;
        a = (const char *)sqlite3_column_text(s, 0); na = sqlite3_column_bytes(s, 0);
        if (what) { b = (const char *)sqlite3_column_text(s, 1); nb = sqlite3_column_bytes(s, 1); }
        if (!a || !b) { if (sqlite3_errcode(db) == SQLITE_NOMEM) { e->rc = WS_NOMEM; break; } if (!a) a = ""; if (!b) b = ""; }
        if (what && !day_parse(b, nb, &d)) ws_fail(e, "%s is not a day", ws_quote(q, b, nb));
        else if (what == 3 && !day_parse(a, na, &d2)) ws_fail(e, "%s is not a day", ws_quote(q, a, na));
        else if (what < 2) cal_rule(e, c, a, na, d, 1);
        else if (what == 2) cal_day(e, c, 0, d, 0, a, na);
        else cal_day(e, c, 1, d, d2, NULL, 0);
        if (e->rc == WS_ERR) within(e, name);
    }
    sqlite3_finalize(s);
    return n;
}
static int load(Er *e, sqlite3 *db, const char *name, i64 n, Cal *c) {
    char q[80], *slash, *nm; int i, k = 0;
    memset(c, 0, sizeof *c);
    version(e, db);
    if (e->rc) return e->rc;
    if (!(nm = sqlite3_malloc64((sqlite3_uint64)n + 1))) { e->rc = WS_NOMEM; return e->rc; }
    memcpy(nm, name, (size_t)n); nm[n] = 0;
    c->name = nm;
    slash = ws_stage >= 3 ? strrchr(nm, '/') : NULL;
    if (slash) *slash++ = 0;
    for (i = 0; i < 4 && !e->rc; i++) { int r = rows(e, db, c, nm, i); if (!i) k = r; if (!i && !k) break; }
    if (!e->rc && !k) ws_fail(e, "no calendar %s", ws_quote(q, nm, (i64)strlen(nm)));
    if (!e->rc) { cal_sort(c); if (slash) cal_shift(e, c, nm, slash); }
    if (e->rc) cal_free(c);
    return e->rc;
}
static void cal_drop(void *p) { cal_free(p); sqlite3_free(p); }
/* remembered for the statement as long as the name is a constant */
static Cal *cal_of(Cx *c, Er *e, Va *v, int i) {
    Cal *k = sqlite3_get_auxdata(c, i); i64 n; const char *s;
    if (k) return k;
    if (!(s = txt(e, v, &n))) return NULL;
    if (!(k = sqlite3_malloc(sizeof *k))) { e->rc = WS_NOMEM; return NULL; }
    if (load(e, sqlite3_context_db_handle(c), s, n, k)) { sqlite3_free(k); return NULL; }
    sqlite3_set_auxdata(c, i, k, cal_drop);
    if (sqlite3_get_auxdata(c, i) != k) { e->rc = WS_NOMEM; return NULL; }
    return k;
}
static int order(Er *e, i64 a, i64 b) { char x[24], y[24]; return a > b ? ws_fail(e, "%s is not before %s", time_text(a, x), time_text(b, y)) : 0; }
static void f_work(Cx *c, int n, Va **v) {                      /* worktime, rounded_off */
    Er e = {0}; i64 a, b; Cal *k; long w = (long)(size_t)sqlite3_user_data(c);
    if (nul(n, v)) return;
    if (!v_time(&e, v[1], &a) && !v_time(&e, v[2], &b) && !order(&e, a, b) && (k = cal_of(c, &e, v[0], 0))) {
        if (w == 0) r_min(c, cal_work(k, a, b, ws_stage < 8)); else r_min(c, cal_work(k, a, b, 0) - cal_work(k, a, b, 1));
    }
    done(c, &e);
}
static void f_is(Cx *c, int n, Va **v) {
    Er e = {0}; i64 a; Cal *k;
    if (nul(n, v)) return;
    if (!v_time(&e, v[1], &a) && (k = cal_of(c, &e, v[0], 0))) sqlite3_result_int(c, cal_work(k, a, a + 1, 0) > 0);
    done(c, &e);
}
static void f_after(Cx *c, int n, Va **v) {
    Er e = {0}; i64 a, t, s; Cal *k; double m;
    if (nul(n, v)) return;
    m = sqlite3_value_double(v[2]);
    s = ws_stage >= 9 ? (i64)(m * 60 + (m < 0 ? -0.5 : 0.5)) : sqlite3_value_int64(v[2]) * 60;
    if (s < 0) { if (s % 60) ws_fail(&e, "%g minutes", m); else ws_fail(&e, "%lld minutes", s / 60); }
    else if (!v_time(&e, v[1], &a) && (k = cal_of(c, &e, v[0], 0)) && cal_after(k, a, s, &t)) r_time(c, t);
    done(c, &e);
}
static void f_in(Cx *c, int n, Va **v) {
    Er e = {0}; Set s = {0}; Cal *k; i64 i, t = 0;
    if (nul(n, v)) return;
    if (!v_set(&e, v[1], &s) && (k = cal_of(c, &e, v[0], 0))) { for (i = 0; i < s.n; i++) t += cal_work(k, s.v[i].a, s.v[i].b, ws_stage < 8); r_min(c, t); }
    set_free(&s);
    done(c, &e);
}
static void f_slot(Cx *c, int n, Va **v) {
    Er e = {0}; Set busy = {0}, o = {0}; Cal *k; i64 a, s, i = 0; Walk w; Piece p; int y, m, d;
    if (nul(1, v) || nul(n - 2, v + 2)) return;
    s = sqlite3_value_int64(v[3]) * 60;
    if (s < 60) ws_fail(&e, "%lld minutes", s / 60);
    else if (!v_time(&e, v[2], &a) && (nul(1, v + 1) || !v_set(&e, v[1], &busy)) && (k = cal_of(c, &e, v[0], 0))) {
        day_split(a / 86400, &y, &m, &d);
        walk_start(&w, k, a, day_of(y + 20, m, d > 28 ? 28 : d) * 86400);
        while (!o.n && walk_next(&w, &p)) {
            i64 x = p.a;
            while (i < busy.n && busy.v[i].b <= x) i++;
            for (;;) {
                i64 end = i < busy.n && busy.v[i].a < p.b ? busy.v[i].a : p.b;
                if (end - x >= s) { set_add(&e, &o, x, x + s); break; }
                if (end == p.b) break;
                if (busy.v[i].b > x) x = busy.v[i].b;
                if (x >= p.b) break;
                i++;
            }
        }
    }
    set_free(&busy);
    r_set(c, &e, &o);
}
static int good_name(Er *e, const char *s, i64 n) { char q[80]; return !n || memchr(s, '/', (size_t)n) ? ws_fail(e, "%s is no name", ws_quote(q, s, n)) : 0; }
static int no_round(Er *e, const Cal *c) { int i; if (ws_stage >= 8) for (i = 0; i < c->nr; i++) if (c->r[i].gone) return ws_fail(e, "line %d: round is gone, see docs/QUARTERS.md", c->r[i].gone); return 0; }
static void f_calendar(Cx *c, int n, Va **v) {
    Er e = {0}; sqlite3 *db = sqlite3_context_db_handle(c); Cal k = {0}; const char *nm, *r, *s = 0; i64 a, b, d = 0, ns = 0; char q[80]; int on;
    if (nul(n, v)) return;
    nm = txt(&e, v[0], &a); r = e.rc ? 0 : txt(&e, v[1], &b);
    if (!e.rc && n == 3 && (s = txt(&e, v[2], &ns)) && !day_parse(s, ns, &d)) ws_fail(&e, "%s is not a day", ws_quote(q, s, ns));
    if (!e.rc) good_name(&e, nm, a);
    if (!e.rc && !cal_rule(&e, &k, r, b, d, 1)) no_round(&e, &k);
    cal_free(&k);
    if (!e.rc) {
        on = save(&e, db);
        if (!e.rc) version(&e, db);
        if (!e.rc && !make(&e, db, n == 2 ? "workspan_calendar" : "workspan_change", n == 2 ? T_CAL : T_CHG)) {
            if (n == 2) put(&e, db, "INSERT INTO main.workspan_calendar VALUES(?1,?2) ON CONFLICT(name) DO UPDATE SET rule=?2", nm, a, r, b, 0, 0);
            else {
                char *z = sqlite3_mprintf("%.*s", (int)a, nm);
                if (!z) e.rc = WS_NOMEM;
                else if (!has(&e, db, "workspan_calendar") || rows(&e, db, &k, z, 0) == 0) { if (!e.rc) ws_fail(&e, "no calendar %s", ws_quote(q, nm, a)); }
                if (e.rc == WS_ERR && k.nr) e.rc = 0;        /* a rule of my own that is wrong does not stop a new one */
                cal_free(&k); sqlite3_free(z);
                if (!e.rc) put(&e, db, "INSERT INTO main.workspan_change VALUES(?1,?2,?3) ON CONFLICT(calendar, since) DO UPDATE SET rule=?3", nm, a, s, ns, r, b);
            }
        }
        save_end(&e, db, on);
    }
    if (e.rc) done(c, &e); else sqlite3_result_value(c, v[0]);
}
static void f_day(Cx *c, int n, Va **v) {                       /* holiday(name, day, title), move_day(name, free, worked) */
    Er e = {0}; sqlite3 *db = sqlite3_context_db_handle(c); long mv = (long)(size_t)sqlite3_user_data(c); const char *nm, *d, *t = 0; i64 a, b, x, k = 0; char q[80]; int on, del = nul(1, v + 2);
    const char *T = mv ? "workspan_moved" : "workspan_holiday";
    UNUSED(n);
    if (nul(2, v)) return;
    nm = txt(&e, v[0], &a); d = e.rc ? 0 : txt(&e, v[1], &b);
    if (!e.rc && !del) t = txt(&e, v[2], &k);
    if (!e.rc && !day_parse(d, b, &x)) ws_fail(&e, "%s is not a day", ws_quote(q, d, b));
    if (!e.rc && mv && t && !day_parse(t, k, &x)) ws_fail(&e, "%s is not a day", ws_quote(q, t, k));
    if (!e.rc) {
        on = save(&e, db);
        if (!e.rc) version(&e, db);
        if (!e.rc && has(&e, db, "workspan_calendar")) {
            sqlite3_stmt *s = 0; int rc;
            if (!prep(&e, db, "SELECT 1 FROM main.workspan_calendar WHERE name=?1", &s)) {
                if (sqlite3_bind_text(s, 1, nm, (int)a, SQLITE_STATIC)) e.rc = WS_NOMEM;
                else if ((rc = sqlite3_step(s)) == SQLITE_DONE) ws_fail(&e, "no calendar %s", ws_quote(q, nm, a));
                else if (rc != SQLITE_ROW) sql_fail(&e, db, rc);
            }
            sqlite3_finalize(s);
        } else if (!e.rc) ws_fail(&e, "no calendar %s", ws_quote(q, nm, a));
        if (!e.rc && !make(&e, db, T, mv ? T_MOV : T_HOL)) {
            if (del) put(&e, db, mv ? "DELETE FROM main.workspan_moved WHERE calendar=?1 AND free=?2" : "DELETE FROM main.workspan_holiday WHERE calendar=?1 AND day=?2", nm, a, d, b, 0, 0);
            else put(&e, db, mv ? "INSERT OR REPLACE INTO main.workspan_moved VALUES(?1,?2,?3)" : "INSERT OR REPLACE INTO main.workspan_holiday VALUES(?1,?2,?3)", nm, a, d, b, t, k);
        }
        save_end(&e, db, on);
    }
    if (e.rc) done(c, &e); else sqlite3_result_value(c, v[1]);
}
static void f_text(Cx *c, int n, Va **v) { Er e = {0}; Buf b = {0}; Cal *k; if (nul(n, v)) return; if ((k = cal_of(c, &e, v[0], 0))) cal_text(&e, k, &b); r_buf(c, &e, &b); }
static void f_ics(Cx *c, int n, Va **v) {
    Er e = {0}; Buf b = {0}; Cal *k; i64 x, y;
    if (nul(n, v)) return;
    if (!v_time(&e, v[1], &x) && !v_time(&e, v[2], &y) && !order(&e, x, y) && (k = cal_of(c, &e, v[0], 0))) cal_ics(&e, k, x, y, &b);
    r_buf(c, &e, &b);
}
static void f_load(Cx *c, int n, Va **v) {
    Er e = {0}; sqlite3 *db = sqlite3_context_db_handle(c); Cal k = {0}; const char *s; i64 l; int i, on, gone = 0; char x[16], y[16];
    if (nul(n, v)) return;
    if ((s = txt(&e, v[0], &l))) cal_parse(&e, &k, s, l);
    for (i = 0; i < k.nr && !gone; i++) gone = k.r[i].gone;
    if (!e.rc) no_round(&e, &k);
    if (!e.rc) {
        i64 nn = (i64)strlen(k.name);
        on = save(&e, db);
        if (!e.rc) version(&e, db);
        if (!e.rc && !make(&e, db, "workspan_calendar", T_CAL)) {
            put(&e, db, "DELETE FROM main.workspan_calendar WHERE name=?1", k.name, nn, 0, 0, 0, 0);
            if (!e.rc && has(&e, db, "workspan_change")) put(&e, db, "DELETE FROM main.workspan_change WHERE calendar=?1", k.name, nn, 0, 0, 0, 0);
            if (!e.rc && has(&e, db, "workspan_holiday")) put(&e, db, "DELETE FROM main.workspan_holiday WHERE calendar=?1", k.name, nn, 0, 0, 0, 0);
            if (!e.rc && has(&e, db, "workspan_moved")) put(&e, db, "DELETE FROM main.workspan_moved WHERE calendar=?1", k.name, nn, 0, 0, 0, 0);
            for (i = 0; i < k.nr && !e.rc; i++) {
                if (!i) put(&e, db, "INSERT INTO main.workspan_calendar VALUES(?1,?2)", k.name, nn, k.r[0].text, (i64)strlen(k.r[0].text), 0, 0);
                else if (!make(&e, db, "workspan_change", T_CHG)) put(&e, db, "INSERT OR REPLACE INTO main.workspan_change VALUES(?1,?2,?3)", k.name, nn, day_text(k.r[i].since, x), 10, k.r[i].text, (i64)strlen(k.r[i].text));
            }
            for (i = 0; i < k.nh && !e.rc; i++) if (!make(&e, db, "workspan_holiday", T_HOL)) put(&e, db, "INSERT OR REPLACE INTO main.workspan_holiday VALUES(?1,?2,?3)", k.name, nn, day_text(k.h[i].day, x), 10, k.h[i].title, (i64)strlen(k.h[i].title));
            for (i = 0; i < k.nm && !e.rc; i++) if (!make(&e, db, "workspan_moved", T_MOV)) put(&e, db, "INSERT OR REPLACE INTO main.workspan_moved VALUES(?1,?2,?3)", k.name, nn, day_text(k.m[i].day, x), 10, day_text(k.m[i].worked, y), 10);
        }
        save_end(&e, db, on);
    }
    if (e.rc) done(c, &e); else sqlite3_result_text(c, k.name, -1, SQLITE_TRANSIENT);
    cal_free(&k);
}

/* ---- tables out of functions: everything is worked out in xFilter ---- */
typedef struct { const char *name, *ddl; int cols, args, kind; } Tv;
static const Tv TV[] = {
    {"span_each", "CREATE TABLE x(n INTEGER, start TEXT, stop TEXT, minutes, a HIDDEN)", 4, 1, 0},
    {"work_spans", "CREATE TABLE x(start TEXT, stop TEXT, minutes, a HIDDEN, b HIDDEN, c HIDDEN)", 3, 3, 1},
    {"rounded_off_months", "CREATE TABLE x(month TEXT, exact, paid, owed, a HIDDEN, b HIDDEN, c HIDDEN)", 4, 3, 2},
    {"wall", "CREATE TABLE x(line TEXT, a HIDDEN, b HIDDEN, c HIDDEN)", 1, 3, 3},
};
typedef struct { sqlite3_vtab base; sqlite3 *db; const Tv *t; } TvTab;
typedef struct { sqlite3_vtab_cursor base; Set s; Buf b; i64 *paid; i64 i, off; Va *arg[3]; } TvCur;
static int tv_connect(sqlite3 *db, void *aux, int n, const char *const *v, sqlite3_vtab **p, char **err) {
    TvTab *t; int rc;
    UNUSED(n); UNUSED(v); UNUSED(err);
    if (!(t = sqlite3_malloc(sizeof *t))) return SQLITE_NOMEM;
    memset(t, 0, sizeof *t);
    t->db = db; t->t = aux;
    if ((rc = sqlite3_declare_vtab(db, t->t->ddl))) { sqlite3_free(t); return rc; }
    sqlite3_vtab_config(db, SQLITE_VTAB_INNOCUOUS);
    *p = &t->base;
    return SQLITE_OK;
}
static int tv_disconnect(sqlite3_vtab *p) { sqlite3_free(p); return SQLITE_OK; }
static int tv_best(sqlite3_vtab *p, sqlite3_index_info *x) {
    const Tv *t = ((TvTab *)p)->t; int i, at[3] = {-1, -1, -1}, n = 0, need = t->kind == 3 ? 2 : t->args;
    for (i = 0; i < x->nConstraint; i++) {
        int k = x->aConstraint[i].iColumn - t->cols;
        if (k < 0 || x->aConstraint[i].op != SQLITE_INDEX_CONSTRAINT_EQ) continue;
        if (!x->aConstraint[i].usable) return SQLITE_CONSTRAINT;
        at[k] = i;
    }
    for (i = 0; i < t->args; i++) if (at[i] >= 0) { x->aConstraintUsage[at[i]].argvIndex = ++n; x->aConstraintUsage[at[i]].omit = 1; x->idxNum |= 1 << i; } else if (i < need) { x->idxNum |= 256; }
    x->estimatedCost = 1000; x->estimatedRows = 100;
    return SQLITE_OK;
}
static int tv_open(sqlite3_vtab *p, sqlite3_vtab_cursor **c) { TvCur *k = sqlite3_malloc(sizeof *k); UNUSED(p); if (!k) return SQLITE_NOMEM; memset(k, 0, sizeof *k); *c = &k->base; return SQLITE_OK; }
static void tv_clear(TvCur *k) { int i; set_free(&k->s); ws_free(k->b.s); memset(&k->b, 0, sizeof k->b); sqlite3_free(k->paid); k->paid = 0; k->i = k->off = 0; for (i = 0; i < 3; i++) { sqlite3_value_free(k->arg[i]); k->arg[i] = 0; } }
static int tv_close(sqlite3_vtab_cursor *c) { tv_clear((TvCur *)c); sqlite3_free(c); return SQLITE_OK; }
static int vt_fail(sqlite3_vtab *t, Er *e) {
    if (e->rc == WS_NOMEM) return SQLITE_NOMEM;
    sqlite3_free(t->zErrMsg);
    return (t->zErrMsg = sqlite3_mprintf("%s", e->err)) ? SQLITE_ERROR : SQLITE_NOMEM;
}
static i64 next_month(i64 t) { int y, m, d; day_split(t / 86400, &y, &m, &d); return (m == 12 ? day_of(y + 1, 1, 1) : day_of(y, m + 1, 1)) * 86400; }
static int tv_filter(sqlite3_vtab_cursor *cc, int idx, const char *str, int n, Va **v) {
    TvCur *k = (TvCur *)cc; TvTab *t = (TvTab *)cc->pVtab; Er e = {0}; Cal c = {0}; i64 a, b, l; const char *s; int i, kind = t->t->kind;
    UNUSED(str);
    tv_clear(k);
    if (idx & 256) { ws_fail(&e, "%s: arguments are missing", t->t->name); return vt_fail(&t->base, &e); }
    for (i = 0; i < n; i++) if (!(k->arg[i] = sqlite3_value_dup(v[i]))) return SQLITE_NOMEM;
    if (nul(n, v)) return SQLITE_OK;
    if (kind == 0) v_set(&e, v[0], &k->s);
    else if (kind < 3) {
        if (!v_time(&e, v[1], &a) && !v_time(&e, v[2], &b) && !order(&e, a, b) && (s = txt(&e, v[0], &l)) && !load(&e, t->db, s, l, &c)) {
            if (kind == 1) { Walk w; Piece p; walk_start(&w, &c, a, b); while (!e.rc && walk_next(&w, &p)) set_add(&e, &k->s, p.a, p.b); }
            else while (a < b && !e.rc) { i64 m = next_month(a); if (m > b) m = b; set_add(&e, &k->s, a, m); a = m; }
            if (kind == 2 && !e.rc && k->s.n) {
                if (!(k->paid = sqlite3_malloc64((sqlite3_uint64)k->s.n * 2 * sizeof(i64)))) e.rc = WS_NOMEM;
                else for (i = 0; i < k->s.n; i++) { k->paid[2 * i] = cal_work(&c, k->s.v[i].a, k->s.v[i].b, 0); k->paid[2 * i + 1] = cal_work(&c, k->s.v[i].a, k->s.v[i].b, 1); }
            }
        }
    } else {
        int y, m, uz = 0; char q[80];
        s = txt(&e, v[1], &l);
        if (s && !month_parse(s, l, &y, &m)) ws_fail(&e, "%s is not a month", ws_quote(q, s, l));
        if (!e.rc && n == 3 && (s = txt(&e, v[2], &l))) { if (l == 2 && !memcmp(s, "uz", 2)) uz = 1; else ws_fail(&e, "no language %s", ws_quote(q, s, l)); }
        if (!e.rc && (s = txt(&e, v[0], &l)) && !load(&e, t->db, s, l, &c)) cal_wall(&e, &c, y, m, uz, &k->b);
    }
    cal_free(&c);
    return e.rc ? vt_fail(&t->base, &e) : SQLITE_OK;
}
static int tv_next(sqlite3_vtab_cursor *cc) { TvCur *k = (TvCur *)cc; k->i++; if (k->b.s) { const char *p = memchr(k->b.s + k->off, '\n', (size_t)(k->b.n - k->off)); k->off = p ? p - k->b.s + 1 : k->b.n; } return SQLITE_OK; }
static int tv_eof(sqlite3_vtab_cursor *cc) { TvCur *k = (TvCur *)cc; return ((TvTab *)cc->pVtab)->t->kind == 3 ? k->off >= k->b.n : k->i >= k->s.n; }
static int tv_column(sqlite3_vtab_cursor *cc, Cx *c, int i) {
    TvCur *k = (TvCur *)cc; const Tv *t = ((TvTab *)cc->pVtab)->t; Span p;
    if (i >= t->cols) { if (k->arg[i - t->cols]) sqlite3_result_value(c, k->arg[i - t->cols]); return SQLITE_OK; }
    if (t->kind == 3) { const char *s = k->b.s + k->off, *e = memchr(s, '\n', (size_t)(k->b.n - k->off)); sqlite3_result_text(c, s, (int)(e ? e - s : k->b.n - k->off), SQLITE_TRANSIENT); return SQLITE_OK; }
    p = k->s.v[k->i];
    if (t->kind == 2) { char x[24]; if (!i) sqlite3_result_text(c, time_text(p.a, x), 7, SQLITE_TRANSIENT); else r_min(c, i == 3 ? k->paid[2 * k->i] - k->paid[2 * k->i + 1] : k->paid[2 * k->i + i - 1]); return SQLITE_OK; }
    if (t->kind == 1) i++;
    if (i == 0) sqlite3_result_int64(c, k->i + 1); else if (i == 1) r_time(c, p.a); else if (i == 2) r_time(c, p.b); else r_min(c, p.b - p.a);
    return SQLITE_OK;
}
static int tv_rowid(sqlite3_vtab_cursor *cc, sqlite3_int64 *r) { *r = ((TvCur *)cc)->i + 1; return SQLITE_OK; }
static const sqlite3_module tv_module = {.iVersion = 1, .xConnect = tv_connect, .xBestIndex = tv_best, .xDisconnect = tv_disconnect, .xOpen = tv_open, .xClose = tv_close, .xFilter = tv_filter, .xNext = tv_next, .xEof = tv_eof, .xColumn = tv_column, .xRowid = tv_rowid};

/* ---- spanindex: sorted by start, with the largest stop of each half above it ---- */
typedef struct { i64 id; char a[24], b[24]; } Row;
typedef struct { sqlite3_vtab base; sqlite3 *db; char *schema, *name; int more, v2; Row *r; int *top; i64 n, changes, gen; int seen; i64 dv; } Ix;
typedef struct { sqlite3_vtab_cursor base; i64 *hit; i64 n, cap, i; sqlite3_stmt *more; } IxCur;
static int ix_forget(Ix *t) { sqlite3_free(t->r); sqlite3_free(t->top); t->r = 0; t->top = 0; t->n = 0; t->seen = 0; return SQLITE_OK; }
static int ix_free(sqlite3_vtab *p) { Ix *t = (Ix *)p; ix_forget(t); sqlite3_free(t->schema); sqlite3_free(t->name); sqlite3_free(t); return SQLITE_OK; }
static int ix_sql(Ix *t, Er *e, const char *fmt, sqlite3_stmt **s) {        /* %1 .. the data table */
    char *z = sqlite3_mprintf(fmt, t->schema, t->name); int rc;
    if (!z) { e->rc = WS_NOMEM; return e->rc; }
    if (s) prep(e, t->db, z, s); else if ((rc = sqlite3_exec(t->db, z, 0, 0, 0))) sql_fail(e, t->db, rc);
    sqlite3_free(z);
    return e->rc;
}
static int ix_init(sqlite3 *db, int create, int n, const char *const *v, sqlite3_vtab **p, char **err) {
    Ix *t = sqlite3_malloc(sizeof *t); Er e = {0}; int i, rc; char *cols = 0, *ddl = 0;
    if (!t) return SQLITE_NOMEM;
    memset(t, 0, sizeof *t);
    t->db = db; t->more = n - 3;
    t->schema = sqlite3_mprintf("%s", v[1]); t->name = sqlite3_mprintf("%s", v[2]);
    cols = sqlite3_mprintf("%s", "");
    for (i = 3; i < n && cols; i++) { char *x = sqlite3_mprintf("%s, %s", cols, v[i]); sqlite3_free(cols); cols = x; }
    if (!t->schema || !t->name || !cols) e.rc = WS_NOMEM;
    if (!e.rc) {
        t->v2 = version(&e, db) == 2;
        if (!e.rc && create) {
            if (ws_stage >= 9 && !t->v2 && blank(&e, db, v[2]) && !e.rc && !mark2(&e, db)) t->v2 = 1;
            if (!e.rc) {
                ddl = t->v2 ? sqlite3_mprintf("CREATE TABLE \"%w\".\"%w_data\"(id INTEGER PRIMARY KEY, start INTEGER NOT NULL, stop INTEGER NOT NULL%s)", v[1], v[2], cols)
                            : sqlite3_mprintf("CREATE TABLE \"%w\".\"%w_data\"(id INTEGER PRIMARY KEY, start TEXT NOT NULL, stop TEXT NOT NULL%s)", v[1], v[2], cols);
                if (!ddl) e.rc = WS_NOMEM; else run(&e, db, ddl);
                sqlite3_free(ddl);
            }
        }
    }
    if (!e.rc) {
        ddl = sqlite3_mprintf("CREATE TABLE x(id INTEGER, start TEXT, stop TEXT%s)", cols);
        if (!ddl) e.rc = WS_NOMEM; else if ((rc = sqlite3_declare_vtab(db, ddl))) sql_fail(&e, db, rc);
        sqlite3_free(ddl);
    }
    sqlite3_free(cols);
    if (e.rc) { if (e.rc == WS_ERR && !(*err = sqlite3_mprintf("%s", e.err))) e.rc = WS_NOMEM; ix_free(&t->base); return e.rc == WS_NOMEM ? SQLITE_NOMEM : SQLITE_ERROR; }
    *p = &t->base;
    return SQLITE_OK;
}
static int ix_create(sqlite3 *db, void *x, int n, const char *const *v, sqlite3_vtab **p, char **err) { UNUSED(x); return ix_init(db, 1, n, v, p, err); }
static int ix_connect(sqlite3 *db, void *x, int n, const char *const *v, sqlite3_vtab **p, char **err) { UNUSED(x); return ix_init(db, 0, n, v, p, err); }
static int ix_destroy(sqlite3_vtab *p) { Er e = {0}; if (ix_sql((Ix *)p, &e, "DROP TABLE \"%w\".\"%w_data\"", 0)) return vt_fail(p, &e); return ix_free(p); }
static int ix_best(sqlite3_vtab *p, sqlite3_index_info *x) {
    int i, n = 0, s = 0, e = 0, id = 0; char *z = x->nConstraint ? sqlite3_malloc(x->nConstraint * 2 + 1) : 0;
    UNUSED(p);
    if (x->nConstraint && !z) return SQLITE_NOMEM;
    for (i = 0; i < x->nConstraint; i++) {
        int c = x->aConstraint[i].iColumn, op = x->aConstraint[i].op; char o = 0;
        if (!x->aConstraint[i].usable) continue;
        if (c == -1) c = 0;
        if (c > 2) continue;
        switch (op) { case SQLITE_INDEX_CONSTRAINT_EQ: o = '='; break; case SQLITE_INDEX_CONSTRAINT_LT: o = '<'; break; case SQLITE_INDEX_CONSTRAINT_LE: o = 'l'; break; case SQLITE_INDEX_CONSTRAINT_GT: o = '>'; break; case SQLITE_INDEX_CONSTRAINT_GE: o = 'g'; break; }
        if (!o || (c == 0 && o != '=')) continue;
        if (c && sqlite3_stricmp(sqlite3_vtab_collation(x, i), "BINARY")) continue;
        z[2 * n] = (char)('0' + c); z[2 * n + 1] = o;
        x->aConstraintUsage[i].argvIndex = ++n;
        if (c == 0) id = 1; else if (c == 1) s = 1; else e = 1;
    }
    if (z) z[2 * n] = 0;
    x->idxStr = z; x->needToFreeIdxStr = 1;
    x->estimatedCost = id ? 2 : s && e ? 50 : s || e ? 50000 : 200000;
    x->estimatedRows = id ? 1 : s && e ? 25 : 10000;
    return SQLITE_OK;
}
static int cmp_row(const Row *x, const Row *y) { int c = strcmp(x->a, y->a); return c ? c : x->id < y->id ? -1 : x->id > y->id; }
static int build(Ix *t, i64 lo, i64 hi, i64 node) {
    int l, r;
    if (hi - lo == 1) return t->top[node] = (int)lo;
    l = build(t, lo, (lo + hi) / 2, 2 * node + 1); r = build(t, (lo + hi) / 2, hi, 2 * node + 2);
    return t->top[node] = strcmp(t->r[l].b, t->r[r].b) >= 0 ? l : r;
}
static i64 data_version(Er *e, sqlite3 *db) { sqlite3_stmt *s = 0; i64 v = 0; if (!prep(e, db, "PRAGMA data_version", &s) && sqlite3_step(s) == SQLITE_ROW) v = sqlite3_column_int64(s, 0); if (sqlite3_finalize(s) == SQLITE_NOMEM) e->rc = WS_NOMEM; return v; }
static int ix_fill(Ix *t, Er *e) {
    sqlite3_stmt *s = 0; int rc; i64 cap = 0, i, dv = data_version(e, t->db), gap, j; Row x;
    if (e->rc) return e->rc;
    if (t->seen && t->changes == sqlite3_total_changes64(t->db) && t->gen == generation && t->dv == dv) return 0;
    ix_forget(t);
    if (strcmp(bug, "cached")) t->v2 = version(e, t->db) == 2;
    if (e->rc) return e->rc;
    if (ix_sql(t, e, "SELECT id, start, stop FROM \"%w\".\"%w_data\"", &s)) return e->rc;
    while ((rc = sqlite3_step(s)) == SQLITE_ROW) {
        if (t->n == cap) { Row *q = sqlite3_realloc64(t->r, (sqlite3_uint64)(cap = cap ? cap * 2 : 64) * sizeof *q); if (!q) { e->rc = WS_NOMEM; break; } t->r = q; }
        x.id = sqlite3_column_int64(s, 0);
        if (t->v2) { time_text(sqlite3_column_int64(s, 1), x.a); time_text(sqlite3_column_int64(s, 2), x.b); }
        else {
            const char *a = (const char *)sqlite3_column_text(s, 1), *b = (const char *)sqlite3_column_text(s, 2);
            if (!a || !b) { e->rc = WS_NOMEM; break; }
            snprintf(x.a, sizeof x.a, "%s", a); snprintf(x.b, sizeof x.b, "%s", b);
        }
        t->r[t->n++] = x;
    }
    if (!e->rc && rc != SQLITE_DONE) sql_fail(e, t->db, rc);
    sqlite3_finalize(s);
    if (e->rc) { ix_forget(t); return e->rc; }
    for (gap = t->n / 2; gap > 0; gap = gap == 2 ? 1 : gap * 5 / 11) for (i = gap; i < t->n; i++) { x = t->r[i]; for (j = i; j >= gap && cmp_row(&t->r[j - gap], &x) > 0; j -= gap) t->r[j] = t->r[j - gap]; t->r[j] = x; }
    if (t->n) { if (!(t->top = sqlite3_malloc64((sqlite3_uint64)t->n * 4 * sizeof(int)))) { ix_forget(t); e->rc = WS_NOMEM; return e->rc; } build(t, 0, t->n, 0); }
    t->seen = 1; t->changes = sqlite3_total_changes64(t->db); t->gen = generation; t->dv = dv;
    return 0;
}
static int ix_open(sqlite3_vtab *p, sqlite3_vtab_cursor **c) { IxCur *k = sqlite3_malloc(sizeof *k); UNUSED(p); if (!k) return SQLITE_NOMEM; memset(k, 0, sizeof *k); *c = &k->base; return SQLITE_OK; }
static int ix_close(sqlite3_vtab_cursor *c) { IxCur *k = (IxCur *)c; sqlite3_free(k->hit); sqlite3_finalize(k->more); sqlite3_free(k); return SQLITE_OK; }
static int ix_hit(IxCur *k, i64 i) { if (k->n == k->cap) { i64 *q = sqlite3_realloc64(k->hit, (sqlite3_uint64)(k->cap = k->cap ? 2 * k->cap : 32) * sizeof *q); if (!q) return 1; k->hit = q; } k->hit[k->n++] = i; return 0; }
typedef struct { Va *v; char op; } Cond;
static int ok_text(const char *s, const Cond *c) { const char *t = (const char *)sqlite3_value_text(c->v); int r; if (!t) return -1; r = strcmp(s, t); switch (c->op) { case '=': return r == 0; case '<': return r < 0; case 'l': return r <= 0; case '>': return r > 0; } return r >= 0; }
static int ix_walk(Ix *t, IxCur *k, i64 lo, i64 hi, i64 node, i64 last, const Cond *e, int ne) {
    int i, r;
    if (lo >= last) return 0;
    for (i = 0; i < ne; i++) { if (e[i].op == '<' || e[i].op == 'l') continue; looked++; if ((r = ok_text(t->r[t->top[node]].b, &e[i])) < 0) return 1; if (!r && e[i].op != '=') return 0; }
    if (hi - lo == 1) { looked++; for (i = 0; i < ne; i++) { if ((r = ok_text(t->r[lo].b, &e[i])) < 0) return 1; if (!r) return 0; } return ix_hit(k, lo); }
    return ix_walk(t, k, lo, (lo + hi) / 2, 2 * node + 1, last, e, ne) || ix_walk(t, k, (lo + hi) / 2, hi, 2 * node + 2, last, e, ne);
}
static int ix_filter(sqlite3_vtab_cursor *cc, int idx, const char *str, int n, Va **v) {
    IxCur *k = (IxCur *)cc; Ix *t = (Ix *)cc->pVtab; Er e = {0}; int i, ne = 0, r; i64 lo = 0, hi, j; Cond *ec; Va *id = 0;
    UNUSED(idx);
    k->n = k->i = 0; sqlite3_finalize(k->more); k->more = 0;
    for (i = 0; i < n; i++) if (sqlite3_value_type(v[i]) == SQLITE_NULL) return SQLITE_OK;
    if (ix_fill(t, &e)) return vt_fail(&t->base, &e);
    hi = t->n;
    if (!(ec = sqlite3_malloc((n + 1) * (int)sizeof *ec))) return SQLITE_NOMEM;
    for (i = 0; i < n; i++) {
        Cond c; c.v = v[i]; c.op = str[2 * i + 1];
        if (str[2 * i] == '0') { if (sqlite3_value_type(v[i]) == SQLITE_INTEGER) id = v[i]; continue; }
        if (sqlite3_value_type(v[i]) != SQLITE_TEXT) continue;
        if (str[2 * i] == '2') { ec[ne++] = c; continue; }
        if (c.op != '>' && c.op != 'g') {                 /* upper end: the first one that is too late */
            i64 a = 0, b = t->n; c.op = c.op == '<' ? '<' : 'l';
            while (a < b) { i64 m = (a + b) / 2; looked++; if ((r = ok_text(t->r[m].a, &c)) < 0) goto nomem; if (r) a = m + 1; else b = m; }
            if (a < hi) hi = a;
            c.op = str[2 * i + 1] == '=' ? 'g' : 0;
        }
        if (c.op) { i64 a = 0, b = t->n; while (a < b) { i64 m = (a + b) / 2; looked++; if ((r = ok_text(t->r[m].a, &c)) < 0) goto nomem; if (r) b = m; else a = m + 1; } if (a > lo) lo = a; }
    }
    if (id) { i64 want = sqlite3_value_int64(id); for (j = 0; j < t->n; j++) if (t->r[j].id == want) { looked++; if (ix_hit(k, j)) goto nomem; } }
    else if (!strcmp(bug, "scan") || lo > 0) { for (j = lo; j < hi; j++) { looked++; for (i = 0, r = 1; i < ne && r > 0; i++) r = ok_text(t->r[j].b, &ec[i]); if (r < 0 || (r && ix_hit(k, j))) goto nomem; } }
    else if (hi > 0 && ix_walk(t, k, 0, t->n, 0, hi, ec, ne)) goto nomem;
    looked += k->n;
    sqlite3_free(ec);
    return SQLITE_OK;
nomem:
    sqlite3_free(ec);
    return SQLITE_NOMEM;
}
static int ix_next(sqlite3_vtab_cursor *c) { IxCur *k = (IxCur *)c; k->i++; if (k->more) sqlite3_reset(k->more); return SQLITE_OK; }
static int ix_eof(sqlite3_vtab_cursor *c) { return ((IxCur *)c)->i >= ((IxCur *)c)->n; }
static int ix_column(sqlite3_vtab_cursor *cc, Cx *c, int i) {
    IxCur *k = (IxCur *)cc; Ix *t = (Ix *)cc->pVtab; Row *r = &t->r[k->hit[k->i]]; Er e = {0};
    if (i == 0) sqlite3_result_int64(c, r->id);
    else if (i < 3) sqlite3_result_text(c, i == 1 ? r->a : r->b, -1, SQLITE_TRANSIENT);
    else {
        if (!k->more && ix_sql(t, &e, "SELECT * FROM \"%w\".\"%w_data\" WHERE id=?1", &k->more)) return vt_fail(&t->base, &e);
        if (!sqlite3_stmt_busy(k->more)) { sqlite3_bind_int64(k->more, 1, r->id); if (sqlite3_step(k->more) != SQLITE_ROW) { int rc = sqlite3_reset(k->more); return rc ? rc : SQLITE_OK; } }
        sqlite3_result_value(c, sqlite3_column_value(k->more, i));
    }
    return SQLITE_OK;
}
static int ix_rowid(sqlite3_vtab_cursor *cc, sqlite3_int64 *r) { IxCur *k = (IxCur *)cc; *r = ((Ix *)cc->pVtab)->r[k->hit[k->i]].id; return SQLITE_OK; }
static int ix_update(sqlite3_vtab *p, int n, Va **v, sqlite3_int64 *rowid) {
    Ix *t = (Ix *)p; Er e = {0}; sqlite3_stmt *s = 0; int i, rc; i64 a, b;
    generation++;
    if (n == 1 || (sqlite3_value_type(v[0]) != SQLITE_NULL && sqlite3_value_type(v[2]) != SQLITE_NULL && sqlite3_value_int64(v[0]) != sqlite3_value_int64(v[2]))) {
        if (ix_sql(t, &e, "DELETE FROM \"%w\".\"%w_data\" WHERE id=?1", &s)) return vt_fail(p, &e);
        sqlite3_bind_value(s, 1, v[0]); sqlite3_step(s);
        if ((rc = sqlite3_finalize(s))) { sql_fail(&e, t->db, rc); return vt_fail(p, &e); }
        if (n == 1) return SQLITE_OK;
        s = 0;
    }
    if (nul(2, v + 3)) { ws_fail(&e, "a span without start or stop"); return vt_fail(p, &e); }
    if (v_time(&e, v[3], &a) || v_time(&e, v[4], &b)) return vt_fail(p, &e);
    if (a >= b) { char x[24], y[24]; ws_fail(&e, "%s is not before %s", time_text(a, x), time_text(b, y)); return vt_fail(p, &e); }
    if (strcmp(bug, "cached")) t->v2 = version(&e, t->db) == 2;
    if (e.rc) return vt_fail(p, &e);
    if (!t->v2 && (a % 60 || b % 60)) { ws_fail(&e, "seconds need workspan_upgrade()"); return vt_fail(p, &e); }
    {
        char *q = sqlite3_mprintf("%s INTO \"%w\".\"%w_data\" VALUES(?1,?2,?3", sqlite3_value_type(v[0]) == SQLITE_NULL && sqlite3_vtab_on_conflict(t->db) != SQLITE_REPLACE ? "INSERT" : "REPLACE", t->schema, t->name), x[24], y[24];
        for (i = 0; i < t->more && q; i++) { char *z = sqlite3_mprintf("%s,?%d", q, i + 4); sqlite3_free(q); q = z; }
        if (q) { char *z = sqlite3_mprintf("%s)", q); sqlite3_free(q); q = z; }
        if (!q) return SQLITE_NOMEM;
        prep(&e, t->db, q, &s); sqlite3_free(q);
        if (e.rc) return vt_fail(p, &e);
        sqlite3_bind_value(s, 1, sqlite3_value_type(v[2]) == SQLITE_NULL && sqlite3_value_type(v[0]) == SQLITE_NULL ? v[1] : sqlite3_value_type(v[2]) == SQLITE_NULL ? v[0] : v[2]);
        if (t->v2) { sqlite3_bind_int64(s, 2, a); sqlite3_bind_int64(s, 3, b); }
        else if (sqlite3_bind_text(s, 2, time_text(a, x), -1, SQLITE_TRANSIENT) || sqlite3_bind_text(s, 3, time_text(b, y), -1, SQLITE_TRANSIENT)) e.rc = WS_NOMEM;
        for (i = 0; i < t->more; i++) if (sqlite3_bind_value(s, i + 4, v[i + 5])) e.rc = WS_NOMEM;
        if (!e.rc) sqlite3_step(s);
        rc = sqlite3_finalize(s);
        if (e.rc) return SQLITE_NOMEM;
        if (rc == SQLITE_CONSTRAINT) { sqlite3_free(p->zErrMsg); p->zErrMsg = sqlite3_mprintf("%s", sqlite3_errmsg(t->db)); return p->zErrMsg ? SQLITE_CONSTRAINT : SQLITE_NOMEM; }
        if (rc) { sql_fail(&e, t->db, rc); return vt_fail(p, &e); }
        *rowid = sqlite3_value_type(v[2]) == SQLITE_NULL && sqlite3_value_type(v[0]) == SQLITE_NULL ? sqlite3_last_insert_rowid(t->db) : sqlite3_value_int64(sqlite3_value_type(v[2]) == SQLITE_NULL ? v[0] : v[2]);
    }
    return SQLITE_OK;
}
static int ix_bump(sqlite3_vtab *p) { UNUSED(p); generation++; return SQLITE_OK; }
static int ix_bump2(sqlite3_vtab *p, int n) { UNUSED(p); UNUSED(n); generation++; return SQLITE_OK; }
static int ix_rename(sqlite3_vtab *p, const char *to) {
    Ix *t = (Ix *)p; char *z = sqlite3_mprintf("ALTER TABLE \"%w\".\"%w_data\" RENAME TO \"%w_data\"", t->schema, t->name, to), *n = sqlite3_mprintf("%s", to); Er e = {0}; int rc = SQLITE_NOMEM;
    if (z && n) { rc = sqlite3_exec(t->db, z, 0, 0, 0); if (rc) { sql_fail(&e, t->db, rc); rc = vt_fail(p, &e); } else { sqlite3_free(t->name); t->name = n; n = 0; } }
    sqlite3_free(z); sqlite3_free(n);
    return rc;
}
static int ix_shadow(const char *n) { return !sqlite3_stricmp(n, "data"); }
static const sqlite3_module ix_module = {.iVersion = 3, .xCreate = ix_create, .xConnect = ix_connect, .xBestIndex = ix_best, .xDisconnect = ix_free, .xDestroy = ix_destroy, .xOpen = ix_open, .xClose = ix_close, .xFilter = ix_filter, .xNext = ix_next, .xEof = ix_eof, .xColumn = ix_column,
                                         .xRowid = ix_rowid, .xUpdate = ix_update, .xBegin = ix_bump, .xCommit = ix_bump, .xRollback = ix_bump, .xRename = ix_rename, .xSavepoint = ix_bump2, .xRelease = ix_bump2, .xRollbackTo = ix_bump2, .xShadowName = ix_shadow};
static void f_looked(Cx *c, int n, Va **v) { UNUSED(n); UNUSED(v); sqlite3_result_int64(c, looked); looked = 0; }

/* ---- versions ---- */
static void f_version(Cx *c, int n, Va **v) { Er e = {0}; int k = version(&e, sqlite3_context_db_handle(c)); UNUSED(n); UNUSED(v); if (e.rc) done(c, &e); else sqlite3_result_int(c, k); }
static void f_upgrade(Cx *c, int n, Va **v) {
    Er e = {0}; sqlite3 *db = sqlite3_context_db_handle(c); sqlite3_stmt *s = 0; int k = 0, on, rc; char **names = 0; i64 cap = 0, i;
    UNUSED(n); UNUSED(v);
    if (version(&e, db) == 2 || e.rc) { if (e.rc) done(c, &e); else sqlite3_result_int(c, 0); return; }
    on = save(&e, db);
    if (!e.rc && !on) ws_fail(&e, "workspan_upgrade() stands alone: SELECT workspan_upgrade()");
    if (!e.rc && !prep(&e, db, "SELECT name FROM main.sqlite_master WHERE type='table' AND sql LIKE 'create virtual table%using%spanindex%'", &s)) {
        while (!e.rc && (rc = sqlite3_step(s)) == SQLITE_ROW) {
            const char *t = (const char *)sqlite3_column_text(s, 0);
            if (k == cap) { char **q = sqlite3_realloc64(names, (sqlite3_uint64)(cap = cap * 2 + 8) * sizeof *q); if (!q) { e.rc = WS_NOMEM; break; } names = q; }
            if (!t || !(names[k] = sqlite3_mprintf("%s", t))) { e.rc = WS_NOMEM; break; }
            k++;
        }
        if (!e.rc && rc != SQLITE_DONE) sql_fail(&e, db, rc);
    }
    sqlite3_finalize(s); s = 0;
    for (i = 0; i < k && !e.rc; i++) {
        char *q, *d = 0, *z; const char *t, *cols;
        q = sqlite3_mprintf("SELECT sql FROM main.sqlite_master WHERE name='%q_data'", names[i]);
        if (!q) { e.rc = WS_NOMEM; break; }
        if (!prep(&e, db, q, &s)) {
            if (sqlite3_step(s) == SQLITE_ROW && (t = (const char *)sqlite3_column_text(s, 0))) {
                cols = strstr(t, "stop TEXT NOT NULL");
                d = cols ? sqlite3_mprintf("%s", cols + 18) : 0;
                if (!cols) ws_fail(&e, "%s_data is not as it was made", names[i]); else if (!d) e.rc = WS_NOMEM;
            } else sql_fail(&e, db, sqlite3_errcode(db));
        }
        sqlite3_finalize(s); s = 0; sqlite3_free(q);
        if (!e.rc) {
            z = sqlite3_mprintf("CREATE TABLE main.workspan_new(id INTEGER PRIMARY KEY, start INTEGER NOT NULL, stop INTEGER NOT NULL%s;"
                                "INSERT INTO main.workspan_new SELECT * FROM main.\"%w_data\"; UPDATE main.workspan_new SET start=unixepoch(start), stop=unixepoch(stop);"
                                "DROP TABLE main.\"%w_data\"; ALTER TABLE main.workspan_new RENAME TO \"%w_data\"", d, names[i], names[i], names[i]);
            if (!z) e.rc = WS_NOMEM; else run(&e, db, z);
            sqlite3_free(z);
        }
        sqlite3_free(d);
    }
    if (!e.rc) mark2(&e, db);
    save_end(&e, db, on);
    for (i = 0; i < k; i++) sqlite3_free(names[i]);
    sqlite3_free(names);
    generation++;
    if (e.rc) done(c, &e); else sqlite3_result_int(c, k);
}

#define IN (SQLITE_UTF8 | SQLITE_DETERMINISTIC | SQLITE_INNOCUOUS)
#define OUT_ SQLITE_UTF8
static const struct { const char *n; int args, flags, stage; size_t u; void (*f)(Cx *, int, Va **); void (*end)(Cx *); } F[] = {
    {"span", 2, IN, 1, 0, f_span, 0}, {"span_start", 1, IN, 1, 0, f_one, 0}, {"span_stop", 1, IN, 1, 1, f_one, 0}, {"span_minutes", 1, IN, 1, 2, f_one, 0}, {"span_overlaps", 2, IN, 1, 0, f_two, 0}, {"span_and", 2, IN, 1, 1, f_two, 0},
    {"span_or", 2, IN, 1, 2, f_two, 0}, {"span_minus", 2, IN, 1, 3, f_two, 0}, {"span_union", 1, IN, 1, 0, a_union, a_union_end},
    {"calendar", 2, OUT_, 2, 0, f_calendar, 0}, {"calendar", 3, OUT_, 3, 0, f_calendar, 0}, {"holiday", 3, OUT_, 2, 0, f_day, 0}, {"move_day", 3, OUT_, 3, 1, f_day, 0},
    {"worktime", 3, OUT_, 2, 0, f_work, 0}, {"is_work", 2, OUT_, 2, 0, f_is, 0}, {"work_after", 3, OUT_, 2, 0, f_after, 0}, {"calendar_text", 1, OUT_, 4, 0, f_text, 0}, {"calendar_load", 1, OUT_, 4, 0, f_load, 0},
    {"worktime_in", 2, OUT_, 5, 0, f_in, 0}, {"spanindex_looked", 0, OUT_, 5, 0, f_looked, 0}, {"work_slot", 4, OUT_, 6, 0, f_slot, 0}, {"span_depth", 2, IN, 6, 0, a_union, a_depth_end},
    {"rounded_off", 3, OUT_, 8, 1, f_work, 0}, {"workspan_version", 0, OUT_, 9, 0, f_version, 0}, {"workspan_upgrade", 0, OUT_, 9, 0, f_upgrade, 0}, {"calendar_ics", 3, OUT_, 10, 0, f_ics, 0}};
#ifdef _WIN32
__declspec(dllexport)
#endif
int sqlite3_workspan_init(sqlite3 *db, char **err, const sqlite3_api_routines *api) {
    size_t i; int rc = SQLITE_OK; const char *s = getenv("REF_STAGE"), *b = getenv("REF_BUG");
    UNUSED(err);
    SQLITE_EXTENSION_INIT2(api);
    ws_re = re_; ws_free = sqlite3_free;
    if (s) ws_stage = atoi(s);
    snprintf(bug, sizeof bug, "%s", b ? b : "");
    ws_midnight = !strcmp(bug, "midnight");
    for (i = 0; i < sizeof F / sizeof *F && !rc; i++) if (F[i].stage <= ws_stage) rc = sqlite3_create_function_v2(db, F[i].n, F[i].args, F[i].flags, (void *)F[i].u, F[i].end ? 0 : F[i].f, F[i].end ? F[i].f : 0, F[i].end, 0);
    for (i = 0; i < 4 && !rc; i++) if ((i == 0) || (i == 1 && ws_stage >= 2) || (i == 2 && ws_stage >= 8) || (i == 3 && ws_stage >= 10)) rc = sqlite3_create_module_v2(db, TV[i].name, &tv_module, (void *)&TV[i], 0);
    if (!rc && ws_stage >= 5) rc = sqlite3_create_module_v2(db, "spanindex", &ix_module, 0, 0);
    return rc;
}

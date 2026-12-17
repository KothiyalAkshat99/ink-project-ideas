/* SQLite with an allocator that fails at the k-th call, for every k: oom WORKSPAN.SO SCRIPT DBFILE
   Each statement of the script (one per line) is run with k = 1, 2, 3 ... until the failure does not come any more.
   Each one stands between BEGIN and COMMIT, after an error comes ROLLBACK. A failed one must say SQLITE_NOMEM; one that goes through must give what it gives with enough memory. */
#include "sqlite3.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static long countdown = 0, fired = 0;
static void *m_malloc(int n) {
    long long *p;
    if (countdown > 0 && --countdown == 0) { fired++; return 0; }
    p = malloc((size_t)n + 16);
    if (!p) return 0;
    p[0] = n;
    return p + 2;
}
static void m_free(void *p) { if (p) free((long long *)p - 2); }
static int m_size(void *p) { return p ? (int)((long long *)p)[-2] : 0; }
static void *m_realloc(void *p, int n) {
    long long *q;
    if (countdown > 0 && --countdown == 0) { fired++; return 0; }
    q = realloc((long long *)p - 2, (size_t)n + 16);
    if (!q) return 0;
    q[0] = n;
    return q + 2;
}
static int m_round(int n) { return (n + 7) & ~7; }
static int m_init(void *x) { (void)x; return 0; }
static void m_end(void *x) { (void)x; }

static char *out; static size_t on, oc;
static void put(const char *s) { size_t n = strlen(s); if (on + n + 1 > oc) { oc = (on + n + 1) * 2; out = realloc(out, oc); if (!out) abort(); } memcpy(out + on, s, n + 1); on += n; }
static int run(sqlite3 *db, const char *sql) {                  /* the result of one statement in `out` */
    sqlite3_stmt *s = 0; int rc, i;
    on = 0; put("");
    rc = sqlite3_prepare_v2(db, sql, -1, &s, 0);
    if (rc) return rc;
    while ((rc = sqlite3_step(s)) == SQLITE_ROW)
        for (i = 0; i < sqlite3_column_count(s); i++) {
            const unsigned char *t;
            if (sqlite3_column_type(s, i) == SQLITE_NULL) { put("NULL|"); continue; }
            t = sqlite3_column_text(s, i);
            if (!t) { sqlite3_finalize(s); return SQLITE_NOMEM; }
            put((const char *)t); put("|");
        }
    rc = sqlite3_finalize(s);
    return rc;
}
static int open_(const char *file, const char *so, sqlite3 **db) {
    char *err = 0; int rc = sqlite3_open(file, db);
    if (!rc) { sqlite3_enable_load_extension(*db, 1); rc = sqlite3_load_extension(*db, so, 0, &err); if (rc && sqlite3_errcode(*db) == SQLITE_NOMEM) rc = SQLITE_NOMEM; if (rc && !err) rc = SQLITE_NOMEM; sqlite3_free(err); }
    if (rc) { sqlite3_close(*db); *db = 0; }
    return rc & 255;
}
int main(int argc, char **v) {
    static sqlite3_mem_methods m = {m_malloc, m_free, m_realloc, m_size, m_round, m_init, m_end, 0};
    static char line[65536]; char good[4096]; char **want = 0; sqlite3 *db = 0; FILE *f; int n = 0, i, rc, stmts = 0, said = 0; long nomem = 0, other = 0, wrong = 0, k, loads = 0, left;
    if (argc < 4) return 2;
    sqlite3_config(SQLITE_CONFIG_MALLOC, &m);
    sqlite3_config(SQLITE_CONFIG_LOOKASIDE, 0, 0);
    sqlite3_initialize();
    snprintf(good, sizeof good, "%s.good", v[3]);
    remove(v[3]); remove(good);
    if ((rc = open_(good, v[1], &db))) { printf("the extension is not loaded, %d\n", rc); return 1; }
    if (!(f = fopen(v[2], "r"))) return 2;
    while (fgets(line, sizeof line, f)) {
        if (line[0] == '\n' || !strncmp(line, "--", 2)) continue;
        rc = run(db, line);
        if (rc) { printf("with enough memory: %s: %.200s", sqlite3_errmsg(db), line); return 1; }
        want = realloc(want, sizeof *want * (size_t)(n + 1)); want[n++] = strdup(out);
    }
    sqlite3_close(db); db = 0;
    for (k = 1; k < 100000; k++) {                               /* loading it */
        countdown = k; fired = 0;
        rc = open_(v[3], v[1], &db);
        countdown = 0;
        if (!rc) break;
        loads++;
        if (rc != SQLITE_NOMEM && !fired) { printf("loading: %d\n", rc); return 1; }
    }
    if (!db) { printf("it never loads\n"); return 1; }
    rewind(f); i = 0;
    while (fgets(line, sizeof line, f)) {
        if (line[0] == '\n' || !strncmp(line, "--", 2)) continue;
        stmts++;
        for (k = 1; k < 2000000 && said < 3; k++) {
            sqlite3_exec(db, "BEGIN", 0, 0, 0);
            countdown = k; fired = 0;
            rc = run(db, line);
            countdown = 0;
            if (rc) { char e[200]; snprintf(e, sizeof e, "%s", sqlite3_errmsg(db)); sqlite3_exec(db, "ROLLBACK", 0, 0, 0); if ((rc & 255) != SQLITE_NOMEM) { other++; if (said++ < 3) printf("k=%ld: error %d %.100s: %.60s...\n", k, rc, e, line); break; } nomem++; continue; }
            if (sqlite3_exec(db, fired ? "ROLLBACK" : "COMMIT", 0, 0, 0)) { other++; if (said++ < 3) printf("k=%ld: no COMMIT, %.100s: %.60s...\n", k, sqlite3_errmsg(db), line); break; }
            if (strcmp(out, want[i])) { wrong++; if (said++ < 3) printf("k=%ld: %.60s...: %.120s instead of %.120s\n", k, line, out, want[i]); }
            if (!fired) break;
        }
        i++;
    }
    fclose(f);
    rc = sqlite3_close(db);
    sqlite3_shutdown();
    left = (long)sqlite3_memory_used();
    printf("statements=%s nomem=%s loads=%s other=%ld wrong=%ld close=%d left=%s\n", stmts == n && n ? "all" : "not all", nomem > 20L * n ? "many" : "few", loads > 5 ? "many" : "few", other, wrong, rc, left ? "something" : "nothing");
    if (left) fprintf(stderr, "%ld bytes\n", left);
    remove(v[3]); remove(good);
    return 0;
}

/* Reference for tilecheck: reads a puzzle and a certificate and believes nothing. C11, standard library. Never shown to anyone who builds the product. BAD=nocolour, noseen, notend: wrong on purpose. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
enum { MC = 250, MW = 200 };
typedef struct { int r, c; } Cell;
typedef struct { int a, b, c; } Pt;
typedef struct { char name; int n, count, noflip; Cell cell[MC]; } Tile;
typedef struct { int n, cell[MC]; } Place;
static Tile tile[64]; static int ntile, shifted, grid, N, rows, cols, at[MW][MW * 2]; static Cell S[MC]; static char full[MC];
static Place *pl[64]; static int npl[64]; static int sym[12][MC], nsym;
static FILE *in; static int line; static char buf[70000]; static const char *BAD = "";
#ifndef TCMAIN
#define TCMAIN main
#endif
static void wrong(void) { printf("wrong: line %d\n", line); exit(1); }
static void bad(const char *m) { fprintf(stderr, "%s\n", m); exit(2); }
static Pt pt(Cell x) { Pt p; int r = x.r, c = x.c; if (grid == 0) { p.a = 2 * r; p.b = 2 * c; p.c = 0; } else if (grid == 1) { p.a = (c - r) / 2; p.c = r; p.b = -p.a - p.c; if ((c - r) % 2) bad("not on one honeycomb"); } else { int q = ((r + c) % 2 + 2) % 2; p.a = (c + q - r) / 2; p.b = r; p.c = p.a - c + 1; } return p; }
static Cell back(Pt p) { Cell x; if (grid == 0) { x.r = p.a / 2; x.c = p.b / 2; } else if (grid == 1) { x.r = p.c; x.c = 2 * p.a + p.c; } else { x.r = p.b; x.c = p.a - p.c + 1; } return x; }
static int nturn(void) { return grid ? 12 : 8; }
static int flips(int t) { return grid ? t >= 6 : t >= 4; }
static Pt turn(Pt p, int t) { int k, v; Pt q = p; if (!grid) { for (k = 0; k < t % 4; k++) { v = q.a; q.a = q.b; q.b = -v; } if (t >= 4) q.b = -q.b; return q; } for (k = 0; k < t % 3; k++) { v = q.a; q.a = q.b; q.b = q.c; q.c = v; } if (t / 3 % 2) { int s = grid == 2; q.a = s - q.a; q.b = s - q.b; q.c = s - q.c; } if (t >= 6) { v = q.a; q.a = q.c; q.c = v; } return q; }
static int cmpi(const void *x, const void *y) { return *(const int *)x - *(const int *)y; }
static int cmpp(const void *x, const void *y) { const Place *a = (const Place *)x, *b = (const Place *)y; for (int i = 0; i < a->n; i++) if (a->cell[i] != b->cell[i]) return a->cell[i] - b->cell[i]; return 0; }
static int find(Cell x) { return x.r < 0 || x.c < 0 || x.r >= MW || x.c >= MW * 2 ? -1 : at[x.r][x.c]; }
static int move(const Cell *from, int n, int t, Cell first, int *out) { /* turns the cells and puts the first one of them on `first` */
  Pt o = turn(pt(from[0]), t), g = pt(first); for (int i = 0; i < n; i++) { Pt p = turn(pt(from[i]), t); p.a += g.a - o.a; p.b += g.b - o.b; p.c += g.c - o.c; if (grid == 2 && p.a + p.b + p.c != 1 && p.a + p.b + p.c != 2) return 0; out[i] = find(back(p)); if (out[i] < 0) return 0; if (grid == 2 && (o.a + o.b + o.c) != (g.a + g.b + g.c)) return 0; } return 1; }
static void puzzle(const char *f) { char l[4096]; int draw = -1, k = 0; in = fopen(f, "r"); if (!in) bad("cannot open the puzzle"); memset(at, -1, sizeof at);
  while (fgets(l, sizeof l, in)) { l[strcspn(l, "\r\n")] = 0; char *p = l; while (isspace((unsigned char)*p)) p++; if (*p == ';') continue; if (!*p) { draw = -1; continue; } if (!strncmp(p, "grid", 4)) { grid = strstr(p, "hex") ? 1 : 2; continue; }
    if (!strncmp(p, "tile", 4)) { Tile *t = &tile[ntile]; char w[2][20] = { "", "" }; sscanf(p, "tile %c %19s %19s", &t->name, w[0], w[1]); t->count = 1; for (int i = 0; i < 2; i++) if (!strcmp(w[i], "any")) t->count = 1 << 20; else if (!strcmp(w[i], "noflip")) t->noflip = 1; else if (w[i][0]) t->count = atoi(w[i]); draw = ntile++; k = 0; continue; } if (!strcmp(p, "shape")) { draw = 99; k = 0; continue; }
    if (draw < 0) bad("puzzle");
    for (int c = 0; l[c]; c++) if (l[c] == '#') { if (draw == 99) { if (N >= MC) bad("too large"); at[k][c] = N; S[N].r = k; S[N++].c = c; if (c >= cols) cols = c + 1; } else { Tile *t = &tile[draw]; t->cell[t->n].r = k; t->cell[t->n++].c = c; } } k++; if (draw == 99) rows = k; }
  if (grid == 1 && (S[0].r + S[0].c) % 2) { shifted = 1; memset(at, -1, sizeof at); for (int i = 0; i < N; i++) at[S[i].r][++S[i].c] = i; } /* shifted by one, so that r + c is even */
  if (grid == 1) for (int t = 0; t < ntile; t++) if ((tile[t].cell[0].r + tile[t].cell[0].c) % 2) for (int i = 0; i < tile[t].n; i++) tile[t].cell[i].c++;
  int turnsonly = 0; for (int t = 0; t < ntile; t++) { Tile *x = &tile[t]; turnsonly |= x->noflip; pl[t] = (Place *)malloc(sizeof(Place) * (size_t)(N * 12 + 1)); Place *q = pl[t]; for (int g = 0; g < nturn(); g++) if (!(x->noflip && flips(g))) for (int s = 0; s < N; s++) if (move(x->cell, x->n, g, S[s], q->cell)) { q->n = x->n; qsort(q->cell, (size_t)q->n, sizeof(int), cmpi); q++; } int m = (int)(q - pl[t]), j = 0; qsort(pl[t], (size_t)m, sizeof(Place), cmpp); for (int i = 0; i < m; i++) if (!i || cmpp(&pl[t][i], &pl[t][i - 1])) pl[t][j++] = pl[t][i]; npl[t] = j; }
  for (int g = 0; g < nturn(); g++) if (!(turnsonly && flips(g))) for (int s = 0; s < N; s++) if (move(S, N, g, S[s], sym[nsym])) { nsym++; break; } }
static int next(void) { line++; if (!fgets(buf, sizeof buf, in)) { buf[0] = 0; return 0; } buf[strcspn(buf, "\r\n")] = 0; return 1; }
static int cellno(const char *s, char **e) { long r = strtol(s, e, 10); if (*e == s || **e != ',') wrong(); s = *e + 1; long c = strtol(s, e, 10); if (*e == s || r < 1 || c < 1 || r > MW || c > MW) wrong(); Cell x = { (int)r - 1, (int)c - 1 }; x.c += shifted; int k = find(x); if (k < 0) wrong(); return k; }
typedef struct { int m, w[MC]; } Colour; static Colour *col[256];
typedef struct { char full[MC]; int left[64], done; } Step; static Step **step; static int nstep, capstep;
static int fits(const Place *p) { for (int i = 0; i < p->n; i++) if (full[p->cell[i]]) return 0; return 1; }
static int dead_by_colour(const Colour *k) { int e = 0, want = 0, m = k->m; for (int i = 0; i < N; i++) if (!full[i]) { e++; want += k->w[i]; } want %= m; char *can = (char *)calloc((size_t)(e + 1) * (size_t)m, 1), *v = (char *)malloc((size_t)m); can[0] = 1;
  for (int t = 0; t < ntile; t++) if (tile[t].count > 0 && tile[t].n <= e) { int some = 0, n = tile[t].n; memset(v, 0, (size_t)m); for (int i = 0; i < npl[t]; i++) if (fits(&pl[t][i])) { int s = 0; for (int j = 0; j < n; j++) s += k->w[pl[t][i].cell[j]]; v[s % m] = 1; some = 1; } if (!some) continue;
    for (int u = 0; u < tile[t].count && u < e / n; u++) { int grew = 0; for (int a = e - n; a >= 0; a--) for (int r = 0; r < m; r++) if (can[a * m + r]) for (int d = 0; d < m; d++) if (v[d] && !can[(a + n) * m + (r + d) % m]) can[(a + n) * m + (r + d) % m] = 1, grew = 1; if (!grew) break; } }
  int ok = !can[e * m + want]; free(can); free(v); return ok; }
static void prove(void) { if (!next()) wrong(); if (nstep == capstep) step = (Step **)realloc(step, sizeof *step * (size_t)(capstep = capstep * 2 + 64)); Step *s = step[nstep++] = (Step *)malloc(sizeof(Step)); memcpy(s->full, full, sizeof full); for (int t = 0; t < ntile; t++) s->left[t] = tile[t].count; s->done = 0;
  if (!strncmp(buf, "cell ", 5)) { char *e; int c = cellno(buf + 5, &e); if (*e || full[c]) wrong(); for (int t = 0; t < ntile; t++) if (tile[t].count > 0) for (int i = 0; i < npl[t]; i++) { Place *p = &pl[t][i]; int on = 0; for (int j = 0; j < p->n; j++) on |= p->cell[j] == c; if (!on || !fits(p)) continue; for (int j = 0; j < p->n; j++) full[p->cell[j]] = 1; tile[t].count--; int left = 0; for (int j = 0; j < N; j++) left += !full[j]; if (!left) wrong(); prove(); tile[t].count++; for (int j = 0; j < p->n; j++) full[p->cell[j]] = 0; } }
  else if (!strncmp(buf, "colour ", 7) && buf[7] && !buf[8]) { Colour *k = col[(unsigned char)buf[7]]; if (!k || (!dead_by_colour(k) && strcmp(BAD, "nocolour"))) wrong(); }
  else if (!strncmp(buf, "seen ", 5)) { char *e; long k = strtol(buf + 5, &e, 10); if (e == buf + 5 || *e || k < 1 || k > nstep - 1 || !step[k - 1]->done) wrong(); Step *o = step[k - 1]; int same = !strcmp(BAD, "noseen"); for (int t = 0; t < ntile; t++) if (o->left[t] != tile[t].count) wrong(); for (int g = 0; g < nsym && !same; g++) { same = 1; for (int i = 0; i < N && same; i++) same = o->full[sym[g][i]] == full[i]; } if (!same) wrong(); }
  else wrong();
  s->done = 1; }
int TCMAIN(int ac, char **av) { if (getenv("BAD")) BAD = getenv("BAD"); if (ac < 3) bad("tilecheck PUZZLE CERTIFICATE"); puzzle(av[1]); fclose(in); in = fopen(av[2], "r"); if (!in) bad("cannot open the certificate"); if (!next()) wrong();
  if (!strcmp(buf, "yes")) { while (next()) { int c[MC], n = 0, t; char *p = buf + 1; for (t = 0; t < ntile && tile[t].name != buf[0]; t++); if (t == ntile || tile[t].count-- <= 0) wrong(); while (*p == ' ') { if (n == MC) wrong(); c[n++] = cellno(p + 1, &p); } if (*p || n != tile[t].n) wrong(); int ok = 0; for (int i = 0; i < npl[t] && !ok; i++) { ok = 1; for (int j = 0; j < n; j++) ok &= pl[t][i].cell[j] == c[j]; } if (!ok) wrong(); for (int j = 0; j < n; j++) { if (full[c[j]]) wrong(); full[c[j]] = 1; } } for (int i = 0; i < N; i++) if (!full[i]) wrong(); puts("right: covered"); return 0; }
  if (strcmp(buf, "no")) wrong();
  for (;;) { long at = ftell(in); if (!next()) wrong(); if (strncmp(buf, "colouring ", 10)) { fseek(in, at, SEEK_SET); line--; break; } char n; int m; if (sscanf(buf, "colouring %c %d", &n, &m) != 2 || !isalpha((unsigned char)n) || m < 1 || m > 1000) wrong(); Colour *k = col[(unsigned char)n] = (Colour *)calloc(1, sizeof *k); k->m = m; int seen = 0; for (int r = 0; r < rows; r++) { if (!next()) wrong(); for (int c = 0; buf[c]; c++) if (buf[c] != '.' && buf[c] != ' ') { Cell x = { r, c }; x.c += shifted; int q = find(x); if (q < 0 || !(isdigit((unsigned char)buf[c]) || islower((unsigned char)buf[c]))) wrong(); k->w[q] = isdigit((unsigned char)buf[c]) ? buf[c] - '0' : buf[c] - 'a' + 10; seen++; } } if (seen != N) wrong(); }
  prove(); if (next() && strcmp(BAD, "notend")) wrong(); puts("right: cannot be covered"); return 0; }

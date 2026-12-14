/* ffdrive.c -- forecast driver (C89). Reads a network file and a boundary CSV, calls floodkern, writes outflows.
   Build: cc -O2 -o ffdrive ffdrive.c -I../include -L../lib -lfloodkern */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "floodkern.h"

#define MAXB 16
#define MAXT 4000

static double inflow[MAXB * MAXT];

int main(int argc, char **argv)
{
    FILE *f;
    char line[4096];
    int err = 0, nb = 0, nt = 0, i, t, n;
    fk_net *net;
    double *out;
    if (argc < 4) {
        fprintf(stderr, "usage: ffdrive NETWORK BOUNDARY.csv OUT.csv\n");
        return 2;
    }
    net = fk_load(argv[1], &err);
    if (!net) {
        fprintf(stderr, "fk_load failed: %d\n", err);
        return 1;
    }
    f = fopen(argv[2], "r");
    if (!f) { perror(argv[2]); return 1; }
    if (fgets(line, sizeof line, f)) {               /* header: step,time,b1,b2,... */
        char *p = line;
        for (; *p; p++) if (*p == ',') nb++;
        nb -= 1;
    }
    while (fgets(line, sizeof line, f) && nt < MAXT) {
        char *p = strchr(line, ',');
        if (!p) break;
        p = strchr(p + 1, ',');
        for (i = 0; i < nb && p; i++) {
            inflow[i * MAXT + nt] = atof(p + 1);
            p = strchr(p + 1, ',');
        }
        nt++;
    }
    fclose(f);
    {   /* compact to nb x nt */
        double *in = malloc(sizeof(double) * nb * nt);
        for (i = 0; i < nb; i++) for (t = 0; t < nt; t++) in[i * nt + t] = inflow[i * MAXT + t];
        n = fk_nreach(net);
        out = malloc(sizeof(double) * n * nt);
        err = fk_route(net, in, nb, nt, out);
        free(in);
    }
    if (err != FK_OK) { fprintf(stderr, "fk_route failed: %d\n", err); return 1; }
    f = fopen(argv[3], "w");
    fprintf(f, "step");
    for (i = 0; i < n; i++) fprintf(f, ",%s", fk_reach_id(net, i));
    fprintf(f, "\n");
    for (t = 0; t < nt; t++) {
        fprintf(f, "%d", t);
        for (i = 0; i < n; i++) fprintf(f, ",%.2f", out[i * nt + t]);
        fprintf(f, "\n");
    }
    fclose(f);
    free(out);
    fk_free(net);
    return 0;
}

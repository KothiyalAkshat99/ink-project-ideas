/* v2_caller.c -- checks the v2 additions. Prints the version's major digit, then member/step/reach outflows. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "floodkern2.h"

int main(int argc, char **argv)
{
    int err = 0, nb, nt, nmem = 3, i, t, m, n;
    double *in, *out;
    FILE *f;
    fk_net *net;
    if (argc < 4) return 2;
    nb = atoi(argv[3]);
    printf("major %c\n", fk2_version()[0]);
    net = fk_load(argv[1], &err);
    f = fopen(argv[2], "rb");
    fseek(f, 0, SEEK_END);
    nt = (int)(ftell(f) / (long)sizeof(double)) / (nb * nmem);
    fseek(f, 0, SEEK_SET);
    in = malloc(sizeof(double) * nmem * nb * nt);
    if (fread(in, sizeof(double), (size_t)(nmem * nb * nt), f) != (size_t)(nmem * nb * nt)) return 1;
    fclose(f);
    n = fk_nreach(net);
    out = malloc(sizeof(double) * nmem * n * nt);
    err = fk2_route_ensemble(net, in, nmem, nb, nt, 2, out);
    if (err) { printf("ensemble error %d %s\n", err, fk2_last_error()); return 1; }
    for (m = 0; m < nmem; m++)
        for (t = 0; t < nt; t += 120)
            for (i = 0; i < n; i++)
                printf("%d %d %s %.1f\n", m, t, fk_reach_id(net, i), out[((size_t)m * n + i) * nt + t]);
    err = fk2_route_ensemble(net, in, nmem, nb, nt, 0, out);
    printf("threads=0 -> %d\n", err);
    fk_free(net);
    return 0;
}

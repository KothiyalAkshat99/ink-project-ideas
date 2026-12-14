/* v1_caller.c -- an old caller of the v1 interface (from the 2019 student project), never recompiled against v2.
   Prints the outflow of every reach at steps 0, 100, 200, ... with 1 decimal. */
#include <stdio.h>
#include <stdlib.h>
#include "floodkern.h"

int main(int argc, char **argv)
{
    int err = 0, nb, nt, i, t, n;
    double *in, *out;
    FILE *f;
    fk_net *net;
    if (argc < 4) return 2;
    nb = atoi(argv[3]);
    net = fk_load(argv[1], &err);
    if (!net) { printf("load error %d\n", err); return 1; }
    f = fopen(argv[2], "rb");                 /* raw little-endian doubles, nb x nt */
    fseek(f, 0, SEEK_END);
    nt = (int)(ftell(f) / (long)sizeof(double)) / nb;
    fseek(f, 0, SEEK_SET);
    in = malloc(sizeof(double) * nb * nt);
    if (fread(in, sizeof(double), (size_t)(nb * nt), f) != (size_t)(nb * nt)) return 1;
    fclose(f);
    n = fk_nreach(net);
    out = malloc(sizeof(double) * n * nt);
    err = fk_route(net, in, nb, nt, out);
    if (err) { printf("route error %d\n", err); return 1; }
    for (t = 0; t < nt; t += 100)
        for (i = 0; i < n; i++)
            printf("%d %s %.1f\n", t, fk_reach_id(net, i), out[i * nt + t]);
    printf("bad path -> %s\n", fk_load("/nonexistent/net.cfg", &err) == NULL && err == FK_ERR_FILE ? "FK_ERR_FILE" : "WRONG");
    fk_free(net);
    free(in);
    free(out);
    return 0;
}

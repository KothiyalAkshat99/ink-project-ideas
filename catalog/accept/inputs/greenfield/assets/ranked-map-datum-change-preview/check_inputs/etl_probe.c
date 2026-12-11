/* ETL probe: what the nightly asset ETL will call. Compiled by the checks against the product's header and library. */
#include <stdio.h>
#include "datumshift.h"

int main(int argc, char **argv) {
    const double pts[3][2] = {{472021.934, 6516926.392}, {480099.431, 6508422.857}, {435396.090, 6519216.603}};
    ds_ctx *ctx = NULL;
    if (argc < 2 || ds_open(argv[1], &ctx) != DS_OK) { fprintf(stderr, "open failed\n"); return 2; }
    for (int i = 0; i < 3; i++) {
        double e2 = 0, n2 = 0;
        int rc = ds_mga94_to_mga2020(ctx, 56, pts[i][0], pts[i][1], &e2, &n2);
        if (rc == DS_OUTSIDE_GRID) printf("OUTSIDE\n");
        else if (rc != DS_OK) printf("ERROR %d\n", rc);
        else printf("%.3f %.3f\n", e2, n2);
    }
    ds_close(ctx);
    return 0;
}

/* floodkern2.h -- v2 additions (Nusrat's draft, agreed with the driver maintainers). v1 (floodkern.h) stays
   exactly as it is: same symbols, same behaviour, so programs built against v1 keep working without recompiling. */
#ifndef FLOODKERN2_H
#define FLOODKERN2_H
#include "floodkern.h"
#ifdef __cplusplus
extern "C" {
#endif

#define FK_ABI_VERSION 2
#define FK_ERR_THREADS 5

/* "2.<minor>.<patch>" */
const char *fk2_version(void);
/* route nmem ensemble members at once. members: nmem x nb x nt (member, then boundary in file order, then step);
   out: nmem x nreach x nt. threads >= 1 (anything else: FK_ERR_THREADS); results must not depend on threads. */
int fk2_route_ensemble(fk_net *net, const double *members, int nmem, int nb, int nt, int threads, double *out);
/* text of the last error on this thread, "" if none */
const char *fk2_last_error(void);

#ifdef __cplusplus
}
#endif
#endif

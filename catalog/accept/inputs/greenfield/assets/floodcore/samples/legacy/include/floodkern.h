/* floodkern.h -- C interface of the flood routing kernel (v1, 2009). Used by ffdrive and the Python scripts. */
#ifndef FLOODKERN_H
#define FLOODKERN_H
#ifdef __cplusplus
extern "C" {
#endif

typedef struct fk_net fk_net;               /* opaque network handle */

#define FK_OK 0
#define FK_ERR_FILE 1
#define FK_ERR_PARSE 2
#define FK_ERR_ARG 3

/* load a network file (keyword format, see the manual); NULL on failure, *err set */
fk_net *fk_load(const char *path, int *err);
/* number of reaches, and the id of reach i (0-based, in file order); the string stays valid until fk_free */
int fk_nreach(const fk_net *net);
const char *fk_reach_id(const fk_net *net, int i);
/* route nt steps. inflow: nb x nt values, boundary reaches in file order, row-major (boundary 0 all steps, then
   boundary 1...). out: nreach x nt values, reaches in file order, row-major. Units as the network file says. */
int fk_route(fk_net *net, const double *inflow, int nb, int nt, double *out);
/* units: 0 = SI (m3/s, m), 1 = cusec and feet. Overrides the file. */
int fk_set_units(fk_net *net, int units);
void fk_free(fk_net *net);

#ifdef __cplusplus
}
#endif
#endif

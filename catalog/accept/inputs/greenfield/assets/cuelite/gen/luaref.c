#define _POSIX_C_SOURCE 200809L
/* luaref: the reference effect runner behind cuelite's truth files (hand-written for the card, 2026-12-14).
 * Runs ONE effect activation as docs/EFFECTS.md says (s2 API, s3 sandbox) on the vendored Lua 5.4.7 and prints
 * what the host must see per frame. Job on stdin:
 *   line 1  script path            line 2  N (fixtures)       line 3  K (frames to run)
 *   line 4  params as k=v words (may be empty)                line 5  N base levels
 *   line 6  mode: efficient | naive   (naive reloads the chunk and builds a new out table every frame; used only to
 *           calibrate the s4 bounds)
 * With LUAREF_EXACT=1 in the environment the hook runs every instruction (exact counts, slow).
 * Output: "F x1 .. xN" per frame (x = the clamped number as a C99 hex float, or b = not a number: keep the cue level), "F PRINT text", "F STOP instructions|memory|error: msg", then
 *         "STATS instructions=I allocs=A" (I = 100 x count-hook calls, A = allocator calls giving a new or larger block).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "lua.h"
#include "lauxlib.h"
#include "lualib.h"

#define MEMCAP 524288
#define LOAD_BUDGET 500000
#define FRAME_BUDGET 50000
static long HOOK_EVERY = 100;  /* LUAREF_EXACT=1 counts every instruction (s4 calibration) */

typedef struct { size_t used; long allocs; int refused; } Mem;
static Mem mem;
static long hooks, budget, spent;
static int over;
static long frame_no;

static void *alloc(void *ud, void *ptr, size_t osize, size_t nsize) {
  Mem *m = (Mem *)ud;
  size_t old = ptr ? osize : 0;
  if (nsize == 0) { free(ptr); m->used -= old; return NULL; }
  if (m->used - old + nsize > MEMCAP) { m->refused = 1; return NULL; }
  void *p = realloc(ptr, nsize);
  if (!p) { m->refused = 1; return NULL; }
  if (!ptr || nsize > old) m->allocs++;
  m->used = m->used - old + nsize;
  return p;
}

static void hook(lua_State *L, lua_Debug *ar) {
  (void)ar;
  hooks++;
  spent += HOOK_EVERY;
  if (spent > budget) {
    over = 1;
    lua_sethook(L, hook, LUA_MASKCOUNT, 1);
    luaL_error(L, "instruction budget");
  }
}

static int l_print(lua_State *L) {
  int n = lua_gettop(L);
  luaL_Buffer b;
  luaL_buffinit(L, &b);
  for (int i = 1; i <= n; i++) {
    if (i > 1) luaL_addchar(&b, '\t');
    luaL_tolstring(L, i, NULL);
    luaL_addvalue(&b);
  }
  luaL_pushresult(&b);
  printf("%ld PRINT %s\n", frame_no, lua_tostring(L, -1));
  return 0;
}

static const char *script, *paramline;
static int N;

static void nilglobal(lua_State *L, const char *lib, const char *name) {
  if (lib) { lua_getglobal(L, lib); lua_pushnil(L); lua_setfield(L, -2, name); lua_pop(L, 1); }
  else { lua_pushnil(L); lua_setglobal(L, name); }
}

static lua_State *newstate(void) {
  lua_State *L = lua_newstate(alloc, &mem);
  if (!L) return NULL;
  static const luaL_Reg libs[] = {{LUA_GNAME, luaopen_base}, {LUA_STRLIBNAME, luaopen_string},
    {LUA_TABLIBNAME, luaopen_table}, {LUA_MATHLIBNAME, luaopen_math}, {LUA_UTF8LIBNAME, luaopen_utf8}, {NULL, NULL}};
  for (const luaL_Reg *l = libs; l->func; l++) { luaL_requiref(L, l->name, l->func, 1); lua_pop(L, 1); }
  const char *gone[] = {"dofile", "loadfile", "load", "require", "collectgarbage", NULL};
  for (int i = 0; gone[i]; i++) nilglobal(L, NULL, gone[i]);
  nilglobal(L, "math", "random"); nilglobal(L, "math", "randomseed");
  nilglobal(L, "string", "dump");
  lua_pushcfunction(L, l_print); lua_setglobal(L, "print");
  lua_pushinteger(L, N); lua_setglobal(L, "N");
  lua_newtable(L);
  char *pl = strdup(paramline), *save = NULL;
  for (char *w = strtok_r(pl, " \t\r\n", &save); w; w = strtok_r(NULL, " \t\r\n", &save)) {
    char *eq = strchr(w, '=');
    if (!eq) continue;
    *eq = 0;
    const char *v = eq + 1;
    if (lua_stringtonumber(L, v) == 0) lua_pushstring(L, v);
    lua_setfield(L, -2, w);
  }
  free(pl);
  lua_setglobal(L, "params");
  return L;
}

static char *src; static size_t srclen;

/* returns 0 ok, else prints STOP */
static int run_protected(lua_State *L, int nargs, long b) {
  budget = b; spent = 0; over = 0;
  lua_sethook(L, hook, LUA_MASKCOUNT, HOOK_EVERY);
  int rc = lua_pcall(L, nargs, 0, 0);
  lua_sethook(L, NULL, 0, 0);
  if (over) { printf("%ld STOP instructions\n", frame_no); return 1; }
  if (mem.refused || rc == LUA_ERRMEM) { printf("%ld STOP memory\n", frame_no); return 1; }
  if (rc != LUA_OK) {
    const char *msg = lua_tostring(L, -1);
    printf("%ld STOP error: %s\n", frame_no, msg ? msg : "(error object is not a string)");
    return 1;
  }
  return 0;
}

static int load(lua_State *L) {
  if (luaL_loadbuffer(L, src, srclen, script) != LUA_OK) {
    if (mem.refused) { printf("%ld STOP memory\n", frame_no); return 1; }
    printf("%ld STOP error: %s\n", frame_no, lua_tostring(L, -1));
    return 1;
  }
  if (run_protected(L, 0, LOAD_BUDGET)) return 1;
  lua_getglobal(L, "frame");
  int isf = lua_isfunction(L, -1);
  lua_pop(L, 1);
  if (!isf) { printf("%ld STOP error: no frame function\n", frame_no); return 1; }
  return 0;
}

int main(void) {
  char line[65536], path[4096], params[65536];
  if (getenv("LUAREF_EXACT")) HOOK_EVERY = 1;
  if (!fgets(path, sizeof path, stdin)) return 2;
  path[strcspn(path, "\r\n")] = 0;
  script = path;
  if (!fgets(line, sizeof line, stdin)) return 2;
  N = atoi(line);
  if (!fgets(line, sizeof line, stdin)) return 2;
  long K = atol(line);
  if (!fgets(params, sizeof params, stdin)) params[0] = 0;
  paramline = params;
  int *base = calloc(N + 1, sizeof(int));
  for (int i = 1; i <= N; i++) if (scanf("%d", &base[i]) != 1) return 2;
  char mode[32] = "efficient";
  if (scanf("%31s", mode) != 1) strcpy(mode, "efficient");
  int naive = strcmp(mode, "naive") == 0;
  FILE *f = fopen(script, "rb");
  if (!f) { printf("0 STOP error: cannot open %s\n", script); return 0; }
  fseek(f, 0, SEEK_END); srclen = ftell(f); fseek(f, 0, SEEK_SET);
  src = malloc(srclen + 1);
  if (fread(src, 1, srclen, f) != srclen) { fclose(f); return 2; }
  fclose(f);
  frame_no = 0;
  lua_State *L = newstate();
  if (!L) { printf("0 STOP memory\n"); goto done; }
  if (load(L)) goto done;
  lua_createtable(L, N, 0);
  int outref = luaL_ref(L, LUA_REGISTRYINDEX);
  for (long k = 0; k < K; k++) {
    frame_no = k;
    if (naive && k > 0) { if (load(L)) goto done; }
    if (naive) { lua_newtable(L); } else { lua_rawgeti(L, LUA_REGISTRYINDEX, outref); }
    for (int i = 1; i <= N; i++) { lua_pushinteger(L, base[i]); lua_rawseti(L, -2, i); }
    lua_getglobal(L, "frame");
    lua_pushnumber(L, (double)k / 44.0);
    lua_pushvalue(L, -3);
    if (run_protected(L, 2, FRAME_BUDGET)) goto done;
    printf("%ld", k);
    for (int i = 1; i <= N; i++) {
      lua_rawgeti(L, -1, i);
      if (lua_type(L, -1) == LUA_TNUMBER) {
        double x = lua_tonumber(L, -1);
        if (isnan(x)) x = 0;
        if (x < 0) x = 0;
        if (x > 255) x = 255;
        printf(" %a", x);
      } else {
        printf(" b");
      }
      lua_pop(L, 1);
    }
    printf("\n");
    lua_pop(L, 1);
  }
done:
  printf("STATS instructions=%ld allocs=%ld\n", hooks * HOOK_EVERY, mem.allocs);
  return 0;
}

"""The rcd C project (robot-cell daemon) used to make genuine ELF objects, archives and executables.

Shared by gen/build_c.py (compiles the code states with gcc/ar, non-reproducible across toolchains) and
gen/build.py (assembles CI build trees from the prebuilt states, pure Python, deterministic).

A *code state* is a dict of per-file revisions (+ an optional trace flag). Version string, __DATE__/__TIME__ stamp
and ELF build-id are compiled with fixed placeholders and patched per build by gen/build.py; gen/build_c.py proves
that patching gives the same bytes as compiling with the real values (self-test).
"""
import random

SRC = "/builds/rc7/rcd"            # GIT_CLONE_PATH used on every runner
BLD = SRC + "/build"

VERSION_PLACEHOLDER = "Z.Z.Z+gzzzzzzzzzz"            # 17 chars, e.g. 4.7.1+g3c9e0d2c41
STAMP_PLACEHOLDER = "Jan  1 1970 00:00:00"           # SOURCE_DATE_EPOCH=0
BUILD_ID_PLACEHOLDER = "5a17c0de5a17c0de5a17c0de5a17c0de"   # 16 bytes, like --build-id=uuid

CFLAGS = "-O2 -DNDEBUG -std=gnu11 -Wall -Wextra -ffile-prefix-map=%s=." % SRC
DEFINES = "-DRC_BOARD_RC7=1"
INCLUDES = "-I%s/include -I%s/generated" % (SRC, BLD)

# target -> (rule kind, sources)
LIBS = {
    "core": ["src/core/ring.c", "src/core/crc32.c", "src/core/log.c"],
    "motion": ["src/motion/pid.c", "src/motion/kinematics.c", "src/motion/trajectory.c"],
    "comm": ["src/comm/ecat_frame.c", "src/comm/modbus.c"],
}
EXES = {
    "rcd": (["src/app/main.c", "src/app/about.c", "src/app/config.c"], ["motion", "comm", "core"]),
    "rctool": (["tools/rctool.c"], ["comm", "core"]),
}
LEGACY = {  # objects left behind in long-lived warm build dirs (sources deleted in 2026)
    "motion": ["src/motion/kinematics_legacy.c"],
    "comm": ["src/comm/canopen.c"],
}
GENERATED = "generated/version_gen.h"
USES_VERSION = {"src/comm/modbus.c", "src/app/about.c"}


def obj_path(target, src):
    return "CMakeFiles/%s.dir/%s.o" % (target, src)


def objects():
    """[(target, src, objpath)] in CMake order."""
    out = []
    for t, srcs in LIBS.items():
        out += [(t, s, obj_path(t, s)) for s in srcs]
    for t, (srcs, _) in EXES.items():
        out += [(t, s, obj_path(t, s)) for s in srcs]
    return out


def rev_key(src):
    return {
        "src/core/ring.c": "ring", "src/core/crc32.c": "crc", "src/core/log.c": "log",
        "src/motion/pid.c": "pid", "src/motion/kinematics.c": "kin", "src/motion/trajectory.c": "traj",
        "src/comm/ecat_frame.c": "ecat", "src/comm/modbus.c": "modbus", "src/app/main.c": "main",
        "src/app/about.c": "about", "src/app/config.c": "config", "tools/rctool.c": "tool",
        "src/motion/kinematics_legacy.c": "legacy", "src/comm/canopen.c": "legacy",
    }[src]


def _vals(tag, rev, n, lo, hi, nd=3):
    r = random.Random("%s:%d" % (tag, rev))
    return [round(r.uniform(lo, hi), nd) for _ in range(n)]


def _f(xs):
    return ", ".join("%sf" % x for x in xs)


def render(state):
    """state: {'revs': {key: int}, 'trace': bool} -> {relpath: text}"""
    rv = dict(ring=1, crc=1, log=1, pid=1, kin=1, traj=1, cfg=1, ecat=1, modbus=1, main=1, about=1, config=1,
              tool=1, legacy=1)
    rv.update(state.get("revs", {}))
    f = {}
    f["VERSION"] = "4.7\n"
    f["include/rc/types.h"] = """#ifndef RC_TYPES_H
#define RC_TYPES_H
#include <stdint.h>
#include <stddef.h>

#define RC_AXES 6
typedef struct { float q[RC_AXES]; } rc_joints_t;
typedef struct { float x, y, z, rx, ry, rz; } rc_pose_t;
typedef int32_t rc_status_t;
enum { RC_OK = 0, RC_EFULL = -1, RC_EEMPTY = -2, RC_ERANGE = -3, RC_ECRC = -4 };
#endif
"""
    f["include/rc/ring.h"] = """#ifndef RC_RING_H
#define RC_RING_H
#include "rc/types.h"
typedef struct { uint8_t *buf; size_t cap, head, tail; } rc_ring_t;
void rc_ring_init(rc_ring_t *r, uint8_t *buf, size_t cap);
rc_status_t rc_ring_put(rc_ring_t *r, const uint8_t *src, size_t n);
rc_status_t rc_ring_get(rc_ring_t *r, uint8_t *dst, size_t n);
size_t rc_ring_used(const rc_ring_t *r);
#endif
"""
    f["include/rc/crc32.h"] = """#ifndef RC_CRC32_H
#define RC_CRC32_H
#include "rc/types.h"
uint32_t rc_crc32(const uint8_t *p, size_t n);
int rc_crc32_selftest(void);
#endif
"""
    f["include/rc/log.h"] = """#ifndef RC_LOG_H
#define RC_LOG_H
#include "rc/types.h"
enum { RC_LOG_ERR, RC_LOG_WARN, RC_LOG_INFO, RC_LOG_DEBUG };
void rc_log(int level, const char *fmt, ...) __attribute__((format(printf, 2, 3)));
void rc_log_set_level(int level);
#endif
"""
    f["include/rc/motion_cfg.h"] = """#ifndef RC_MOTION_CFG_H
#define RC_MOTION_CFG_H
/* per-axis limits for the RC-7 arm (rev %d) */
#define RC_CYCLE_US 1000
static const float rc_vmax[6] = {%s};
static const float rc_amax[6] = {%s};
static const float rc_jmax[6] = {%s};
#endif
""" % (rv["cfg"], _f(_vals("v", rv["cfg"], 6, 2.0, 3.6)), _f(_vals("a", rv["cfg"], 6, 8.0, 15.0)),
       _f(_vals("j", rv["cfg"], 6, 60.0, 140.0, 1)))
    f["include/rc/pid.h"] = """#ifndef RC_PID_H
#define RC_PID_H
#include "rc/types.h"
typedef struct { float kp, ki, kd, i, prev, imax; } rc_pid_t;
void rc_pid_init(rc_pid_t *p, int axis);
float rc_pid_step(rc_pid_t *p, float err, float dt);
#endif
"""
    f["include/rc/kinematics.h"] = """#ifndef RC_KINEMATICS_H
#define RC_KINEMATICS_H
#include "rc/types.h"
rc_status_t rc_fk(const rc_joints_t *j, rc_pose_t *out);
rc_status_t rc_check_limits(const rc_joints_t *j, const rc_joints_t *v);
#endif
"""
    f["include/rc/trajectory.h"] = """#ifndef RC_TRAJECTORY_H
#define RC_TRAJECTORY_H
#include "rc/types.h"
typedef struct { float t, pos, vel, acc; } rc_tp_t;
float rc_scurve_time(int axis, float dist);
rc_status_t rc_scurve_sample(int axis, float dist, float t, rc_tp_t *out);
#endif
"""
    f["include/rc/ecat.h"] = """#ifndef RC_ECAT_H
#define RC_ECAT_H
#include "rc/types.h"
size_t rc_ecat_build_pdo(uint8_t *frame, size_t cap, const rc_joints_t *target, uint16_t seq);
rc_status_t rc_ecat_parse_pdo(const uint8_t *frame, size_t n, rc_joints_t *actual);
#endif
"""
    f["include/rc/modbus.h"] = """#ifndef RC_MODBUS_H
#define RC_MODBUS_H
#include "rc/types.h"
size_t rc_modbus_device_id(uint8_t *out, size_t cap, uint8_t object_id);
rc_status_t rc_modbus_check(const uint8_t *adu, size_t n);
#endif
"""
    f["include/rc/about.h"] = """#ifndef RC_ABOUT_H
#define RC_ABOUT_H
extern const char rc_build_stamp[];
extern const char rc_support_line[];
const char *rc_version(void);
void rc_print_about(void);
#endif
"""
    f["include/rc/config.h"] = """#ifndef RC_CONFIG_H
#define RC_CONFIG_H
#include "rc/types.h"
typedef struct { int cell; int axes; float cycle_ms; char fieldbus[16]; } rc_config_t;
rc_status_t rc_config_load(const char *path, rc_config_t *cfg);
#endif
"""
    f["src/core/ring.c"] = """#include <string.h>
#include "rc/ring.h"

void rc_ring_init(rc_ring_t *r, uint8_t *buf, size_t cap)
{
    r->buf = buf; r->cap = cap; r->head = r->tail = 0;
}

size_t rc_ring_used(const rc_ring_t *r)
{
    return (r->head + r->cap - r->tail) %% r->cap;
}

rc_status_t rc_ring_put(rc_ring_t *r, const uint8_t *src, size_t n)
{
    if (n > r->cap - 1 - rc_ring_used(r))
        return RC_EFULL;
    for (size_t i = 0; i < n; i++) {
        r->buf[r->head] = src[i];
        r->head = (r->head + 1) %% r->cap;
    }
    return RC_OK;
}

rc_status_t rc_ring_get(rc_ring_t *r, uint8_t *dst, size_t n)
{
    if (n > rc_ring_used(r))
        return RC_EEMPTY;
    for (size_t i = 0; i < n; i++) {
        dst[i] = r->buf[r->tail];
        r->tail = (r->tail + 1) %% r->cap;
    }
    return RC_OK;  /* rev %d */
}
""" % rv["ring"]
    crc_vec = random.Random("crc:%d" % rv["crc"])
    vec = "".join(chr(crc_vec.randint(0x41, 0x5a)) for _ in range(9 + rv["crc"]))
    f["src/core/crc32.c"] = """#include "rc/crc32.h"

static uint32_t table[256];
static int table_ready;

static void build_table(void)
{
    for (uint32_t i = 0; i < 256; i++) {
        uint32_t c = i;
        for (int k = 0; k < 8; k++)
            c = (c & 1) ? 0xEDB88320u ^ (c >> 1) : c >> 1;
        table[i] = c;
    }
    table_ready = 1;
}

uint32_t rc_crc32(const uint8_t *p, size_t n)
{
    uint32_t c = 0xFFFFFFFFu;
    if (!table_ready)
        build_table();
    while (n--)
        c = table[(c ^ *p++) & 0xFF] ^ (c >> 8);
    return c ^ 0xFFFFFFFFu;
}

int rc_crc32_selftest(void)
{
    static const uint8_t v[] = "%s";
    return rc_crc32(v, sizeof v - 1) != 0;
}
""" % vec
    f["src/core/log.c"] = """#include <stdarg.h>
#include <stdio.h>
#include "rc/log.h"

static int g_level = RC_LOG_INFO;
static const char *const names[] = {"ERR", "WRN", "INF", "DBG"};

void rc_log_set_level(int level) { g_level = level; }

void rc_log(int level, const char *fmt, ...)
{
    va_list ap;
    if (level > g_level)
        return;
    fprintf(stderr, "[rcd %%s] ", names[level & 3]);
    va_start(ap, fmt);
    vfprintf(stderr, fmt, ap);
    va_end(ap);
    fputc('\\n', stderr);
}
/* log format rev %d */
""" % rv["log"]
    gains = _vals("pid", rv["pid"], 18, 0.05, 40.0)
    imax = _vals("imax", rv["pid"], 6, 0.5, 4.0)
    clamp = "" if rv["pid"] < 2 else """    if (p->i > p->imax) p->i = p->imax;          /* anti-windup clamp */
    if (p->i < -p->imax) p->i = -p->imax;
"""
    f["src/motion/pid.c"] = """#include "rc/pid.h"

static const float gains[6][3] = {
    {%s}, {%s}, {%s},
    {%s}, {%s}, {%s},
};
static const float imax[6] = {%s};

void rc_pid_init(rc_pid_t *p, int axis)
{
    p->kp = gains[axis][0]; p->ki = gains[axis][1]; p->kd = gains[axis][2];
    p->i = 0.0f; p->prev = 0.0f; p->imax = imax[axis];
}

float rc_pid_step(rc_pid_t *p, float err, float dt)
{
    float d = (err - p->prev) / dt;
    p->i += err * dt;
%s    p->prev = err;
    return p->kp * err + p->ki * p->i + p->kd * d;
}
""" % tuple([_f(gains[i * 3:i * 3 + 3]) for i in range(6)] + [_f(imax), clamp])
    links = _vals("dh", rv["kin"], 6, 0.08, 0.72)
    f["src/motion/kinematics.c"] = """#include <math.h>
#include "rc/kinematics.h"
#include "rc/motion_cfg.h"

static const float link_len[6] = {%s};

rc_status_t rc_fk(const rc_joints_t *j, rc_pose_t *out)
{
    float x = 0, y = 0, z = link_len[0], a = 0;
    for (int i = 1; i < RC_AXES; i++) {
        a += j->q[i];
        x += link_len[i] * cosf(j->q[0]) * cosf(a);
        y += link_len[i] * sinf(j->q[0]) * cosf(a);
        z += link_len[i] * sinf(a);
    }
    out->x = x; out->y = y; out->z = z;
    out->rx = j->q[3]; out->ry = j->q[4]; out->rz = j->q[5];
    return RC_OK;
}

rc_status_t rc_check_limits(const rc_joints_t *j, const rc_joints_t *v)
{
    for (int i = 0; i < RC_AXES; i++)
        if (fabsf(v->q[i]) > rc_vmax[i] || fabsf(j->q[i]) > 3.1f)
            return RC_ERANGE;
    return RC_OK;
}
""" % _f(links)
    trace = state.get("trace")
    f["src/motion/trajectory.c"] = """#include <math.h>
#include "rc/trajectory.h"
#include "rc/motion_cfg.h"
#ifdef RC_TRACE
#include "rc/log.h"
#endif

float rc_scurve_time(int axis, float dist)
{
    float j = rc_jmax[axis], a = rc_amax[axis], v = rc_vmax[axis];
    float tj = a / j, ta = v / a - tj;
    if (ta < 0) ta = 0;
    return 2 * tj + ta + fabsf(dist) / v * %sf;
}

rc_status_t rc_scurve_sample(int axis, float dist, float t, rc_tp_t *out)
{
    float T = rc_scurve_time(axis, dist);
    if (t < 0 || t > T)
        return RC_ERANGE;
    float s = t / T;
    out->t = t;
    out->pos = dist * (10 * s * s * s - 15 * s * s * s * s + 6 * s * s * s * s * s);
    out->vel = dist / T * (30 * s * s - 60 * s * s * s + 30 * s * s * s * s);
    out->acc = dist / (T * T) * (60 * s - 180 * s * s + 120 * s * s * s);
#ifdef RC_TRACE
    rc_log(RC_LOG_DEBUG, "scurve ax%%d t=%%.4f pos=%%.5f", axis, (double)t, (double)out->pos);
#endif
    return RC_OK;
}
""" % _vals("tr", rv["traj"], 1, 0.9, 1.1)[0]
    f["src/comm/ecat_frame.c"] = """#include <string.h>
#include "rc/ecat.h"
#include "rc/crc32.h"

#define PDO_HDR 4

size_t rc_ecat_build_pdo(uint8_t *frame, size_t cap, const rc_joints_t *target, uint16_t seq)
{
    size_t n = PDO_HDR + sizeof target->q + 4;
    if (cap < n)
        return 0;
    frame[0] = 0x10; frame[1] = 0x%02x;
    frame[2] = (uint8_t)seq; frame[3] = (uint8_t)(seq >> 8);
    memcpy(frame + PDO_HDR, target->q, sizeof target->q);
    uint32_t c = rc_crc32(frame, n - 4);
    memcpy(frame + n - 4, &c, 4);
    return n;
}

rc_status_t rc_ecat_parse_pdo(const uint8_t *frame, size_t n, rc_joints_t *actual)
{
    uint32_t c;
    if (n != PDO_HDR + sizeof actual->q + 4)
        return RC_ERANGE;
    memcpy(&c, frame + n - 4, 4);
    if (c != rc_crc32(frame, n - 4))
        return RC_ECRC;
    memcpy(actual->q, frame + PDO_HDR, sizeof actual->q);
    return RC_OK;
}
""" % (0x20 + rv["ecat"])
    f["src/comm/modbus.c"] = """#include <string.h>
#include "rc/modbus.h"
#include "version_gen.h"

static const char *const ident[] = {"RC-7 cell controller", "RCD", RC_VERSION_FULL};

/* Modbus function 0x2B / MEI 0x0E: read device identification (basic objects 0..2) */
size_t rc_modbus_device_id(uint8_t *out, size_t cap, uint8_t object_id)
{
    if (object_id > 2)
        return 0;
    size_t len = strlen(ident[object_id]);
    if (cap < len + 2)
        return 0;
    out[0] = object_id;
    out[1] = (uint8_t)len;
    memcpy(out + 2, ident[object_id], len);
    return len + 2;
}

rc_status_t rc_modbus_check(const uint8_t *adu, size_t n)
{
    return (n >= 4 && n <= %d && adu[0] != 0) ? RC_OK : RC_ERANGE;
}
""" % (256 + rv["modbus"] - 1)
    f["src/app/about.c"] = """#include <stdio.h>
#include "rc/about.h"
#include "version_gen.h"

const char rc_build_stamp[] = __DATE__ " " __TIME__;
const char rc_support_line[] = "service hotline: internal ext. %d";

const char *rc_version(void)
{
    return RC_VERSION_FULL;
}

void rc_print_about(void)
{
    printf("rcd %%s (built %%s)\\n%%s\\n", rc_version(), rc_build_stamp, rc_support_line);
}
""" % (4200 + rv["about"])
    f["src/app/config.c"] = """#include <stdio.h>
#include <string.h>
#include "rc/config.h"

rc_status_t rc_config_load(const char *path, rc_config_t *cfg)
{
    char line[128];
    FILE *fp = fopen(path, "r");
    cfg->cell = 0; cfg->axes = RC_AXES; cfg->cycle_ms = %d.0f;
    strcpy(cfg->fieldbus, "ethercat");
    if (!fp)
        return RC_EEMPTY;
    while (fgets(line, sizeof line, fp)) {
        if (sscanf(line, "cell = %%d", &cfg->cell) == 1) continue;
        if (sscanf(line, "cycle_ms = %%f", &cfg->cycle_ms) == 1) continue;
        sscanf(line, "fieldbus = %%15s", cfg->fieldbus);
    }
    fclose(fp);
    return RC_OK;
}
""" % rv["config"]
    f["src/app/main.c"] = """#include <stdio.h>
#include <string.h>
#include "rc/about.h"
#include "rc/config.h"
#include "rc/crc32.h"
#include "rc/ecat.h"
#include "rc/kinematics.h"
#include "rc/log.h"
#include "rc/pid.h"
#include "rc/trajectory.h"

int main(int argc, char **argv)
{
    rc_config_t cfg;
    rc_pid_t pid[RC_AXES];
    rc_joints_t j = {{0}}, v = {{0}};
    rc_pose_t pose;
    uint8_t frame[64];

    if (argc > 1 && strcmp(argv[1], "--version") == 0) {
        rc_print_about();
        return 0;
    }
    rc_config_load(argc > 2 ? argv[2] : "/etc/rcd/cell.conf", &cfg);
    if (!rc_crc32_selftest())
        rc_log(RC_LOG_ERR, "crc self-test failed");
    for (int i = 0; i < RC_AXES; i++)
        rc_pid_init(&pid[i], i);
    rc_fk(&j, &pose);
    if (rc_check_limits(&j, &v) != RC_OK)
        return 2;
    size_t n = rc_ecat_build_pdo(frame, sizeof frame, &j, 1);
    rc_log(RC_LOG_INFO, "cell %%d: %%d axes, %%zu byte PDO, T(axis1)=%%.3f s", cfg.cell, cfg.axes, n,
           (double)rc_scurve_time(0, 1.0f));
    return 0;
}
"""
    f["tools/rctool.c"] = """#include <stdio.h>
#include <string.h>
#include "rc/crc32.h"
#include "rc/modbus.h"

/* rctool: service tool for the cell PC (device id, frame checks) */
int main(int argc, char **argv)
{
    uint8_t buf[64];
    if (argc > 1 && strcmp(argv[1], "ident") == 0) {
        for (uint8_t id = 0; id < 3; id++) {
            size_t n = rc_modbus_device_id(buf, sizeof buf, id);
            printf("%%u: %%.*s\\n", id, (int)(n - 2), (const char *)buf + 2);
        }
        return 0;
    }
    if (argc > 2 && strcmp(argv[1], "crc") == 0) {
        printf("%%08x\\n", rc_crc32((const uint8_t *)argv[2], strlen(argv[2])));
        return 0;
    }
    fprintf(stderr, "usage: rctool ident | crc STRING  (tool rev %d)\\n");
    return 1;
}
""" % rv["tool"]
    f["src/motion/kinematics_legacy.c"] = """#include <math.h>
#include "rc/kinematics.h"
/* pre-2026 closed-form solver, kept for the RC-5 arms */
rc_status_t rc_fk_rc5(const rc_joints_t *j, rc_pose_t *out)
{
    out->x = 0.45f * cosf(j->q[0]) + 0.40f * cosf(j->q[0] + j->q[1]);
    out->y = 0.45f * sinf(j->q[0]) + 0.40f * sinf(j->q[0] + j->q[1]);
    out->z = 0.33f + j->q[2] * 0.1f;
    out->rx = out->ry = 0.0f; out->rz = j->q[3];
    return RC_OK;
}
"""
    f["src/comm/canopen.c"] = """#include <string.h>
#include "rc/types.h"
/* CANopen bridge for the RC-5 gripper (removed with the RC-5 retirement) */
size_t rc_canopen_sdo(uint8_t *out, uint16_t index, uint8_t sub, uint32_t value)
{
    out[0] = 0x23; out[1] = (uint8_t)index; out[2] = (uint8_t)(index >> 8); out[3] = sub;
    memcpy(out + 4, &value, 4);
    return 8;
}
"""
    return f


def version_header(full):
    ver, commit = full.split("+g")
    return ("/* Generated by cmake/gen_version.py -- do not edit */\n"
            "#ifndef RC_VERSION_GEN_H\n#define RC_VERSION_GEN_H\n"
            "#define RC_VERSION \"%s\"\n#define RC_GIT_COMMIT \"%s\"\n"
            "#define RC_VERSION_FULL RC_VERSION \"+g\" RC_GIT_COMMIT\n#endif\n" % (ver, commit))


def compile_cmd(target, src, trace=False):
    o = obj_path(target, src)
    extra = " -DRC_TRACE=1" if (trace and src == "src/motion/trajectory.c") else ""
    return ("/usr/bin/cc %s%s %s %s -MD -MT %s -MF %s.d -o %s -c %s/%s"
            % (DEFINES, extra, INCLUDES, CFLAGS, o, o, o, SRC, src))


def lib_cmd(target, objs):
    return (": && /usr/bin/cmake -E rm -f lib%s.a && /usr/bin/ar qc lib%s.a  %s && /usr/bin/ranlib lib%s.a && :"
            % (target, target, " ".join(objs), target))


def exe_cmd(target, objs, libs):
    return (": && /usr/bin/cc -O2 -DNDEBUG -Wl,--build-id=uuid %s -o %s  %s  -lm && :"
            % (" ".join(objs), target, "  ".join("lib%s.a" % l for l in libs)))


def gen_cmd():
    return ("cd %s && /usr/bin/python3 %s/cmake/gen_version.py --version-file %s/VERSION --out %s/%s"
            % (BLD, SRC, SRC, BLD, GENERATED))


def steps(trace=False):
    """All 18 ninja steps: [(output, rule, explicit_inputs, implicit, order_only, command)] in a valid order."""
    out = [(GENERATED, "CUSTOM_COMMAND", [SRC + "/VERSION", SRC + "/cmake/gen_version.py"], [], [], gen_cmd())]
    for t, srcs in LIBS.items():
        for s in srcs:
            out.append((obj_path(t, s), "C_COMPILER__%s_unscanned_Release" % t, [SRC + "/" + s], [],
                        ["cmake_object_order_depends_target_%s" % t], compile_cmd(t, s, trace)))
    for t, (srcs, _) in EXES.items():
        for s in srcs:
            out.append((obj_path(t, s), "C_COMPILER__%s_unscanned_Release" % t, [SRC + "/" + s], [],
                        ["cmake_object_order_depends_target_%s" % t], compile_cmd(t, s, trace)))
    for t, srcs in LIBS.items():
        objs = [obj_path(t, s) for s in srcs]
        out.append(("lib%s.a" % t, "C_STATIC_LIBRARY_LINKER__%s_Release" % t, objs, [], [], lib_cmd(t, objs)))
    for t, (srcs, libs) in EXES.items():
        objs = [obj_path(t, s) for s in srcs]
        la = ["lib%s.a" % l for l in libs]
        out.append((t, "C_EXECUTABLE_LINKER__%s_Release" % t, objs, la, la, exe_cmd(t, objs, libs)))
    return out


def order_only_phony():
    """cmake_object_order_depends_target_<t>: phony || deps (generated header for comm and rcd)."""
    return {
        "cmake_object_order_depends_target_core": [],
        "cmake_object_order_depends_target_motion": [],
        "cmake_object_order_depends_target_comm": ["cmake_object_order_depends_target_core", GENERATED],
        "cmake_object_order_depends_target_rcd": ["cmake_object_order_depends_target_comm",
                                                  "cmake_object_order_depends_target_core",
                                                  "cmake_object_order_depends_target_motion", GENERATED],
        "cmake_object_order_depends_target_rctool": ["cmake_object_order_depends_target_comm",
                                                     "cmake_object_order_depends_target_core"],
    }


# ---- code states (per-file revisions). Every state is compiled in full by build_c.py.
# Names are referred to by build.py. 'mix' states take some objects from another state (stale objects in warm
# build dirs) and are archived/linked from that mix.
STATES = {
    # s1-s5 / s10 (Nov-Dec 2026, main and release/4.7)
    "m01": {"revs": {}},
    "m02": {"revs": {"pid": 2}},                                  # anti-windup clamp
    "m03": {"revs": {"pid": 2, "traj": 2}},
    "m04": {"revs": {"pid": 2, "traj": 2, "crc": 2}},
    "m04t": {"revs": {"pid": 2, "traj": 2, "crc": 2}, "trace": True},   # nightly with RC_TRACE on trajectory.c
    "m02_stalepid": {"mix": "m02", "take": {"src/motion/pid.c": "m01"}},
    "r01": {"revs": {"about": 2}},                                # release/4.7 (4.7.2)
    "r02": {"revs": {"pid": 2, "about": 2}},                      # release/4.7 + anti-windup backport
    # s6-s8 (December main)
    "m05": {"revs": {"pid": 2, "traj": 2, "crc": 2, "config": 2}},
    "m06": {"revs": {"pid": 2, "traj": 2, "crc": 2, "config": 2, "cfg": 2}},       # jerk limits raised
    "m06_stalekin": {"mix": "m06", "take": {"src/motion/kinematics.c": "m05"}},
    "m07": {"revs": {"pid": 3, "traj": 2, "crc": 2, "config": 2, "cfg": 2}},
    "m07_stalepid": {"mix": "m07", "take": {"src/motion/pid.c": "m06"}},
    "m08": {"revs": {"pid": 4, "traj": 2, "crc": 2, "config": 2, "cfg": 2}},
    "m09": {"revs": {"pid": 4, "traj": 2, "crc": 2, "config": 2, "cfg": 2, "ecat": 2}},
    # s9 (November history)
    "n01": {"revs": {"ring": 2}},
    "n02": {"revs": {"ring": 2, "cfg": 3}},
    "n02_stalekin": {"mix": "n02", "take": {"src/motion/kinematics.c": "n01"}},
    "n03": {"revs": {"ring": 2, "cfg": 3, "log": 2}},
    "n04": {"revs": {"ring": 2, "cfg": 3, "log": 2, "modbus": 2}},
    "n05": {"revs": {"ring": 2, "cfg": 3, "log": 2, "modbus": 2, "tool": 2}},
    "n06": {"revs": {"ring": 2, "cfg": 3, "log": 2, "modbus": 2, "tool": 2, "crc": 3}},
    "n06_stalecrc": {"mix": "n06", "take": {"src/core/crc32.c": "n05"}},
    "n07": {"revs": {"ring": 2, "cfg": 3, "log": 2, "modbus": 2, "tool": 2, "crc": 3, "main": 2}},
    "n08": {"revs": {"ring": 2, "cfg": 3, "log": 2, "modbus": 2, "tool": 2, "crc": 3, "main": 2, "kin": 2}},
}

"""Firmware model, ELF32/DWARF4 writer and sampler for the flamediff card. Hand-written 2026-12-14 (next50, w3).

The "firmware" of a robot vacuum's main MCU (Cortex-M7, Thumb-2) is a call graph of C functions. Each build lays the
functions out in flash; small helpers are inlined from 1.6.0 on. The ELF carries a symbol table (Thumb bit set on
function symbols, $t/$d mapping symbols, file and object symbols) and DWARF 4 (.debug_info with subprograms and
inlined_subroutine chains, .debug_line, .debug_abbrev, .debug_str). The code bytes are filler: no tool here
disassembles. The sampler walks the same model, so every sample's true frames are known.
"""
import hashlib, random, struct

FLASH = 0x08000000
TEXT0 = FLASH + 0x200

FILES = ["boot.c", "motor.c", "lidar.c", "nav.c", "costmap.c", "slam.c", "ui.c", "rtos.c", "isr.c", "math_util.c", "ring.c",
         "crc.c", "board.c", "hal.c", "flashlog.c", "link.c", "selftest.c"]
# cold code: never on a sampled stack, but it fills flash, the symbol table and DWARF as real firmware does
COLD = {
 "boot.c": "reset_entry sys_init clock_init mpu_config cache_enable boot_check_image fault_hardfault_handler fault_dump_regs",
 "hal.c": "hal_gpio_init hal_gpio_write hal_uart_init hal_uart_write hal_spi_init hal_spi_xfer hal_i2c_init hal_i2c_read "
          "hal_i2c_write hal_adc_init hal_tim_init hal_dma_init hal_flash_erase hal_flash_write hal_rcc_config hal_wdg_init hal_wdg_kick",
 "flashlog.c": "log_init log_write log_flush log_format_u32 log_format_f flashlog_append flashlog_rotate flashlog_scan",
 "link.c": "link_init link_poll link_send msg_encode_pose msg_encode_map_tile msg_decode_cmd ota_receive_chunk ota_verify ota_commit",
 "selftest.c": "selftest_motors selftest_lidar selftest_bumpers selftest_battery selftest_report",
}

HDR = {"clamp_f": "math_util.h", "lowpass_f": "math_util.h", "fast_sqrt": "math_util.h", "vec2_norm": "math_util.h",
       "ring_push": "ring.h", "crc8_update": "crc.h"}
INLINE_HELPERS = set(HDR)

# fn: (file, n_stmts, self_weight, static)
FN = {
 "motor_task": ("motor.c", 6, 2, 0), "motor_control_step": ("motor.c", 10, 6, 0), "motor_check_stall": ("motor.c", 7, 3, 1),
 "motor_emergency_stop": ("motor.c", 3, 100, 1), "pid_step": ("motor.c", 12, 14, 1), "read_wheel_encoders": ("motor.c", 8, 10, 0),
 "pwm_set_duty": ("motor.c", 6, 8, 0), "wheel_odometry_update": ("motor.c", 14, 9, 0), "motor_pwm_isr": ("motor.c", 5, 6, 0),
 "lidar_task": ("lidar.c", 6, 2, 0), "lidar_parse_frame": ("lidar.c", 16, 12, 0), "lidar_decode_point": ("lidar.c", 12, 18, 1),
 "lidar_scan_filter": ("lidar.c", 18, 14, 0), "median5": ("lidar.c", 9, 20, 1), "lidar_dma_isr": ("lidar.c", 6, 5, 0),
 "uart_rx_isr": ("lidar.c", 5, 6, 0), "ring_pop": ("ring.c", 6, 9, 0),
 "nav_task": ("nav.c", 7, 2, 0), "nav_plan_step": ("nav.c", 14, 6, 0), "nav_check_bumpers": ("nav.c", 6, 7, 0),
 "grid_astar": ("nav.c", 24, 22, 0), "heap_push": ("nav.c", 9, 12, 1), "heap_pop": ("nav.c", 11, 14, 1),
 "path_smooth": ("nav.c", 12, 10, 0), "bumper_isr": ("nav.c", 4, 5, 0),
 "costmap_update": ("costmap.c", 16, 8, 0), "grid_cost": ("costmap.c", 7, 16, 0), "raytrace_line": ("costmap.c", 14, 18, 0),
 "slam_task": ("slam.c", 6, 2, 0), "scan_match": ("slam.c", 22, 16, 0), "grid_lookup_bilinear": ("slam.c", 12, 24, 1),
 "vec2_rotate": ("slam.c", 7, 14, 0), "fast_atan2": ("slam.c", 9, 16, 0), "pose_graph_update": ("slam.c", 18, 12, 0),
 "ui_task": ("ui.c", 5, 2, 0), "led_animate": ("ui.c", 10, 10, 0), "voice_prompt_poll": ("ui.c", 8, 8, 0),
 "idle_task": ("rtos.c", 3, 1, 0), "idle_wfi": ("rtos.c", 2, 100, 1), "rtos_delay_until": ("rtos.c", 6, 4, 0),
 "rtos_queue_receive": ("rtos.c", 9, 5, 0), "rtos_schedule": ("rtos.c", 14, 12, 0), "rtos_tick": ("rtos.c", 7, 6, 0),
 "SysTick_Handler": ("isr.c", 3, 2, 0), "TIM1_UP_IRQHandler": ("isr.c", 3, 2, 0), "DMA2_Stream0_IRQHandler": ("isr.c", 3, 2, 0),
 "USART3_IRQHandler": ("isr.c", 3, 2, 0), "EXTI15_10_IRQHandler": ("isr.c", 3, 2, 0), "ADC_IRQHandler": ("isr.c", 3, 2, 0),
 "battery_sample_isr": ("board.c", 6, 8, 0), "memcpy_fast": ("board.c", 8, 30, 0),
 "clamp_f": ("math_util.c", 4, 30, 0), "lowpass_f": ("math_util.c", 4, 30, 0), "fast_sqrt": ("math_util.c", 6, 40, 0),
 "vec2_norm": ("math_util.c", 4, 10, 0), "ring_push": ("ring.c", 7, 12, 0), "crc8_update": ("crc.c", 5, 40, 0),
}
for _f, _names in COLD.items():
    for _n in _names.split():
        FN[_n] = (_f, 4 + (sum(map(ord, _n)) % 40), 0, 0)
# fn -> [(callee, weight, n_sites)]
EDGES = {
 "motor_task": [("motor_control_step", 50, 1), ("wheel_odometry_update", 20, 1), ("motor_check_stall", 6, 1), ("rtos_delay_until", 20, 1)],
 "motor_control_step": [("pid_step", 40, 2), ("read_wheel_encoders", 20, 1), ("pwm_set_duty", 15, 1), ("clamp_f", 10, 1)],
 "motor_check_stall": [("read_wheel_encoders", 10, 1), ("motor_emergency_stop", 8, 1)],
 "pid_step": [("clamp_f", 20, 2), ("lowpass_f", 15, 1)],
 "wheel_odometry_update": [("vec2_rotate", 20, 1), ("fast_atan2", 15, 1), ("vec2_norm", 10, 1)],
 "motor_pwm_isr": [("read_wheel_encoders", 10, 1)],
 "lidar_task": [("lidar_parse_frame", 40, 1), ("lidar_scan_filter", 30, 1), ("ring_pop", 10, 1), ("rtos_queue_receive", 20, 1)],
 "lidar_parse_frame": [("crc8_update", 30, 1), ("lidar_decode_point", 40, 1)],
 "lidar_decode_point": [("fast_atan2", 10, 1), ("vec2_rotate", 10, 1)],
 "lidar_scan_filter": [("median5", 30, 1), ("vec2_norm", 20, 2)],
 "vec2_norm": [("fast_sqrt", 30, 1)],
 "lidar_dma_isr": [("ring_push", 20, 1)], "uart_rx_isr": [("ring_push", 10, 1)],
 "ring_push": [("memcpy_fast", 20, 1)],
 "nav_task": [("nav_plan_step", 50, 1), ("nav_check_bumpers", 10, 1), ("rtos_queue_receive", 15, 1)],
 "nav_plan_step": [("grid_astar", 50, 1), ("path_smooth", 20, 1), ("costmap_update", 30, 1)],
 "grid_astar": [("heap_push", 20, 1), ("heap_pop", 20, 1), ("grid_cost", 30, 2), ("fast_sqrt", 10, 1)],
 "path_smooth": [("vec2_norm", 15, 1)],
 "costmap_update": [("grid_cost", 20, 1), ("raytrace_line", 30, 1)],
 "slam_task": [("scan_match", 60, 1), ("pose_graph_update", 20, 1), ("rtos_queue_receive", 10, 1)],
 "scan_match": [("grid_lookup_bilinear", 50, 1), ("vec2_rotate", 20, 1), ("fast_atan2", 10, 1)],
 "pose_graph_update": [("vec2_norm", 10, 1), ("clamp_f", 10, 1)],
 "ui_task": [("led_animate", 30, 1), ("voice_prompt_poll", 20, 1), ("rtos_delay_until", 30, 1)],
 "idle_task": [("idle_wfi", 100, 1)],
 "rtos_delay_until": [("rtos_schedule", 20, 1)], "rtos_queue_receive": [("rtos_schedule", 20, 1)],
 "SysTick_Handler": [("rtos_tick", 20, 1)], "rtos_tick": [("rtos_schedule", 10, 1)],
 "TIM1_UP_IRQHandler": [("motor_pwm_isr", 20, 1)], "DMA2_Stream0_IRQHandler": [("lidar_dma_isr", 20, 1)],
 "USART3_IRQHandler": [("uart_rx_isr", 20, 1)], "EXTI15_10_IRQHandler": [("bumper_isr", 20, 1)],
 "ADC_IRQHandler": [("battery_sample_isr", 20, 1)], "battery_sample_isr": [("lowpass_f", 10, 1)],
}
TASKS = ["motor", "lidar", "nav", "slam", "ui", "idle"]
ROOT = {"motor": "motor_task", "lidar": "lidar_task", "nav": "nav_task", "slam": "slam_task", "ui": "ui_task", "idle": "idle_task"}
ISRS = ["SysTick_Handler", "TIM1_UP_IRQHandler", "DMA2_Stream0_IRQHandler", "USART3_IRQHandler", "EXTI15_10_IRQHandler", "ADC_IRQHandler"]
NORETURN = {"motor_emergency_stop"}


def build_spec(version):
    """Per-build graph changes; returns (fn, edges, inline_set, seed)."""
    fn = {k: list(v) for k, v in FN.items()}
    ed = {k: [list(e) for e in v] for k, v in EDGES.items()}
    inl = set()
    def setw(a, b, w):
        for e in ed[a]:
            if e[0] == b:
                e[1] = w
    if version >= "1.5.0":
        setw("grid_astar", "heap_push", 60)            # open-set heap grew: the 1.5.0 regression
        fn["costmap_inflate"] = ["costmap.c", 15, 20, 0]
        ed["costmap_update"].append(["costmap_inflate", 40, 1])
        ed["costmap_inflate"] = [["grid_cost", 25, 1]]
        fn["lidar_scan_filter"][2] = 8
    if version >= "1.6.0":
        inl = set(INLINE_HELPERS)
        setw("scan_match", "grid_lookup_bilinear", 35)
    if version >= "2.0.0":
        fn["edge_follow_step"] = ["nav.c", 13, 10, 0]
        ed["nav_task"].append(["edge_follow_step", 25, 1])
        ed["edge_follow_step"] = [["raytrace_line", 20, 1], ["clamp_f", 10, 1]]
    if version >= "2.0.1":
        setw("costmap_update", "costmap_inflate", 15)
    return fn, ed, inl


class Build:
    def __init__(self, version):
        self.version = version
        self.fn, self.ed, self.inl = build_spec(version)
        r = random.Random("layout-" + version)
        # decl lines per file (stable across builds, new functions appended)
        self.decl = {}
        nxt = {}
        for name in sorted(self.fn, key=lambda n: list(FN).index(n) if n in FN else 1000 + len(n)):
            f = self.fn[name][0]
            if name in self.inl:
                f = HDR[name]
            dl = nxt.get(f, 20)
            self.decl[name] = dl
            nxt[f] = dl + 4 + self.fn[name][1] * 2 + 3
        self.file_of = {n: (HDR[n] if n in self.inl else self.fn[n][0]) for n in self.fn}
        self.r = r
        self.layout()

    # body: list of items; stmt = ("s", line, size); call = ("c", callee, line, site_no); inline = ("i", callee, line, site_no, items)
    def body(self, name):
        n = self.fn[name][1]
        line = self.decl[name] + 2
        sites = []
        for callee, w, ns in self.ed.get(name, []):
            for k in range(ns):
                sites.append((callee, k))
        rr = random.Random("body-%s-%s" % (self.version if self.version < "1.6.0" else "1.6.0", name))
        if self.version >= "2.0.0":
            rr = random.Random("body-%s-%s" % (self.version[:3], name))
        slots = sorted(rr.sample(range(1, n + len(sites)), len(sites))) if sites else []
        items, si = [], 0
        total = n + len(sites)
        for pos in range(total):
            if si < len(sites) and pos == slots[si] and not (name == "motor_check_stall" and sites[si][0] == "motor_emergency_stop"):
                callee, k = sites[si]
                si += 1
                if callee in self.inl:
                    items.append(("i", callee, line, k, self.body(callee)))
                else:
                    items.append(("c", callee, line, k))
            else:
                items.append(("s", line, 2 * rr.randint(1, 6)))
            line += 1 + (rr.random() < 0.3)
        while si < len(sites):        # the noreturn call is always last
            callee, k = sites[si]
            si += 1
            items.append(("c", callee, line, k))
        return items

    def layout(self):
        order = [n for n in self.fn if n not in self.inl]
        rr = random.Random("order-" + self.version)
        files = {}
        for n in order:
            files.setdefault(self.fn[n][0], []).append(n)
        for f in files.values():
            if self.version >= "1.5.0":
                rr.shuffle(f)
            if "motor_check_stall" in f:        # the noreturn call falls through to pwm_set_duty
                f.remove("pwm_set_duty")
                f.insert(f.index("motor_check_stall") + 1, "pwm_set_duty")
        self.funcs = {}      # name -> dict(addr, size, items, pool)
        self.rows = []       # (addr, file, line) per function sequence
        self.sites = {}      # (caller, callee, k, inline_ctx tuple) -> ret address (even)
        self.inlines = {}    # name -> list of inline instance trees
        a = TEXT0
        for f in FILES:
            for n in files.get(f, []):
                items = self.body(n)
                start = a
                rows = []
                tree = []
                a = self._place(n, items, a, rows, (), tree)
                pool = 0 if n in ("motor_check_stall",) else 4 * random.Random("pool" + n).randint(0, 2)
                self.funcs[n] = {"addr": start, "size": a - start + pool, "items": items, "pool": pool, "rows": rows,
                                 "inl": tree, "code_end": a}
                a += pool
        self.text_end = a

    def _place(self, owner, items, a, rows, ctx, tree):
        for it in items:
            if it[0] == "s":
                rows.append((a, self.file_of[ctx[-1][0]] if ctx else self.fn[owner][0], it[1]))
                a += it[2]
            elif it[0] == "c":
                rows.append((a, self.file_of[ctx[-1][0]] if ctx else self.fn[owner][0], it[2]))
                self.sites[(owner, ctx, it[1], it[3])] = a + 4
                a += 4
            else:
                node = {"fn": it[1], "call_file": self.file_of[ctx[-1][0]] if ctx else self.fn[owner][0], "call_line": it[2],
                        "lo": a, "children": []}
                a = self._place(owner, it[4], a, rows, ctx + ((it[1], it[3]),), node["children"])
                node["hi"] = a
                tree.append(node)
        return a


# ------------------------------------------------------------------------------------------- sampling
class Sampler:
    def __init__(self, b, seed, task_w=None, isr_share=0.08, emerg=1.0):
        self.b, self.r = b, random.Random(seed)
        self.task_w = task_w or {"motor": 22, "lidar": 20, "nav": 22, "slam": 18, "ui": 6, "idle": 12}
        self.isr_share = isr_share
        self.emerg = emerg

    def pick(self, opts):
        t = sum(w for _, w in opts)
        x = self.r.random() * t
        for o, w in opts:
            x -= w
            if x < 0:
                return o
        return opts[-1][0]

    def sample(self, task_w=None):
        """-> (task, pc, rets innermost-first, frames root..leaf as (name, inlined, line_in_frame), leaf (file,line))."""
        b, r = self.b, self.r
        if r.random() < self.isr_share * (1.6 if b.version >= "2.0.0" else 1.0):
            task, fn = "isr", self.pick([(h, 3.5 if (h == "DMA2_Stream0_IRQHandler" and b.version >= "2.0.0") else 1.0) for h in ISRS])
        else:
            tw = task_w or self.task_w
            task = self.pick(list(tw.items()))
            fn = ROOT[task]
        frames, rets = [], []
        owner, ctx, items = fn, (), b.funcs[fn]["items"]
        cur = fn
        inl_flag = False
        while True:
            opts = [("self", b.fn[cur][2])]
            for it in items:
                if it[0] in "ci":
                    w = [e[1] for e in b.ed[cur] if e[0] == it[1]][0]
                    if it[1] == "motor_emergency_stop":
                        w *= self.emerg
                    n = sum(1 for e in b.ed[cur] if e[0] == it[1] for _ in range(e[2]))
                    opts.append((it, w / n))
            if len(frames) > 12:
                opts = opts[:1]
            ch = self.pick(opts) if cur not in NORETURN else "self"
            if ch == "self":
                st = [it for it in items if it[0] == "s"]
                # address of a chosen statement: recompute from rows
                addrs = self._stmt_addrs(owner, ctx)
                k = r.randrange(len(st))
                a0, line, size = addrs[k]
                pc = a0 + 2 * r.randrange(size // 2)
                frames.append((cur, inl_flag, line))
                return task, pc, rets[::-1], frames, (b.file_of[cur], line)
            it = ch
            frames.append((cur, inl_flag, it[2]))
            if it[0] == "c":
                rets.append(b.sites[(owner, ctx, it[1], it[3])] | 1)
                owner, ctx, cur, items, inl_flag = it[1], (), it[1], b.funcs[it[1]]["items"], False
            else:
                ctx = ctx + ((it[1], it[3]),)
                cur, items, inl_flag = it[1], it[4], True

    def _stmt_addrs(self, owner, ctx):
        key = (owner, ctx)
        c = getattr(self, "_cache", None)
        if c is None:
            c = self._cache = {}
        if key not in c:
            b = self.b
            items = b.funcs[owner]["items"]
            a = b.funcs[owner]["addr"]
            path = list(ctx)
            out = []
            def walk(items, a, depth):
                for it in items:
                    if it[0] == "s":
                        if depth == len(path):
                            out.append((a, it[1], it[2]))
                        a += it[2]
                    elif it[0] == "c":
                        a += 4
                    else:
                        if depth < len(path) and (it[1], it[3]) == path[depth]:
                            a = walk(it[4], a, depth + 1)
                        else:
                            a = walk(it[4], a, 10 ** 6)
                return a
            walk(items, a, 0)
            c[key] = out
        return c[key]


# ------------------------------------------------------------------------------------------- ELF writer
def uleb(v):
    out = bytearray()
    while True:
        b = v & 0x7F
        v >>= 7
        if v:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def sleb(v):
    out = bytearray()
    while True:
        b = v & 0x7F
        v >>= 7
        if (v == 0 and not b & 0x40) or (v == -1 and b & 0x40):
            out.append(b)
            return bytes(out)
        out.append(b | 0x80)


DW = dict(TAG_compile_unit=0x11, TAG_subprogram=0x2e, TAG_inlined_subroutine=0x1d,
          AT_name=0x03, AT_producer=0x25, AT_language=0x13, AT_comp_dir=0x1b, AT_low_pc=0x11, AT_high_pc=0x12,
          AT_stmt_list=0x10, AT_decl_file=0x3a, AT_decl_line=0x3b, AT_inline=0x20, AT_abstract_origin=0x31,
          AT_call_file=0x58, AT_call_line=0x59, AT_external=0x3f,
          FORM_addr=0x01, FORM_data1=0x0b, FORM_data2=0x05, FORM_data4=0x06, FORM_strp=0x0e, FORM_ref4=0x13,
          FORM_sec_offset=0x17, FORM_flag_present=0x19)


def abbrevs():
    D = DW
    A = {
        1: (D["TAG_compile_unit"], 1, [("AT_producer", "FORM_strp"), ("AT_language", "FORM_data1"), ("AT_name", "FORM_strp"),
                                     ("AT_comp_dir", "FORM_strp"), ("AT_low_pc", "FORM_addr"), ("AT_high_pc", "FORM_data4"),
                                     ("AT_stmt_list", "FORM_sec_offset")]),
        2: (D["TAG_subprogram"], 0, [("AT_name", "FORM_strp"), ("AT_decl_file", "FORM_data1"), ("AT_decl_line", "FORM_data2"),
                                    ("AT_inline", "FORM_data1")]),
        3: (D["TAG_subprogram"], 0, [("AT_name", "FORM_strp"), ("AT_decl_file", "FORM_data1"),
                                    ("AT_decl_line", "FORM_data2"), ("AT_low_pc", "FORM_addr"), ("AT_high_pc", "FORM_data4")]),
        4: (D["TAG_subprogram"], 1, [("AT_name", "FORM_strp"), ("AT_decl_file", "FORM_data1"),
                                    ("AT_decl_line", "FORM_data2"), ("AT_low_pc", "FORM_addr"), ("AT_high_pc", "FORM_data4")]),
        5: (D["TAG_inlined_subroutine"], 0, [("AT_abstract_origin", "FORM_ref4"), ("AT_low_pc", "FORM_addr"), ("AT_high_pc", "FORM_data4"),
                                            ("AT_call_file", "FORM_data1"), ("AT_call_line", "FORM_data2")]),
        6: (D["TAG_inlined_subroutine"], 1, [("AT_abstract_origin", "FORM_ref4"), ("AT_low_pc", "FORM_addr"), ("AT_high_pc", "FORM_data4"),
                                            ("AT_call_file", "FORM_data1"), ("AT_call_line", "FORM_data2")]),
    }
    out = bytearray()
    for code, (tag, ch, attrs) in A.items():
        out += uleb(code) + uleb(tag) + bytes([ch])
        for at, fm in attrs:
            out += uleb(D[at]) + uleb(D[fm])
        out += b"\0\0"
    out += b"\0"
    return bytes(out)


class Strs:
    def __init__(self):
        self.b, self.m = bytearray(), {}
    def __call__(self, s):
        if s not in self.m:
            self.m[s] = len(self.b)
            self.b += s.encode() + b"\0"
        return self.m[s]


def line_program(files, seqs):
    """files: list of names (index 1..); seqs: list of (start, end, rows[(addr, file_idx, line)])."""
    hdr = bytearray()
    hdr += bytes([1, 1, 1]) + struct.pack("<b", -5) + bytes([14, 13]) + bytes([0, 1, 1, 1, 1, 0, 0, 0, 1, 0, 0, 1])
    hdr += b"src\0\0"                                   # include_directories: "src", end
    for f in files:
        hdr += f.encode() + b"\0" + uleb(1) + uleb(0) + uleb(0)
    hdr += b"\0"
    prog = bytearray()
    for start, end, rows in seqs:
        prog += b"\0" + uleb(5) + b"\x02" + struct.pack("<I", start)     # DW_LNE_set_address
        cf, cl, ca = 1, 1, start
        for addr, fi, ln in rows:
            if fi != cf:
                prog += b"\x04" + uleb(fi); cf = fi
            if ln != cl:
                prog += b"\x03" + sleb(ln - cl); cl = ln
            if addr != ca:
                prog += b"\x02" + uleb(addr - ca); ca = addr
            prog += b"\x01"
        prog += b"\x02" + uleb(end - ca)
        prog += b"\0" + uleb(1) + b"\x01"                                  # DW_LNE_end_sequence
    body = struct.pack("<H", 4) + struct.pack("<I", len(hdr)) + bytes(hdr) + bytes(prog)
    return struct.pack("<I", len(body)) + body


def write_elf(b, path):
    strs = Strs()
    info = bytearray()
    lines = bytearray()
    for f in FILES:
        fns = [n for n in b.funcs if b.fn[n][0] == f]
        if not fns:
            continue
        fns.sort(key=lambda n: b.funcs[n]["addr"])
        flist = [f]
        def fidx(name):
            if name not in flist:
                flist.append(name)
            return flist.index(name) + 1
        # collect inline functions used in this CU
        used = []
        def walk(nodes):
            for nd in nodes:
                if nd["fn"] not in used:
                    used.append(nd["fn"])
                walk(nd["children"])
        for n in fns:
            walk(b.funcs[n]["inl"])
        lo = min(b.funcs[n]["addr"] for n in fns)
        hi = max(b.funcs[n]["addr"] + b.funcs[n]["size"] for n in fns)
        cu = bytearray()
        cu_start = len(info)
        die = bytearray()
        # header placeholder: unit_length(4) version(2) abbrev_off(4) addr_size(1) = 11 bytes
        def off():
            return 11 + len(die)
        die += uleb(1) + struct.pack("<I", strs("GNU C17 12.3.1 -mcpu=cortex-m7 -mthumb -O2 -g -fno-omit-frame-pointer"))
        die += bytes([0x0c]) + struct.pack("<I", strs(f)) + struct.pack("<I", strs("/build/fw"))
        die += struct.pack("<II", lo, hi - lo) + struct.pack("<I", len(lines))
        abs_off = {}
        for n in used:
            abs_off[n] = off()
            die += uleb(2) + struct.pack("<I", strs(n)) + bytes([fidx(HDR[n])]) + struct.pack("<H", b.decl[n]) + bytes([3])
        def emit_inl(nodes):
            nonlocal die
            for nd in nodes:
                code = 6 if nd["children"] else 5
                die += uleb(code) + struct.pack("<I", abs_off[nd["fn"]]) + struct.pack("<II", nd["lo"], nd["hi"] - nd["lo"])
                die += bytes([fidx(nd["call_file"])]) + struct.pack("<H", nd["call_line"])
                if nd["children"]:
                    emit_inl(nd["children"])
                    die += b"\0"
        for n in fns:
            fu = b.funcs[n]
            code = 4 if fu["inl"] else 3
            die += uleb(code) + struct.pack("<I", strs(n)) + bytes([fidx(f)]) + struct.pack("<H", b.decl[n])
            die += struct.pack("<II", fu["addr"], fu["size"])
            if fu["inl"]:
                emit_inl(fu["inl"])
                die += b"\0"
        die += b"\0"
        seqs = []
        for n in fns:
            fu = b.funcs[n]
            seqs.append((fu["addr"], fu["addr"] + fu["size"], [(a, fidx(fl), ln) for a, fl, ln in fu["rows"]]))
        lines += line_program(flist, seqs)
        unit = struct.pack("<H", 4) + struct.pack("<I", 0) + bytes([4]) + bytes(die)
        info += struct.pack("<I", len(unit)) + unit
    abbr = abbrevs()
    # .text filler and vector table
    text = bytearray()
    tr = random.Random("text-" + b.version)
    for n in sorted(b.funcs, key=lambda n: b.funcs[n]["addr"]):
        fu = b.funcs[n]
        assert TEXT0 + len(text) == fu["addr"], n
        text += bytes(tr.getrandbits(8) for _ in range(fu["size"]))
    vec = bytearray(struct.pack("<I", 0x20080000))
    for i in range(1, 98):
        h = None
        if i == 15: h = "SysTick_Handler"
        elif i == 16 + 25: h = "TIM1_UP_IRQHandler"
        elif i == 16 + 56: h = "DMA2_Stream0_IRQHandler"
        elif i == 16 + 39: h = "USART3_IRQHandler"
        elif i == 16 + 40: h = "EXTI15_10_IRQHandler"
        elif i == 16 + 18: h = "ADC_IRQHandler"
        vec += struct.pack("<I", (b.funcs[h]["addr"] | 1) if h else 0)
    vec += bytes(0x200 - len(vec))
    bid = hashlib.sha1(bytes(text) + bytes(info) + bytes(lines) + b.version.encode()).digest()
    note = struct.pack("<III", 4, 20, 3) + b"GNU\0" + bid
    # symbols
    sstr = Strs(); sstr("")
    syms_local, syms_glob = [], []
    def sym(name, val, size, info_, shndx):
        return struct.pack("<IIIBBH", sstr(name), val, size, info_, 0, shndx)
    STT_NOTYPE, STT_OBJECT, STT_FUNC, STT_FILE = 0, 1, 2, 4
    syms_local.append(sym("$d", FLASH, 0, STT_NOTYPE, 1))
    for f in FILES:
        fns = sorted((n for n in b.funcs if b.fn[n][0] == f), key=lambda n: b.funcs[n]["addr"])
        if not fns:
            continue
        syms_local.append(sym(f, 0, 0, STT_FILE, 0xfff1))
        for n in fns:
            fu = b.funcs[n]
            syms_local.append(sym("$t", fu["addr"], 0, STT_NOTYPE, 2))
            if fu["pool"]:
                syms_local.append(sym("$d", fu["code_end"], 0, STT_NOTYPE, 2))
            if b.fn[n][3]:
                syms_local.append(sym(n, fu["addr"] | 1, fu["size"], STT_FUNC, 2))
            else:
                syms_glob.append(sym(n, fu["addr"] | 1, fu["size"], (1 << 4) | STT_FUNC, 2))
    for nm, a, sz in (("g_pose", 0x20000100, 24), ("g_costmap", 0x20001000, 16384), ("g_scan", 0x20005000, 2880)):
        syms_glob.append(sym(nm, a, sz, (1 << 4) | STT_OBJECT, 0xfff1))
    symtab = bytes(16) + b"".join(syms_local) + b"".join(syms_glob)
    first_glob = 1 + len(syms_local)
    sh = Strs(); sh("")
    secs = [  # name, type, flags, addr, data, link, info, align, entsize
        (".isr_vector", 1, 2, FLASH, bytes(vec), 0, 0, 4, 0),
        (".text", 1, 6, TEXT0, bytes(text), 0, 0, 2, 0),
        (".note.gnu.build-id", 7, 0, 0, note, 0, 0, 4, 0),
        (".debug_abbrev", 1, 0, 0, abbr, 0, 0, 1, 0),
        (".debug_info", 1, 0, 0, bytes(info), 0, 0, 1, 0),
        (".debug_line", 1, 0, 0, bytes(lines), 0, 0, 1, 0),
        (".debug_str", 1, 0x30, 0, bytes(strs.b), 0, 0, 1, 1),
        (".symtab", 2, 0, 0, symtab, 9, first_glob, 4, 16),
        (".strtab", 3, 0, 0, bytes(sstr.b), 0, 0, 1, 0),
        (".shstrtab", 3, 0, 0, None, 0, 0, 1, 0),
    ]
    for s in secs:
        sh(s[0])
    secs[-1] = secs[-1][:4] + (bytes(sh.b),) + secs[-1][5:]
    out = bytearray(52 + 32)
    offs = []
    for s in secs:
        while len(out) % max(4, s[7]):
            out += b"\0"
        offs.append(len(out))
        out += s[4]
    while len(out) % 4:
        out += b"\0"
    shoff = len(out)
    out += bytes(40)
    for s, o in zip(secs, offs):
        out += struct.pack("<IIIIIIIIII", sh.m[s[0]], s[1], s[2], s[3], o, len(s[4]), s[5], s[6], s[7], s[8])
    ehdr = b"\x7fELF" + bytes([1, 1, 1, 0]) + bytes(8)
    ehdr += struct.pack("<HHIIIIIHHHHHH", 2, 40, 1, b.funcs["motor_task"]["addr"] | 1, 52, shoff, 0x05000400, 52, 32, 1, 40,
                        len(secs) + 1, len(secs))
    out[0:52] = ehdr
    load_len = offs[1] + len(secs[1][4]) - offs[0]
    out[52:84] = struct.pack("<IIIIIIII", 1, offs[0], FLASH, FLASH, load_len, load_len, 5, 4)
    assert offs[1] - offs[0] == TEXT0 - FLASH
    open(path, "wb").write(out)
    return bid

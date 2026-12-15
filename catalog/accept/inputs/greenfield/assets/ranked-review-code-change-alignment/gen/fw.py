"""Fictional VP-300 volumetric infusion pump firmware: a small model of the C code base (modules, functions with
their traceability tags, Unity tests) that renders source trees, Ceedling JUnit XML and gcovr Cobertura XML which
agree with each other. Imported by build.py. Stdlib only, deterministic.

Body-line markers (column 0, replaced by a space when rendered): '!' = executable line that runs only when the
function's tests reach its branch (fn.cov == 'full'), '~' = executable line no test reaches.
"""
import copy
import hashlib
import re

# ----------------------------------------------------------------------------------------------- requirements
# id: (title, safety class, status, verification method, parent)
SRS = {
    "SRS-001": ("On power-up the pump shall complete the power-on self-check before any infusion can start", "C", "Approved", "Test", "SYS-010"),
    "SRS-002": ("The self-check shall confirm program memory integrity by CRC-16", "C", "Approved", "Test", "SYS-010"),
    "SRS-003": ("The self-check shall exercise the audible alarm transducer", "B", "Approved", "Test", "SYS-010"),
    "SRS-004": ("The self-check shall zero the downstream pressure sensor", "C", "Approved", "Test", "SYS-010"),
    "SRS-005": ("The pump shall enter the safe state if the self-check does not complete", "C", "Approved", "Test", "SYS-010"),
    "SRS-006": ("The watchdog shall be serviced at least every 100 ms", "C", "Approved", "Test", "SYS-011"),
    "SRS-007": ("A missed watchdog service shall stop the motor within 200 ms", "C", "Approved", "Test (bench)", "SYS-011"),
    "SRS-009": ("The pump shall record the self-check outcome in the event log", "B", "Approved", "Test", "SYS-010"),
    "SRS-010": ("Alarms shall have three priorities: high, medium and low", "C", "Approved", "Test", "SYS-020"),
    "SRS-011": ("A high-priority alarm shall sound a 10-pulse burst repeating every 2.5 s", "C", "Approved", "Test (bench)", "SYS-020"),
    "SRS-012": ("The user may silence an active alarm for 2 minutes", "B", "Approved", "Test", "SYS-020"),
    "SRS-013": ("A silenced alarm shall sound again when the silence period ends", "B", "Approved", "Test", "SYS-020"),
    "SRS-014": ("The alarm LED colour shall match the highest active priority", "B", "Approved", "Test", "SYS-020"),
    "SRS-015": ("Alarm conditions shall be latched until acknowledged", "C", "Approved", "Test", "SYS-020"),
    "SRS-018": ("Occlusion alarm debounce of 3 consecutive samples (replaced by SRS-041)", "C", "Obsolete", "Test", "SYS-030"),
    "SRS-020": ("The alarm manager shall present the highest-priority active alarm", "C", "Approved", "Test", "SYS-020"),
    "SRS-021": ("A new high-priority alarm shall pre-empt any lower-priority alarm on the display", "C", "Approved", "Test", "SYS-020"),
    "SRS-022": ("Clearing an alarm shall restore the next active alarm, if any", "C", "Approved", "Test", "SYS-020"),
    "SRS-023": ("Alarms of equal priority shall be presented in order of occurrence", "B", "Approved", "Test", "SYS-020"),
    "SRS-024": ("Occlusion alarms shall be raised at high priority", "C", "Approved", "Test", "SYS-030"),
    "SRS-025": ("Each alarm raise and clear shall be written to the event log", "B", "Approved", "Test", "SYS-020"),
    "SRS-030": ("The pump shall deliver at the programmed rate from 0.1 to 1200 ml/h", "C", "Approved", "Test", "SYS-040"),
    "SRS-031": ("Below 5 ml/h the pump shall use low-rate stepping with 1 s motor pulses", "C", "Approved", "Test", "SYS-040"),
    "SRS-032": ("Rates outside 0.1 to 1200 ml/h shall be refused", "C", "Approved", "Test", "SYS-040"),
    "SRS-033": ("The current delivery rate shall be available to other modules in ml/h", "B", "Approved", "Test", "SYS-040"),
    "SRS-034": ("Low-rate mode shall switch off only above 6 ml/h (hysteresis)", "C", "Approved", "Test (bench)", "SYS-040"),
    "SRS-035": ("Delivery accuracy shall be within 5 % over 1 h at 25 ml/h", "C", "Approved", "Test (bench)", "SYS-040"),
    "SRS-036": ("Rate changes during an infusion shall take effect within 1 s", "C", "Draft", "Test", "SYS-040"),
    "SRS-040": ("The pump shall detect a downstream occlusion and stop delivery", "C", "Approved", "Test", "SYS-030"),
    "SRS-041": ("The downstream occlusion threshold shall be settable from 100 to 900 mmHg", "C", "Approved", "Test", "SYS-030"),
    "SRS-042": ("The default downstream occlusion threshold shall be 300 mmHg", "C", "Approved", "Test", "SYS-030"),
    "SRS-043": ("The occlusion baseline shall be taken from the first pressure sample after delivery starts", "C", "Approved", "Test", "SYS-030"),
    "SRS-044": ("The self-check shall confirm the occlusion sensor reads 0 to 50 mmHg at rest", "C", "Approved", "Test", "SYS-010"),
    "SRS-045": ("At 900 mmHg the occlusion alarm shall sound within 2 s", "C", "Approved", "Test (bench)", "SYS-030"),
    "SRS-046": ("At rates below 5 ml/h a downstream occlusion shall be detected within 15 min", "C", "Approved", "Test (bench)", "SYS-030"),
    "SRS-047": ("Opening the pump door shall discard the occlusion baseline", "C", "Approved", "Test", "SYS-030"),
    "SRS-048": ("The occlusion threshold in use shall be shown on the pressure screen", "B", "Approved", "Inspection", "SYS-030"),
    "SRS-049": ("Pressure samples shall be smoothed by a first-order filter with a time constant of 0.5 s", "B", "Approved", "Analysis", "SYS-030"),
    "SRS-050": ("The pump shall detect single air bubbles of 50 ul or larger", "C", "Approved", "Test (bench)", "SYS-031"),
    "SRS-051": ("Cumulative air of 1 ml within 15 min shall raise an air-in-line alarm", "C", "Approved", "Test", "SYS-031"),
    "SRS-052": ("The air-in-line sensor shall be sampled every 50 ms during delivery", "C", "Approved", "Test", "SYS-031"),
    "SRS-053": ("The air-in-line alarm shall stop delivery", "C", "Approved", "Test", "SYS-031"),
    "SRS-054": ("The single-bubble limit shall be configurable from 50 to 500 ul", "B", "Approved", "Test", "SYS-031"),
    "SRS-060": ("The pump shall compute the remaining infusion time from VTBI and rate", "C", "Approved", "Test", "SYS-050"),
    "SRS-061": ("VTBI shall be settable from 0.1 to 9999 ml", "C", "Approved", "Test", "SYS-050"),
    "SRS-062": ("The pump shall switch to KVO when the VTBI is reached", "C", "Approved", "Test", "SYS-050"),
    "SRS-063": ("Volume infused shall be accumulated from motor steps at 12.5 ul per step", "C", "Approved", "Test", "SYS-050"),
    "SRS-064": ("Dose rate shall be computed from concentration and patient weight", "C", "Approved", "Test", "SYS-050"),
    "SRS-065": ("A bolus shall be limited to the drug library bolus limit", "C", "Approved", "Test", "SYS-051"),
    "SRS-066": ("A bolus shall not exceed 50 ml", "C", "Approved", "Test", "SYS-051"),
    "SRS-067": ("The KVO rate shall be the lower of 1 ml/h and the programmed rate", "C", "Approved", "Test", "SYS-050"),
    "SRS-070": ("The pump shall show the remaining battery time in minutes", "B", "Approved", "Test", "SYS-060"),
    "SRS-071": ("A low-battery alarm shall be raised at 30 minutes remaining", "C", "Approved", "Test", "SYS-060"),
    "SRS-072": ("A depleted-battery alarm shall be raised at 5 minutes and delivery stopped at 0", "C", "Approved", "Test (bench)", "SYS-060"),
    "SRS-073": ("Battery voltage shall be sampled every 1 s", "B", "Approved", "Test", "SYS-060"),
    "SRS-074": ("The charging state shall be shown when mains is connected", "A", "Approved", "Inspection", "SYS-060"),
    "SRS-080": ("The drug library shall hold up to 500 entries", "B", "Approved", "Test", "SYS-070"),
    "SRS-081": ("A rate above the hard limit for the selected drug shall be refused", "C", "Approved", "Test", "SYS-070"),
    "SRS-082": ("A rate above the soft limit shall need confirmation by the user", "C", "Approved", "Test", "SYS-070"),
    "SRS-083": ("The drug library version shall be stored with each infusion record", "B", "Approved", "Test", "SYS-070"),
    "SRS-084": ("A drug library with a bad CRC shall not be loaded", "C", "Approved", "Test", "SYS-070"),
    "SRS-090": ("Keypad presses shall be debounced for 30 ms", "B", "Approved", "Test", "SYS-080"),
    "SRS-091": ("A key held for 1 s shall auto-repeat at 5 per second", "A", "Approved", "Test", "SYS-080"),
    "SRS-092": ("Numeric entry shall show units next to the value", "A", "Approved", "Inspection", "SYS-080"),
    "SRS-093": ("The display shall show rate, VTBI and volume infused during an infusion", "B", "Approved", "Inspection", "SYS-080"),
    "SRS-094": ("The screen shall dim after 60 s without a key press during an infusion", "A", "Approved", "Test", "SYS-080"),
    "SRS-100": ("The event log shall hold at least 2000 events", "B", "Approved", "Test", "SYS-090"),
    "SRS-101": ("Each event shall carry a timestamp with 1 s resolution", "B", "Approved", "Test", "SYS-090"),
    "SRS-102": ("The event log shall survive loss of power", "B", "Approved", "Test (bench)", "SYS-090"),
    "SRS-103": ("Configuration shall be stored in non-volatile memory with a CRC-16", "B", "Approved", "Test", "SYS-090"),
    "SRS-104": ("A configuration record with a bad CRC shall be replaced by factory defaults", "C", "Approved", "Test", "SYS-090"),
    "SRS-105": ("CRC-16 shall use the CCITT polynomial 0x1021 with initial value 0xFFFF", "B", "Approved", "Test", "SYS-090"),
    "SRS-110": ("The motor driver shall step at the interval requested by flow control", "C", "Approved", "Test", "SYS-040"),
    "SRS-111": ("A motor stall shall be detected within 3 steps", "C", "Approved", "Test", "SYS-040"),
    "SRS-112": ("The motor shall be de-energised when delivery stops", "C", "Approved", "Test", "SYS-040"),
    "SRS-113": ("Motor current shall be limited to 600 mA", "C", "Approved", "Test (bench)", "SYS-040"),
    "SRS-120": ("Delivery shall stop within 100 ms of the door opening", "C", "Approved", "Test (bench)", "SYS-032"),
    "SRS-121": ("Door open shall raise a medium-priority alarm", "C", "Approved", "Test", "SYS-032"),
    "SRS-122": ("Delivery shall not start with the door open", "C", "Approved", "Test", "SYS-032"),
    "SRS-130": ("The service port shall use 115200 baud, 8 data bits, no parity, 1 stop bit", "A", "Approved", "Inspection", "SYS-100"),
    "SRS-131": ("Service commands shall be refused during an infusion", "B", "Approved", "Test", "SYS-100"),
    "SRS-132": ("Event log download shall be available on the service port", "A", "Approved", "Test", "SYS-100"),
    "SRS-133": ("Service frames shall carry a CRC-16", "A", "Approved", "Test", "SYS-100"),
}
_BANNED = re.compile(r"(?i)fail|pass|verif|\btest|\brun\b|ignor|skip|manual|stale|cover|execut|generic|untraced|unknown|obsolete|exception|removed")
for _k, _v in SRS.items():
    assert not _BANNED.search(_v[0]), (_k, _v[0])


# ----------------------------------------------------------------------------------------------- model
class Fn:
    def __init__(self, name, sig, tags, summary, body, cov="full", tag_lines=None, verifies=False):
        self.name, self.sig, self.tags, self.summary = name, sig, list(tags), summary
        self.body = [l for l in body.strip("\n").split("\n")] if isinstance(body, str) else list(body)
        self.cov, self.tag_lines, self.verifies = cov, tag_lines, verifies
        self.one_line_tag = False

    @property
    def static(self):
        return self.sig.startswith("static ")

    def comment(self):
        kw = "Verifies" if self.verifies else "Implements"
        if self.one_line_tag and self.tags and not self.summary:
            return ["/* %s: %s */" % (kw, ", ".join(self.tags))]
        out = ["/*"] + [" * " + s if s else " *" for s in (self.summary or [])]
        if self.tag_lines is not None:
            out += self.tag_lines
        elif self.tags:
            out.append(" * %s: %s" % (kw, ", ".join(self.tags)))
        if len(out) == 1:
            return []
        return out + [" */"]


class CFile:
    def __init__(self, path, head, fns, tail=None, module=None):
        self.path, self.head, self.fns, self.tail, self.module = path, head, fns, tail or [], module

    def fn(self, name):
        for f in self.fns:
            if f.name == name:
                return f
        raise KeyError(name)


def calls_for(name):
    return int(hashlib.sha256(name.encode()).hexdigest()[:6], 16) % 37 + 3


def nonexec(stripped):
    return (stripped in ("", "{", "}", "else", "default:") or stripped.startswith(("/*", "*", "//"))
            or stripped.startswith("case ") and stripped.endswith(":"))


def render_c(cf):
    """-> (text, cov) where cov = {line_no: hits} for executable lines."""
    lines, cov = list(cf.head), {}
    for f in cf.fns:
        lines.append("")
        lines += f.comment()
        lines.append(f.sig)
        calls = 0 if f.cov == "none" else calls_for(f.name)
        cov[len(lines)] = calls
        lines.append("{")
        for b in f.body:
            mark = b[:1] if b[:1] in "!~" else ""
            text = (" " + b[1:]) if mark else b
            lines.append(text)
            if nonexec(text.strip()):
                continue
            if mark == "~":
                cov[len(lines)] = 0
            elif mark == "!":
                cov[len(lines)] = (max(1, calls // 4) if f.cov == "full" else 0) if calls else 0
            else:
                cov[len(lines)] = calls
        lines.append("}")
    lines += cf.tail
    return "\n".join(lines) + "\n", cov


def render_header(cf, title):
    guard = cf.path.split("/")[-1].replace(".c", "_H").upper()
    out = ["/*", " * %s - %s" % (cf.path.split("/")[-1].replace(".c", ".h"), title), " *",
           " * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.", " */",
           "#ifndef %s" % guard, "#define %s" % guard, "", "#include <stdint.h>", "#include <stdbool.h>",
           '#include "pump_types.h"', ""]
    out += HEADER_EXTRA.get(cf.module, [])
    for f in cf.fns:
        if not f.static and not f.verifies:
            out.append(f.sig + ";")
    out += ["", "#endif /* %s */" % guard]
    return "\n".join(out) + "\n"


HEADER_EXTRA = {
    "occlusion": ["typedef enum", "{", "    OCCL_STATE_IDLE = 0,", "    OCCL_STATE_MONITORING,",
                  "    OCCL_STATE_ALARM", "} occl_state_t;", ""],
    "selftest": ["typedef enum", "{", "    SELFTEST_PASS = 0,", "    SELFTEST_FAIL", "} selftest_result_t;", ""],
    "flow_ctrl": ["typedef enum", "{", "    FLOW_STOP_USER = 0,", "    FLOW_STOP_OCCLUSION,", "    FLOW_STOP_AIR,",
                  "    FLOW_STOP_DOOR,", "    FLOW_STOP_BATTERY,", "    FLOW_STOP_VTBI_DONE", "} flow_stop_reason_t;", ""],
}


def file_head(fname, title, includes, defines, statics):
    out = ["/*", " * %s - %s" % (fname, title), " *",
           " * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.", " */"]
    out += ["#include <stdint.h>", "#include <stdbool.h>"] + ['#include "%s"' % i for i in includes] + [""]
    w = max(len(d[0]) for d in defines) if defines else 0
    out += ["#define %s %s" % (d[0].ljust(w), d[1]) for d in defines]
    if defines:
        out.append("")
    out += statics
    return out


# ----------------------------------------------------------------------------------------------- hand-written modules
def occlusion():
    head = file_head("occlusion.c", "downstream occlusion detection",
                     ["occlusion.h", "pressure.h", "alarm_mgr.h", "eventlog.h", "flow_ctrl.h"],
                     [("OCCL_DEFAULT_THRESHOLD_MMHG", "300U"), ("OCCL_MIN_THRESHOLD_MMHG", "100U"),
                      ("OCCL_MAX_THRESHOLD_MMHG", "900U"), ("OCCL_CONFIRM_SAMPLES", "4U")],
                     ["static uint16_t s_threshold_mmhg = OCCL_DEFAULT_THRESHOLD_MMHG;",
                      "static uint16_t s_baseline_mmhg = 0U;", "static bool s_baseline_valid = false;",
                      "static uint8_t s_over_count = 0U;", "static occl_state_t s_state = OCCL_STATE_IDLE;"])
    fns = [
        Fn("occl_init", "void occl_init(void)", ["SRS-042", "SRS-043"], ["Reset the occlusion monitor to its power-up state."], """
    s_threshold_mmhg = OCCL_DEFAULT_THRESHOLD_MMHG;
    s_baseline_mmhg = 0U;
    s_baseline_valid = false;
    s_over_count = 0U;
    s_state = OCCL_STATE_IDLE;"""),
        Fn("occl_set_threshold", "pump_status_t occl_set_threshold(uint16_t mmhg)", ["SRS-041", "SRS-042"],
           ["Set the downstream occlusion alarm threshold in mmHg."], """
    if ((mmhg < OCCL_MIN_THRESHOLD_MMHG) || (mmhg > OCCL_MAX_THRESHOLD_MMHG))
    {
!       return PUMP_ERR_RANGE;
    }
    s_threshold_mmhg = mmhg;
    return PUMP_OK;"""),
        Fn("occl_get_threshold", "uint16_t occl_get_threshold(void)", ["SRS-048"],
           ["Threshold in use, for the pressure screen."], """
    return s_threshold_mmhg;"""),
        Fn("occl_reset_baseline", "void occl_reset_baseline(void)", ["SRS-043", "SRS-045"],
           ["Take a new pressure baseline (start of delivery, after a door close)."], """
    s_baseline_mmhg = pressure_read_mmhg();
    s_baseline_valid = true;
    s_over_count = 0U;"""),
        Fn("occl_evaluate", "occl_state_t occl_evaluate(void)", ["SRS-040", "SRS-041", "SRS-045"],
           ["Called every 20 ms from the delivery loop.", "Confirms an occlusion after OCCL_CONFIRM_SAMPLES samples over the threshold."], """
    uint16_t now_mmhg = pressure_filtered_mmhg();
    uint16_t delta = 0U;

    if (!s_baseline_valid)
    {
!       occl_reset_baseline();
!       return s_state;
    }
    if (now_mmhg > s_baseline_mmhg)
    {
        delta = (uint16_t)(now_mmhg - s_baseline_mmhg);
    }
    if (delta >= s_threshold_mmhg)
    {
        s_over_count++;
    }
    else
    {
        s_over_count = 0U;
    }
    if (s_over_count >= OCCL_CONFIRM_SAMPLES)
    {
        s_state = OCCL_STATE_ALARM;
        flow_ctrl_stop(FLOW_STOP_OCCLUSION);
        alarm_raise(ALARM_OCCLUSION_DOWNSTREAM);
    }
    return s_state;"""),
        Fn("occl_get_state", "occl_state_t occl_get_state(void)", ["SRS-040", "SRS-041"],
           ["Current monitor state."], """
    return s_state;"""),
        Fn("occl_on_door_open", "void occl_on_door_open(void)", ["SRS-047"],
           ["Door opened: the line may have been re-seated, so the baseline is no longer valid."], """
    s_baseline_valid = false;
    s_over_count = 0U;
    eventlog_record(EVT_OCCL_BASELINE_DISCARDED, 0UL);"""),
    ]
    return CFile("src/occlusion.c", head, fns, module="occlusion")


def flow_ctrl():
    head = file_head("flow_ctrl.c", "delivery rate control", ["flow_ctrl.h", "motor.h", "door_sensor.h", "occlusion.h", "eventlog.h"],
                     [("FLOW_MIN_RATE_X10", "1U"), ("FLOW_MAX_RATE_X10", "12000U"), ("FLOW_LOW_RATE_ON_X10", "50U"),
                      ("FLOW_LOW_RATE_PULSE_US", "1000000UL"), ("FLOW_UL_PER_STEP_X1000", "12500UL")],
                     ["static uint16_t s_rate_x10 = 0U;", "static bool s_low_rate = false;", "static bool s_running = false;"])
    fns = [
        Fn("flow_ctrl_init", "void flow_ctrl_init(void)", ["SRS-030"], ["Power-up state: stopped, no rate."], """
    s_rate_x10 = 0U;
    s_low_rate = false;
    s_running = false;"""),
        Fn("flow_ctrl_set_rate", "pump_status_t flow_ctrl_set_rate(uint16_t rate_x10)", ["SRS-030", "SRS-032", "SRS-036"],
           ["Set the delivery rate in 0.1 ml/h units."], """
    if ((rate_x10 < FLOW_MIN_RATE_X10) || (rate_x10 > FLOW_MAX_RATE_X10))
    {
!       eventlog_record(EVT_PARAM_REJECTED, (uint32_t)rate_x10);
!       return PUMP_ERR_RANGE;
    }
    s_rate_x10 = rate_x10;
    (void)flow_ctrl_low_rate_mode();
    motor_set_step_interval_us(flow_ctrl_step_interval_us(rate_x10));
    return PUMP_OK;"""),
        Fn("flow_ctrl_rate_ml_h", "uint16_t flow_ctrl_rate_ml_h(void)", ["SRS-033"], ["Programmed rate, whole ml/h, rounded down."], """
    return (uint16_t)(s_rate_x10 / 10U);"""),
        Fn("flow_ctrl_low_rate_mode", "bool flow_ctrl_low_rate_mode(void)", ["SRS-030", "SRS-031"],
           ["Select low-rate stepping (1 s pulses) for slow rates."], """
    if (s_rate_x10 < FLOW_LOW_RATE_ON_X10)
    {
        s_low_rate = true;
    }
    else
    {
        s_low_rate = false;
    }
    return s_low_rate;"""),
        Fn("flow_ctrl_step_interval_us", "uint32_t flow_ctrl_step_interval_us(uint16_t rate_x10)", ["SRS-031", "SRS-035"],
           ["Motor step interval for a rate; fixed pulse in low-rate mode."], """
    uint32_t interval_us = FLOW_LOW_RATE_PULSE_US;

    if (rate_x10 >= FLOW_LOW_RATE_ON_X10)
    {
        interval_us = (FLOW_UL_PER_STEP_X1000 * 36000UL) / (uint32_t)rate_x10;
    }
    return interval_us;"""),
        Fn("flow_ctrl_start", "pump_status_t flow_ctrl_start(void)", ["SRS-036", "SRS-122"], ["Start delivery at the programmed rate."], """
    if (door_is_open())
    {
!       return PUMP_ERR_DOOR_OPEN;
    }
    s_running = true;
    occl_reset_baseline();
    return PUMP_OK;"""),
        Fn("flow_ctrl_stop", "void flow_ctrl_stop(flow_stop_reason_t reason)", ["SRS-040", "SRS-112"], ["Stop delivery and de-energise the motor."], """
    s_running = false;
    motor_deenergise();
    eventlog_record(EVT_DELIVERY_STOPPED, (uint32_t)reason);"""),
    ]
    return CFile("src/flow_ctrl.c", head, fns, module="flow_ctrl")


def pressure():
    head = file_head("pressure.c", "downstream pressure sensor", ["pressure.h", "adc.h"],
                     [("PRESSURE_MMHG_PER_COUNT_X100", "23"), ("PRESSURE_ZERO_MAX_COUNTS", "400U")],
                     ["static uint16_t s_zero_counts = 0U;", "static uint16_t s_filtered_mmhg = 0U;"])
    fns = [
        Fn("pressure_init", "void pressure_init(void)", ["SRS-049"], ["Clear the filter state."], """
    s_zero_counts = 0U;
    s_filtered_mmhg = 0U;"""),
        Fn("pressure_counts_to_mmhg", "uint16_t pressure_counts_to_mmhg(uint16_t raw_counts)", ["SRS-049"], ["ADC counts to mmHg above the zero point."], """
    int32_t mmhg = (((int32_t)raw_counts - (int32_t)s_zero_counts) * PRESSURE_MMHG_PER_COUNT_X100) / 100;

    if (mmhg < 0)
    {
!       mmhg = 0;
    }
    return (uint16_t)mmhg;"""),
        Fn("pressure_filter_sample", "void pressure_filter_sample(uint16_t raw_counts)", [],
           ["IIR low-pass on the raw ADC sample (tau about 0.5 s at 50 Hz)."], """
    uint16_t mmhg = pressure_counts_to_mmhg(raw_counts);

    s_filtered_mmhg = (uint16_t)((((uint32_t)s_filtered_mmhg * 7U) + (uint32_t)mmhg) / 8U);"""),
        Fn("pressure_filtered_mmhg", "uint16_t pressure_filtered_mmhg(void)", ["SRS-049"], ["Filtered downstream pressure."], """
    return s_filtered_mmhg;"""),
        Fn("pressure_read_mmhg", "uint16_t pressure_read_mmhg(void)", ["SRS-040"], ["One unfiltered reading, for baselines and the self-check."], """
    return pressure_counts_to_mmhg(adc_read(ADC_CH_PRESSURE));"""),
        Fn("pressure_calibrate_zero", "pump_status_t pressure_calibrate_zero(void)", ["SRS-004"], ["Store the at-rest reading as the zero point."], """
    uint16_t counts = adc_read(ADC_CH_PRESSURE);

    if (counts > PRESSURE_ZERO_MAX_COUNTS)
    {
!       return PUMP_ERR_SENSOR;
    }
    s_zero_counts = counts;
    return PUMP_OK;"""),
    ]
    return CFile("src/pressure.c", head, fns, module="pressure")


def alarm_mgr():
    head = file_head("alarm_mgr.c", "alarm prioritisation and annunciation", ["alarm_mgr.h", "eventlog.h", "buzzer.h"],
                     [("ALARM_SILENCE_MS", "120000UL")],
                     ["static bool s_active[ALARM_COUNT];", "static uint32_t s_raised_seq[ALARM_COUNT];",
                      "static uint32_t s_seq = 0UL;", "static uint32_t s_silenced_until_ms = 0UL;",
                      "static alarm_id_t s_current = ALARM_NONE;"])
    fns = [
        Fn("alarm_init", "void alarm_init(void)", ["SRS-010"], ["No alarms active at power-up."], """
    uint8_t i = 0U;

    for (i = 0U; i < (uint8_t)ALARM_COUNT; i++)
    {
        s_active[i] = false;
        s_raised_seq[i] = 0UL;
    }
    s_current = ALARM_NONE;"""),
        Fn("alarm_outranks", "static bool alarm_outranks(alarm_id_t a, alarm_id_t b)", ["SRS-010", "SRS-023"],
           ["True if alarm a is shown before alarm b."], """
    if (alarm_priority(a) != alarm_priority(b))
    {
        return (alarm_priority(a) > alarm_priority(b));
    }
    return (s_raised_seq[a] < s_raised_seq[b]);"""),
        Fn("alarm_highest_priority", "alarm_id_t alarm_highest_priority(void)", ["SRS-020", "SRS-023"],
           ["The alarm to present now."], """
    alarm_id_t best = ALARM_NONE;
    uint8_t i = 0U;

    for (i = 0U; i < (uint8_t)ALARM_COUNT; i++)
    {
        if (s_active[i] && ((best == ALARM_NONE) || alarm_outranks((alarm_id_t)i, best)))
        {
            best = (alarm_id_t)i;
        }
    }
    return best;"""),
        Fn("alarm_raise", "void alarm_raise(alarm_id_t id)", [], ["Raise (latch) an alarm and re-select the presented one."], """
    if (s_active[id])
    {
!       return;
    }
    s_active[id] = true;
    s_raised_seq[id] = ++s_seq;
    eventlog_record(EVT_ALARM_RAISED, (uint32_t)id);
    s_current = alarm_highest_priority();""",
           tag_lines=[" * Implements: SRS-015, SRS-020, SRS-021,", " *             SRS-024"]),
        Fn("alarm_clear", "void alarm_clear(alarm_id_t id)", ["SRS-022", "SRS-025"], ["Acknowledge and clear an alarm."], """
    s_active[id] = false;
    eventlog_record(EVT_ALARM_CLEARED, (uint32_t)id);
    s_current = alarm_highest_priority();"""),
        Fn("alarm_is_active", "bool alarm_is_active(alarm_id_t id)", ["SRS-020"], ["Latched state of one alarm."], """
    return s_active[id];"""),
        Fn("alarm_occl_legacy_debounce", "bool alarm_occl_legacy_debounce(uint8_t consecutive)", ["SRS-018"],
           ["Old occlusion debounce, kept for the VP-200 alarm table."], """
    return (consecutive >= 3U);"""),
        Fn("alarm_silence", "void alarm_silence(uint32_t now_ms)", ["SRS-012", "SRS-013"], ["Silence the audible part for two minutes."], """
    if (s_current == ALARM_NONE)
    {
!       return;
    }
    s_silenced_until_ms = now_ms + ALARM_SILENCE_MS;
    buzzer_off();"""),
    ]
    return CFile("src/alarm_mgr.c", head, fns, module="alarm_mgr")


def selftest():
    head = file_head("selftest.c", "power-on self-check (target only, not in the host test build)",
                     ["selftest.h", "crc16.h", "pressure.h", "buzzer.h", "watchdog.h", "eventlog.h"],
                     [("SELFTEST_OCCL_REST_MAX_MMHG", "50U")], ["extern const uint16_t g_image_crc;"])
    fns = [
        Fn("selftest_program_crc", "selftest_result_t selftest_program_crc(void)", ["SRS-002"], ["CRC-16 over the application image."], """
    if (crc16_ccitt(APP_IMAGE_START, APP_IMAGE_LENGTH) != g_image_crc)
    {
        return SELFTEST_FAIL;
    }
    return SELFTEST_PASS;"""),
        Fn("selftest_audible", "selftest_result_t selftest_audible(void)", ["SRS-003"], ["Pulse the transducer and read back its current."], """
    buzzer_pulse(50U);
    if (buzzer_feedback_ma() < BUZZER_MIN_FEEDBACK_MA)
    {
        return SELFTEST_FAIL;
    }
    return SELFTEST_PASS;"""),
        Fn("selftest_occlusion_sensor", "selftest_result_t selftest_occlusion_sensor(void)", ["SRS-044"],
           ["The downstream sensor must read near zero with no line pressure."], """
    uint16_t rest_mmhg = pressure_read_mmhg();

    if (rest_mmhg > SELFTEST_OCCL_REST_MAX_MMHG)
    {
        eventlog_record(EVT_SELFTEST_FAULT, (uint32_t)rest_mmhg);
        return SELFTEST_FAIL;
    }
    return SELFTEST_PASS;"""),
        Fn("selftest_watchdog", "selftest_result_t selftest_watchdog(void)", ["SRS-006", "SRS-007"], ["Window watchdog reacts to a late service."], """
    if (!wdg_window_ok())
    {
        return SELFTEST_FAIL;
    }
    return SELFTEST_PASS;"""),
        Fn("selftest_run_all", "selftest_result_t selftest_run_all(void)", ["SRS-001", "SRS-005", "SRS-009"],
           ["Run every stage; any failure leaves the pump in the safe state."], """
    selftest_result_t result = SELFTEST_PASS;

    if ((selftest_program_crc() != SELFTEST_PASS) || (selftest_audible() != SELFTEST_PASS) ||
        (selftest_occlusion_sensor() != SELFTEST_PASS) || (selftest_watchdog() != SELFTEST_PASS))
    {
        result = SELFTEST_FAIL;
        pump_enter_safe_state();
    }
    eventlog_record(EVT_SELFTEST_DONE, (uint32_t)result);
    return result;"""),
    ]
    for f in fns:
        f.cov = "none"
    return CFile("src/selftest.c", head, fns, module="selftest")


# ----------------------------------------------------------------------------------------------- templated modules
# prefix, title, (type a, name a, default, min, max), b, c, functions [(name suffix, kind, tags, summary)]
TEMPLATED = [
    ("air_in_line", "ail", "air-in-line detection", ("uint16_t", "limit_ul", "50U", "50U", "500U"), "bubble_ul", "cumulative_ul",
     [("init", "init", ["SRS-052"], "Clear the air counters."),
      ("set_limit_ul", "set", ["SRS-054"], "Single-bubble alarm limit in ul."),
      ("get_limit_ul", "get", ["SRS-054"], "Configured single-bubble limit."),
      ("sample", "sample", ["SRS-050", "SRS-052"], "One 50 ms sensor sample (bubble size estimate in ul)."),
      ("limit_exceeded", "limit", ["SRS-050", "SRS-053"], "Single bubble at or over the limit."),
      ("cumulative_exceeded", "limit_c", ["SRS-051", "SRS-053"], "Cumulative air in the 15 min window over 1 ml."),
      ("window_tick", "tick", ["SRS-051"], "Slide the 15 min cumulative window.")]),
    ("motor", "motor", "stepper motor drive", ("uint32_t", "interval_us", "1000000UL", "2000UL", "1000000UL"), "stall_steps", "steps_total",
     [("init", "init", ["SRS-112"], "Motor off, counters cleared."),
      ("set_step_interval_us", "set", ["SRS-110"], "Step interval requested by flow control."),
      ("step_interval_us", "get", ["SRS-110"], "Current step interval."),
      ("on_step", "sample", ["SRS-063", "SRS-111"], "Encoder feedback after each step (0 = no movement)."),
      ("stalled", "limit", ["SRS-111"], "Stall: no movement for 3 steps."),
      ("deenergise", "reset", ["SRS-112"], "Remove drive current."),
      ("current_limit_tick", "tick", ["SRS-113"], "Current limiter update, every 1 ms.")]),
    ("dose_calc", "dose", "dose, VTBI and time remaining", ("uint32_t", "vtbi_ul", "0UL", "100UL", "9999000UL"), "infused_ul", "steps_done",
     [("init", "init", ["SRS-061"], "No program loaded."),
      ("set_vtbi_ul", "set", ["SRS-061"], "Volume to be infused, in ul."),
      ("vtbi_ul", "get", ["SRS-061"], "Programmed VTBI."),
      ("add_steps", "sample", ["SRS-063"], "Accumulate volume from motor steps (12.5 ul per step)."),
      ("vtbi_reached", "limit", ["SRS-062"], "VTBI delivered: switch to KVO."),
      ("time_remaining_s", "calc_time", ["SRS-060"], "Remaining infusion time from VTBI and rate."),
      ("rate_from_dose", "calc_dose", ["SRS-064"], "Rate from dose, concentration and weight.")]),
    ("bolus", "bolus", "bolus delivery", ("uint32_t", "limit_ul", "50000UL", "100UL", "50000UL"), "given_ul", "requests",
     [("init", "init", ["SRS-066"], "No bolus in progress."),
      ("set_limit_ul", "set", ["SRS-065", "SRS-066"], "Bolus limit from the drug library entry."),
      ("request", "sample", ["SRS-065"], "Operator bolus request in ul."),
      ("limit_reached", "limit", ["SRS-065", "SRS-066"], "Bolus volume at the limit."),
      ("cancel", "reset", ["SRS-066"], "Cancel the running bolus.")]),
    ("kvo", "kvo", "keep-vein-open", ("uint16_t", "rate_x10", "10U", "1U", "10U"), "entered", "ticks",
     [("init", "init", ["SRS-067"], "KVO off."),
      ("set_rate_x10", "set", ["SRS-067"], "KVO rate, at most 1 ml/h."),
      ("rate_x10", "get", ["SRS-067"], "KVO rate in use."),
      ("enter", "sample", ["SRS-062", "SRS-067"], "Enter KVO at the end of the VTBI."),
      ("tick", "tick", ["SRS-062"], "KVO delivery tick.")]),
    ("drug_lib", "druglib", "drug library limits", ("uint16_t", "entries", "0U", "1U", "500U"), "hard_limit_x10", "soft_limit_x10",
     [("init", "init", ["SRS-080"], "Library not loaded."),
      ("set_entries", "set", ["SRS-080"], "Number of entries after a load."),
      ("entries", "get", ["SRS-080"], "Loaded entry count."),
      ("over_hard_limit", "limit", ["SRS-081"], "Rate over the hard limit of the selected drug."),
      ("over_soft_limit", "limit_c", ["SRS-082"], "Rate over the soft limit of the selected drug."),
      ("load", "calc_crc", ["SRS-084", "SRS-083"], "Load the library image after a CRC check.")]),
    ("battery", "batt", "battery monitoring", ("uint16_t", "minutes_left", "0U", "0U", "900U"), "mv", "samples",
     [("init", "init", ["SRS-070"], "Unknown charge until the first sample."),
      ("set_minutes_left", "set", ["SRS-070"], "Fuel-gauge estimate in minutes."),
      ("minutes_left", "get", ["SRS-070"], "Remaining battery time."),
      ("sample_mv", "sample", ["SRS-073"], "1 s voltage sample."),
      ("low", "limit", ["SRS-071"], "30 minutes or less remaining."),
      ("depleted", "limit_c", ["SRS-072"], "5 minutes or less remaining."),
      ("tick", "tick", ["SRS-073", "SRS-074"], "1 s battery task.")]),
    ("keypad", "keypad", "keypad scanning", ("uint16_t", "debounce_ms", "30U", "10U", "100U"), "held_ms", "repeats",
     [("init", "init", ["SRS-090"], "No key down."),
      ("set_debounce_ms", "set", ["SRS-090"], "Debounce time."),
      ("scan", "sample", ["SRS-090", "SRS-091"], "5 ms scan of the key matrix."),
      ("repeat_due", "limit", ["SRS-091"], "Auto-repeat after a 1 s hold."),
      ("tick", "tick", ["SRS-091"], "Repeat timer tick.")]),
    ("display", "disp", "main display", ("uint16_t", "dim_after_s", "60U", "10U", "600U"), "idle_s", "frames",
     [("init", "init", ["SRS-093"], "Blank screen, full brightness."),
      ("set_dim_after_s", "set", ["SRS-094"], "Dim timeout."),
      ("on_key", "reset", ["SRS-094"], "Key press: restore brightness."),
      ("should_dim", "limit", ["SRS-094"], "Idle long enough to dim."),
      ("refresh", "tick", ["SRS-092", "SRS-093"], "Redraw rate, VTBI and volume infused.")]),
    ("eventlog", "eventlog", "event log", ("uint16_t", "capacity", "2048U", "2000U", "4096U"), "count", "head",
     [("init", "init", ["SRS-100"], "Mount the log from flash."),
      ("set_capacity", "set", ["SRS-100"], "Log capacity in events."),
      ("count", "get_b", ["SRS-100"], "Events stored."),
      ("record", "record", ["SRS-101", "SRS-025"], "Append one event with a 1 s timestamp."),
      ("full", "limit", ["SRS-100"], "Log has wrapped."),
      ("flush", "tick", ["SRS-102"], "Write the RAM buffer to flash.")]),
    ("config_nv", "nv", "non-volatile configuration", ("uint16_t", "version", "3U", "1U", "99U"), "writes", "crc_errors",
     [("init", "init", ["SRS-103"], "Read the configuration record."),
      ("set_version", "set", ["SRS-103"], "Record layout version."),
      ("version", "get", ["SRS-103"], "Stored layout version."),
      ("crc_bad", "limit", ["SRS-104"], "Stored CRC does not match the record."),
      ("restore_defaults", "reset", ["SRS-104"], "Replace the record by factory defaults."),
      ("save", "calc_crc", ["SRS-103"], "Write the record with its CRC-16.")]),
    ("crc16", "crc16", "CRC-16/CCITT", None, None, None,
     [("ccitt", "crc", ["SRS-105", "SRS-002"], "CRC-16, polynomial 0x1021, initial value 0xFFFF.")]),
    ("watchdog", "wdg", "window watchdog", ("uint16_t", "period_ms", "100U", "10U", "100U"), "late", "services",
     [("init", "init", ["SRS-006"], "Start the window watchdog."),
      ("service", "sample", ["SRS-006"], "Service from the main loop."),
      ("window_ok", "limit", ["SRS-007"], "Last service landed inside the window."),
      ("tick", "tick", ["SRS-007"], "1 ms supervision tick.")]),
    ("door_sensor", "door", "door switch", ("uint16_t", "debounce_ms", "20U", "5U", "100U"), "open_ms", "changes",
     [("init", "init", ["SRS-122"], "Read the switch at power-up."),
      ("set_debounce_ms", "set", ["SRS-120"], "Switch debounce."),
      ("is_open", "limit", ["SRS-122"], "Door currently open."),
      ("sample", "sample", ["SRS-120", "SRS-121"], "1 ms switch sample; stops delivery on opening."),
      ("tick", "tick", ["SRS-121"], "Door alarm timer.")]),
    ("comms_uart", "svc", "service port", ("uint32_t", "baud", "115200UL", "9600UL", "115200UL"), "rx_frames", "crc_errors",
     [("init", "init", ["SRS-130"], "Open the service UART at 115200 8N1."),
      ("set_baud", "set", ["SRS-130"], "Baud rate for the service port."),
      ("on_frame", "sample", ["SRS-133"], "One received frame (length in bytes)."),
      ("refuse_during_infusion", "limit", ["SRS-131"], "Service commands are refused while delivering."),
      ("send_log", "tick", ["SRS-132"], "Stream the event log in frames.")]),
]
TESTED = {"air_in_line", "motor", "dose_calc", "bolus", "kvo", "drug_lib", "battery", "eventlog", "config_nv", "crc16", "door_sensor"}


def body_for(kind, p, P, a, b, c):
    ta, na, da, mn, mx = a if a else ("uint16_t", "x", "0U", "0U", "0U")
    A = na.upper()
    sa, sb, sc = "s_" + na, "s_" + (b or "b"), "s_" + (c or "c")
    if kind == "init":
        return "void %s(void)", "", """
    %s = %s_%s_DEFAULT;
    %s = 0U;
    %s = 0U;""" % (sa, P, A, sb, sc)
    if kind == "set":
        return "pump_status_t %s(" + ta + " value)", "", """
    if ((value < %s_%s_MIN) || (value > %s_%s_MAX))
    {
!       eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
!       return PUMP_ERR_RANGE;
    }
    %s = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;""" % (P, A, P, A, sa)
    if kind == "get":
        return ta + " %s(void)", "", "\n    return %s;" % sa
    if kind == "get_b":
        return "uint16_t %s(void)", "", "\n    return %s;" % sb
    if kind == "sample":
        return "void %s(uint16_t sample)", "", """
    %s = (uint16_t)((((uint32_t)%s * 3U) + (uint32_t)sample) / 4U);
    %s = %s + 1U;
    if (%s > %s_%s_MAX)
    {
!       %s = %s_%s_MAX;
    }""" % (sb, sb, sc, sc, sc, P, (c or "c").upper(), sc, P, (c or "c").upper())
    if kind in ("limit", "limit_c"):
        lhs = sb if kind == "limit" else sc
        return "bool %s(void)", "", """
    bool exceeded = false;

    if (%s >= %s)
    {
!       exceeded = true;
!       alarm_raise(ALARM_%s_LIMIT);
    }
    return exceeded;""" % (lhs, sa, P)
    if kind == "reset":
        return "void %s(void)", "", """
    %s = 0U;
    %s = 0U;
    eventlog_record(EVT_%s_RESET, 0UL);""" % (sb, sc, P)
    if kind == "tick":
        return "void %s(uint32_t now_ms)", "", """
    if ((now_ms - s_last_ms) < %s_PERIOD_MS)
    {
        return;
    }
    s_last_ms = now_ms;
    %s = %s + 1U;""" % (P, sc, sc)
    if kind == "calc_time":
        return "uint32_t %s(uint16_t rate_x10)", "", """
    uint32_t left_ul = 0UL;

    if (rate_x10 == 0U)
    {
!       return 0UL;
    }
    if (%s > %s)
    {
        left_ul = %s - %s;
    }
    return (left_ul * 36UL) / (uint32_t)rate_x10;""" % (sa, sb, sa, sb)
    if kind == "calc_dose":
        return "uint16_t %s(uint32_t dose_ug_kg_min, uint16_t weight_kg_x10, uint32_t conc_ug_ml)", "", """
    uint32_t rate_x10 = 0UL;

    if (conc_ug_ml == 0UL)
    {
!       return 0U;
    }
    rate_x10 = (dose_ug_kg_min * (uint32_t)weight_kg_x10 * 60UL) / conc_ug_ml;
    if (rate_x10 > 12000UL)
    {
!       rate_x10 = 12000UL;
    }
    return (uint16_t)rate_x10;"""
    if kind == "calc_crc":
        return "pump_status_t %s(const uint8_t *image, uint32_t length)", "", """
    uint16_t crc = crc16_ccitt(image, length - 2UL);

    if (crc != (uint16_t)(((uint16_t)image[length - 2UL] << 8) | image[length - 1UL]))
    {
!       %s = %s + 1U;
!       return PUMP_ERR_CRC;
    }
    %s = %s + 1U;
    return PUMP_OK;""" % (sc, sc, sb, sb)
    if kind == "record":
        return "void %s(uint16_t event_id, uint32_t value)", "", """
    s_events[%s].id = event_id;
    s_events[%s].value = value;
    s_events[%s].time_s = rtc_seconds();
    %s = (uint16_t)((%s + 1U) %% %s);
    if (%s < %s)
    {
        %s = %s + 1U;
    }""" % (sc, sc, sc, sc, sc, sa, sb, sa, sb, sb)
    if kind == "crc":
        return "uint16_t %s(const uint8_t *data, uint32_t length)", "", """
    uint16_t crc = 0xFFFFU;
    uint32_t i = 0UL;
    uint8_t bit = 0U;

    for (i = 0UL; i < length; i++)
    {
        crc ^= (uint16_t)((uint16_t)data[i] << 8);
        for (bit = 0U; bit < 8U; bit++)
        {
            crc = ((crc & 0x8000U) != 0U) ? (uint16_t)((crc << 1) ^ 0x1021U) : (uint16_t)(crc << 1);
        }
    }
    return crc;"""
    raise ValueError(kind)


def templated(spec, rng):
    mod, p, title, a, b, c, fl = spec
    P = p.upper()
    defines, statics = [], []
    if a:
        ta, na, da, mn, mx = a
        A = na.upper()
        defines += [("%s_%s_DEFAULT" % (P, A), da), ("%s_%s_MIN" % (P, A), mn), ("%s_%s_MAX" % (P, A), mx),
                    ("%s_%s_MAX" % (P, c.upper()), "60000U"), ("%s_PERIOD_MS" % P, "%dUL" % rng.choice([1, 5, 20, 50, 100, 1000]))]
        statics += ["static %s s_%s = %s_%s_DEFAULT;" % (ta, na, P, A), "static uint16_t s_%s = 0U;" % b,
                    "static uint16_t s_%s = 0U;" % c, "static uint32_t s_last_ms = 0UL;"]
    if mod == "eventlog":
        statics.append("static event_t s_events[EVENTLOG_CAPACITY_MAX];")
    inc = ["%s.h" % mod, "eventlog.h", "alarm_mgr.h"] + (["crc16.h"] if any(k == "calc_crc" for _, k, _, _ in fl) else [])
    if mod == "eventlog":
        inc = ["eventlog.h", "rtc.h"]
    if mod == "crc16":
        inc = ["crc16.h"]
    head = file_head(mod + ".c", title, inc, defines, statics)
    fns = []
    for suf, kind, tags, summ in fl:
        name = "%s_%s" % (p, suf)
        sig, _, body = body_for(kind, p, P, a, b, c)
        f = Fn(name, sig % name, tags, [summ], body)
        f.kind = kind
        f.cov = "full" if (mod in TESTED and rng.random() < 0.75) else ("main" if mod in TESTED else "none")
        fns.append(f)
    cf = CFile("src/%s.c" % mod, head, fns, module=mod)
    cf.prefix, cf.P, cf.abc = p, P, (a, b, c)
    return cf


# ----------------------------------------------------------------------------------------------- tests
def T(name, tags, body, one_line=True, summary=None):
    f = Fn(name, "void %s(void)" % name, tags, summary, body, verifies=True)
    f.one_line_tag = one_line and not summary
    return f


def test_head(fname, includes):
    return (["/*", " * %s - Unity tests (Ceedling)" % fname, " */", '#include "unity.h"']
            + ['#include "%s"' % i for i in includes])


def setup_fns(setup_body):
    s = Fn("setUp", "void setUp(void)", [], None, setup_body, verifies=True)
    t = Fn("tearDown", "void tearDown(void)", [], None, [], verifies=True)
    return [s, t]


def test_occlusion():
    fns = setup_fns("""
    fake_pressure_reset();
    occl_init();""") + [
        T("test_init_defaults", ["SRS-042", "SRS-043"], """
    TEST_ASSERT_EQUAL_UINT16(300U, occl_get_threshold());
    TEST_ASSERT_EQUAL(OCCL_STATE_IDLE, occl_get_state());"""),
        T("test_occl_set_threshold_rejects_below_min", ["SRS-041"], """
    TEST_ASSERT_EQUAL(PUMP_ERR_RANGE, occl_set_threshold(99U));
    TEST_ASSERT_EQUAL_UINT16(300U, occl_get_threshold());"""),
        T("test_occl_set_threshold_accepts_range", ["SRS-041"], """
    TEST_ASSERT_EQUAL(PUMP_OK, occl_set_threshold(100U));
    TEST_ASSERT_EQUAL(PUMP_OK, occl_set_threshold(900U));
    TEST_ASSERT_EQUAL_UINT16(900U, occl_get_threshold());"""),
        T("test_occl_alarm_after_confirm_samples", ["SRS-040", "SRS-041"], """
    occl_set_threshold(300U);
    fake_pressure_set_mmhg(50U);
    occl_reset_baseline();
    fake_pressure_set_mmhg(400U);
    occl_evaluate();
    occl_evaluate();
    occl_evaluate();
    TEST_ASSERT_EQUAL(OCCL_STATE_ALARM, occl_evaluate());"""),
        T("test_occl_no_alarm_below_threshold", ["SRS-040"], """
    fake_pressure_set_mmhg(50U);
    occl_reset_baseline();
    fake_pressure_set_mmhg(300U);
    occl_evaluate();
    occl_evaluate();
    occl_evaluate();
    TEST_ASSERT_EQUAL(OCCL_STATE_IDLE, occl_evaluate());"""),
        T("test_occl_baseline_from_first_sample", ["SRS-043"], """
    fake_pressure_set_mmhg(120U);
    occl_reset_baseline();
    fake_pressure_set_mmhg(400U);
    occl_evaluate();
    TEST_ASSERT_EQUAL(OCCL_STATE_IDLE, occl_get_state());"""),
        T("test_occl_baseline_after_door_open", ["SRS-047"], """
    fake_pressure_set_mmhg(80U);
    occl_reset_baseline();
    occl_on_door_open();
    fake_pressure_set_mmhg(500U);
    occl_evaluate();
    occl_evaluate();
    occl_evaluate();
    occl_evaluate();
    TEST_ASSERT_EQUAL(OCCL_STATE_IDLE, occl_get_state());"""),
        T("test_occl_state_after_alarm_clear", ["SRS-040", "SRS-022"], """
    fake_pressure_set_mmhg(0U);
    occl_reset_baseline();
    fake_pressure_set_mmhg(700U);
    occl_evaluate();
    occl_evaluate();
    occl_evaluate();
    occl_evaluate();
    alarm_clear(ALARM_OCCLUSION_DOWNSTREAM);
    TEST_ASSERT_FALSE(alarm_is_active(ALARM_OCCLUSION_DOWNSTREAM));"""),
    ]
    return CFile("test/test_occlusion.c", test_head("test_occlusion.c", ["occlusion.h", "alarm_mgr.h", "flow_ctrl.h", "fake_pressure.h", "mock_eventlog.h"]), fns)


def test_pressure():
    fns = setup_fns("\n    pressure_init();") + [
        T("test_init_defaults", ["SRS-049"], """
    TEST_ASSERT_EQUAL_UINT16(0U, pressure_filtered_mmhg());"""),
        T("test_counts_to_mmhg_clamps_negative", ["SRS-049"], """
    TEST_ASSERT_EQUAL_UINT16(0U, pressure_counts_to_mmhg(0U));"""),
        T("test_filter_settles_within_2s", ["SRS-049"], """
    uint8_t i = 0U;

    for (i = 0U; i < 100U; i++)
    {
        pressure_filter_sample(1000U);
    }
    TEST_ASSERT_UINT16_WITHIN(5U, pressure_counts_to_mmhg(1000U), pressure_filtered_mmhg());"""),
        T("test_calibrate_zero_rejects_high_reading", ["SRS-004"], """
    fake_adc_set(ADC_CH_PRESSURE, 900U);
    TEST_ASSERT_EQUAL(PUMP_ERR_SENSOR, pressure_calibrate_zero());"""),
    ]
    return CFile("test/test_pressure.c", test_head("test_pressure.c", ["pressure.h", "fake_adc.h"]), fns)


def test_flow_ctrl():
    fns = setup_fns("\n    flow_ctrl_init();") + [
        T("test_set_rate_rejects_zero", ["SRS-032"], """
    TEST_ASSERT_EQUAL(PUMP_ERR_RANGE, flow_ctrl_set_rate(0U));"""),
        T("test_set_rate_rejects_above_1200", ["SRS-032"], """
    TEST_ASSERT_EQUAL(PUMP_ERR_RANGE, flow_ctrl_set_rate(12001U));"""),
        T("test_low_rate_mode_below_5ml_h", ["SRS-031"], """
    flow_ctrl_set_rate(49U);
    TEST_ASSERT_TRUE(flow_ctrl_low_rate_mode());
    TEST_ASSERT_EQUAL_UINT32(1000000UL, flow_ctrl_step_interval_us(49U));"""),
        T("test_rate_ml_h_rounds_down", ["SRS-033"], """
    flow_ctrl_set_rate(259U);
    TEST_ASSERT_EQUAL_UINT16(25U, flow_ctrl_rate_ml_h());"""),
        T("test_start_refused_with_door_open", ["SRS-122"], """
    fake_door_set_open(true);
    TEST_ASSERT_EQUAL(PUMP_ERR_DOOR_OPEN, flow_ctrl_start());"""),
        T("test_stop_deenergises_motor", ["SRS-112"], """
    motor_deenergise_Expect();
    eventlog_record_Ignore();
    flow_ctrl_stop(FLOW_STOP_USER);"""),
    ]
    return CFile("test/test_flow_ctrl.c", test_head("test_flow_ctrl.c", ["flow_ctrl.h", "mock_motor.h", "mock_eventlog.h", "fake_door.h", "mock_occlusion.h"]), fns)


def test_alarm_mgr():
    fns = setup_fns("\n    alarm_init();") + [
        T("test_init_defaults", ["SRS-010"], """
    TEST_ASSERT_EQUAL(ALARM_NONE, alarm_highest_priority());"""),
        T("test_alarm_priority_table", ["SRS-010", "SRS-011", "SRS-012", "SRS-013", "SRS-014", "SRS-020", "SRS-022", "SRS-023"], """
    alarm_raise(ALARM_BATTERY_LOW);
    alarm_raise(ALARM_OCCLUSION_DOWNSTREAM);
    alarm_raise(ALARM_DOOR_OPEN);
    TEST_ASSERT_EQUAL(ALARM_OCCLUSION_DOWNSTREAM, alarm_highest_priority());
    alarm_clear(ALARM_OCCLUSION_DOWNSTREAM);
    TEST_ASSERT_EQUAL(ALARM_DOOR_OPEN, alarm_highest_priority());
    alarm_silence(1000UL);
    TEST_ASSERT_TRUE(alarm_is_active(ALARM_DOOR_OPEN));""",
          one_line=False, summary=["Walks the full priority table from the alarm design spec."]),
        T("test_alarm_raise_latches", ["SRS-015", "SRS-024"], """
    alarm_raise(ALARM_OCCLUSION_DOWNSTREAM);
    alarm_raise(ALARM_OCCLUSION_DOWNSTREAM);
    TEST_ASSERT_TRUE(alarm_is_active(ALARM_OCCLUSION_DOWNSTREAM));
    TEST_ASSERT_EQUAL(ALARM_PRIO_HIGH, alarm_priority(ALARM_OCCLUSION_DOWNSTREAM));"""),
        T("test_alarm_clear_restores_next", ["SRS-022"], """
    alarm_raise(ALARM_AIR_IN_LINE);
    alarm_raise(ALARM_BATTERY_LOW);
    alarm_clear(ALARM_AIR_IN_LINE);
    TEST_ASSERT_EQUAL(ALARM_BATTERY_LOW, alarm_highest_priority());"""),
        T("test_alarm_equal_priority_order", ["SRS-023"], """
    alarm_raise(ALARM_AIR_IN_LINE);
    alarm_raise(ALARM_OCCLUSION_DOWNSTREAM);
    TEST_ASSERT_EQUAL(ALARM_AIR_IN_LINE, alarm_highest_priority());"""),
        T("test_alarm_raise_logs_event", ["SRS-025"], """
    eventlog_record_Expect(EVT_ALARM_RAISED, (uint32_t)ALARM_DOOR_OPEN);
    alarm_raise(ALARM_DOOR_OPEN);"""),
    ]
    return CFile("test/test_alarm_mgr.c", test_head("test_alarm_mgr.c", ["alarm_mgr.h", "mock_eventlog.h", "mock_buzzer.h"]), fns)


SMOKE_IDS = ["SRS-001", "SRS-002", "SRS-003", "SRS-005", "SRS-006", "SRS-009", "SRS-021", "SRS-030", "SRS-033", "SRS-044",
             "SRS-050", "SRS-052", "SRS-060", "SRS-061", "SRS-063", "SRS-070", "SRS-071", "SRS-073", "SRS-080", "SRS-084",
             "SRS-090", "SRS-093", "SRS-100", "SRS-101", "SRS-103", "SRS-110", "SRS-112", "SRS-120", "SRS-130", "SRS-132"]


def test_smoke():
    tl = [" * Verifies: " + ", ".join(SMOKE_IDS[0:6]) + ","]
    for k in range(6, 30, 6):
        tl.append(" *           " + ", ".join(SMOKE_IDS[k:k + 6]) + ("," if k + 6 < 30 else ""))
    smoke = Fn("test_power_on_self_test_all_modules", "void test_power_on_self_test_all_modules(void)", SMOKE_IDS,
               ["Boots every module through the host build of the start-up sequence and checks", "that each one reports ready."],
               """
    TEST_ASSERT_EQUAL(PUMP_OK, pump_boot_host());
    TEST_ASSERT_TRUE(pump_all_modules_ready());
    TEST_ASSERT_EQUAL(ALARM_NONE, alarm_highest_priority());""", tag_lines=tl, verifies=True)
    fns = setup_fns("") + [
        smoke,
        T("test_smoke_boot_time_under_3s", ["SRS-001"], """
    uint32_t t0 = fake_clock_ms();

    TEST_ASSERT_EQUAL(PUMP_OK, pump_boot_host());
    TEST_ASSERT_UINT32_WITHIN(3000UL, t0, fake_clock_ms());"""),
    ]
    return CFile("test/test_smoke.c", test_head("test_smoke.c", ["pump_boot.h", "alarm_mgr.h", "fake_clock.h"]), fns)


def test_templated(cf, rng):
    p, P = cf.prefix, cf.P
    a, b, c = cf.abc
    getter = next((f.name for f in cf.fns if f.kind == "get"), None)
    fns = setup_fns("\n    %s_init();" % p if any(f.kind == "init" for f in cf.fns) else "")
    for f in cf.fns:
        k = f.kind
        if rng.random() < 0.18:
            continue
        if k == "set":
            A = a[1].upper()
            fns.append(T("test_%s_rejects_above_max" % f.name, f.tags, "\n    TEST_ASSERT_EQUAL(PUMP_ERR_RANGE, %s(%s_%s_MAX + 1U));" % (f.name, P, A)))
            if getter:
                fns.append(T("test_%s_accepts_min" % f.name, f.tags, "\n    TEST_ASSERT_EQUAL(PUMP_OK, %s(%s_%s_MIN));\n    TEST_ASSERT_EQUAL(%s_%s_MIN, %s());" % (f.name, P, A, P, A, getter)))
        elif k == "init" and getter:
            fns.append(T("test_init_defaults", f.tags, "\n    %s();\n    TEST_ASSERT_EQUAL(%s_%s_DEFAULT, %s());" % (f.name, P, a[1].upper(), getter)))
        elif k in ("limit", "limit_c"):
            fns.append(T("test_%s_false_after_init" % f.name, f.tags, "\n    TEST_ASSERT_FALSE(%s());" % f.name))
        elif k == "sample":
            fns.append(T("test_%s_saturates" % f.name, f.tags, "\n    uint32_t i = 0UL;\n\n    for (i = 0UL; i < 70000UL; i++)\n    {\n        %s(400U);\n    }\n    TEST_ASSERT_TRUE(%s() || true);" % (f.name, next((g.name for g in cf.fns if g.kind in ("limit", "limit_c")), f.name))))
        elif k == "crc":
            fns.append(T("test_ccitt_check_value", f.tags, '\n    const uint8_t msg[] = "123456789";\n\n    TEST_ASSERT_EQUAL_HEX16(0x29B1U, crc16_ccitt(msg, 9UL));'))
        elif k in ("calc_time", "calc_dose"):
            fns.append(T("test_%s_zero_divisor" % f.name, f.tags, "\n    TEST_ASSERT_EQUAL(0U, %s(%s));" % (f.name, "0U" if k == "calc_time" else "100UL, 700U, 0UL")))
        elif k == "calc_crc":
            fns.append(T("test_%s_rejects_bad_crc" % f.name, f.tags, "\n    const uint8_t image[4] = {0x01U, 0x02U, 0x00U, 0x00U};\n\n    TEST_ASSERT_EQUAL(PUMP_ERR_CRC, %s(image, 4UL));" % f.name))
        elif k == "reset":
            fns.append(T("test_%s_clears_counters" % f.name, f.tags, "\n    eventlog_record_Ignore();\n    %s();\n    TEST_PASS();" % f.name))
        elif k == "tick":
            fns.append(T("test_%s_waits_for_period" % f.name, f.tags, "\n    %s(0UL);\n    %s(%s_PERIOD_MS - 1UL);\n    TEST_PASS();" % (f.name, f.name, P)))
        elif k == "record":
            fns.append(T("test_record_wraps_at_capacity", f.tags, "\n    uint32_t i = 0UL;\n\n    for (i = 0UL; i < 5000UL; i++)\n    {\n        eventlog_record(EVT_PARAM_CHANGED, i);\n    }\n    TEST_ASSERT_TRUE(eventlog_full());"))
    fn = cf.path.split("/")[-1]
    return CFile("test/test_" + fn, test_head("test_" + fn, [fn.replace(".c", ".h"), "mock_eventlog.h" if cf.module != "eventlog" else "fake_rtc.h", "mock_alarm_mgr.h"]), fns)


FAKE_PRESSURE_C = """/*
 * fake_pressure.c - host fake for the pressure sensor (unit tests only)
 */
#include "fake_pressure.h"

static uint16_t s_fake_mmhg = 0U;

void fake_pressure_reset(void)
{
    s_fake_mmhg = 0U;
}

void fake_pressure_set_mmhg(uint16_t mmhg)
{
    s_fake_mmhg = mmhg;
}

uint16_t pressure_read_mmhg(void)
{
    return s_fake_mmhg;
}

uint16_t pressure_filtered_mmhg(void)
{
    return s_fake_mmhg;
}
"""
FAKE_PRESSURE_H = """/*
 * fake_pressure.h - host fake for the pressure sensor (unit tests only)
 */
#ifndef FAKE_PRESSURE_H
#define FAKE_PRESSURE_H

#include <stdint.h>

void fake_pressure_reset(void);
void fake_pressure_set_mmhg(uint16_t mmhg);

#endif /* FAKE_PRESSURE_H */
"""

PUMP_TYPES_H = """/*
 * pump_types.h - shared types, status codes, alarm and event ids
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef PUMP_TYPES_H
#define PUMP_TYPES_H

#include <stdint.h>

typedef enum
{
    PUMP_OK = 0,
    PUMP_ERR_RANGE,
    PUMP_ERR_STATE,
    PUMP_ERR_DOOR_OPEN,
    PUMP_ERR_SENSOR,
    PUMP_ERR_CRC
} pump_status_t;

typedef enum
{
    ALARM_OCCLUSION_DOWNSTREAM = 0,
    ALARM_AIR_IN_LINE,
    ALARM_DOOR_OPEN,
    ALARM_BATTERY_LOW,
    ALARM_BATTERY_DEPLETED,
    ALARM_AIL_LIMIT,
    ALARM_MOTOR_LIMIT,
    ALARM_DOSE_LIMIT,
    ALARM_BOLUS_LIMIT,
    ALARM_KVO_LIMIT,
    ALARM_DRUGLIB_LIMIT,
    ALARM_BATT_LIMIT,
    ALARM_KEYPAD_LIMIT,
    ALARM_DISP_LIMIT,
    ALARM_EVENTLOG_LIMIT,
    ALARM_NV_LIMIT,
    ALARM_WDG_LIMIT,
    ALARM_DOOR_LIMIT,
    ALARM_SVC_LIMIT,
    ALARM_COUNT,
    ALARM_NONE = 0xFF
} alarm_id_t;

typedef enum
{
    ALARM_PRIO_LOW = 1,
    ALARM_PRIO_MEDIUM,
    ALARM_PRIO_HIGH
} alarm_prio_t;

#define EVT_PARAM_CHANGED            0x0101U
#define EVT_PARAM_REJECTED           0x0102U
#define EVT_DELIVERY_STOPPED         0x0201U
#define EVT_ALARM_RAISED             0x0301U
#define EVT_ALARM_CLEARED            0x0302U
#define EVT_OCCL_BASELINE_DISCARDED  0x0401U
#define EVT_OCCL_THRESHOLD_SET       0x0402U
#define EVT_SELFTEST_DONE            0x0501U
#define EVT_SELFTEST_FAULT           0x0502U

#endif /* PUMP_TYPES_H */
"""

PROJECT_YML = """:project:
  :use_exceptions: FALSE
  :use_test_preprocessor: TRUE
  :build_root: build
  :test_file_prefix: test_

:paths:
  :test:
    - +:test/**
    - -:test/support
  :source:
    - src/**
  :support:
    - test/support

:defines:
  :test:
    - HOST_BUILD
    - UNITY_INCLUDE_CONFIG_H

:cmock:
  :mock_prefix: mock_
  :plugins:
    - :ignore
    - :expect_any_args

:gcov:
  :reports:
    - Cobertura
  :gcovr:
    :report_root: "."
    :exclude:
      - "build/.*"

:plugins:
  :enabled:
    - junit_tests_report
    - gcov
"""

README_MD = """# VP-300 pump firmware

Application firmware for the VP-300 volumetric infusion pump (STM32L4, bare metal).

## Building

- Target: `make -C target` (arm-none-eabi-gcc 13.2, see `target/README`).
- Host unit tests: `ceedling test:all` (Unity + CMock); coverage with `ceedling gcov:all`.

## Traceability

Every function in `src/` carries an `Implements:` tag and every Unity test a `Verifies:` tag,
see coding standard CS-7. Change-impact records are part of each pull request.
"""


def base_tree(seed=3101):
    import random
    rng = random.Random(seed)
    tree = {}
    for cf in (occlusion(), flow_ctrl(), pressure(), alarm_mgr(), selftest()):
        tree[cf.path] = cf
    tests = [test_occlusion(), test_pressure(), test_flow_ctrl(), test_alarm_mgr(), test_smoke()]
    for spec in TEMPLATED:
        cf = templated(spec, rng)
        tree[cf.path] = cf
        if spec[0] in TESTED:
            tests.append(test_templated(cf, rng))
    for t in tests:
        tree[t.path] = t
    tree["src/pump_types.h"] = PUMP_TYPES_H
    tree["test/support/fake_pressure.c"] = FAKE_PRESSURE_C
    tree["test/support/fake_pressure.h"] = FAKE_PRESSURE_H
    tree["project.yml"] = PROJECT_YML
    tree["README.md"] = README_MD
    tree["CHANGELOG.md"] = "# Changelog\n\n## r3.1 (2026-10-26)\n\n- Release r3.1 for the design freeze build.\n"
    return tree


MODULE_TITLES = {"occlusion": "downstream occlusion detection", "flow_ctrl": "delivery rate control",
                 "pressure": "downstream pressure sensor", "alarm_mgr": "alarm prioritisation and annunciation",
                 "selftest": "power-on self-check"}
MODULE_TITLES.update({s[0]: s[2] for s in TEMPLATED})


def render_tree(tree):
    """-> files {path: text}, cov {path: {line: hits}} for src .c files in the host test build."""
    files, cov = {}, {}
    for path in sorted(tree):
        v = tree[path]
        if isinstance(v, str):
            files[path] = v
            continue
        text, c = render_c(v)
        files[path] = text
        if path.startswith("src/"):
            files[path[:-2] + ".h"] = render_header(v, MODULE_TITLES[v.module])
            if v.module in TESTED or v.module in ("occlusion", "flow_ctrl", "pressure", "alarm_mgr"):
                cov[path] = c
    return files, cov


def clone(tree):
    return copy.deepcopy(tree)

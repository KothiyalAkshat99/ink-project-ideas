#!/usr/bin/env python3
"""msgbind 0.9.1: generated message headers -> bindings/msgs.rs (Rust #[repr(C)] mirrors of the structs).
Usage: msgbind.py --headers <build>/include/msgs --out <build>/bindings/msgs.rs"""
import argparse, os, re

VERSION = "0.9.1"
RTYPE = {"float": "f32", "double": "f64", "uint8_t": "u8", "uint16_t": "u16", "uint32_t": "u32", "int32_t": "i32",
         "int64_t": "i64", "uint64_t": "u64", "bool": "bool", "std::string": "*const c_char"}


def render(headers):
    out = ["// msgbind 0.9.1 output -- do not edit", "#![allow(non_snake_case)]", "use std::os::raw::c_char;", ""]
    for name in sorted(headers):
        text = headers[name]
        m = re.search(r"struct (\w+) \{(.*?)\};", text, re.S)
        if not m:
            continue
        out += ["#[repr(C)]", f"pub struct {m.group(1)} {{"]
        for line in m.group(2).strip().splitlines():
            parts = line.strip().rstrip(";").rsplit(" ", 1)
            if len(parts) == 2:
                out.append(f"    pub {parts[1]}: {RTYPE.get(parts[0], parts[0])},")
        out += ["}", ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--headers", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    hs = {}
    for f in os.listdir(a.headers):
        if f.endswith(".hpp") and f != "all.hpp":
            with open(os.path.join(a.headers, f), encoding="utf-8") as fh:
                hs[f[:-4]] = fh.read()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(render(hs))


if __name__ == "__main__":
    main()

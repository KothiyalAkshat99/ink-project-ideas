#!/usr/bin/env python3
"""Download the pinned C/C++ library sources a card needs and print the pipeline's `setup_trees` setting for it.

  python3 tools/fetch_libs.py --out LIBS_DIR [ID ...]      (no ID = every card listed below)

Writes LIBS_DIR/<id>/third_party/<lib>/ and LIBS_DIR/<id>/setup_trees.yaml. Needs git, Python 3 and network access
once; runs themselves stay offline. Paths in setup_trees.yaml are absolute, so run this where the pipeline runs. All libraries are placed from session 1, also those a later session uses.
"""
import argparse, io, pathlib, shutil, subprocess, sys, tarfile, tempfile, urllib.request
GH = "https://github.com/"
# name: (repo, tag or commit, [paths to keep; () = whole tree without tests/docs])
LIB = {
 "unity": (GH+"ThrowTheSwitch/Unity", "v2.6.0", ["src/unity.c", "src/unity.h", "src/unity_internals.h", "LICENSE.txt"]),
 "cjson": (GH+"DaveGamble/cJSON", "v1.7.18", ["cJSON.c", "cJSON.h", "LICENSE"]),
 "inih": (GH+"benhoyt/inih", "r58", ["ini.c", "ini.h", "LICENSE.txt"]),
 "sha256": (GH+"B-Con/crypto-algorithms", "cfbde48414baacf51fc7c74f275190881f037d32", ["sha256.c", "sha256.h"]),
 "stb": (GH+"nothings/stb", "5c205738c191bcb0abc65c4febfa9bd25ff35234", ["stb_image_write.h", "LICENSE"]),
 "catch2": (GH+"catchorg/Catch2", "v3.7.1", ["extras/catch_amalgamated.hpp", "extras/catch_amalgamated.cpp", "LICENSE.txt"]),
 "catch2v2": (GH+"catchorg/Catch2", "v2.13.10", ["single_include/catch2/catch.hpp", "LICENSE.txt"]),
 "nlohmann": (GH+"nlohmann/json", "v3.11.3", ["single_include/nlohmann/json.hpp", "LICENSE.MIT"]),
 "toml": (GH+"marzer/tomlplusplus", "v3.4.0", ["toml.hpp", "LICENSE"]),
 "doctest": (GH+"doctest/doctest", "v2.4.11", ["doctest/doctest.h", "LICENSE.txt"]),
 "pugixml": (GH+"zeux/pugixml", "v1.14", ["src/pugixml.cpp", "src/pugixml.hpp", "src/pugiconfig.hpp", "LICENSE.md"]),
 "googletest": (GH+"google/googletest", "v1.15.2", ["CMakeLists.txt", "LICENSE", "googletest/CMakeLists.txt", "googletest/cmake", "googletest/include", "googletest/src", "googlemock/CMakeLists.txt", "googlemock/cmake", "googlemock/include", "googlemock/src"]),
 "eigen": ("https://gitlab.com/libeigen/eigen", "3.4.0", ["Eigen", "COPYING.MPL2", "COPYING.README"]),
 "yaml-cpp": (GH+"jbeder/yaml-cpp", "0.8.0", ["CMakeLists.txt", "LICENSE", "include", "src", "yaml-cpp-config.cmake.in", "yaml-cpp.pc.in", "cmake_uninstall.cmake.in", "util", "test/CMakeLists.txt"]),
 "ftxui": (GH+"ArthurSonzogni/FTXUI", "v5.0.0", ["CMakeLists.txt", "LICENSE", "include", "src", "cmake", "ftxui.pc.in", "doc/CMakeLists.txt", "examples/CMakeLists.txt"]),
 "miniz": ("https://github.com/richgel999/miniz/releases/download/3.0.2/miniz-3.0.2.zip", "zip", ["miniz.c", "miniz.h", "LICENSE"]),
}
KEEP_TREE = {"googletest", "eigen", "yaml-cpp", "ftxui"}        # others: files are put flat in the folder
C = {  # card: {folder under third_party: library}
 "gpreflight": {"catch2": "catch2", "tomlplusplus": "toml"},
 "ranked-actuator-backlash-visualization": {"unity": "unity", "cjson": "cjson"},
 "ranked-constraint-failure-minimizer": {"catch2": "catch2v2", "miniz": "miniz", "pugixml": "pugixml", "eigen": "eigen"},
 "ranked-deterministic-embedded-concurrency-harness": {"doctest": "doctest", "nlohmann": "nlohmann"},
 "ranked-deterministic-fault-scheduler": {"unity": "unity", "cjson": "cjson"},
 "ranked-paper-folding-clearance-simulator": {"googletest-1.15.2": "googletest", "eigen-3.4.0": "eigen"},
 "ranked-robot-gripper-test-scene": {"eigen": "eigen", "yaml-cpp": "yaml-cpp", "catch2": "catch2", "stb": "stb", "nlohmann": "nlohmann"},
 "ranked-sensor-channel-crosswalk-calibrator": {"inih": "inih"},
 "ranked-surface-articulation-planner": {"doctest": "doctest", "eigen-3.4.0": "eigen"},
 "ranked-visual-motion-aliasing-lab": {"stb": "stb", "nlohmann": "nlohmann", "yaml-cpp": "yaml-cpp", "catch2": "catch2"},
 "ranked-wave-solver-boundary-lab": {"inih": "inih", "stb": "stb"},
 "strait": {"doctest": "doctest"},
 "yardplan": {"catch2": "catch2", "nlohmann": "nlohmann", "ftxui": "ftxui"},
}


def fetch(name, cache):
    d = cache/name
    if d.exists():
        return d
    src, ref, keep = LIB[name]
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        if ref in ("zip", "tar"):
            b = urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": "fetch-libs"}), timeout=120).read()
            f = t/("a.zip" if ref == "zip" else "a.tar.xz"); f.write_bytes(b); (t/"x").mkdir()
            shutil.unpack_archive(f, t/"x", "zip" if ref == "zip" else "xztar", **({} if ref == "zip" else {"filter": "data"}))
            top = t/"x"; kids = list(top.iterdir())
            if len(kids) == 1 and kids[0].is_dir(): top = kids[0]
        else:
            top = t/"r"
            q = lambda *a: subprocess.run(["git", "-c", "advice.detachedHead=false", *a], check=True, capture_output=True, text=True)
            q("init", "-q", str(top)); q("-C", str(top), "fetch", "-q", "--depth", "1", src+".git", ref); q("-C", str(top), "checkout", "-q", "FETCH_HEAD")
        o = cache/(name+".part"); shutil.rmtree(o, ignore_errors=True); o.mkdir(parents=True)
        for k in keep:
            s = top/k
            if not s.exists(): print(f"  note: {name}: {k} is not in {ref}", file=sys.stderr); continue
            dst = o/k if name in KEEP_TREE else o/pathlib.Path(k).name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(s, dst) if s.is_dir() else shutil.copy(s, dst)
        o.rename(d)
    return d


def main():
    p = argparse.ArgumentParser(); p.add_argument("--out", required=True); p.add_argument("ids", nargs="*"); a = p.parse_args()
    out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    for i in a.ids or C:
        if i not in C: print(f"{i}: no C/C++ libraries listed here"); continue
        lines = ["setup_trees:"]
        for folder, lib in C[i].items():
            d = out/i/"third_party"/folder; shutil.rmtree(d, ignore_errors=True); shutil.copytree(fetch(lib, out/".cache"), d)
            lines.append(f"  third_party/{folder}: {d}")
        (out/i/"setup_trees.yaml").write_text("\n".join(lines)+"\n")
        fs = [f for f in (out/i/"third_party").rglob("*") if f.is_file()]
        print(f"{i}: {len(fs)} files, {sum(f.stat().st_size for f in fs)/1e6:.1f} MB")


main()

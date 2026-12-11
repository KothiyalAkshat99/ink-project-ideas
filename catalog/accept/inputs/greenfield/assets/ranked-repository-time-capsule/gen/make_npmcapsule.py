#!/usr/bin/env python3
"""npmcapsule assets: a fictional TypeScript-SDK company's repo history, its old Verdaccio storage, salvaged tarballs
and a Git LFS object store. Every npm package is own-made (tiny CommonJS modules under invented scopes).

Writes samples/, check_inputs/ and truth/. Needs Python 3 stdlib and the system git (fixed identities and dates,
so commit ids are stable). Usage: python3 -I gen/make_npmcapsule.py
"""
import base64
import gzip
import hashlib
import io
import json
import os
import random
import shutil
import struct
import subprocess
import tarfile
import tempfile
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
S, T, C = HERE / "samples", HERE / "truth", HERE / "check_inputs"
SEED = 3807
REG = "https://npm.corvane.internal"
NPM_MTIME = 499162500  # npm pack's fixed mtime (1985-10-26)

PKG = {  # (name, version): dependencies (name -> range)
    ("@corvane/http-core", "1.2.0"): {},
    ("@corvane/http-core", "1.4.2"): {"@mosswork/retry": "^1.0.0"},
    ("@corvane/http-core", "2.0.1"): {"@mosswork/retry": "^1.1.0"},
    ("@corvane/auth", "0.8.0"): {"@corvane/http-core": "~1.2.0"},
    ("@corvane/schema", "3.1.0"): {},
    ("@corvane/schema", "3.2.4"): {},
    ("@corvane/schema", "4.0.0"): {},
    ("@corvane/log", "2.2.0"): {},
    ("@corvane/log", "2.3.1"): {},
    ("@mosswork/retry", "1.0.0"): {},
    ("@mosswork/retry", "1.1.3"): {"@mosswork/ms-tiny": "^1.0.0"},
    ("@mosswork/retry", "1.1.4"): {"@mosswork/ms-tiny": "^1.0.0"},
    ("@mosswork/ms-tiny", "1.0.4"): {},
    ("@mosswork/tint", "0.2.1"): {},
    ("@mosswork/argv-lite", "0.3.2"): {},
    ("@mosswork/jsonpath-mini", "2.0.0"): {},
    ("@mosswork/jsonpath-mini", "2.1.0"): {},
    ("@mosswork/kv-cache", "0.5.0"): {},
}


def pkg_index(name, version, deps):
    body = [f"'use strict';", f"// {name} {version}: internal build (fixture package)"]
    for d in deps:
        body.append(f"const dep_{d.split('/')[-1].replace('-', '_')} = require('{d}');")
    extra = ""
    if name == "@corvane/auth":
        extra = "  httpCoreVersion: require('@corvane/http-core').version,\n"
    if name == "@corvane/schema":
        extra = "  validate(obj, keys) { return keys.every((k) => Object.prototype.hasOwnProperty.call(obj, k)); },\n"
    if name == "@mosswork/jsonpath-mini":
        extra = "  get(obj, p) { return p.split('.').reduce((o, k) => (o == null ? o : o[k]), obj); },\n"
    if name == "@mosswork/retry":
        extra = "  attempts: 3,\n"
    body.append(f"module.exports = {{\n  name: '{name}',\n  version: '{version}',\n{extra}}};\n")
    return "\n".join(body)


def tgz(name, version, deps, salt=""):
    pj = {"name": name, "version": version, "description": f"{name.split('/')[-1]} for Corvane SDK builds",
          "main": "index.js", "license": "MIT", "author": "Corvane platform team"}
    if deps:
        pj["dependencies"] = deps
    files = {"package/package.json": json.dumps(pj, indent=2) + "\n",
             "package/index.js": pkg_index(name, version, deps) + salt,
             "package/LICENSE": f"MIT License\n\nCopyright (c) 2023 {'Mosswork contributors' if 'mosswork' in name else 'Corvane'}\n\n"
                                "Permission is hereby granted, free of charge, to any person obtaining a copy of this "
                                "software, to deal in the Software without restriction.\n"}
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        for p in sorted(files):
            b = files[p].encode()
            ti = tarfile.TarInfo(p)
            ti.size, ti.mtime, ti.mode, ti.uid, ti.gid, ti.uname, ti.gname = len(b), NPM_MTIME, 0o644, 0, 0, "", ""
            tf.addfile(ti, io.BytesIO(b))
    return gzip.compress(raw.getvalue(), compresslevel=9, mtime=0)


def sri(b, algo="sha512"):
    return f"{algo}-" + base64.b64encode(hashlib.new(algo, b).digest()).decode()


def tar_name(name, version):
    return f"{name.split('/')[-1]}-{version}.tgz"


def resolved(name, version):
    return f"{REG}/{name.replace('/', '%2f')}/-/{tar_name(name, version)}"


# ------------------------------------------------------------------ lockfiles
TAGS = {
    "v1.0.0": dict(lock=1, sha1=True, top={"@corvane/http-core": "1.2.0", "@corvane/schema": "3.1.0",
                                           "@mosswork/tint": "0.2.1", "@mosswork/jsonpath-mini": "2.0.0"}, nested={}),
    "v1.4.0": dict(lock=1, top={"@corvane/http-core": "1.4.2", "@mosswork/retry": "1.0.0", "@corvane/auth": "0.8.0",
                                "@corvane/schema": "3.1.0", "@mosswork/tint": "0.2.1", "@mosswork/jsonpath-mini": "2.0.0"},
                   nested={"@corvane/auth": {"@corvane/http-core": "1.2.0"}}),
    "v2.0.0": dict(lock=2, top={"@corvane/http-core": "1.4.2", "@mosswork/retry": "1.0.0", "@corvane/auth": "0.8.0",
                                "@corvane/schema": "3.2.4", "@mosswork/jsonpath-mini": "2.1.0", "@corvane/log": "2.2.0"},
                   nested={"@corvane/auth": {"@corvane/http-core": "1.2.0"}}),
    "v2.3.0": dict(lock=2, top={"@corvane/http-core": "2.0.1", "@mosswork/retry": "1.1.3", "@mosswork/ms-tiny": "1.0.4",
                                "@corvane/auth": "0.8.0", "@corvane/schema": "3.2.4", "@mosswork/jsonpath-mini": "2.1.0",
                                "@corvane/log": "2.2.0", "@mosswork/argv-lite": "0.3.2"},
                   nested={"@corvane/auth": {"@corvane/http-core": "1.2.0"}}),
    "v3.0.0": dict(lock=3, top={"@corvane/http-core": "2.0.1", "@mosswork/retry": "1.1.3", "@mosswork/ms-tiny": "1.0.4",
                                "@corvane/schema": "4.0.0", "@corvane/log": "2.3.1", "@mosswork/kv-cache": "0.5.0",
                                "@mosswork/argv-lite": "0.3.2"}, nested={}),
    "main": dict(lock=3, top={"@corvane/http-core": "2.0.1", "@mosswork/retry": "1.1.4", "@mosswork/ms-tiny": "1.0.4",
                              "@corvane/schema": "4.0.0", "@corvane/log": "2.3.1", "@mosswork/kv-cache": "0.5.0",
                              "@mosswork/argv-lite": "0.3.2"}, nested={}),
}
DIRECT = {  # the SDK's own dependencies per tag (others are transitive)
    "v1.0.0": ["@corvane/http-core", "@corvane/schema", "@mosswork/tint", "@mosswork/jsonpath-mini"],
    "v1.4.0": ["@corvane/http-core", "@corvane/auth", "@corvane/schema", "@mosswork/tint", "@mosswork/jsonpath-mini"],
    "v2.0.0": ["@corvane/http-core", "@corvane/auth", "@corvane/schema", "@mosswork/jsonpath-mini", "@corvane/log"],
    "v2.3.0": ["@corvane/http-core", "@corvane/auth", "@corvane/schema", "@mosswork/jsonpath-mini", "@corvane/log",
               "@mosswork/argv-lite"],
}
WS = {  # v3 workspaces
    "packages/sdk": ["@corvane/http-core", "@corvane/schema", "@corvane/log", "@mosswork/kv-cache"],
    "packages/cli": ["@mosswork/argv-lite"],
}
VERSIONS = {"v1.0.0": "1.0.0", "v1.4.0": "1.4.0", "v2.0.0": "2.0.0", "v2.3.0": "2.3.0", "v3.0.0": "3.0.0", "main": "3.1.0-dev"}
ENGINES = {"v1.0.0": {"node": ">=12"}, "v1.4.0": {"node": ">=12"}, "v2.0.0": {"node": ">=16"},
           "v2.3.0": {"node": ">=18.17 <21", "npm": ">=8"}, "v3.0.0": {"node": ">=20"}, "main": {"node": ">=20"}}
NVMRC = {"v2.0.0": "lts/hydrogen\n", "v2.3.0": "18.19.0\n", "v3.0.0": "v22.11.0\n", "main": "v22.11.0\n"}


def caret(v):
    return "^" + v


def lock_entries(tag, tarballs):
    """[(path, name, version)] in node_modules layout."""
    t = TAGS[tag]
    out = [(f"node_modules/{n}", n, v) for n, v in sorted(t["top"].items())]
    for parent, kids in sorted(t["nested"].items()):
        for n, v in sorted(kids.items()):
            out.append((f"node_modules/{parent}/node_modules/{n}", n, v))
    return out


def integ(tag, n, v, tarballs):
    b = tarballs[(n, v)]
    return sri(b, "sha1") if TAGS[tag].get("sha1") else sri(b)


def lockfile(tag, tarballs):
    t = TAGS[tag]
    ver = VERSIONS[tag]
    ents = lock_entries(tag, tarballs)
    direct = DIRECT.get(tag, [])
    if t["lock"] in (1, 2):
        legacy = {}
        for path, n, v in ents:
            if path.count("node_modules/") > 1:
                continue
            d = {"version": v, "resolved": resolved(n, v), "integrity": integ(tag, n, v, tarballs)}
            if PKG[(n, v)]:
                d["requires"] = dict(PKG[(n, v)])
            kids = t["nested"].get(n)
            if kids:
                d["dependencies"] = {k: {"version": kv, "resolved": resolved(k, kv), "integrity": integ(tag, k, kv, tarballs)}
                                     for k, kv in sorted(kids.items())}
            legacy[n] = d
    if t["lock"] == 1:
        return {"name": "@corvane/sdk", "version": ver, "lockfileVersion": 1, "requires": True, "dependencies": legacy}
    pk = {}
    if t["lock"] == 2:
        pk[""] = {"name": "@corvane/sdk", "version": ver, "license": "UNLICENSED",
                  "dependencies": {n: caret(t["top"][n]) for n in direct}, "engines": ENGINES[tag]}
    else:
        pk[""] = {"name": "@corvane/sdk-monorepo", "version": ver, "license": "UNLICENSED", "workspaces": ["packages/*"],
                  "engines": ENGINES[tag]}
        pk["node_modules/@corvane/cli"] = {"resolved": "packages/cli", "link": True}
        pk["node_modules/@corvane/sdk"] = {"resolved": "packages/sdk", "link": True}
    for path, n, v in ents:
        d = {"version": v, "resolved": resolved(n, v), "integrity": integ(tag, n, v, tarballs)}
        if PKG[(n, v)]:
            d["dependencies"] = dict(PKG[(n, v)])
        pk[path] = d
    if t["lock"] == 3:
        pk["packages/cli"] = {"name": "@corvane/cli", "version": ver, "license": "UNLICENSED",
                              "dependencies": {"@corvane/sdk": ver, "@mosswork/argv-lite": "^0.3.2"},
                              "bin": {"corvane": "bin/corvane.js"}}
        pk["packages/sdk"] = {"name": "@corvane/sdk", "version": ver, "license": "UNLICENSED",
                              "dependencies": {n: caret(t["top"][n]) for n in WS["packages/sdk"]}}
    pk = dict(sorted(pk.items(), key=lambda kv: (kv[0] != "", kv[0])))
    doc = {"name": pk[""]["name"], "version": ver, "lockfileVersion": t["lock"], "requires": True, "packages": pk}
    if t["lock"] == 2:
        doc["dependencies"] = legacy
    return doc


# ------------------------------------------------------------------ repo files
def png(w, h, seed):
    rng = random.Random(seed)
    rows = b"".join(b"\x00" + bytes(rng.randrange(256) for _ in range(w * 3)) for _ in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def lfs_pointer(data):
    return f"version https://git-lfs.github.com/spec/v1\noid sha256:{hashlib.sha256(data).hexdigest()}\nsize {len(data)}\n"


def invoices(n, edited=False):
    rng = random.Random(f"{SEED}-inv")
    inv = []
    for i in range(n):
        inv.append({"id": f"INV-2024-{1001 + i}", "customer": f"C-{rng.randint(100, 999)}",
                    "amount_cents": rng.randint(10_000, 900_000), "currency": rng.choice(["EUR", "NOK", "USD"]),
                    "lines": rng.randint(1, 9)})
    if edited:
        inv[3]["currency"] = "SEK"
    return (json.dumps({"schema": "corvane.invoice/2", "invoices": inv}, indent=2) + "\n").encode()


def ledger(rows):
    rng = random.Random(f"{SEED}-ledger")
    out = io.StringIO()
    out.write('{"entries": [\n')
    for i in range(rows):
        out.write(json.dumps({"n": i, "acct": f"{rng.randint(1000, 8999)}", "cents": rng.randint(-50000, 50000)}))
        out.write(",\n" if i < rows - 1 else "\n")
    out.write("]}\n")
    return out.getvalue().encode()


def test_js(tag):
    t = TAGS[tag]
    lines = ["'use strict';", "const assert = require('assert');", "const fs = require('fs');",
             "const path = require('path');", "", "let n = 0;",
             "function t(name, fn) { fn(); n += 1; console.log(`ok ${n} - ${name}`); }", ""]
    hc = t["top"]["@corvane/http-core"]
    lines.append(f"t('http-core {hc}', () => assert.strictEqual(require('@corvane/http-core').version, '{hc}'));")
    if "@corvane/auth" in t["top"]:
        lines.append("t('auth keeps its own http-core', () => assert.strictEqual(require('@corvane/auth').httpCoreVersion, '1.2.0'));")
    fx = "test/data/sample.json" if tag in ("v3.0.0", "main") else "fixtures/sample.json"
    nn = 12
    lines.append(f"const sample = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '{fx}'), 'utf8'));")
    lines.append(f"t('fixture has {nn} invoices', () => assert.strictEqual(sample.invoices.length, {nn}));")
    lines.append("t('schema check', () => assert.ok(require('@corvane/schema').validate(sample.invoices[0], ['id', 'amount_cents'])));")
    if tag not in ("v1.0.0", "v1.4.0"):
        lines.append("const cfg = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'examples', 'basic', 'config.json'), 'utf8'));")
        lines.append("t('example config', () => assert.strictEqual(cfg.retries, require('@mosswork/retry').attempts));")
    lines.append("console.log(`# ${n} tests passed`);")
    return "\n".join(lines) + "\n"


def readme(tag):
    v = VERSIONS[tag]
    base = (f"# Corvane SDK\n\nTypeScript-first client for the Corvane invoicing API (version {v}).\n\n"
            "## Install\n\n```\nnpm install @corvane/sdk\n```\n\n## Test\n\n```\nnpm test\n```\n")
    if tag == "main":
        base += "\n## Support\n\nReleases older than 2.0 are no longer supported; see docs/support.md.\n"
    return base


def tree(tag, objects):
    t = TAGS[tag]
    files = {}
    pj = {"name": "@corvane/sdk" if t["lock"] < 3 else "@corvane/sdk-monorepo", "version": VERSIONS[tag],
          "private": t["lock"] == 3, "description": "Corvane invoicing API client", "main": "src/index.js",
          "scripts": {"test": "node test/run.js"}, "engines": ENGINES[tag], "license": "UNLICENSED"}
    if t["lock"] < 3:
        pj["dependencies"] = {n: caret(t["top"][n]) for n in DIRECT[tag]}
    else:
        pj["workspaces"] = ["packages/*"]
        pj["packageManager"] = "npm@10.9.0"
        files["packages/sdk/package.json"] = json.dumps({"name": "@corvane/sdk", "version": VERSIONS[tag], "main": "index.js",
                                                         "dependencies": {n: caret(t["top"][n]) for n in WS["packages/sdk"]},
                                                         "license": "UNLICENSED"}, indent=2) + "\n"
        files["packages/sdk/index.js"] = "'use strict';\nmodule.exports = { http: require('@corvane/http-core') };\n"
        files["packages/cli/package.json"] = json.dumps({"name": "@corvane/cli", "version": VERSIONS[tag],
                                                         "bin": {"corvane": "bin/corvane.js"},
                                                         "dependencies": {"@corvane/sdk": VERSIONS[tag],
                                                                          "@mosswork/argv-lite": "^0.3.2"},
                                                         "engines": {"node": ">=22.12"}, "license": "UNLICENSED"}, indent=2) + "\n"
        files["packages/cli/bin/corvane.js"] = "#!/usr/bin/env node\n'use strict';\nconsole.log(require('@corvane/sdk').http.version);\n"
    files["package.json"] = json.dumps(pj, indent=2) + "\n"
    files["package-lock.json"] = None  # filled by caller
    if tag in NVMRC:
        files[".nvmrc"] = NVMRC[tag]
    files["README.md"] = readme(tag)
    files["CHANGELOG.md"] = "".join(f"## {VERSIONS[k]}\n\n- release {VERSIONS[k]}\n\n" for k in TAGS if k != "main"
                                    and list(TAGS).index(k) <= list(TAGS).index(tag))
    files["src/index.js"] = ("'use strict';\nconst http = require('@corvane/http-core');\n"
                             f"module.exports = {{ version: '{VERSIONS[tag]}', http }};\n")
    files["test/run.js"] = test_js(tag)
    lfs = tag not in ("v1.0.0", "v1.4.0")
    fx = "test/data/sample.json" if tag in ("v3.0.0", "main") else "fixtures/sample.json"
    sample = invoices(12, edited=tag in ("v3.0.0", "main"))
    if lfs:
        files[".gitattributes"] = f"{fx.rsplit('/', 1)[0]}/*.json filter=lfs diff=lfs merge=lfs -text\n" \
                                  f"{fx.rsplit('/', 1)[0]}/*.csv filter=lfs diff=lfs merge=lfs -text\n"
        objects[hashlib.sha256(sample).hexdigest()] = sample
        files[fx] = lfs_pointer(sample)
        led = ledger(6000)
        objects[hashlib.sha256(led).hexdigest()] = led
        files[fx.rsplit("/", 1)[0] + "/ledger-2024.json"] = lfs_pointer(led)
        legacy = ("id;amount\n" + "".join(f"{i};{i * 37 % 1000}\n" for i in range(2000))).encode()
        files[fx.rsplit("/", 1)[0] + "/legacy-export.csv"] = lfs_pointer(legacy)   # object never uploaded
        files["examples/basic/config.json"] = json.dumps({"endpoint": "https://api.corvane.invalid/v2", "retries": 3}, indent=2) + "\n"
        files["examples/basic/index.js"] = "'use strict';\nconst sdk = require('../../src');\nconsole.log(sdk.version);\n"
        for k in range(4):
            files[f"examples/webapp/public/screenshot-{k + 1}.png"] = png(220, 160, f"{tag}-{k}" if tag == "v2.0.0" else f"w-{k}")
        files["examples/webapp/package.json"] = json.dumps({"name": "corvane-webapp-example", "private": True,
                                                            "dependencies": {"@corvane/sdk": "file:../.."}}, indent=2) + "\n"
        for k in range(6):
            files[f"docs/images/flow-{k + 1}.png"] = png(260, 200, f"doc-{k}")
        files["docs/guide.md"] = "# Guide\n\n" + "".join(f"## Step {i}\n\nCall the client and check the result.\n\n" for i in range(1, 60))
        files["docs/support.md"] = "# Support\n\nCapsules of old releases live on the support share.\n"
    else:
        files[fx] = sample.decode()
    return files


# ------------------------------------------------------------------ git
ENV0 = {"GIT_CONFIG_NOSYSTEM": "1", "HOME": "/nonexistent", "GIT_AUTHOR_NAME": "Elena Petrova",
        "GIT_AUTHOR_EMAIL": "elena.petrova@corvane.invalid", "GIT_COMMITTER_NAME": "Elena Petrova",
        "GIT_COMMITTER_EMAIL": "elena.petrova@corvane.invalid", "TZ": "UTC", "LC_ALL": "C", "PATH": os.environ["PATH"]}
COMMITS = [
    ("v1.0.0", "2023-02-14T10:12:00+01:00", "First public release of the SDK", None),
    ("v1.4.0", "2023-09-05T14:40:00+02:00", "Add auth client; retries in http-core", None),
    ("v2.0.0", "2024-03-11T09:05:00+01:00", "Node 18, npm 8 lockfile; fixtures to LFS; docs and examples",
     "2.0.0\n\nBreaking: Node 16 or later. Fixtures moved to Git LFS."),
    ("v2.3.0", "2024-09-20T16:30:00+02:00", "Release 2.3.0",
     "2.3.0 - the release most enterprise customers run\n\nTested on Node 18.19.0 with npm 10.2.3.\nKnown issue: "
     "retry backoff ignores Retry-After (fixed in 3.0)."),
    ("rename", "2025-02-03T11:20:00+01:00", "Move test fixtures under test/data; fix currency in sample", None),
    ("v3.0.0", "2025-06-16T13:00:00+02:00", "Workspaces: split sdk and cli", "3.0.0\n\nnpm workspaces; Node 20+."),
    ("main", "2025-11-20T15:45:00+01:00", "Bump retry to 1.1.4; support policy in README", None),
]


def git(cwd, *args, date=None, inp=None):
    env = dict(ENV0)
    if date:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = date
    return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True, input=inp).stdout.decode().strip()


def write_tree(root, files):
    for p in list(root.iterdir()):
        if p.name != ".git":
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    for rel, content in files.items():
        f = root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(content if isinstance(content, bytes) else content.encode())


def main():
    for d in (S, T, C):
        shutil.rmtree(d, ignore_errors=True)
    T.mkdir(parents=True)
    C.mkdir(parents=True)
    tarballs = {k: tgz(k[0], k[1], v) for k, v in PKG.items()}
    objects = {}
    truth = {}

    # repo
    tmp = Path(tempfile.mkdtemp(prefix="npmcapsule-"))
    repo = tmp / "corvane-sdk"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "core.autocrlf", "false")
    ids = {}
    trees = {}
    for tag, date, msg, annot in COMMITS:
        key = "v2.3.0" if tag == "rename" else tag
        files = tree(key, objects)
        if tag == "rename":   # 2.3.0 content, fixtures moved + edited, no release
            files = {(k.replace("fixtures/", "test/data/") if k.startswith("fixtures/") else k): v for k, v in files.items()}
            files[".gitattributes"] = files[".gitattributes"].replace("fixtures/", "test/data/")
            edited = invoices(12, edited=True)
            objects[hashlib.sha256(edited).hexdigest()] = edited
            files["test/data/sample.json"] = lfs_pointer(edited)
            files["test/run.js"] = files["test/run.js"].replace("'fixtures/sample.json'", "'test/data/sample.json'")
        files["package-lock.json"] = json.dumps(lockfile(key, tarballs), indent=2) + "\n"
        trees[tag] = files
        write_tree(repo, files)
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", msg, date=date)
        ids[tag] = git(repo, "rev-parse", "HEAD")
        if tag.startswith("v"):
            if annot:
                git(repo, "tag", "-a", tag, "-m", annot, date=date)
            else:
                git(repo, "tag", tag)
    bundle = S / "s1" / "repos" / "corvane-sdk.bundle"
    bundle.parent.mkdir(parents=True)
    git(repo, "-c", "pack.threads=1", "bundle", "create", str(bundle), "--all")
    tag_obj = {t: git(repo, "rev-parse", t) for t in TAGS if t != "main"}
    tree_id = {t: git(repo, "rev-parse", f"{t}^{{tree}}") for t in TAGS if t != "main"}
    ls = {t: git(repo, "ls-tree", "-r", "--name-only", t).splitlines() for t in ("v1.4.0", "v2.3.0", "v3.0.0")}
    follow = git(repo, "log", "--follow", "--name-status", "--format=%H %s", "--", "test/data/sample.json")
    truth["s1"] = dict(commit_v230=ids["v2.3.0"], tag_object_v230=tag_obj["v2.3.0"], tree_v230=tree_id["v2.3.0"],
                       annotated=["v2.0.0", "v2.3.0", "v3.0.0"], lightweight=["v1.0.0", "v1.4.0"],
                       commit_v140=ids["v1.4.0"], tree_v140=tree_id["v1.4.0"],
                       tag_message_first_line="2.3.0 - the release most enterprise customers run",
                       tagger_date="2024-09-20T16:30:00+02:00", files_v230=len(ls["v2.3.0"]), files_v140=len(ls["v1.4.0"]),
                       head_main=ids["main"], readme_v230_sha256=hashlib.sha256(trees["v2.3.0"]["README.md"].encode()).hexdigest())

    # s2: mirror (Verdaccio storage) + salvage
    store = S / "s2" / "mirror" / "storage"
    for (n, v), b in sorted(tarballs.items()):
        if (n, v) in (("@mosswork/argv-lite", "0.3.2"), ("@mosswork/tint", "0.2.1")):
            continue
        d = store / n
        d.mkdir(parents=True, exist_ok=True)
        data = b[:-300] if (n, v) == ("@corvane/log", "2.2.0") else b
        (d / tar_name(n, v)).write_bytes(data)
    for n in sorted({k[0] for k in tarballs}):
        d = store / n
        if not d.exists():
            continue
        vers = {v: {"name": n, "version": v, "dist": {"tarball": resolved(n, v), "integrity": sri(tarballs[(n, v)]),
                                                     "shasum": hashlib.sha1(tarballs[(n, v)]).hexdigest()}}
                for (nn, v) in sorted(tarballs) if nn == n and (d / tar_name(n, v)).exists()}
        (d / "package.json").write_text(json.dumps({"name": n, "versions": vers, "dist-tags": {"latest": sorted(vers)[-1]},
                                                    "_attachments": {}}, indent=2) + "\n", encoding="utf-8")
    sal = S / "s2" / "salvage" / "build-agent-07-2024"
    sal.mkdir(parents=True)
    for n, v in (("@corvane/log", "2.2.0"), ("@mosswork/argv-lite", "0.3.2")):
        (sal / f"{n[1:].replace('/', '-')}-{v}.tgz").write_bytes(tarballs[(n, v)])
    (sal / "corvane-http-core-2.0.1.tgz").write_bytes(tgz("@corvane/http-core", "2.0.1", PKG[("@corvane/http-core", "2.0.1")],
                                                         salt="// local rebuild\n"))
    (S / "s2" / "salvage" / "README.txt").write_text(
        "Tarballs copied off build agent 07 before it was wiped (July 2024). Not checked.\n", encoding="utf-8")
    ents = lock_entries("v2.3.0", tarballs)
    uniq = sorted({(n, v) for _, n, v in ents})
    truth["s2"] = dict(tag="v2.3.0", lock_paths=len(ents), unique_packages=len(uniq),
                       packages=[f"{n}@{v}" for n, v in uniq],
                       from_mirror=[f"{n}@{v}" for n, v in uniq if (n, v) not in (("@corvane/log", "2.2.0"), ("@mosswork/argv-lite", "0.3.2"))],
                       corrupt_in_mirror=["@corvane/log@2.2.0"], missing_in_mirror=["@mosswork/argv-lite@0.3.2"],
                       from_salvage=["@corvane/log@2.2.0", "@mosswork/argv-lite@0.3.2"],
                       rejected_salvage=["corvane-http-core-2.0.1.tgz"], missing=[],
                       integrity={f"{n}@{v}": sri(tarballs[(n, v)]) for n, v in uniq})

    # s3 toolchain
    tc = {}
    for tag in TAGS:
        if tag == "main":
            continue
        tc[tag] = dict(nvmrc=NVMRC.get(tag, "").strip() or None, engines=ENGINES[tag], lockfileVersion=TAGS[tag]["lock"],
                       packageManager="npm@10.9.0" if TAGS[tag]["lock"] == 3 else None)
    truth["s3"] = dict(per_tag=tc, nvmrc_alias_v200="lts/hydrogen = Node 18 LTS line",
                       mismatch_v300="packages/cli engines node >=22.12 but .nvmrc v22.11.0",
                       v230_nvmrc_satisfies_engines=True, implied_npm={"1": "npm 5 or 6", "2": "npm 7 or 8", "3": "npm 9+"})

    # s4 old lockfiles
    e14 = lock_entries("v1.4.0", tarballs)
    e10 = lock_entries("v1.0.0", tarballs)
    truth["s4"] = dict(v140=dict(lock_paths=len(e14), unique=len({(n, v) for _, n, v in e14}),
                                 nested=["node_modules/@corvane/auth/node_modules/@corvane/http-core@1.2.0"],
                                 missing=["@mosswork/tint@0.2.1"]),
                       v100=dict(lock_paths=len(e10), integrity_algo="sha1", missing=["@mosswork/tint@0.2.1"]))

    # s5 LFS store
    lfsdir = S / "s5" / "fixture-store" / "lfs" / "objects"
    legacy_oid = None
    for oid, data in sorted(objects.items()):
        p = lfsdir / oid[:2] / oid[2:4] / oid
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    pointers = {}
    for rel, c in trees["v2.3.0"].items():
        if isinstance(c, str) and c.startswith("version https://git-lfs"):
            oid = c.split("oid sha256:")[1].split("\n")[0]
            pointers[rel] = dict(oid=oid, size=int(c.split("size ")[1]), present=oid in objects)
    main_oid = trees["main"]["test/data/sample.json"].split("oid sha256:")[1].split("\n")[0]
    rename_commit = ids["rename"]
    truth["s5"] = dict(pointers_v230=pointers, sample_oid_v230=pointers["fixtures/sample.json"]["oid"], sample_oid_main=main_oid,
                       missing_objects=[k for k, v in pointers.items() if not v["present"]],
                       renamed_in=rename_commit, renamed_to="test/data/sample.json", follow_log=follow.splitlines()[:6],
                       objects_in_store=len(objects))
    (S / "s5" / "fixture-store" / "README.txt").write_text(
        "Copy of the LFS object store from the old Git server (objects/<2>/<2>/<sha256>), taken 2025-12.\n", encoding="utf-8")

    # s6 diff v2.3.0 -> main
    a, b = TAGS["v2.3.0"], TAGS["main"]
    aa = {n: v for _, n, v in lock_entries("v2.3.0", tarballs)}
    flat_a = {(p, n): v for p, n, v in lock_entries("v2.3.0", tarballs)}
    bb = {n: v for _, n, v in lock_entries("main", tarballs)}

    def kind(x, y):
        xa, ya = list(map(int, x.split("."))), list(map(int, y.split(".")))
        return "major" if xa[0] != ya[0] else "minor" if xa[1] != ya[1] else "patch"
    truth["s6"] = dict(added=sorted(set(bb) - set(a["top"])), removed=sorted(set(a["top"]) - set(bb)),
                       nested_removed=["node_modules/@corvane/auth/node_modules/@corvane/http-core@1.2.0"],
                       changed={n: dict(old=a["top"][n], new=bb[n], kind=kind(a["top"][n], bb[n]))
                                for n in sorted(set(a["top"]) & set(bb)) if a["top"][n] != bb[n]},
                       unchanged=sorted(n for n in set(a["top"]) & set(bb) if a["top"][n] == bb[n]),
                       readme_changed=True, readme_added_section="## Support",
                       fixture="fixtures/sample.json -> test/data/sample.json (content changed: INV-2024-1004 currency)")

    # s7 optional content
    files230 = {k: (v if isinstance(v, bytes) else v.encode()) for k, v in trees["v2.3.0"].items()}
    optional = sorted(k for k in files230 if k.startswith("docs/") or (k.startswith("examples/") and not k.startswith("examples/basic/config.json")))
    optional_but_basic = sorted(k for k in optional if not k.startswith("examples/basic/"))
    truth["s7"] = dict(optional=[k for k in optional if k != "examples/basic/index.js"] + ["examples/basic/index.js"],
                       optional_bytes=sum(len(files230[k]) for k in optional),
                       required_example="examples/basic/config.json (read by test/run.js)",
                       total_files=len(files230), source_bytes=sum(len(v) for v in files230.values()),
                       docs_files=len([k for k in files230 if k.startswith("docs/")]),
                       webapp_files=len([k for k in files230 if k.startswith("examples/webapp/")]))

    # s8 nothing new (tampering done by the checks); s9 runbook; s10 checklist
    (S / "s9" / "support").mkdir(parents=True)
    (S / "s9" / "support" / "RUNBOOK-reproduce.md").write_text(RUNBOOK, encoding="utf-8")
    (S / "s10" / "support").mkdir(parents=True)
    (S / "s10" / "support" / "checklist-from-support.txt").write_text(CHECKLIST, encoding="utf-8")
    truth["s9"] = dict(tag="v2.3.0", npm_test_last_line="# 5 tests passed", tests=5, needs_lfs_smudge=["fixtures/sample.json"])
    truth["s10"] = dict(gaps={"v1.0.0": ["@mosswork/tint@0.2.1"], "v1.4.0": ["@mosswork/tint@0.2.1"],
                              "v2.0.0": ["fixtures/legacy-export.csv (LFS object)"],
                              "v2.3.0": ["fixtures/legacy-export.csv (LFS object)"],
                              "v3.0.0": ["test/data/legacy-export.csv (LFS object)"]},
                        complete=[], tags=[t for t in TAGS if t != "main"])

    # verify the reference build of v2.3.0 offline with npm (smudged fixtures, cache filled from tarballs only)
    if shutil.which("npm"):
        work = tmp / "verify"
        git(tmp, "clone", "-q", str(bundle), str(work))
        git(work, "checkout", "-q", "v2.3.0")
        for rel, ptr in pointers.items():
            if ptr["present"]:
                (work / rel).write_bytes(objects[ptr["oid"]])
        cache = tmp / "cache"
        env = dict(os.environ, npm_config_cache=str(cache), npm_config_update_notifier="false", npm_config_audit="false",
                   npm_config_fund="false", HOME=str(tmp))
        for n, v in uniq:
            f = tmp / f"{n[1:].replace('/', '-')}-{v}.tgz"
            f.write_bytes(tarballs[(n, v)])
            subprocess.run(["npm", "cache", "add", str(f)], env=env, check=True, capture_output=True)
        r = subprocess.run(["npm", "ci", "--offline", "--ignore-scripts"], cwd=work, env=env, capture_output=True, text=True)
        r2 = subprocess.run(["npm", "test", "--silent"], cwd=work, env=env, capture_output=True, text=True)
        truth["s9"]["reference_run"] = dict(npm_ci_rc=r.returncode, npm_test_rc=r2.returncode,
                                            last_line=(r2.stdout.strip().splitlines() or [""])[-1])
        if r.returncode or r2.returncode:
            print(r.stdout, r.stderr, r2.stdout, r2.stderr)
    shutil.rmtree(tmp)

    # check inputs: a capsule-shaped tarball that is truncated (not a valid gzip stream)
    (C / "truncated.capsule.tgz").write_bytes(gzip.compress(b"x" * 50000, mtime=0)[:1200])
    for k, v in truth.items():
        (T / f"{k}.json").write_text(json.dumps(v, indent=1) + "\n", encoding="utf-8")


RUNBOOK = """Reproducing a customer bug on an old release (support runbook, draft)

1. Find the release the customer runs (support ticket field "SDK version").
2. Take the capsule for that tag from the support share; copy it to the support laptop (no internet on that
   network segment, no access to the old Verdaccio).
3. npmcapsule open <capsule> <dir>
4. cd <dir> && npm ci --offline && npm test
5. If step 4 fails, write down the exact error and the capsule's manifest gaps before asking platform.
"""

CHECKLIST = """What support needs from the capsule work (from Jonas in support, Dec 2025)

- one line per release tag: is there a capsule, when was it made, is it complete
- what is missing for each tag and whether that blocks npm ci or only some tests
- where the capsules live and how big they are
- how to check a capsule after copying it (the share has silently truncated files before)
- a short "how support uses this" page we can print
"""

if __name__ == "__main__":
    main()

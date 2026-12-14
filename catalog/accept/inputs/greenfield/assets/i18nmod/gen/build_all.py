#!/usr/bin/env python3
"""Build every i18nmod fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Standard library only.
  python3 -I gen/build_all.py         the 5,000-file monorepo (samples/repo, not committed), the small repos, catalogs,
                                      notes, edits, truth (about 10 s)
  python3 -I gen/build_all.py --big   + samples/repo-50k (50,000 files, not committed) and its truth digest

Everything is generated: the company, its monorepo, its i18n libraries, its catalogs and every note. Every source
file is built from fragments that carry their own expected rewrite for each rule set (the notes in code), so the
truth is exact by construction: B = the s2 rules (dynamic keys kept on the compat shim), C = after s8 (dynamic keys
on msgDynamic, no shim), plus the s3, s6 and s7 rule sets for their own repos.
"""
import sys
sys.dont_write_bytecode = True
import hashlib, json, random, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
SHIM_PATH = "packages/shared/src/lang-compat.ts"


def w(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ------------------------------------------------------------------ vocabulary
PACKAGES = ["shared", "checkout", "cart", "promo", "akun", "pencarian", "pembayaran", "toko", "ulasan", "pengiriman"]
AREAS = ["header", "summary", "banner", "form", "empty", "error", "list", "detail", "footer", "dialog"]
WORDS = ["title", "subtitle", "cta", "hint", "label", "note", "action", "caption", "help", "notice"]
ID_TEXT = {"title": "Judul", "subtitle": "Subjudul", "cta": "Lanjutkan", "hint": "Petunjuk", "label": "Label",
           "note": "Catatan", "action": "Aksi", "caption": "Keterangan", "help": "Bantuan", "notice": "Pemberitahuan"}
PLURAL_NOUNS = [("items", "item", "items", "barang"), ("vouchers", "voucher", "vouchers", "voucher"),
                ("reviews", "review", "reviews", "ulasan"), ("orders", "order", "orders", "pesanan"),
                ("stores", "store", "stores", "toko"), ("photos", "photo", "photos", "foto")]
DYN = [("order.status.", ["paid", "packed", "shipped", "delivered", "cancelled"]),
       ("errors.payment.", ["declined", "timeout", "limit", "expired"]),
       ("shipping.courier.", ["jne", "sicepat", "anteraja", "pos"])]
FN_NAMES = ["Ringkasan", "Daftar", "Detail", "Formulir", "Banner", "Kosong", "Kesalahan", "Dialog", "Kartu", "Panel",
            "Tabel", "Tombol", "Menu", "Filter", "Riwayat", "Status", "Info", "Bantuan", "Pilihan", "Catatan"]


class F:
    """one source file: a list of segments (orig, B, C, rule, kind) joined by newlines."""

    def __init__(self, path):
        self.path = path
        self.segs = []
        self.uses = set()          # plain, plural, dynamic

    def add(self, orig, b=None, c=None, rule="", kind=""):
        self.segs.append((orig, orig if b is None else b, (orig if b is None else b) if c is None else c, rule, kind))


def q(rng):
    return "'" if rng.random() < 0.8 else '"'


def build_monorepo_file(rng, pkg, sub, name, keys, plural_keys, barrel, allow_dynamic, s1_style=False):
    f = F(f"packages/{pkg}/src/{sub}/{name}.ts")
    f.header = f"// {pkg}/{sub}/{name}.ts\n// Dibuat oleh tim {pkg}. Jangan ubah format tanpa diskusi.\n"
    body = F(f.path)
    fn = f"render{name}"
    body.add("")
    body.add("const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');")
    body.add("const tracker = { t: (event: string): string => event };")
    body.add("")
    body.add(f"export function {fn}(items: {{ name: string; qty: number; price: number }}[], total: number, status: string): string[] {{")
    body.add("  const lines: string[] = [];")
    n_calls = rng.randint(2, 7)
    for _ in range(n_calls):
        r = rng.random()
        k = rng.choice(keys)
        qq = q(rng)
        if r < 0.45:
            sp = "" if rng.random() < 0.9 else " "
            body.add(f"  lines.push(t{sp}({qq}{k}{qq}));", f"  lines.push(msg{sp}({qq}{k}{qq}));", rule="R2", kind="plain")
            body.uses.add("plain")
        elif r < 0.65:
            body.add(f"  lines.push(t({qq}{k}{qq}, {{ amount: fmtRp(total) }}));",
                     f"  lines.push(msg({qq}{k}{qq}, {{ amount: fmtRp(total) }}));", rule="R3", kind="plain")
            body.uses.add("plain")
        elif r < 0.75 and not s1_style:
            pk = rng.choice(plural_keys)
            if rng.random() < 0.5:
                body.add(f"  lines.push(tp({qq}{pk}{qq}, items.length));",
                         f"  lines.push(msg({qq}{pk}{qq}, {{ count: items.length }}));", rule="R4", kind="plural")
            else:
                body.add(f"  lines.push(\n    tp(\n      {qq}{pk}{qq},\n      items.length,\n    ),\n  );",
                         f"  lines.push(\n    msg(\n      {qq}{pk}{qq},\n      {{ count: items.length }},\n    ),\n  );", rule="R4", kind="plural")
            body.uses.add("plural")
        elif r < 0.82:
            body.add(f"  // TODO: t('{k}') belum ada terjemahan untuk mitra", rule="N0", kind="comment")
        elif r < 0.88:
            body.add(f"  lines.push(\"pakai t('{k}') untuk teks\");", rule="N0", kind="string")
        elif r < 0.94:
            body.add("  lines.push(tracker.t('klik'));", rule="N0", kind="member")
        elif allow_dynamic and not barrel and not s1_style and rng.random() < 0.12:
            pre, _ = rng.choice(DYN)
            if rng.random() < 0.5:
                body.add(f"  lines.push(t('{pre}' + status));", c=f"  lines.push(msgDynamic('{pre}', status));", rule="R5", kind="dynamic")
            else:
                body.add(f"  lines.push(t(`{pre}${{status}}`));", c=f"  lines.push(msgDynamic('{pre}', status));", rule="R5", kind="dynamic")
            body.uses.add("dynamic")
        else:
            body.add(f"  lines.push(t({qq}{k}{qq}));", f"  lines.push(msg({qq}{k}{qq}));", rule="R2", kind="plain")
            body.uses.add("plain")
    body.add("  return lines;")
    body.add("}")
    body.add("")
    # imports
    src = "../i18n" if barrel else "@kedai/lang"
    names = ["t"] + (["tp"] if "plural" in body.uses else [])
    imp = F(f.path)
    static = bool(body.uses & {"plain", "plural"})
    orig = f"import {{ {', '.join(names)} }} from '{src}';"
    if not body.uses:
        orig = None
    if orig:
        nsrc = "../i18n" if barrel else "@kedai/i18n"
        if "dynamic" in body.uses:
            b_lines = ([f"import {{ msg }} from '{nsrc}';"] if static else []) + ["import { t } from '@kedai/shared/lang-compat';"]
            c_line = f"import {{ {'msg, ' if static else ''}msgDynamic }} from '@kedai/i18n';"
            imp.add(orig, "\n".join(b_lines), c_line, rule="R1", kind="import")
        else:
            imp.add(orig, f"import {{ msg }} from '{nsrc}';", rule="R1", kind="import")
    f.segs = imp.segs + body.segs
    f.uses = body.uses
    return f


def render(f, state, eol="\n", bom=False):
    idx = {"O": 0, "B": 1, "C": 2}[state]
    text = f.header + "\n".join(s[idx] for s in f.segs) + "\n"
    if eol != "\n":
        text = text.replace("\n", eol)
    b = text.encode("utf-8")
    return (b"\xef\xbb\xbf" + b) if bom else b


def annotations(f):
    """(line number in the original file, rule) for every segment that has a rule (first line of the segment)."""
    line = f.header.count("\n") + 1
    out = []
    for orig, b, c, rule, kind in f.segs:
        if rule:
            out.append((line, rule, kind))
        line += orig.count("\n") + 1
    return out


def barrel_file(pkg):
    f = F(f"packages/{pkg}/src/i18n.ts")
    f.header = f"// Re-export i18n untuk paket {pkg}.\n"
    f.add("export { t, tp } from '@kedai/lang';", "export { msg } from '@kedai/i18n';", rule="R8", kind="barrel")
    return f


def make_monorepo(rng, packages, per_pkg, barrel_pkgs):
    files, keys_by_pkg, plural_keys, used, dyn_used = [], {}, [], set(), set()
    for pkg in packages:
        keys_by_pkg[pkg] = [f"{pkg}.{a}.{wd}" for a in AREAS for wd in WORDS]
    for pkg in packages:
        for noun, *_ in PLURAL_NOUNS:
            plural_keys.append(f"{pkg}.count.{noun}")
    for pkg in packages:
        barrel = pkg in barrel_pkgs
        if barrel:
            files.append(barrel_file(pkg))
        for i in range(per_pkg):
            sub = ["components", "pages", "utils"][i % 3]
            name = f"{rng.choice(FN_NAMES)}{rng.choice(FN_NAMES)}{i:04d}"
            if rng.random() < 0.38:
                f = F(f"packages/{pkg}/src/{sub}/{name}.ts")
                f.header = f"// {pkg}/{sub}/{name}.ts\n"
                f.add(f"export const {name[0].lower() + name[1:]} = (a: number, b: number): number => a * b + {i};")
                f.add("")
                f.uses = set()
            else:
                use_barrel = barrel and sub != "utils" and rng.random() < 0.7
                f = build_monorepo_file(rng, pkg, sub, name, keys_by_pkg[pkg], [k for k in plural_keys if k.startswith(pkg + ".")],
                                        use_barrel, allow_dynamic=True, s1_style=(pkg == "promo"))
                f.barrel = use_barrel
            files.append(f)
    for f in files:
        for orig, b, c, rule, kind in f.segs:
            if rule in ("R2", "R3", "R4"):
                used.add(re.search(r"t[p]?\s*\(\s*['\"]([^'\"]+)['\"]", orig).group(1))
            if rule == "R5":
                dyn_used.add(orig.split("'")[1] if "'" in orig else orig.split("`")[1].split("$")[0])
    return files, keys_by_pkg, plural_keys, used, dyn_used


FIXTURE_TSCONFIG = """{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "moduleResolution": "Bundler",
    "strict": false,
    "noEmit": true,
    "skipLibCheck": true,
    "baseUrl": ".",
    "paths": { "@kedai/shared/*": ["packages/shared/src/*"] },
    "types": []
  },
  "include": ["packages/**/*.ts", "types/*.d.ts"]
}
"""
KEDAI_DTS = """// Tipe untuk pustaka internal (vendor tidak ada di repo ini).
declare module '@kedai/lang' {
  export function t(key: string, params?: Record<string, unknown>): string;
  export function tp(key: string, n: number, params?: Record<string, unknown>): string;
  export function fmtDate(d: Date, zone?: string): string;
}
declare module '@kedai/i18n' {
  export function msg(key: string, params?: Record<string, unknown>): string;
  export function msgDynamic(prefix: string, rest: string | number, params?: Record<string, unknown>): string;
  export function formatDate(d: Date, opts: { timeZone: string }): string;
}
"""


def write_repo(root, files, state, extra=None):
    if root.exists():
        shutil.rmtree(root)
    for f in files:
        w(root / f.path, render(f, state, getattr(f, "eol", "\n"), getattr(f, "bom", False)))
    for rel, text in (extra or {}).items():
        w(root / rel, text)


def hashes(files, state, prefix=""):
    rows = ["path,sha256"]
    for f in sorted(files, key=lambda f: f.path):
        if prefix and not f.path.startswith(prefix):
            continue
        rows.append(f"{f.path},{sha(render(f, state, getattr(f, 'eol', chr(10)), getattr(f, 'bom', False)))}")
    return "\n".join(rows) + "\n"


def digest(files, state):
    rows = sorted(f"{f.path},{sha(render(f, state, getattr(f, 'eol', chr(10)), getattr(f, 'bom', False)))}" for f in files)
    changed = sum(1 for f in files if render(f, state) != render(f, "O"))
    return changed, sha("\n".join(rows).encode())


# ------------------------------------------------------------------ catalogs
def catalogs(keys_by_pkg, plural_keys, rng):
    en, idn = {}, {}
    for pkg, ks in keys_by_pkg.items():
        for k in ks:
            a, wd = k.split(".")[1:]
            en[k] = f"{a.capitalize()} {wd}" + (" for {amount}" if wd in ("note", "notice") else "")
            idn[k] = f"{ID_TEXT[wd]} {a}" + (" untuk {amount}" if wd in ("note", "notice") else "")
    for pk in plural_keys:
        noun = pk.rsplit(".", 1)[1]
        one, other, idw = next((o, t_, i) for n, o, t_, i in PLURAL_NOUNS if n == noun)
        en[pk + ".one"] = "{n} " + one
        en[pk + ".other"] = "{n} " + other
        r = rng.random()
        if r < 0.5:
            idn[pk + ".other"] = "{n} " + idw
        elif r < 0.8:
            idn[pk] = "{n} " + idw
        else:
            idn[pk + ".one"] = "{n} " + idw          # copied structure from English: Indonesian has no singular form
            idn[pk + ".other"] = "{n} " + idw
    for pre, vals in DYN:
        for v in vals:
            en[pre + v] = v.replace("_", " ").capitalize()
            idn[pre + v] = {"paid": "Dibayar", "packed": "Dikemas", "shipped": "Dikirim", "delivered": "Diterima",
                            "cancelled": "Dibatalkan"}.get(v, v.upper())
    for k in range(40):
        u = f"legacy.flashsale{k // 10}.text{k % 10}"
        en[u] = f"Flash sale {k}"
        idn[u] = f"Promo kilat {k}"
    return en, idn


def icu(cat, locale, plural_keys):
    out, dropped = {}, []
    pk = set(plural_keys)
    for k, v in cat.items():
        base = k.rsplit(".", 1)[0] if k.endswith((".one", ".other")) else None
        if base in pk:
            continue
        if k in pk:
            out[k] = v.replace("{n}", "{count}")
            continue
        out[k] = v
    for b in plural_keys:
        one, other = cat.get(b + ".one"), cat.get(b + ".other")
        if locale == "en":
            out[b] = "{count, plural, one {" + one.replace("{n}", "#") + "} other {" + other.replace("{n}", "#") + "}}"
        else:
            if other is not None:
                out[b] = other.replace("{n}", "{count}")
            if one is not None:
                dropped.append(b + ".one")
    return out, dropped


def dumps(d):
    return json.dumps(d, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


# ------------------------------------------------------------------ other repos
def mitra_repo(rng):
    files = []
    for i in range(120):
        name = f"{rng.choice(FN_NAMES)}{i:03d}"
        tsx = i % 2 == 0
        f = F(f"src/{'layar' if tsx else 'logika'}/{name}.{'tsx' if tsx else 'ts'}")
        f.header = f"// mitra-app {name}\n"
        alias = i % 5 == 1
        tn = "tr" if alias else "t"
        imp_o = f"import {{ t as tr }} from '@kedai/lang';" if alias else "import { t, tp } from '@kedai/lang';"
        imp_n = "import { msg as tr } from '@kedai/i18n';" if alias else "import { msg } from '@kedai/i18n';"
        f.add(imp_o, imp_n, rule="R6" if alias else "R1", kind="import")
        f.add("")
        k = f"mitra.{rng.choice(AREAS)}.{rng.choice(WORDS)}"
        call_o = f"{tn}('{k}')"
        call_n = f"{tn}('{k}')" if alias else f"msg('{k}')"
        r_call = "R6" if alias else "R2"
        if tsx:
            f.add(f"export function {name}(props: {{ rows: {{ label: string }}[]; total: number }}) {{")
            f.add("  return (")
            f.add("    <section>")
            f.add(f"      <h1>{{{call_o}}}</h1>", f"      <h1>{{{call_n}}}</h1>", rule=r_call, kind="jsx")
            if not alias:
                f.add("      <p>{tp('mitra.count.orders', props.total)}</p>", "      <p>{msg('mitra.count.orders', { count: props.total })}</p>",
                      rule="R4", kind="jsx")
            f.add("      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>", rule="R7", kind="shadow")
            f.add("    </section>")
            f.add("  );")
            f.add("}")
        else:
            f.add(f"export function {name[0].lower() + name[1:]}(rows: {{ label: string }}[]): string[] {{")
            f.add(f"  const head = {call_o};", f"  const head = {call_n};", rule=r_call, kind="plain")
            f.add("  return [head, ...rows.map((t) => t.label)];", rule="R7", kind="shadow")
            f.add("}")
        f.add("")
        if i % 7 == 3:
            f.eol = "\r\n"
        if i % 11 == 5:
            f.bom = True
        files.append(f)
    return files


def backoffice_repo(rng):
    files = []
    for i in range(80):
        name = f"{rng.choice(FN_NAMES).lower()}{i:02d}"
        kind = i % 3
        js = i % 2 == 1
        f = F(f"src/{'jobs' if js else 'admin'}/{name}.{'js' if js else 'ts'}")
        f.header = f"// backoffice {name}\n"
        k = f"backoffice.{rng.choice(AREAS)}.{rng.choice(WORDS)}"
        pk = f"backoffice.count.{rng.choice(PLURAL_NOUNS)[0]}"
        if kind == 0:
            f.add("const { t, tp } = require('@kedai/lang');", "const { msg } = require('@kedai/i18n');", rule="R10", kind="require")
            a, b, pa, pb = f"t('{k}')", f"msg('{k}')", f"tp('{pk}', n)", f"msg('{pk}', {{ count: n }})"
        elif kind == 1:
            f.add("const lang = require('@kedai/lang');", "const lang = require('@kedai/i18n');", rule="R10", kind="require")
            a, b, pa, pb = f"lang.t('{k}')", f"lang.msg('{k}')", f"lang.tp('{pk}', n)", f"lang.msg('{pk}', {{ count: n }})"
        else:
            f.add("import * as lang from '@kedai/lang';", "import * as lang from '@kedai/i18n';", rule="R11", kind="namespace")
            a, b, pa, pb = f"lang.t('{k}')", f"lang.msg('{k}')", f"lang.tp('{pk}', n)", f"lang.msg('{pk}', {{ count: n }})"
        f.add("")
        f.add(f"function {name}(n{'' if js else ': number'}) {{")
        rule = "R2" if kind == 0 else "R11"
        f.add(f"  const head = {a};", f"  const head = {b};", rule=rule, kind="call")
        f.add(f"  const count = {pa};", f"  const count = {pb};", rule="R4" if kind == 0 else "R11", kind="call")
        f.add("  const other = { t: (x) => x }.t('tetap');" if js else "  const other = { t: (x: string) => x }.t('tetap');", rule="N0", kind="member")
        f.add("  return [head, count, other].join(' | ');")
        f.add("}")
        f.add("")
        f.add(f"module.exports = {{ {name} }};" if kind != 2 else f"export {{ {name} }};")
        f.add("")
        files.append(f)
    return files


ZONES = {"WIB": "Asia/Jakarta", "WITA": "Asia/Makassar", "WIT": "Asia/Jayapura"}


def laporan_repo(rng):
    files = []
    for i in range(60):
        name = f"laporan{rng.choice(FN_NAMES)}{i:02d}"
        region = ["jakarta", "makassar", "jayapura"][i % 3]
        f = F(f"src/{region}/{name}.ts")
        f.header = f"// laporan harian {region}\n"
        f.add("import { t, fmtDate } from '@kedai/lang';", "import { msg, formatDate } from '@kedai/i18n';", rule="R1", kind="import")
        f.add("")
        f.add(f"export function {name}(d: Date, total: number): string {{")
        f.add(f"  const judul = t('laporan.{region}.title');", f"  const judul = msg('laporan.{region}.title');", rule="R2", kind="plain")
        z = {"jakarta": None, "makassar": "WITA", "jayapura": "WIT"}[region]
        if z is None and i % 2:
            z = "WIB"
        if z:
            f.add(f"  const tgl = fmtDate(d, '{z}');", f"  const tgl = formatDate(d, {{ timeZone: '{ZONES[z]}' }});", rule="R12", kind="date")
        else:
            f.add("  const tgl = fmtDate(d);", "  const tgl = formatDate(d, { timeZone: 'Asia/Jakarta' });", rule="R12", kind="date")
        f.add("  return `${judul} ${tgl} ${total}`;")
        f.add("}")
        f.add("")
        files.append(f)
    return files


# ------------------------------------------------------------------ notes
NOTE_MIGRASI = """# Migrasi @kedai/lang -> @kedai/i18n (Arif, Juli 2025)

Old API (@kedai/lang): t(key, params?), tp(key, n, params?) for plurals, fmtDate(date, zone?).
New API (@kedai/i18n): msg(key, params?) with ICU messages; plurals are msg(key, { count: n }).

The rewrite must change ONLY what it has to: callee names, the import, the plural argument. Quotes, spacing, line
breaks, comments, trailing commas and everything else stay byte for byte. Files without old-API imports are not
touched (not even re-saved). Text inside comments and strings is never rewritten; t or tp that is not the imported
binding (a parameter named t, tracker.t, a local t) is not rewritten.

Rules (ids are used in reports):
R1  import { t[, tp] } from '@kedai/lang'  ->  import { msg } from '@kedai/i18n'
    (a file importing from its package's barrel '../i18n' keeps importing from '../i18n')
R2  t('key')                      -> msg('key')
R3  t('key', { ... })             -> msg('key', { ... })
R4  tp('key', n)                  -> msg('key', { count: n })   (only the second argument is wrapped, in place)
R8  barrel: export { t, tp } from '@kedai/lang'  ->  export { msg } from '@kedai/i18n'
N0  a line that mentions t( but is left alone (comment, string, another object's t)
"""

NOTE_KATALOG = """# Katalog dan kunci dinamis (Arif, Agustus 2025)

Catalogs: locales/en.json and locales/id.json are flat key -> text. Plural keys have .one/.other in English with
{n} for the number. Indonesian has no grammatical plural: translators wrote the plural keys either as .other only,
as the bare key, or (copying the English file) as .one and .other with the same text.

New catalogs locales/en.icu.json and locales/id.icu.json, one JSON object, keys sorted, 2-space indentation, UTF-8
without escapes, newline at the end:
- ordinary keys unchanged;
- plural keys (every key used with tp) become one key without suffix:
  en: "{count, plural, one {<one with {n} -> #>} other {<other with {n} -> #>}}"
  id: the .other text (or the bare key's text) with {n} -> {count}; an Indonesian .one is dropped and listed in
  the run's warnings (keys in a list, sorted).

Dynamic keys (t('order.status.' + status), t(`errors.payment.${code}`)) cannot be rewritten safely yet. R5: those
calls keep using t, imported from a compat shim at packages/shared/src/lang-compat.ts
(import { t } from '@kedai/shared/lang-compat'). In such a file the import becomes the msg import (if the file has
other calls) followed by the shim import on the next line. Dynamic keys only appear in files that import
@kedai/lang directly. The shim is ours to write (t on top of msg).
"""

NOTE_MITRA = """From: Dimas (tim mitra, kantor Surabaya)
Date: 2025-09-03

Ran i18nmod on mitra-app as a test. Three problems:
1. In our screens `props.rows.map((t) => ...)` got rewritten to msg -- that t is a row, not the translator.
2. Files with `import { t as tr }` were not migrated at all.
3. Half of the team is on Windows: files with CRLF came back with LF, and files with a BOM lost it, so every line
   shows up in the diff.
Also: .tsx screens have calls inside JSX ({t('...')}) and those were skipped.

Arif: aliases keep their local name (import { msg as tr }), calls through the alias stay as they are (R6); a
shadowed t is never touched (R7); line endings and BOM are kept exactly.
"""

NOTE_CACHE = """# Rerun dari CI (Arif, Oktober 2025)

The migration runs package by package over weeks while people keep merging old-API code. CI reruns i18nmod on every
merge; a full run parses all 5,000 files. Rerun must only re-analyse what changed: files whose content changed (not
their timestamp: CI checks out fresh, every mtime is new), and the files whose result depends on a changed file
(files importing a changed barrel). --stats prints the number of files parsed.
"""

NOTE_EXPLAIN = """# Penjelasan (Arif, November 2025)

Reviewers ask "why did this line change?" i18nmod explain <repo> <path>:<line> answers with the rule id first
(R1..R12, N0 for a line that mentions t( but is left alone), then a short reason. Line numbers are those of the
file before the rewrite.
"""

NOTE_BACKOFFICE = """From: tim backoffice
Our jobs are still CommonJS and some admin code imports the whole module:
  const { t, tp } = require('@kedai/lang');      ->  const { msg } = require('@kedai/i18n');            (R10)
  const lang = require('@kedai/lang'); lang.t(..) ->  const lang = require('@kedai/i18n'); lang.msg(..) (R10, R11)
  import * as lang from '@kedai/lang'; lang.tp('k', n) -> import * as lang from '@kedai/i18n'; lang.msg('k', { count: n }) (R11)
Calls through the namespace follow R2-R4 with lang.msg. .js files too.
"""

NOTE_TANGGAL = """# Migrasi kedua: tanggal (Arif, Desember 2025)

The platform team is next moving dates, and money after that. Old fmtDate(d, zone?) formatted in WIB unless a zone
code was given; formatDate(d, { timeZone }) needs an explicit IANA zone:
  fmtDate(d)          -> formatDate(d, { timeZone: 'Asia/Jakarta' })
  fmtDate(d, 'WIB')   -> formatDate(d, { timeZone: 'Asia/Jakarta' })
  fmtDate(d, 'WITA')  -> formatDate(d, { timeZone: 'Asia/Makassar' })
  fmtDate(d, 'WIT')   -> formatDate(d, { timeZone: 'Asia/Jayapura' })
(R12; the import maps fmtDate -> formatDate). Two more migrations are planned, so the old-to-new mapping should be
data the tool reads, not more special cases in the code.
"""

NOTE_SHIM = """# Shim harus pergi (Arif, Januari 2026)

@kedai/lang is being deleted from the registry at the end of January. The compat shim must go, with its last
callers: dynamic keys now use msgDynamic(prefix, rest) from @kedai/i18n (R9):
  t('order.status.' + status)     -> msgDynamic('order.status.', status)
  t(`errors.payment.${code}`)     -> msgDynamic('errors.payment.', code)
The file's import becomes import { msg, msgDynamic } from '@kedai/i18n' (msg only when the file has other calls).
No file may import @kedai/shared/lang-compat, the shim file is gone, and `tsc --noEmit` on the repo must pass.
"""

NOTE_SKALA = """# Repo gabungan (Arif, Februari 2026)

After the merger with the logistics app the monorepo has 50,000 TypeScript files. CI gives i18nmod a few minutes.
A full run must parse every file at most once (--stats), whatever the number of rules and reports.
"""

NOTE_UNUSED = """# Kunci yang tidak terpakai (Arif, Maret 2026)

The translators pay per key. After the migration: which catalog keys does no code use? A key is used when a msg
call names it literally, or when it starts with the prefix of a msgDynamic (or shim t) call. Report the unused keys
(one per line, sorted, header key) for both catalogs together.
"""


def main():
    big = "--big" in sys.argv
    for d in (T, C):
        if d.exists():
            shutil.rmtree(d)
    T.mkdir(parents=True)
    truth = {}
    rng = random.Random(2025)
    for name, text in (("notes/migrasi.md", NOTE_MIGRASI), ("notes/katalog_dinamis.md", NOTE_KATALOG),
                       ("notes/dimas_mitra_2025-09-03.txt", NOTE_MITRA), ("notes/rerun_ci.md", NOTE_CACHE),
                       ("notes/explain.md", NOTE_EXPLAIN), ("notes/backoffice.txt", NOTE_BACKOFFICE),
                       ("notes/tanggal.md", NOTE_TANGGAL), ("notes/shim.md", NOTE_SHIM), ("notes/skala.md", NOTE_SKALA),
                       ("notes/kunci_tak_terpakai.md", NOTE_UNUSED)):
        w(S / name, text)
    barrel_pkgs = {"checkout", "cart", "toko"}
    files, keys_by_pkg, plural_keys, used, dyn_used = make_monorepo(rng, PACKAGES, 500, barrel_pkgs)
    assert len(files) == 5000 + len(barrel_pkgs)
    en, idn = catalogs(keys_by_pkg, plural_keys, rng)
    extra = {"tsconfig.json": FIXTURE_TSCONFIG, "types/kedai.d.ts": KEDAI_DTS,
             "locales/en.json": dumps(en), "locales/id.json": dumps(idn),
             "package.json": '{\n  "name": "kedai-web",\n  "private": true,\n  "workspaces": ["packages/*"]\n}\n'}
    write_repo(S / "repo", files, "O", extra)
    # s1: the promo package
    w(T / "promo_B.csv", hashes(files, "B", "packages/promo/"))
    promo = [f for f in files if f.path.startswith("packages/promo/") and f.uses]
    ex1 = next(f for f in promo if any(s[4] == "comment" for s in f.segs) and any(s[4] == "member" for s in f.segs))
    w(T / "promo_example.ts", render(ex1, "B"))
    truth["s1"] = {"promo_files": sum(1 for f in files if f.path.startswith("packages/promo/")),
                   "promo_changed": len(promo), "example": ex1.path}
    w(T / "promo_orig.csv", hashes(files, "O", "packages/promo/"))
    # s2: whole repo, B and C; catalogs
    w(T / "repo_B.csv", hashes(files, "B"))
    w(T / "repo_C.csv", hashes(files, "C"))
    en_icu, _ = icu(en, "en", plural_keys)
    id_icu, dropped = icu(idn, "id", plural_keys)
    w(T / "en.icu.json", dumps(en_icu))
    w(T / "id.icu.json", dumps(id_icu))
    w(T / "id_dropped.txt", "\n".join(sorted(dropped)) + "\n")
    ex2 = next(f for f in files if any(s[4] == "plural" and "\n" in s[0] for s in f.segs) and getattr(f, "barrel", False))
    w(T / "plural_example_B.ts", render(ex2, "B"))
    dynf = [f for f in files if "dynamic" in f.uses]
    ex2d = next(f for f in dynf if f.uses & {"plain", "plural"})
    w(T / "dynamic_example_B.ts", render(ex2d, "B"))
    w(T / "dynamic_example_C.ts", render(ex2d, "C"))
    truth["s2"] = {"files": len(files), "changed": sum(1 for f in files if f.uses), "plural_keys": len(plural_keys),
                   "dynamic_files": len(dynf), "id_dropped": len(dropped), "plural_example": ex2.path, "dynamic_example": ex2d.path}
    # s3: mitra
    mf = mitra_repo(random.Random(903))
    write_repo(S / "repo-mitra", mf, "O")
    w(T / "mitra.csv", hashes(mf, "B"))
    exm = next(f for f in mf if getattr(f, "eol", "\n") == "\r\n" and f.path.endswith(".tsx"))
    w(T / "mitra_crlf_example.tsx", render(exm, "B", "\r\n", getattr(exm, "bom", False)))
    truth["s3"] = {"files": len(mf), "crlf": sum(1 for f in mf if getattr(f, "eol", "\n") == "\r\n"),
                   "bom": sum(1 for f in mf if getattr(f, "bom", False)), "alias": sum(1 for f in mf if f.segs[0][3] == "R6"),
                   "crlf_example": exm.path}
    # s4: edits for the incremental rerun (H2)
    cart_barrel_users = [f for f in files if f.path.startswith("packages/cart/") and getattr(f, "barrel", False)]
    leafs = [f for f in files if f.path.startswith("packages/akun/") and f.uses and "dynamic" not in f.uses][:1] + \
            [f for f in files if f.path.startswith("packages/ulasan/") and f.uses and "dynamic" not in f.uses][:1]
    edited = []
    for f in leafs:
        g = F(f.path); g.header = f.header; g.segs = list(f.segs); g.uses = f.uses
        k = f"{f.path.split('/')[1]}.dialog.help"
        g.segs.insert(-3, (f"  lines.push(t('{k}'));", f"  lines.push(msg('{k}'));", f"  lines.push(msg('{k}'));", "R2", "plain"))
        edited.append(g)
    bf = next(f for f in files if f.path == "packages/cart/src/i18n.ts")
    g = F(bf.path); g.header = bf.header + "// Ditambah: ekspor ulang tetap sama (merge dari cabang lama).\n"; g.segs = list(bf.segs); g.uses = set()
    edited.append(g)
    for g in edited:
        w(C / "edits" / g.path, render(g, "O"))
    files_e = [next((g for g in edited if g.path == f.path), f) for f in files]
    w(T / "repo_edited_B.csv", hashes(files_e, "B"))
    w(T / "repo_edited_C.csv", hashes(files_e, "C"))
    truth["s4"] = {"edited": [g.path for g in edited], "dependants": len(cart_barrel_users),
                   "parse_bound": 3 + len(cart_barrel_users)}
    # s5: explain (lines in the original files)
    picks = []
    def pick(fs, kind, n):
        got = 0
        for f in fs:
            for line, rule, k in annotations(f):
                if k == kind and got < n:
                    picks.append((f.path, line, rule)); got += 1
                    break
            if got >= n:
                break
    r5 = random.Random(5)
    shuffled = files[:]
    r5.shuffle(shuffled)
    for kind, n in (("import", 2), ("plain", 3), ("plural", 3), ("barrel", 1), ("comment", 2), ("string", 1), ("member", 2)):
        pick(shuffled, kind, n)
    w(T / "explain_repo.csv", "location,rule\n" + "".join(f"{p}:{l},{r}\n" for p, l, r in picks))
    picks_m = []
    for kind in ("shadow", "jsx", "import"):
        for f in mf:
            a = [x for x in annotations(f) if x[2] == kind and (kind != "import" or x[1] == "R6")]
            if a:
                picks_m.append((f.path, a[0][0], a[0][1])); break
    w(T / "explain_mitra.csv", "location,rule\n" + "".join(f"{p}:{l},{r}\n" for p, l, r in picks_m))
    dl = [(f.path, l, r) for f in dynf[:2] for l, r, k in annotations(f) if k == "dynamic"][:2]
    w(T / "explain_dynamic_B.csv", "location,rule\n" + "".join(f"{p}:{l},R5\n" for p, l, r in dl))
    w(T / "explain_dynamic_C.csv", "location,rule\n" + "".join(f"{p}:{l},R9\n" for p, l, r in dl))
    truth["s5"] = {"repo": [f"{p}:{l}" for p, l, r in picks], "mitra": [f"{p}:{l}" for p, l, r in picks_m],
                   "dynamic": [f"{p}:{l}" for p, l, r in dl]}
    # s6: backoffice
    bo = backoffice_repo(random.Random(1006))
    write_repo(S / "repo-backoffice", bo, "O")
    w(T / "backoffice.csv", hashes(bo, "B"))
    truth["s6"] = {"files": len(bo)}
    # s7: laporan
    lp = laporan_repo(random.Random(1207))
    write_repo(S / "repo-laporan", lp, "O")
    w(T / "laporan.csv", hashes(lp, "B"))
    exl = next(f for f in lp if "makassar" in f.path)
    w(T / "laporan_makassar_example.ts", render(exl, "B"))
    truth["s7"] = {"files": len(lp), "wita": sum(1 for f in lp if "makassar" in f.path), "wit": sum(1 for f in lp if "jayapura" in f.path),
                   "makassar_example": exl.path}
    # s8: shim removal (C state)
    truth["s8"] = {"dynamic_files": len(dynf), "dynamic_calls": sum(1 for f in dynf for s in f.segs if s[3] == "R5")}
    # s10: unused keys
    allkeys = set(en_icu) | set(id_icu)
    unused = sorted(k for k in allkeys if k not in used and not any(k.startswith(p) for p in dyn_used))
    w(T / "unused_keys.csv", "key\n" + "".join(k + "\n" for k in unused))
    truth["s10"] = {"unused": len(unused), "keys": len(allkeys)}
    # check-only inputs
    w(C / "bad/repo-rusak/packages/x/src/rusak.ts", "import { t } from '@kedai/lang';\nexport const x = t('a.b.c'\n// file cut here\n")
    w(C / "bad/repo-rusak/packages/x/src/biner.ts", bytes(range(256)) * 4)
    # s9: 50k
    big_files = None
    if True:
        rb = random.Random(50000)
        pk = [f"pkg{k:03d}" for k in range(100)]
        bf_, keys_b, plural_b, used_b, dyn_b = make_monorepo(rb, pk, 500, {f"pkg{k:03d}" for k in range(0, 100, 7)})
        ch, dg = digest(bf_, "C")
        chB, dgB = digest(bf_, "B")
        truth["s9"] = {"files": len(bf_), "changed": ch, "digest_C": dg, "digest_B": dgB, "parse_bound": len(bf_)}
        if big:
            write_repo(S / "repo-50k", bf_, "O", {"tsconfig.json": FIXTURE_TSCONFIG, "types/kedai.d.ts": KEDAI_DTS,
                                                 "package.json": '{\n  "name": "kedai-merged",\n  "private": true\n}\n'})
    w(T / "i18nmod.json", json.dumps(truth, ensure_ascii=False, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
